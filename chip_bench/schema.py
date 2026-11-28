"""Typed data models for ChipBench Track A."""

from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Any


@dataclass
class OptimizationWeights:
    """Weights for composite PPA scoring (automatically normalized in scorer)."""

    perf: float = 0.40
    power: float = 0.30
    area: float = 0.30


@dataclass
class TaskBudget:
    """Resource budget enforced for fair agent evaluation."""

    max_iterations: int = 15
    max_wall_clock_sec: int = 3600
    stage_timeout_sec: int = 1200


@dataclass
class TaskSpec:
    """Immutable specification of a Track A benchmark task."""

    task_id: str
    track: str  # "track_a"
    tier: str  # "tier1" | "tier2" | "tier3"
    design_name: str
    platform: str  # e.g. "nangate45", "sky130hd", "asap7"
    orfs_design_relpath: str  # e.g. "designs/nangate45/aes"
    description: str
    sdc_filename: str  # filename inside locked/
    sdc_clock_name: str
    baseline_clock_period_ns: float
    min_clock_period_ns: float
    max_clock_period_ns: float
    strict_setup_closure: bool = False  # If True, requires setup WNS >= 0; else penalizes via F_eff + floor
    min_effective_freq_ratio: float = 0.90  # Must achieve at least 90% of baseline F_eff
    allow_macro_placement: bool = False
    locked_hashes: dict[str, str] = field(default_factory=dict)
    default_knobs: dict[str, Any] = field(default_factory=dict)
    weights: OptimizationWeights = field(default_factory=OptimizationWeights)
    budget: TaskBudget = field(default_factory=TaskBudget)
    docker_image: str = "openroad/orfs:latest"

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> TaskSpec:
        d = dict(data)
        if isinstance(d.get("weights"), dict):
            d["weights"] = OptimizationWeights(**d["weights"])
        if isinstance(d.get("budget"), dict):
            d["budget"] = TaskBudget(**d["budget"])
        return cls(**d)


@dataclass
class PPAMetrics:
    """Structured PPA & signoff metrics extracted from OpenROAD-flow-scripts."""

    stage_reached: str  # synth | floorplan | place | cts | route | final | failed
    clock_period_ns: float | None = None
    setup_wns_ns: float | None = None
    setup_tns_ns: float | None = None
    hold_wns_ns: float | None = None
    hold_tns_ns: float | None = None
    critical_path_ns: float | None = None
    effective_freq_mhz: float | None = None

    total_power_mw: float | None = None
    internal_power_mw: float | None = None
    switching_power_mw: float | None = None
    leakage_power_mw: float | None = None

    core_area_um2: float | None = None
    die_area_um2: float | None = None
    stdcell_area_um2: float | None = None
    utilization_pct: float | None = None
    instance_count: int | None = None
    wirelength_um: float | None = None

    drc_violations: int | None = None
    antenna_violations: int | None = None
    runtime_sec: float | None = None
    raw_fields: dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> PPAMetrics:
        return cls(**data)

    def compact_summary(self) -> dict[str, Any]:
        """Concise dictionary suitable for LLM agent context windows."""
        return {
            "stage_reached": self.stage_reached,
            "clock_period_ns": self.clock_period_ns,
            "setup_wns_ns": self.setup_wns_ns,
            "setup_tns_ns": self.setup_tns_ns,
            "hold_wns_ns": self.hold_wns_ns,
            "critical_path_ns": self.critical_path_ns,
            "effective_freq_mhz": self.effective_freq_mhz,
            "total_power_mw": self.total_power_mw,
            "core_area_um2": self.core_area_um2,
            "stdcell_area_um2": self.stdcell_area_um2,
            "utilization_pct": self.utilization_pct,
            "wirelength_um": self.wirelength_um,
            "drc_violations": self.drc_violations,
            "antenna_violations": self.antenna_violations,
            "runtime_sec": self.runtime_sec,
        }


@dataclass
class HardGateResult:
    """Pass/fail results for all mandatory anti-cheating and signoff gates."""

    passed: bool
    checks: dict[str, dict[str, Any]] = field(default_factory=dict)
    failure_reasons: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass
class ScoreBreakdown:
    """Deterministic benchmark evaluation result."""

    task_id: str
    passed_hard_gates: bool
    hard_gates: HardGateResult
    # Primary ranking score: 0.0 if hard gates fail; else PPA Index (Baseline = 100.0, higher is better)
    final_score: float
    # Percentage relative to baseline (0.0% = baseline, +15.0% = 15% composite improvement)
    ppa_gain_pct: float
    # Single-dimension relative improvements (positive = better than baseline)
    delta_perf_pct: float | None = None
    delta_power_pct: float | None = None
    delta_area_pct: float | None = None
    # Raw diagnostic PPA even when hard gates fail (for debugging)
    diagnostic_ppa_index: float | None = None
    baseline_ppa: dict[str, Any] = field(default_factory=dict)
    candidate_ppa: dict[str, Any] = field(default_factory=dict)
    iterations_used: int = 0
    wall_clock_sec: float = 0.0

    def to_dict(self) -> dict[str, Any]:
        d = asdict(self)
        return d
