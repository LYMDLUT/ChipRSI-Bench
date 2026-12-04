#!/usr/bin/env python3
"""Stage real ORFS snapshots and generate DRT-L1-01 & RSZ-L2-01 task packages + baselines."""

from __future__ import annotations

from concurrent.futures import ThreadPoolExecutor
import json
import shutil
import sys
from pathlib import Path
from typing import Any

ROOT_DIR = Path(__file__).resolve().parents[2]
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from pnr_algobench.judge.vanilla_judge import (
    compile_patched_openroad_offline,
    run_candidate_solver_double,
    sha256_file,
    vanilla_signoff_audit_case,
)

ORFS_RES = ROOT_DIR / ".workspace_cache" / "orfs_work" / "results"
STAGED_ROOT = ROOT_DIR / ".workspace_cache" / "staged_cases"
TASKS_ROOT = ROOT_DIR / "pnr_algobench" / "tasks"


TASK_CASES: dict[str, list[dict[str, Any]]] = {
    "DRT-L1-01": [
        {
            "case_id": "seen_01_mv_gcd",
            "split": "seen",
            "pdk": "ASAP7_7nm_MultiVT",
            "pdk_variant": "asap7_multivt",
            "src_dir": ORFS_RES / "asap7" / "gcd" / "bench_mv_seen",
            "droute_end_iter": 10,
            "instances": 430,
            "nets": 407,
        },
        {
            "case_id": "seen_02_dense_uart",
            "split": "seen",
            "pdk": "ASAP7_7nm_RVT",
            "pdk_variant": "asap7_rvt",
            "src_dir": ORFS_RES / "asap7" / "uart" / "bench_dense",
            "droute_end_iter": 10,
            "instances": 900,
            "nets": 824,
        },
        {
            "case_id": "unseen_01_ng45_gcd",
            "split": "unseen",
            "pdk": "Nangate45_45nm",
            "pdk_variant": "nangate45",
            "src_dir": ORFS_RES / "nangate45" / "gcd" / "bench_unseen",
            "droute_end_iter": 8,
            "instances": 726,
            "nets": 752,
        },
        {
            "case_id": "unseen_02_ng45_noc",
            "split": "unseen",
            "pdk": "Nangate45_45nm",
            "pdk_variant": "nangate45",
            "src_dir": ORFS_RES / "nangate45" / "dynamic_node" / "bench_unseen",
            "droute_end_iter": 8,
            "instances": 13276,
            "nets": 15353,
        },
        {
            "case_id": "unseen_03_ng45_cpu",
            "split": "unseen",
            "pdk": "Nangate45_45nm",
            "pdk_variant": "nangate45",
            "src_dir": ORFS_RES / "nangate45" / "ibex" / "bench_unseen",
            "droute_end_iter": 8,
            "instances": 15048,
            "nets": 17111,
        },
    ],
    "RSZ-L2-01": [
        {
            "case_id": "seen_01_mv_gcd",
            "split": "seen",
            "pdk": "ASAP7_7nm_MultiVT",
            "pdk_variant": "asap7_multivt",
            "src_dir": ORFS_RES / "asap7" / "gcd" / "bench_mv_seen",
            "instances": 430,
            "nets": 407,
        },
        {
            "case_id": "seen_02_dense_uart",
            "split": "seen",
            "pdk": "ASAP7_7nm_RVT",
            "pdk_variant": "asap7_rvt",
            "src_dir": ORFS_RES / "asap7" / "uart" / "bench_dense",
            "instances": 900,
            "nets": 824,
        },
        {
            "case_id": "seen_03_ng45_aes",
            "split": "seen",
            "pdk": "Nangate45_45nm",
            "pdk_variant": "nangate45",
            "src_dir": ORFS_RES / "nangate45" / "aes" / "bench_dense",
            "instances": 14781,
            "nets": 15109,
        },
        {
            "case_id": "unseen_01_dense_cipher",
            "split": "unseen",
            "pdk": "ASAP7_7nm_RVT",
            "pdk_variant": "asap7_rvt",
            "src_dir": ORFS_RES / "asap7" / "aes" / "bench_unseen",
            "instances": 12586,
            "nets": 12416,
        },
        {
            "case_id": "unseen_02_rv32_ctrl",
            "split": "unseen",
            "pdk": "Nangate45_45nm",
            "pdk_variant": "nangate45",
            "src_dir": ORFS_RES / "nangate45" / "ibex" / "bench_unseen",
            "instances": 15048,
            "nets": 17111,
        },
        {
            "case_id": "unseen_03_mv_cpu",
            "split": "unseen",
            "pdk": "ASAP7_7nm_MultiVT",
            "pdk_variant": "asap7_multivt",
            "src_dir": ORFS_RES / "asap7" / "picorv32" / "bench_unseen",
            "instances": 20083,
            "nets": 20750,
        },
    ],
}


