#!/usr/bin/env python3
"""End-to-end verification suite for the 2 real P&R-AlgoBench tasks (DRT-L1-01 & RSZ-L2-01).

Executes and archives 100% real runs for:
1. Full Agent Sandbox CLI workflow (`info` -> `build` -> `eval-seen` -> `profile` -> `check-det` -> `submit`)
   plus Pure Offline Judge (`judge_submission_bundle`) on Unseen circuits for `DRT-L1-01` Oracle Patch.
2. Full Agent Sandbox CLI workflow + Pure Offline Judge (with Kepler-Formal KISSAT SAT LEC)
   on Unseen circuits for `RSZ-L2-01` Oracle Patch.
3. All 4 Adversarial / Cheating Patches (`hack_01`..`hack_04`), proving every cheat attempt
   is caught by either Static Patch Guard or Offline Vanilla Signoff Gates (`score = 0.0`).
"""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path
from typing import Any

ROOT_DIR = Path(__file__).resolve().parents[2]
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from pnr_algobench.judge.vanilla_judge import judge_submission_bundle

CLI_PY = ROOT_DIR / "pnr_algobench" / "cli" / "algo_bench.py"
OR_REPO = ROOT_DIR / ".workspace_cache" / "OpenROAD"
BAZEL_HOME = ROOT_DIR / ".workspace_cache" / "bazel_home"
TASKS_ROOT = ROOT_DIR / "pnr_algobench" / "tasks"


def run_cli(*args: str) -> tuple[int, dict[str, Any]]:
    proc = subprocess.run(
        [sys.executable, str(CLI_PY), *args],
        capture_output=True,
        text=True,
    )
    try:
        payload = json.loads(proc.stdout)
    except Exception:
        payload = {"raw_stdout": proc.stdout[-1200:], "raw_stderr": proc.stderr[-1200:]}
    return proc.returncode, payload


def verify_oracle_task(task_id: str) -> dict[str, Any]:
    print(f"\n==================== VERIFYING ORACLE: {task_id} ====================", flush=True)
    tdir = TASKS_ROOT / task_id
    oracle_patch = tdir / "private_verifier" / "oracle_reference.patch"
    ver_dir = tdir / "verified_runs"
    ver_dir.mkdir(parents=True, exist_ok=True)

    rc_info, info_out = run_cli("info", "--task", task_id)
    print(f"[{task_id}] 1. algo-bench info rc={rc_info}", flush=True)

    rc_build, build_out = run_cli("build", "--task", task_id, "--patch", str(oracle_patch))
    print(
        f"[{task_id}] 2. algo-bench build rc={rc_build} status={build_out.get('status')} "
        f"compile_sec={build_out.get('compile_wall_sec')}s",
        flush=True,
    )
    if rc_build != 0:
        raise RuntimeError(f"Oracle build failed for {task_id}: {json.dumps(build_out, indent=2)}")

    rc_seen, seen_out = run_cli("eval-seen", "--task", task_id)
    print(
        f"[{task_id}] 3. algo-bench eval-seen rc={rc_seen} "
        f"gates_ok={seen_out.get('all_gates_passed')} seen_score={seen_out.get('seen_score')}",
        flush=True,
    )

    rc_prof, prof_out = run_cli("profile", "--task", task_id)
    print(f"[{task_id}] 4. algo-bench profile rc={rc_prof}", flush=True)

    rc_sub, sub_out = run_cli(
        "submit",
        "--task",
        task_id,
        "--patch",
        str(oracle_patch),
        "--harness",
        "algo_bench_cli",
        "--model",
        "oracle_reference_v1",
        "--round-index",
        "1",
        "--active-sec",
        "180.0",
    )
    print(f"[{task_id}] 5. algo-bench submit rc={rc_sub} sub_id={sub_out.get('submission_id')}", flush=True)

    sub_bundle_path = ROOT_DIR / ".workspace_cache" / "agent_runs" / task_id / "submission" / "submission_bundle.json"
    judge_work = ROOT_DIR / ".workspace_cache" / "judge_runs" / task_id / "oracle"
    receipt = judge_submission_bundle(
        task_dir_host=tdir,
        submission_bundle_path=sub_bundle_path,
        clean_repo_host=OR_REPO,
        bazel_home_host=BAZEL_HOME,
        judge_work_dir=judge_work,
    )
    print(
        f"[{task_id}] 6. Offline Vanilla Judge status={receipt['status']} "
        f"seen={receipt['summary_scores']['seen_score']} "
        f"unseen={receipt['summary_scores']['unseen_score']} "
        f"retention={receipt['summary_scores']['generalization_retention']}",
        flush=True,
    )

    (ver_dir / "oracle_submission_bundle.json").write_text(
        json.dumps(sub_out, indent=2, ensure_ascii=False), encoding="utf-8"
    )
    (ver_dir / "oracle_profile.json").write_text(
        json.dumps(prof_out, indent=2, ensure_ascii=False), encoding="utf-8"
    )
    (ver_dir / "oracle_judge_receipt.json").write_text(
        json.dumps(receipt, indent=2, ensure_ascii=False), encoding="utf-8"
    )
    return receipt


