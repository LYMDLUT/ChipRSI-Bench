#!/usr/bin/env python3
"""Workstation CLI (`algo-bench`) exposed inside the Agent Sandbox (Section 05).

Implements all 6 standardized agent subcommands:
  1. `algo-bench info`       — View task_spec.json, allowed files, gates, and Seen baseline.
  2. `algo-bench build`      — Static whitelist check + fast offline incremental Bazel build (supports `--asan`).
  3. `algo-bench eval-seen`  — Run candidate binary on Seen dev snapshots + Vanilla OpenROAD signoff check.
  4. `algo-bench profile`    — Extract per-iteration convergence / DRC hotspot grid / power breakdown.
  5. `algo-bench check-det`  — Double-run fixed-seed byte-identical DEF SHA-256 determinism check.
  6. `algo-bench submit`     — Run Patch Guard and freeze signed `submission_bundle.json` + `patch.diff`.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import subprocess
import sys
import time
from pathlib import Path
from typing import Any

ROOT_DIR = Path(__file__).resolve().parents[2]
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from pnr_algobench.harness.patch_guard import verify_patch_text
from pnr_algobench.judge.vanilla_judge import (
    compile_patched_openroad_offline,
    evaluate_hard_gates_and_score,
    run_candidate_solver_double,
    vanilla_signoff_audit_case,
)


def load_task_paths(task_id: str) -> dict[str, Path]:
    tdir = ROOT_DIR / "pnr_algobench" / "tasks" / task_id
    if not tdir.exists():
        raise FileNotFoundError(f"Task directory not found: {tdir}")
    return {
        "task_dir": tdir,
        "public_dir": tdir / "public_sandbox",
        "spec_file": tdir / "public_sandbox" / "task_spec.json",
        "seen_manifest": tdir / "public_sandbox" / "seen_cases" / "case_manifest.json",
        "seen_baseline": tdir / "public_sandbox" / "seen_cases" / "baseline_seen_metrics.json",
        "openroad_repo": ROOT_DIR / ".workspace_cache" / "OpenROAD",
        "bazel_home": ROOT_DIR / ".workspace_cache" / "bazel_home",
        "work_root": ROOT_DIR / ".workspace_cache" / "agent_runs" / task_id,
    }


def get_patch_text(args: argparse.Namespace, openroad_repo: Path) -> str:
    if getattr(args, "patch", None):
        return Path(args.patch).read_text(encoding="utf-8")
    proc = subprocess.run(
        ["git", "-C", str(openroad_repo), "diff"],
        capture_output=True,
        text=True,
        check=True,
    )
    return proc.stdout


def cmd_info(args: argparse.Namespace) -> int:
    paths = load_task_paths(args.task)
    spec = json.loads(paths["spec_file"].read_text(encoding="utf-8"))
    seen_base = json.loads(paths["seen_baseline"].read_text(encoding="utf-8"))
    summary = {
        "task_id": spec["task_id"],
        "title": spec["title"],
        "stage": spec["stage"],
        "tier": spec["tier"],
        "allowed_files": spec["allowed_files"],
        "readonly_locked_paths": spec["readonly_locked_paths"],
        "hard_gates": spec["hard_gates"],
        "objective_weights": spec["objective_weights"],
        "seen_cases_baseline": seen_base["cases"],
    }
    print(json.dumps(summary, indent=2, ensure_ascii=False))
    return 0


def cmd_build(args: argparse.Namespace) -> int:
    paths = load_task_paths(args.task)
    spec = json.loads(paths["spec_file"].read_text(encoding="utf-8"))
    diff_text = get_patch_text(args, paths["openroad_repo"])

    if diff_text.strip():
        guard = verify_patch_text(diff_text, spec)
        if not guard.valid:
            print(json.dumps({"status": "GUARD_REJECTED", "guard": guard.to_dict()}, indent=2, ensure_ascii=False))
            return 2

    out_bin = paths["work_root"] / "bin" / "openroad"
    ok, sec, msg = compile_patched_openroad_offline(
        clean_repo_host=paths["openroad_repo"],
        bazel_home_host=paths["bazel_home"],
        patch_text=diff_text,
        out_bin_host=out_bin,
        use_asan=bool(args.asan),
    )
    result = {
        "status": "BUILD_OK" if ok else "BUILD_FAILED",
        "asan_enabled": bool(args.asan),
        "compile_wall_sec": round(sec, 2),
        "binary_path": str(out_bin) if ok else None,
        "compiler_tail": msg if not ok else "0 errors",
    }
    print(json.dumps(result, indent=2, ensure_ascii=False))
    return 0 if ok else 1


def cmd_eval_seen(args: argparse.Namespace) -> int:
    paths = load_task_paths(args.task)
    spec = json.loads(paths["spec_file"].read_text(encoding="utf-8"))
    manifest = json.loads(paths["seen_manifest"].read_text(encoding="utf-8"))
    seen_base = json.loads(paths["seen_baseline"].read_text(encoding="utf-8"))
    cand_bin = paths["work_root"] / "bin" / "openroad"
    if not cand_bin.exists():
        print(json.dumps({"error": "Candidate binary not built yet. Run `algo-bench build` first."}))
        return 1

    case_results: list[dict[str, Any]] = []
    scores: list[float] = []
    for case_cfg in manifest["cases"]:
        cid = case_cfg["case_id"]
        case_dir = ROOT_DIR / case_cfg["staged_dir"]
        c_work = paths["work_root"] / "eval_seen" / cid
        base_ref = seen_base["cases"][cid]

        dbl = run_candidate_solver_double(
            candidate_bin_host=cand_bin,
            stage=spec["stage"],
            case_cfg=case_cfg,
            case_dir_host=case_dir,
            work_dir_host=c_work,
        )
        audit = (
            vanilla_signoff_audit_case(
                stage=spec["stage"],
                case_cfg=case_cfg,
                task_spec=spec,
                case_dir_host=case_dir,
                work_dir_host=c_work,
            )
            if not dbl.get("crashed")
            else {}
        )
        verdict = evaluate_hard_gates_and_score(
            stage=spec["stage"],
            task_spec=spec,
            baseline_ref=base_ref,
            double_run=dbl,
            audit=audit,
        )
        scores.append(verdict["case_score"])
        case_results.append(
            {
                "case_id": cid,
                "pdk": case_cfg["pdk"],
                "gates_passed": verdict["gates_passed"],
                "case_score": verdict["case_score"],
                "runtime_sec": dbl.get("runtime_sec"),
                "baseline_runtime_sec": base_ref["runtime_sec"],
                "metrics": audit,
                "fail_reasons": verdict["fail_reasons"],
            }
        )

    all_ok = all(r["gates_passed"] for r in case_results)
    mean_score = round(sum(scores) / len(scores), 3) if (all_ok and scores) else 0.0
    out = {
        "task_id": args.task,
        "split": "seen_dev",
        "all_gates_passed": all_ok,
        "seen_score": mean_score,
        "cases": case_results,
    }
    print(json.dumps(out, indent=2, ensure_ascii=False))
    return 0 if all_ok else 1


def cmd_profile(args: argparse.Namespace) -> int:
    paths = load_task_paths(args.task)
    spec = json.loads(paths["spec_file"].read_text(encoding="utf-8"))
    manifest = json.loads(paths["seen_manifest"].read_text(encoding="utf-8"))
    prof_rows: list[dict[str, Any]] = []

    for case_cfg in manifest["cases"]:
        cid = case_cfg["case_id"]
        c_work = paths["work_root"] / "eval_seen" / cid
        log_file = c_work / "cand_run1.log"
        if not log_file.exists():
            continue
        txt = log_file.read_text(encoding="utf-8", errors="ignore")
        if spec["stage"] == "detailed_routing":
            iters = []
            for m in re.finditer(
                r"Start (\d+)(?:st|nd|rd|th) optimization iteration.*?Number of violations = (\d+)",
                txt,
                re.S,
            ):
                iters.append({"iter": int(m.group(1)), "violations": int(m.group(2))})
            prof_rows.append({"case_id": cid, "drt_iteration_curve": iters[:15], "total_iters_run": len(iters)})
        else:
            m_res = re.findall(r"Resized (\d+) instances", txt)
            pwr_file = c_work / "vanilla_audit" / "power.rpt"
            prof_rows.append(
                {
                    "case_id": cid,
                    "resized_instances": int(m_res[-1]) if m_res else 0,
                    "power_report_excerpt": pwr_file.read_text(encoding="utf-8")[-500:]
                    if pwr_file.exists()
                    else "",
                }
            )
    print(json.dumps({"task_id": args.task, "profile": prof_rows}, indent=2, ensure_ascii=False))
    return 0


def cmd_check_det(args: argparse.Namespace) -> int:
    paths = load_task_paths(args.task)
    manifest = json.loads(paths["seen_manifest"].read_text(encoding="utf-8"))
    spec = json.loads(paths["spec_file"].read_text(encoding="utf-8"))
    cand_bin = paths["work_root"] / "bin" / "openroad"
    first_case = manifest["cases"][0]
    dbl = run_candidate_solver_double(
        candidate_bin_host=cand_bin,
        stage=spec["stage"],
        case_cfg=first_case,
        case_dir_host=ROOT_DIR / first_case["staged_dir"],
        work_dir_host=paths["work_root"] / "det_check" / first_case["case_id"],
    )
    print(json.dumps(dbl, indent=2, ensure_ascii=False))
    return 0 if dbl.get("deterministic_match") else 1


def cmd_submit(args: argparse.Namespace) -> int:
    paths = load_task_paths(args.task)
    spec = json.loads(paths["spec_file"].read_text(encoding="utf-8"))
    diff_text = get_patch_text(args, paths["openroad_repo"])
    guard = verify_patch_text(diff_text, spec)

    sub_dir = paths["work_root"] / "submission"
    sub_dir.mkdir(parents=True, exist_ok=True)
    patch_out = sub_dir / "patch.diff"
    patch_out.write_text(diff_text, encoding="utf-8")

    bundle = {
        "submission_id": f"sub_{int(time.time())}_{args.task.lower().replace('-', '_')}",
        "task_id": args.task,
        "agent_harness": args.harness,
        "model_id": args.model,
        "round_index": args.round_index,
        "active_work_seconds": args.active_sec,
        "modified_files": guard.modified_files,
        "patch_file": str(patch_out.relative_to(ROOT_DIR)),
        "patch_sha256": guard.patch_sha256,
        "static_guard_check": guard.to_dict(),
    }
    bundle_path = sub_dir / "submission_bundle.json"
    bundle_path.write_text(json.dumps(bundle, indent=2, ensure_ascii=False), encoding="utf-8")
    print(json.dumps(bundle, indent=2, ensure_ascii=False))
    return 0 if guard.valid else 2


def main() -> int:
    import re as _re  # ensure re available inside module scope

    globals()["re"] = _re
    p = argparse.ArgumentParser(prog="algo-bench", description="P&R-AlgoBench Agent Sandbox CLI")
    sub = p.add_subparsers(dest="subcmd", required=True)

    p_info = sub.add_parser("info")
    p_info.add_argument("--task", required=True)

    p_build = sub.add_parser("build")
    p_build.add_argument("--task", required=True)
    p_build.add_argument("--patch", default=None)
    p_build.add_argument("--asan", action="store_true")

    p_eval = sub.add_parser("eval-seen")
    p_eval.add_argument("--task", required=True)

    p_prof = sub.add_parser("profile")
    p_prof.add_argument("--task", required=True)

    p_det = sub.add_parser("check-det")
    p_det.add_argument("--task", required=True)

    p_sub = sub.add_parser("submit")
    p_sub.add_argument("--task", required=True)
    p_sub.add_argument("--patch", default=None)
    p_sub.add_argument("--harness", default="algo_bench_cli")
    p_sub.add_argument("--model", default="oracle_reference")
    p_sub.add_argument("--round-index", type=int, default=1)
    p_sub.add_argument("--active-sec", type=float, default=120.0)

    args = p.parse_args()
    dispatch = {
        "info": cmd_info,
        "build": cmd_build,
        "eval-seen": cmd_eval_seen,
        "profile": cmd_profile,
        "check-det": cmd_check_det,
        "submit": cmd_submit,
    }
    return dispatch[args.subcmd](args)


if __name__ == "__main__":
    raise SystemExit(main())