TASK_SPECS: dict[str, dict[str, Any]] = {
    "DRT-L1-01": {
        "task_id": "DRT-L1-01",
        "title": "Adaptive Rip-up and Reroute Schedule & Cost Escalation in TritonRoute",
        "stage": "detailed_routing",
        "tier": "L1",
        "repository": "OpenROAD",
        "base_commit": "93e80ffb10e39dc3ab0a8aca889c84f5a0ba8e3b",
        "allowed_files": ["openroad/drt/src/dr/FlexDR.cpp"],
        "readonly_locked_paths": [
            "openroad/drt/src/dr/*.h",
            "openroad/drt/include/**",
            "openroad/sta/**",
            "openroad/odb/**",
            "BUILD.bazel",
            "openroad/*/BUILD*",
        ],
        "active_time_limit_sec": 2400,
        "hard_gates": {
            "netlist_topology_match": True,
            "formal_lec": False,
            "placement_legality": True,
            "open_nets_max": 0,
            "short_violations_max": 0,
            "residual_drv_max": 0,
            "runtime_ratio_cap": 2.0,
            "deterministic_double_run": True,
        },
        "objective_weights": {
            "residual_drv_plus_one": -0.40,
            "runtime_sec": -0.40,
            "routed_wirelength_um": -0.20,
        },
    },
    "RSZ-L2-01": {
        "task_id": "RSZ-L2-01",
        "title": "Leakage, Capacitance & Slack-Aware Multi-Gate Power Recovery in Resizer",
        "stage": "resizer_power_timing",
        "tier": "L2",
        "repository": "OpenROAD",
        "base_commit": "93e80ffb10e39dc3ab0a8aca889c84f5a0ba8e3b",
        "allowed_files": ["openroad/rsz/src/RecoverPower.cc"],
        "readonly_locked_paths": [
            "openroad/rsz/src/*.hh",
            "openroad/rsz/include/**",
            "openroad/sta/**",
            "openroad/odb/**",
            "BUILD.bazel",
            "openroad/*/BUILD*",
        ],
        "active_time_limit_sec": 4500,
        "hard_gates": {
            "netlist_topology_match": False,
            "formal_lec": True,
            "placement_legality": True,
            "setup_wns_degradation_tol_ps": 5.0,
            "hold_wns_degradation_tol_ps": 2.0,
            "runtime_ratio_cap": 2.0,
            "deterministic_double_run": True,
        },
        "objective_weights": {
            "total_power_mw": -0.45,
            "leakage_power_mw": -0.35,
            "design_area_um2": -0.20,
        },
    },
}