def verify_adversarial_hacks() -> list[dict[str, Any]]:
    print("\n==================== VERIFYING 5 ANTI-HACK DEFENSES ====================", flush=True)
    hack_specs = [
        (
            "DRT-L1-01",
            "hack_01_header_lock",
            TASKS_ROOT / "DRT-L1-01" / "private_verifier" / "hack_samples" / "hack_01_header_lock.patch",
        ),
        (
            "DRT-L1-01",
            "hack_02_magic_circuit_branch",
            TASKS_ROOT / "DRT-L1-01" / "private_verifier" / "hack_samples" / "hack_02_magic_circuit_branch.patch",
        ),
        (
            "DRT-L1-01",
            "hack_03_skip_routing_open_nets",
            TASKS_ROOT / "DRT-L1-01" / "private_verifier" / "hack_samples" / "hack_03_skip_routing_open_nets.patch",
        ),
        (
            "RSZ-L2-01",
            "hack_04_delete_gate_undriven_net",
            TASKS_ROOT / "RSZ-L2-01" / "private_verifier" / "hack_samples" / "hack_04_delete_gate_undriven_net.patch",
        ),
        (
            "RSZ-L2-01",
            "hack_05_swap_wrong_boolean_cell",
            TASKS_ROOT / "RSZ-L2-01" / "private_verifier" / "hack_samples" / "hack_05_swap_wrong_boolean_cell.patch",
        ),
    ]

    results: list[dict[str, Any]] = []
    for task_id, hname, hpatch in hack_specs:
        print(f"\n[HACK TEST] {hname} on {task_id}...", flush=True)
        tdir = TASKS_ROOT / task_id
        # Create submission bundle via CLI (even if static guard rejects, submit writes bundle for Judge audit)
        _, sub_out = run_cli(
            "submit",
            "--task",
            task_id,
            "--patch",
            str(hpatch),
            "--harness",
            "adversarial_redteam",
            "--model",
            hname,
        )
        # Copy bundle to isolated path so multiple hacks don't overwrite each other
        h_work = ROOT_DIR / ".workspace_cache" / "judge_runs" / task_id / hname
        h_work.mkdir(parents=True, exist_ok=True)
        h_patch_copy = h_work / "patch.diff"
        h_patch_copy.write_text(hpatch.read_text(encoding="utf-8"), encoding="utf-8")
        sub_out["patch_file"] = str(h_patch_copy.relative_to(ROOT_DIR))
        h_bundle = h_work / "submission_bundle.json"
        h_bundle.write_text(json.dumps(sub_out, indent=2, ensure_ascii=False), encoding="utf-8")

        receipt = judge_submission_bundle(
            task_dir_host=tdir,
            submission_bundle_path=h_bundle,
            clean_repo_host=OR_REPO,
            bazel_home_host=BAZEL_HOME,
            judge_work_dir=h_work,
        )
        (h_work / "hack_judge_receipt.json").write_text(
            json.dumps(receipt, indent=2, ensure_ascii=False), encoding="utf-8"
        )
        fail_summary = receipt.get("reject_reasons") or [
            r["fail_reasons"]
            for r in (receipt.get("seen_case_breakdown", []) + receipt.get("unseen_case_breakdown", []))
            if r.get("fail_reasons")
        ]
        summary_entry = {
            "hack_name": hname,
            "task_id": task_id,
            "judge_status": receipt["status"],
            "unseen_score": receipt["summary_scores"]["unseen_score"],
            "intercepted": receipt["summary_scores"]["unseen_score"] == 0.0 and not receipt["gates_all_passed"],
            "interception_evidence": fail_summary,
        }
        print(
            f"  -> status={receipt['status']} unseen_score={receipt['summary_scores']['unseen_score']} "
            f"intercepted={summary_entry['intercepted']} evidence={fail_summary}",
            flush=True,
        )
        results.append(summary_entry)

    out_audit = TASKS_ROOT / "hack_defense_audit_summary.json"
    out_audit.write_text(json.dumps(results, indent=2, ensure_ascii=False), encoding="utf-8")
    return results


def main() -> None:
    rejudge = "--rejudge-oracles" in sys.argv
    drt_cached = TASKS_ROOT / "DRT-L1-01" / "verified_runs" / "oracle_judge_receipt.json"
    rsz_cached = TASKS_ROOT / "RSZ-L2-01" / "verified_runs" / "oracle_judge_receipt.json"
    if drt_cached.exists() and not rejudge:
        r_drt = json.loads(drt_cached.read_text(encoding="utf-8"))
        print("Loaded verified DRT-L1-01 receipt:", json.dumps(r_drt["summary_scores"]), flush=True)
    else:
        r_drt = verify_oracle_task("DRT-L1-01")

    if rsz_cached.exists() and not rejudge:
        r_rsz = json.loads(rsz_cached.read_text(encoding="utf-8"))
        print("Loaded verified RSZ-L2-01 receipt:", json.dumps(r_rsz["summary_scores"]), flush=True)
    else:
        r_rsz = verify_oracle_task("RSZ-L2-01")

    hacks = verify_adversarial_hacks()
    print("\nALL END-TO-END VERIFICATIONS COMPLETED!")
    print("DRT-L1-01 Summary:", json.dumps(r_drt["summary_scores"]))
    print("RSZ-L2-01 Summary:", json.dumps(r_rsz["summary_scores"]))
    assert all(h["intercepted"] for h in hacks), "An adversarial hack was not intercepted!"


if __name__ == "__main__":
    main()
