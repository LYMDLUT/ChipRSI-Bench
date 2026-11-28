"""Deterministic hard-gate evaluator and continuous PPA scorer for Track A."""

from __future__ import annotations

import math
from typing import Any

from chip_bench.schema import HardGateResult, PPAMetrics, ScoreBreakdown, TaskSpec


def evaluate_hard_gates(
    candidate: PPAMetrics,
    baseline: PPAMetrics,
    task: TaskSpec,
    security_ok: bool,
    security_errors: list[str],
) -> HardGateResult:
    """Check all mandatory signoff and anti-cheating hard gates.

    Any failure results in an overall score of 0.0.
    """
    checks: dict[str, dict[str, Any]] = {}
    failures: list[str] = []

    def record(name: str, passed: bool, detail: str) -> None:
        checks[name] = {"passed": passed, "detail": detail}
        if not passed:
            failures.append(f"[{name}] {detail}")

    # Gate 1: Security & anti-cheating (locked RTL hashes + knob bounds + SDC lock)
    record(
        "security_integrity",
        security_ok,
        "All locked files and knobs verified" if security_ok else "; ".join(security_errors),
    )

    # Gate 2: Flow completion through final signoff
    flow_ok = candidate.stage_reached == "final"
    record(
        "flow_completion",
        flow_ok,
        f"Reached stage '{candidate.stage_reached}' (required: 'final')",
    )

    # Gate 3: Zero DRC violations
    if candidate.drc_violations is None:
        record("zero_drc", False, "DRC violation count missing from signoff metrics")
    else:
        drc_ok = candidate.drc_violations == 0
        record(
            "zero_drc",
            drc_ok,
            f"DRC violations = {candidate.drc_violations} (required: 0)",
        )

    # Gate 4: Zero Hold timing violations (hold violations break silicon unconditionally)
    # Allow tiny floating-point tolerance (-1e-6 ns)
    if candidate.hold_wns_ns is None:
        record("hold_timing", False, "Hold WNS missing from signoff metrics")
    else:
        hold_ok = candidate.hold_wns_ns >= -1e-4
        record(
            "hold_timing",
            hold_ok,
            f"Hold WNS = {candidate.hold_wns_ns:.4f} ns (required >= 0.0)",
        )

    # Gate 5: Setup timing / Minimum performance floor
    if candidate.setup_wns_ns is None or candidate.effective_freq_mhz is None:
        record("setup_timing", False, "Setup WNS or effective frequency missing")
    else:
        if task.strict_setup_closure:
            setup_ok = candidate.setup_wns_ns >= -1e-4
            record(
                "setup_timing",
                setup_ok,
                f"Setup WNS = {candidate.setup_wns_ns:.4f} ns (strict closure required >= 0.0)",
            )
        else:
            # Must not collapse performance below floor relative to baseline
            base_f = baseline.effective_freq_mhz or 0.0
            min_f = base_f * task.min_effective_freq_ratio
            freq_ok = candidate.effective_freq_mhz >= min_f and candidate.effective_freq_mhz > 0
            record(
                "min_performance_floor",
                freq_ok,
                (
                    f"Effective Fmax = {candidate.effective_freq_mhz:.2f} MHz "
                    f"(required >= {min_f:.2f} MHz, i.e. {task.min_effective_freq_ratio*100:.0f}% of baseline {base_f:.2f} MHz)"
                ),
            )

    # Gate 6: Valid positive PPA values (prevents empty netlist / stripped design bugs)
    ppa_valid = (
        candidate.effective_freq_mhz is not None
        and candidate.effective_freq_mhz > 0
        and candidate.total_power_mw is not None
        and candidate.total_power_mw > 0
        and candidate.core_area_um2 is not None
        and candidate.core_area_um2 > 0
        and (candidate.instance_count is None or candidate.instance_count > 0)
    )
    record(
        "valid_ppa_numbers",
        ppa_valid,
        (
            f"F={candidate.effective_freq_mhz}, P={candidate.total_power_mw}, "
            f"A={candidate.core_area_um2}, inst={candidate.instance_count}"
        ),
    )

    return HardGateResult(passed=(len(failures) == 0), checks=checks, failure_reasons=failures)


def _compute_ppa_index(
    candidate: PPAMetrics,
    baseline: PPAMetrics,
    task: TaskSpec,
) -> tuple[float | None, float | None, float | None, float | None]:
    """Compute geometric PPA index (Baseline = 100.0) and per-metric % deltas.

    Formula:
        PPA_Index = 100 * (F / F0)^w_F * (P0 / P)^w_P * (A0 / A)^w_A

    Using the weighted geometric mean guarantees:
      - Scale-invariance across different process nodes (Nangate45 / Sky130 / ASAP7)
      - Symmetry between gains and regressions
      - Resistance to single-metric gaming
    """
    f0, p0, a0 = baseline.effective_freq_mhz, baseline.total_power_mw, baseline.core_area_um2
    f1, p1, a1 = candidate.effective_freq_mhz, candidate.total_power_mw, candidate.core_area_um2

    if not all(v is not None and v > 0 for v in (f0, p0, a0, f1, p1, a1)):
        return None, None, None, None

    assert f0 and p0 and a0 and f1 and p1 and a1
    w_sum = task.weights.perf + task.weights.power + task.weights.area
    wf = task.weights.perf / w_sum
    wp = task.weights.power / w_sum
    wa = task.weights.area / w_sum

    ratio_f = f1 / f0
    ratio_p = p0 / p1
    ratio_a = a0 / a1

    log_gain = wf * math.log(ratio_f) + wp * math.log(ratio_p) + wa * math.log(ratio_a)
    ppa_index = 100.0 * math.exp(log_gain)

    delta_perf_pct = (f1 - f0) / f0 * 100.0
    delta_power_pct = (p0 - p1) / p0 * 100.0
    delta_area_pct = (a0 - a1) / a0 * 100.0

    return round(ppa_index, 4), round(delta_perf_pct, 3), round(delta_power_pct, 3), round(delta_area_pct, 3)


def compute_score(
    candidate: PPAMetrics,
    baseline: PPAMetrics,
    task: TaskSpec,
    hard_gates: HardGateResult,
    iterations_used: int = 0,
    wall_clock_sec: float = 0.0,
) -> ScoreBreakdown:
    """Produce final deterministic ScoreBreakdown."""
    diag_idx, d_perf, d_power, d_area = _compute_ppa_index(candidate, baseline, task)

    if hard_gates.passed and diag_idx is not None:
        final_score = diag_idx
        ppa_gain_pct = round(diag_idx - 100.0, 3)
    else:
        final_score = 0.0
        ppa_gain_pct = -100.0

    return ScoreBreakdown(
        task_id=task.task_id,
        passed_hard_gates=hard_gates.passed,
        hard_gates=hard_gates,
        final_score=final_score,
        ppa_gain_pct=ppa_gain_pct,
        delta_perf_pct=d_perf,
        delta_power_pct=d_power,
        delta_area_pct=d_area,
        diagnostic_ppa_index=diag_idx,
        baseline_ppa=baseline.compact_summary(),
        candidate_ppa=candidate.compact_summary(),
        iterations_used=iterations_used,
        wall_clock_sec=round(wall_clock_sec, 2),
    )