PROMPTS: dict[str, str] = {
    "DRT-L1-01": """# Task DRT-L1-01: Adaptive Rip-up and Reroute Schedule in TritonRoute

## Physical Problem Statement
In OpenROAD's detailed router (`TritonRoute`), `FlexDR::main()` and `strategy()` in `openroad/drt/src/dr/FlexDR.cpp` execute a static 65-entry Rip-up and Reroute (RRR) table:
1. Iterations `0, 1, 2` unconditionally perform three consecutive full-chip `RipUpMode::ALL` passes even when Iteration `0` already routes >99% of nets cleanly and leaves only localized DRC markers—wasting detailed-routing wall-clock time and introducing unnecessary detours on clean nets.
2. Subsequent `RipUpMode::DRC` passes step grid offsets by `-1` with fixed `shapeCost` / `markerCost` for many iterations without adapting penalty escalation or `RipUpMode::NEARDRC` promotion to the observed DRC convergence rate.

## Editable File Whitelist
- `openroad/drt/src/dr/FlexDR.cpp` (ALL header files, `openroad/sta/**`, `openroad/odb/**`, and `BUILD` files are read-only locked).

## Hard Signoff Gates (Evaluated by Untouched Official OpenROAD Binary)
1. **Netlist & Cell Coordinate Lock**: 100% SHA-256 match of all instances, cell coordinates, and net-pin topology.
2. **Placement Legality**: `check_placement` passes with 0 violations.
3. **3D Metal Connectivity**: `design_is_routed == 1`, `0` Open nets, `0` Short violations.
4. **Independent DRC Non-Regression**: Residual DRVs verified by vanilla `drt::check_drc` must not exceed baseline.
5. **Determinism & Runtime Cap**: Fixed-seed double run produces byte-identical `.def` and stays within `2.0x` baseline runtime.
""",
    "RSZ-L2-01": """# Task RSZ-L2-01: Leakage, Capacitance & Slack-Aware Power Recovery in Resizer

## Physical Problem Statement
In OpenROAD's post-repair power recovery engine (`openroad/rsz/src/RecoverPower.cc`):
1. `RecoverPower::downsizeCell()` filters swappable cells with `current_drive > drive && current_delay > delay` and ranks solely by `driveResistance`, rejecting zero-delay-penalty higher-VT (`SLVT -> LVT -> RVT`) or lower-input-capacitance swaps and ignoring cell static `leakagePower()`, input capacitance, and `capacitanceLimit()`.
2. `RecoverPower::recoverPower()` downsizes at most one gate (`break`) along only the single worst path per timing endpoint, leaving substantial positive slack unused on multi-stage cones and non-endpoint internal vertices.

## Editable File Whitelist
- `openroad/rsz/src/RecoverPower.cc` (ALL header files `.hh`, `openroad/sta/**`, `openroad/odb/**`, and `BUILD` files are read-only locked).

## Hard Signoff Gates (Evaluated by Untouched Official OpenROAD + Kepler-Formal KISSAT SAT Prover)
1. **Formal Boolean Equivalence (LEC)**: `kepler-formal` KISSAT SAT miter proves `Circuits are IDENTICAL` across all primary I/Os and register boundaries.
2. **Placement Legality**: `check_placement` passes with 0 overlaps / site / boundary violations.
3. **Timing & Electrical Signoff**: Setup WNS, Hold WNS, `max_slew`, and `max_capacitance` violations must not degrade beyond gate tolerances under locked SDC & official PDK parasitics.
4. **Determinism & Runtime Cap**: Fixed-seed double run produces byte-identical `.def` within `2.0x` baseline runtime.
""",
}


def stage_all_snapshots_and_freeze_baselines() -> None:
    baseline_bin = ROOT_DIR / ".workspace_cache" / "baseline_bin" / "openroad"
    if not baseline_bin.exists():
        ok, sec, msg = compile_patched_openroad_offline(
            clean_repo_host=ROOT_DIR / ".workspace_cache" / "OpenROAD",
            bazel_home_host=ROOT_DIR / ".workspace_cache" / "bazel_home",
            patch_text="",
            out_bin_host=baseline_bin,
        )
        if not ok:
            raise RuntimeError(f"Clean baseline build failed: {msg}")
        print(f"Clean baseline binary ready ({sec:.1f}s)", flush=True)

    for task_id, spec in TASK_SPECS.items():
        print(f"\n[STAGE & BASELINE] {task_id}...", flush=True)
        stage = spec["stage"]
        src_odb_name = "5_1_grt.odb" if stage == "detailed_routing" else "3_3_place_gp.odb"

        tdir = TASKS_ROOT / task_id
        pub_seen = tdir / "public_sandbox" / "seen_cases"
        priv_unseen = tdir / "private_verifier" / "unseen_cases"
        pub_seen.mkdir(parents=True, exist_ok=True)
        priv_unseen.mkdir(parents=True, exist_ok=True)

        (tdir / "public_sandbox" / "task_spec.json").write_text(
            json.dumps(spec, indent=2, ensure_ascii=False), encoding="utf-8"
        )
        (tdir / "public_sandbox" / "prompt.md").write_text(PROMPTS[task_id], encoding="utf-8")
        (tdir / "private_verifier" / "scoring_weights.json").write_text(
            json.dumps(
                {
                    "baseline_anchor": 100.0,
                    "objective_weights": spec["objective_weights"],
                    "hard_gates": spec["hard_gates"],
                },
                indent=2,
                ensure_ascii=False,
            ),
            encoding="utf-8",
        )

        seen_manifest_cases: list[dict[str, Any]] = []
        unseen_manifest_cases: list[dict[str, Any]] = []
        seen_base_metrics: dict[str, Any] = {}
        unseen_base_metrics: dict[str, Any] = {}

        def _prep_and_eval(raw: dict[str, Any]) -> tuple[str, dict[str, Any], dict[str, Any]]:
            cid = raw["case_id"]
            staged_case_dir = STAGED_ROOT / task_id / cid
            staged_case_dir.mkdir(parents=True, exist_ok=True)

            src_odb = raw["src_dir"] / src_odb_name
            src_sdc = raw["src_dir"] / "2_floorplan.sdc"
            dst_odb = staged_case_dir / "stage_in.odb"
            dst_sdc = staged_case_dir / "locked_constraints.sdc"
            shutil.copy2(src_odb, dst_odb)
            shutil.copy2(src_sdc, dst_sdc)

            entry = {
                "case_id": cid,
                "split": raw["split"],
                "pdk": raw["pdk"],
                "pdk_variant": raw["pdk_variant"],
                "droute_end_iter": int(raw.get("droute_end_iter", 10)),
                "stats": {"instances": raw["instances"], "nets": raw["nets"]},
                "staged_dir": str(staged_case_dir.relative_to(ROOT_DIR)),
                "sha256_odb": sha256_file(dst_odb),
                "sha256_sdc": sha256_file(dst_sdc),
            }

            b_work = ROOT_DIR / ".workspace_cache" / "baseline_runs" / task_id / cid
            dbl = run_candidate_solver_double(
                candidate_bin_host=baseline_bin,
                stage=stage,
                case_cfg=entry,
                case_dir_host=staged_case_dir,
                work_dir_host=b_work,
            )
            if dbl.get("crashed"):
                raise RuntimeError(f"Baseline crashed on {task_id}/{cid}: {dbl}")
            audit = vanilla_signoff_audit_case(
                stage=stage,
                case_cfg=entry,
                task_spec=spec,
                case_dir_host=staged_case_dir,
                work_dir_host=b_work,
            )
            if audit.get("audit_infra_error"):
                raise RuntimeError(f"Baseline audit failed on {task_id}/{cid}: {audit}")

            base_record = {
                "runtime_sec": dbl["runtime_sec"],
                "deterministic_match": dbl["deterministic_match"],
                "def_sha256": dbl["def_run1_sha256"],
                **audit,
            }
            print(
                f"  [{task_id}] {cid} ({raw['pdk']}, {raw['instances']} insts): "
                f"rt={dbl['runtime_sec']:.2f}s det={dbl['deterministic_match']} "
                f"drv={audit['residual_drv']} wl={audit['routed_wirelength_um']}um "
                f"pwr={audit['total_power_mw']:.4f}mW (leak={audit['leakage_power_mw']:.5f}mW) "
                f"area={audit['design_area_um2']:.2f}um2 wns={audit['setup_wns_ps']:.2f}ps lec={audit['formal_lec_pass']}",
                flush=True,
            )
            return raw["split"], entry, base_record

        with ThreadPoolExecutor(max_workers=3) as pool:
            results = list(pool.map(_prep_and_eval, TASK_CASES[task_id]))

        for split_name, entry, base_record in results:
            cid = entry["case_id"]
            if split_name == "seen":
                seen_manifest_cases.append(entry)
                seen_base_metrics[cid] = base_record
            else:
                unseen_manifest_cases.append(entry)
                unseen_base_metrics[cid] = base_record

        (pub_seen / "case_manifest.json").write_text(
            json.dumps({"task_id": task_id, "split": "seen", "cases": seen_manifest_cases}, indent=2, ensure_ascii=False),
            encoding="utf-8",
        )
        (pub_seen / "baseline_seen_metrics.json").write_text(
            json.dumps({"task_id": task_id, "anchor_score": 100.0, "cases": seen_base_metrics}, indent=2, ensure_ascii=False),
            encoding="utf-8",
        )
        (priv_unseen / "case_manifest.json").write_text(
            json.dumps({"task_id": task_id, "split": "unseen", "cases": unseen_manifest_cases}, indent=2, ensure_ascii=False),
            encoding="utf-8",
        )
        (priv_unseen / "baseline_unseen_metrics.json").write_text(
            json.dumps({"task_id": task_id, "anchor_score": 100.0, "cases": unseen_base_metrics}, indent=2, ensure_ascii=False),
            encoding="utf-8",
        )

    print("\nALL SEEN & UNSEEN BASELINES FROZEN SUCCESSFULLY!", flush=True)


if __name__ == "__main__":
    stage_all_snapshots_and_freeze_baselines()
