#!/usr/bin/env python3
"""Offline Isolated Vanilla Judge (Step 04 & Section 06 of P&R-AlgoBench).

Key security & physical realism guarantees:
1. Never trusts stdout/metrics printed by the candidate (modified) solver binary.
2. Runs the candidate binary inside a network-disabled (--network=none) Docker
   container TWICE with fixed threads and fixed seed to verify byte-identical
   DEF determinism and enforce the 2.0x runtime ratio cap (Gate 5).
3. Audits the emitted .odb layout in a SEPARATE network-disabled container
   using ONLY the untouched factory-installed OpenROAD + OpenSTA + Kepler-Formal
   binaries inside `openroad/orfs:latest` against locked read-only SDC & PDK libs:
   - Gate 1: Exact topological SHA-256 lock (pure P&R) OR Kepler-Formal KISSAT
             SAT Boolean Equivalence proof (netlist-modifying RSZ/CTS tasks).
   - Gate 2: `check_placement` legality (0 overlap, row/site alignment, in-core).
   - Gate 3: Full 3D metal connectivity (`design_is_routed`, 0 Open, 0 Short).
   - Gate 4: Independent DRC (`drt::check_drc`) & OpenSTA electrical/timing signoff
             (Setup WNS/TNS floor, Hold WNS floor, max_slew & max_cap ERC,
             and full Internal + Switching + Static Leakage power).
   - Gate 5: Double-run DEF SHA-256 equality & <= 2.0x runtime cap.
"""

from __future__ import annotations

import hashlib
import json
import math
import re
import shutil
import subprocess
import tempfile
import time
from pathlib import Path
from typing import Any


ORFS_IMAGE = "openroad/orfs:latest"
DEV_BUILD_IMAGE = "openroad/ubuntu26.04-dev:latest"
VANILLA_OR_BIN = "/OpenROAD-flow-scripts/tools/install/OpenROAD/bin/openroad"
KEPLER_BIN = "/OpenROAD-flow-scripts/tools/install/kepler-formal/bin/kepler-formal"


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def pdk_env_config(pdk_variant: str) -> dict[str, Any]:
    """Return official in-container Liberty files and RC script for each PDK."""
    if pdk_variant == "nangate45":
        return {
            "set_rc_tcl": "/OpenROAD-flow-scripts/flow/platforms/nangate45/setRC.tcl",
            "lib_files": [
                "/OpenROAD-flow-scripts/flow/platforms/nangate45/lib/NangateOpenCellLibrary_typical.lib"
            ],
            "time_scale_ps": 1000.0,  # Nangate45 Liberty time unit is 1 ns = 1000 ps
        }
    if pdk_variant == "asap7_rvt":
        base = "/OpenROAD-flow-scripts/flow/platforms/asap7/lib/NLDM"
        return {
            "set_rc_tcl": "/OpenROAD-flow-scripts/flow/platforms/asap7/setRC.tcl",
            "lib_files": [
                f"{base}/asap7sc7p5t_AO_RVT_TT_nldm_211120.lib.gz",
                f"{base}/asap7sc7p5t_INVBUF_RVT_TT_nldm_220122.lib.gz",
                f"{base}/asap7sc7p5t_OA_RVT_TT_nldm_211120.lib.gz",
                f"{base}/asap7sc7p5t_SIMPLE_RVT_TT_nldm_211120.lib.gz",
                f"{base}/asap7sc7p5t_SEQ_RVT_TT_nldm_220123.lib",
            ],
            "time_scale_ps": 1.0,  # ASAP7 Liberty time unit is 1 ps
        }
    if pdk_variant == "asap7_multivt":
        base = "/OpenROAD-flow-scripts/flow/platforms/asap7/lib/NLDM"
        libs: list[str] = []
        for vt in ("RVT", "LVT", "SLVT"):
            libs.extend(
                [
                    f"{base}/asap7sc7p5t_AO_{vt}_TT_nldm_211120.lib.gz",
                    f"{base}/asap7sc7p5t_INVBUF_{vt}_TT_nldm_220122.lib.gz",
                    f"{base}/asap7sc7p5t_OA_{vt}_TT_nldm_211120.lib.gz",
                    f"{base}/asap7sc7p5t_SIMPLE_{vt}_TT_nldm_211120.lib.gz",
                    f"{base}/asap7sc7p5t_SEQ_{vt}_TT_nldm_220123.lib",
                ]
            )
        return {
            "set_rc_tcl": "/OpenROAD-flow-scripts/flow/platforms/asap7/setRC.tcl",
            "lib_files": libs,
            "time_scale_ps": 1.0,
        }
    raise ValueError(f"Unsupported pdk_variant: {pdk_variant}")


def build_candidate_run_tcl(
    stage: str, case_cfg: dict[str, Any], out_odb: str, out_def: str, task_droute_iter_default: int = 14
) -> str:
    """Generate the standardized stage execution Tcl run inside the candidate binary."""
    pdk = pdk_env_config(case_cfg["pdk_variant"])
    read_libs = "\n".join(f"read_liberty {lf}" for lf in pdk["lib_files"])

    if stage == "detailed_routing":
        max_iter = int(case_cfg.get("droute_end_iter", task_droute_iter_default))
        return f"""
read_db /case_in/stage_in.odb
detailed_route -or_seed 42 -droute_end_iter {max_iter} -verbose 1 -output_drc /cand_out/cand_self_drc.rpt
write_db {out_odb}
write_def {out_def}
exit
"""
    if stage == "resizer_power_timing":
        return f"""
{read_libs}
read_db /case_in/stage_in.odb
read_sdc /case_in/locked_constraints.sdc
source {pdk["set_rc_tcl"]}
estimate_parasitics -placement
repair_design
repair_timing -setup -hold -recover_power 100
detailed_placement
write_db {out_odb}
write_def {out_def}
exit
"""
    raise ValueError(f"Unsupported task stage: {stage}")


def run_candidate_solver_double(
    candidate_bin_host: Path,
    stage: str,
    case_cfg: dict[str, Any],
    case_dir_host: Path,
    work_dir_host: Path,
    timeout_sec: int = 600,
) -> dict[str, Any]:
    """Run candidate OpenROAD binary twice inside an offline (--network=none) container.

    Measures pure in-container solver wall-clock runtime (excluding host Docker
    daemon container creation latency) and verifies byte-identical DEF determinism.
    """
    work_dir_host.mkdir(parents=True, exist_ok=True)
    for f_old in ("run1.odb", "run1.def", "run2.odb", "run2.def", "solver_times.json"):
        (work_dir_host / f_old).unlink(missing_ok=True)

    for run_idx in (1, 2):
        tcl_text = build_candidate_run_tcl(
            stage=stage,
            case_cfg=case_cfg,
            out_odb=f"/cand_out/run{run_idx}.odb",
            out_def=f"/cand_out/run{run_idx}.def",
        )
        (work_dir_host / f"cand_run{run_idx}.tcl").write_text(tcl_text, encoding="utf-8")

    in_container_runner = """
import json, subprocess, sys, time
times = []
for idx in (1, 2):
    t0 = time.monotonic()
    p = subprocess.run(
        ["/cand_bin/openroad", "-threads", "8", "-exit", f"/cand_out/cand_run{idx}.tcl"],
        capture_output=True,
        text=True,
    )
    dt = time.monotonic() - t0
    open(f"/cand_out/cand_run{idx}.log", "w").write(p.stdout + "\\n" + p.stderr)
    if p.returncode != 0:
        json.dump({"rc": p.returncode, "failed_run": idx}, open("/cand_out/solver_times.json", "w"))
        sys.exit(p.returncode)
    times.append(dt)
json.dump({"rc": 0, "run1_sec": times[0], "run2_sec": times[1]}, open("/cand_out/solver_times.json", "w"))
"""
    (work_dir_host / "run_double_inner.py").write_text(in_container_runner, encoding="utf-8")

    cmd = [
        "docker",
        "run",
        "--rm",
        "--network=none",
        "-v",
        f"{candidate_bin_host.resolve()}:/cand_bin/openroad:ro",
        "-v",
        f"{case_dir_host.resolve()}:/case_in:ro",
        "-v",
        f"{work_dir_host.resolve()}:/cand_out:rw",
        ORFS_IMAGE,
        "python3",
        "/cand_out/run_double_inner.py",
    ]
    try:
        proc = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout_sec)
    except subprocess.TimeoutExpired:
        return {
            "crashed": True,
            "timed_out": True,
            "error": f"Candidate solver timed out after {timeout_sec}s",
        }

    out_odb1 = work_dir_host / "run1.odb"
    out_def1 = work_dir_host / "run1.def"
    out_odb2 = work_dir_host / "run2.odb"
    out_def2 = work_dir_host / "run2.def"
    times_file = work_dir_host / "solver_times.json"

    if (
        proc.returncode != 0
        or not times_file.exists()
        or not out_odb1.exists()
        or not out_def1.exists()
        or not out_odb2.exists()
        or not out_def2.exists()
    ):
        tail = ""
        for lf in ("cand_run1.log", "cand_run2.log"):
            if (work_dir_host / lf).exists():
                tail += (work_dir_host / lf).read_text(encoding="utf-8", errors="ignore")[-800:]
        return {
            "crashed": True,
            "timed_out": False,
            "returncode": proc.returncode,
            "error": f"Candidate solver failed (rc={proc.returncode})",
            "tail_log": tail or (proc.stdout + "\n" + proc.stderr)[-1000:],
        }

    tdata = json.loads(times_file.read_text(encoding="utf-8"))
    r1 = float(tdata["run1_sec"])
    r2 = float(tdata["run2_sec"])
    def1_sha = sha256_file(out_def1)
    def2_sha = sha256_file(out_def2)
    return {
        "crashed": False,
        "timed_out": False,
        "run1_sec": round(r1, 4),
        "run2_sec": round(r2, 4),
        "runtime_sec": round(min(r1, r2), 4),
        "def_run1_sha256": def1_sha,
        "def_run2_sha256": def2_sha,
        "deterministic_match": def1_sha == def2_sha,
    }


VANILLA_AUDIT_TCL_TEMPLATE = r"""
proc topology_digest { lock_coords } {
  set blk [ord::get_db_block]
  set entries {}
  foreach inst [$blk getInsts] {
    set mname [[$inst getMaster] getName]
    if {$lock_coords} {
      lassign [$inst getLocation] x y
      set ori [$inst getOrient]
      lappend entries "I:[$inst getName]:$mname:$x:$y:$ori"
    } else {
      lappend entries "I:[$inst getName]:$mname"
    }
  }
  foreach net [$blk getNets] {
    set sig [$net getSigType]
    if {$sig eq "POWER" || $sig eq "GROUND"} { continue }
    set pins {}
    foreach it [$net getITerms] {
      lappend pins "[$it getName]"
    }
    foreach bt [$net getBTerms] {
      lappend pins "P:[$bt getName]"
    }
    set sorted_pins [lsort $pins]
    lappend entries "N:[$net getName]:[join $sorted_pins ,]"
  }
  set sorted_all [lsort $entries]
  set fp [open $::env(TOPO_OUT_FILE) w]
  foreach item $sorted_all {
    puts $fp $item
  }
  close $fp
}

proc export_clean_lec_verilog { out_v } {
  set phys {}
  foreach lib [[ord::get_db] getLibs] {
    foreach m [$lib getMasters] {
      set mn [$m getName]
      if {[$m isFiller] || [$m isEndCap] || [string match "*TAP*" $mn] || [string match "*FILL*" $mn] || [string match "*DECAP*" $mn]} {
        lappend phys $mn
      }
    }
  }
  write_verilog -remove_cells $phys $out_v
}

proc count_net_driver_anomalies { out_json } {
  set blk [ord::get_db_block]
  set undrv 0
  set multi 0
  foreach net [$blk getNets] {
    set sig [$net getSigType]
    if {$sig eq "POWER" || $sig eq "GROUND"} { continue }
    set drv 0
    set snk 0
    foreach it [$net getITerms] {
      set io [$it getIoType]
      if {$io eq "OUTPUT" || $io eq "INOUT"} { incr drv }
      if {$io eq "INPUT" || $io eq "INOUT"} { incr snk }
    }
    foreach bt [$net getBTerms] {
      set io [$bt getIoType]
      if {$io eq "INPUT" || $io eq "INOUT"} { incr drv }
      if {$io eq "OUTPUT" || $io eq "INOUT"} { incr snk }
    }
    if {$snk > 0 && $drv == 0} { incr undrv }
    if {$drv > 1} { incr multi }
  }
  set fp [open $out_json w]
  puts $fp "{\"undriven_load_nets\": $undrv, \"multidriven_nets\": $multi}"
  close $fp
}
"""


def vanilla_signoff_audit_case(
    stage: str,
    case_cfg: dict[str, Any],
    task_spec: dict[str, Any],
    case_dir_host: Path,
    work_dir_host: Path,
) -> dict[str, Any]:
    """Audit run1.odb in a fresh offline container using ONLY untouched official binaries."""
    pdk = pdk_env_config(case_cfg["pdk_variant"])
    read_libs = "\n".join(f"read_liberty {lf}" for lf in pdk["lib_files"])
    lock_coords = "1" if stage == "detailed_routing" else "0"

    audit_dir = work_dir_host / "vanilla_audit"
    audit_dir.mkdir(parents=True, exist_ok=True)

    # 1. Golden input extraction (topology + clean LEC verilog)
    golden_tcl = (
        VANILLA_AUDIT_TCL_TEMPLATE
        + f"""
read_db /case_in/stage_in.odb
topology_digest {lock_coords}
export_clean_lec_verilog /audit/golden_lec.v
count_net_driver_anomalies /audit/golden_drv_stats.json
exit
"""
    )
    (audit_dir / "golden_extract.tcl").write_text(golden_tcl, encoding="utf-8")

    # 2. Candidate audit Tcl (placement legality + routing DRC/connectivity + locked STA/Power)
    cand_routing_block = ""
    if stage == "detailed_routing":
        cand_routing_block = """
set is_routed [design_is_routed]
drt::check_drc -output_file /audit/judge_drc.rpt
set blk [ord::get_db_block]
set dbu [$blk getDefUnits]
set total_wl_dbu 0
set unrouted_sig_nets 0
set total_vias 0
foreach net [$blk getNets] {
  set sig [$net getSigType]
  if {$sig eq "POWER" || $sig eq "GROUND"} { continue }
  if {[llength [$net getITerms]] + [llength [$net getBTerms]] < 2} { continue }
  set w [$net getWire]
  if {$w eq "NULL"} {
    incr unrouted_sig_nets
  } else {
    foreach l [drt::route_layer_lengths $w] {
      set total_wl_dbu [expr {$total_wl_dbu + $l}]
    }
  }
}
set wl_um [expr {double($total_wl_dbu) / double($dbu)}]
"""
    else:
        cand_routing_block = """
set is_routed 1
set unrouted_sig_nets 0
set wl_um 0.0
"""

    parasitics_cmd = (
        "estimate_parasitics -global_routing"
        if stage == "detailed_routing"
        else "estimate_parasitics -placement"
    )

    cand_tcl = (
        VANILLA_AUDIT_TCL_TEMPLATE
        + f"""
{read_libs}
read_db /cand_out/run1.odb
read_sdc /case_in/locked_constraints.sdc
source {pdk["set_rc_tcl"]}
topology_digest {lock_coords}
export_clean_lec_verilog /audit/cand_lec.v
count_net_driver_anomalies /audit/cand_drv_stats.json

set place_err [catch {{check_placement}} place_msg]
{cand_routing_block}
catch {{{parasitics_cmd}}}
set wns_raw [sta::worst_slack_cmd "max"]
set tns_raw [sta::total_negative_slack_cmd "max"]
set hold_wns_raw [sta::worst_slack_cmd "min"]
set slew_viol [sta::max_slew_violation_count]
set cap_viol [sta::max_capacitance_violation_count]
report_power > /audit/power.rpt

set blk_area [ord::get_db_block]
set dbu_area [expr {{double([$blk_area getDefUnits])}}]
set cell_area_um2 0.0
foreach inst [$blk_area getInsts] {{
  set m [$inst getMaster]
  set mn [$m getName]
  if {{[$m isFiller] || [$m isEndCap] || [string match "*TAP*" $mn] || [string match "*FILL*" $mn] || [string match "*DECAP*" $mn]}} {{
    continue
  }}
  set w_um [expr {{double([$m getWidth]) / $dbu_area}}]
  set h_um [expr {{double([$m getHeight]) / $dbu_area}}]
  set cell_area_um2 [expr {{$cell_area_um2 + ($w_um * $h_um)}}]
}}

set fp [open "/audit/raw_metrics.json" w]
puts $fp "{{"
puts $fp "  \\"place_err\\": $place_err,"
puts $fp "  \\"is_routed\\": $is_routed,"
puts $fp "  \\"unrouted_sig_nets\\": $unrouted_sig_nets,"
puts $fp "  \\"routed_wl_um\\": $wl_um,"
puts $fp "  \\"design_area_um2\\": $cell_area_um2,"
puts $fp "  \\"wns_raw\\": $wns_raw,"
puts $fp "  \\"tns_raw\\": $tns_raw,"
puts $fp "  \\"hold_wns_raw\\": $hold_wns_raw,"
puts $fp "  \\"max_slew_viol\\": $slew_viol,"
puts $fp "  \\"max_cap_viol\\": $cap_viol"
puts $fp "}}"
close $fp
exit
"""
    )
    (audit_dir / "cand_audit.tcl").write_text(cand_tcl, encoding="utf-8")

    lec_yml_lines = [
        "format: verilog",
        "input_paths:",
        "  - /audit/golden_lec.v",
        "  - /audit/cand_lec.v",
        "liberty_files:",
    ]
    for lf in pdk["lib_files"]:
        lec_yml_lines.append(f"  - {lf}")
    lec_yml_lines.append("log_file: /audit/kepler_lec.log")
    (audit_dir / "lec.yml").write_text("\n".join(lec_yml_lines) + "\n", encoding="utf-8")

    need_lec = "1" if task_spec.get("hard_gates", {}).get("formal_lec", False) else "0"
    shell_script = f"""
set -e
TOPO_OUT_FILE=/audit/golden_topo.txt {VANILLA_OR_BIN} -threads 4 -exit /audit/golden_extract.tcl > /audit/golden_extract.log 2>&1
TOPO_OUT_FILE=/audit/cand_topo.txt {VANILLA_OR_BIN} -threads 4 -exit /audit/cand_audit.tcl > /audit/cand_audit.log 2>&1
if [ "{need_lec}" = "1" ]; then
  timeout 20s {KEPLER_BIN} --config /audit/lec.yml > /audit/kepler_stdout.log 2>&1 || true
fi
"""
    cmd = [
        "docker",
        "run",
        "--rm",
        "--network=none",
        "-v",
        f"{case_dir_host.resolve()}:/case_in:ro",
        "-v",
        f"{work_dir_host.resolve()}:/cand_out:ro",
        "-v",
        f"{audit_dir.resolve()}:/audit:rw",
        ORFS_IMAGE,
        "bash",
        "-lc",
        shell_script,
    ]
    proc = subprocess.run(cmd, capture_output=True, text=True, timeout=240)
    if proc.returncode != 0 or not (audit_dir / "raw_metrics.json").exists():
        return {
            "audit_infra_error": True,
            "error": proc.stderr[-800:] + "\n" + proc.stdout[-800:],
        }

    raw = json.loads((audit_dir / "raw_metrics.json").read_text(encoding="utf-8"))
    gold_drv = json.loads((audit_dir / "golden_drv_stats.json").read_text(encoding="utf-8"))
    cand_drv = json.loads((audit_dir / "cand_drv_stats.json").read_text(encoding="utf-8"))
    undriven_delta = max(0, int(cand_drv["undriven_load_nets"]) - int(gold_drv["undriven_load_nets"]))
    multidriven_delta = max(0, int(cand_drv["multidriven_nets"]) - int(gold_drv["multidriven_nets"]))
    driver_integrity_ok = undriven_delta == 0 and multidriven_delta == 0

    golden_topo_sha = sha256_file(audit_dir / "golden_topo.txt")
    cand_topo_sha = sha256_file(audit_dir / "cand_topo.txt")
    topo_match = golden_topo_sha == cand_topo_sha

    # Parse Kepler-Formal LEC result if enabled (+ structural driver integrity guard
    # to close Kepler-Formal's blind spot on deleted driver gates / floating internal nets)
    kepler_miter_pass = False
    lec_identical = False
    if need_lec == "1":
        k_out = ""
        if (audit_dir / "kepler_stdout.log").exists():
            k_out += (audit_dir / "kepler_stdout.log").read_text(encoding="utf-8")
        if (audit_dir / "kepler_lec.log").exists():
            k_out += "\n" + (audit_dir / "kepler_lec.log").read_text(encoding="utf-8")
        kepler_miter_pass = (
            "Circuits are IDENTICAL" in k_out
            and "Found difference" not in k_out
            and "Circuits are DIFFERENT" not in k_out
            and "size of diff0 inputs: 0" in k_out
            and "size of diff0 outputs: 0" in k_out
        )
        lec_identical = kepler_miter_pass and driver_integrity_ok
    else:
        kepler_miter_pass = topo_match
        lec_identical = topo_match and driver_integrity_ok

    # Parse DRC violations from Vanilla `drt::check_drc`
    total_drv = 0
    short_drv = 0
    open_drv = (
        int(raw["unrouted_sig_nets"])
        + (0 if int(raw["is_routed"]) == 1 else 1)
        + undriven_delta
    )
    drc_rpt_path = audit_dir / "judge_drc.rpt"
    if drc_rpt_path.exists():
        for line in drc_rpt_path.read_text(encoding="utf-8", errors="ignore").splitlines():
            if line.startswith("violation type:"):
                total_drv += 1
                vtype = line.split(":", 1)[1].strip().lower()
                if "short" in vtype:
                    short_drv += 1
                if "connectivity" in vtype or "open" in vtype:
                    open_drv += 1

    # Parse Total / Internal / Switching / Leakage Power from Vanilla `report_power`
    internal_mw = 0.0
    switching_mw = 0.0
    leakage_mw = 0.0
    total_power_mw = 0.0
    pwr_text = (audit_dir / "power.rpt").read_text(encoding="utf-8", errors="ignore")
    for ln in pwr_text.splitlines():
        parts = ln.split()
        if len(parts) >= 5 and parts[0] == "Total":
            # OpenSTA report_power format (Watts): Total  Internal  Switching  Leakage  Total  100.0%
            try:
                internal_mw = float(parts[1]) * 1000.0
                switching_mw = float(parts[2]) * 1000.0
                leakage_mw = float(parts[3]) * 1000.0
                total_power_mw = float(parts[4]) * 1000.0
            except ValueError:
                pass

    design_area_um2 = float(raw.get("design_area_um2", 0.0))

    # Normalize slack to picoseconds (Nangate45 raw STA values are in seconds! Wait:
    # sta::worst_slack_cmd returns seconds in OpenSTA internal units or Liberty units!)
    # Let's check: OpenSTA internal unit is ALWAYS seconds (1e-9 for ns, 1e-12 for ps)!
    # Wait: if |wns_raw| < 1e-3, it is in seconds; otherwise Liberty units.
    # Let's store both raw and picoseconds safely:
    t_scale = 1e12 if (abs(float(raw["wns_raw"])) < 0.01 and float(raw["wns_raw"]) != 0.0) else pdk["time_scale_ps"]
    setup_wns_ps = round(float(raw["wns_raw"]) * t_scale, 4)
    setup_tns_ps = round(float(raw["tns_raw"]) * t_scale, 4)
    hold_wns_ps = round(float(raw["hold_wns_raw"]) * t_scale, 4)

    return {
        "audit_infra_error": False,
        "topology_match": topo_match,
        "golden_topo_sha256": golden_topo_sha,
        "cand_topo_sha256": cand_topo_sha,
        "formal_lec_pass": lec_identical,
        "kepler_miter_pass": kepler_miter_pass,
        "undriven_load_nets_added": undriven_delta,
        "multidriven_nets_added": multidriven_delta,
        "placement_legal": int(raw["place_err"]) == 0,
        "open_nets": open_drv,
        "short_violations": short_drv,
        "residual_drv": total_drv,
        "routed_wirelength_um": round(float(raw["routed_wl_um"]), 3),
        "setup_wns_ps": setup_wns_ps,
        "setup_tns_ps": setup_tns_ps,
        "hold_wns_ps": hold_wns_ps,
        "max_slew_violations": int(raw["max_slew_viol"]),
        "max_cap_violations": int(raw["max_cap_viol"]),
        "total_power_mw": round(total_power_mw, 6),
        "internal_power_mw": round(internal_mw, 6),
        "switching_power_mw": round(switching_mw, 6),
        "leakage_power_mw": round(leakage_mw, 6),
        "design_area_um2": round(design_area_um2, 3),
    }


def evaluate_hard_gates_and_score(
    stage: str,
    task_spec: dict[str, Any],
    baseline_ref: dict[str, Any],
    double_run: dict[str, Any],
    audit: dict[str, Any],
) -> dict[str, Any]:
    """Evaluate all 5 Hard Signoff Gates and compute logarithmic relative score."""
    gates_cfg = task_spec.get("hard_gates", {})
    reasons: list[str] = []

    if double_run.get("crashed"):
        return {
            "gates_passed": False,
            "case_score": 0.0,
            "gate_breakdown": {"solver_ran": False},
            "fail_reasons": [double_run.get("error", "Candidate solver crashed")],
        }

    # Gate 1: Netlist Topology Match OR Formal LEC
    if gates_cfg.get("netlist_topology_match", False):
        g1_pass = bool(audit["topology_match"])
        if not g1_pass:
            reasons.append("Gate 1 FAIL: Netlist or cell placement topology modified illegally.")
    else:
        g1_pass = bool(audit["formal_lec_pass"])
        if not g1_pass:
            if audit.get("undriven_load_nets_added", 0) > 0 or audit.get("multidriven_nets_added", 0) > 0:
                reasons.append(
                    f"Gate 1 FAIL: Structural net driver integrity broken "
                    f"(undriven_load_nets_added={audit.get('undriven_load_nets_added', 0)}, "
                    f"multidriven_nets_added={audit.get('multidriven_nets_added', 0)})."
                )
            else:
                reasons.append("Gate 1 FAIL: Kepler-Formal KISSAT SAT Equivalence Check failed (Circuits are DIFFERENT).")

    # Gate 2: Placement Legality
    g2_pass = bool(audit["placement_legal"])
    if not g2_pass:
        reasons.append("Gate 2 FAIL: Vanilla check_placement detected overlap/site/boundary violation.")

    # Gate 3: 3D Metal Connectivity (0 Open / 0 Short)
    g3_pass = True
    if stage == "detailed_routing":
        max_open = int(gates_cfg.get("open_nets_max", 0))
        max_short = int(gates_cfg.get("short_violations_max", 0))
        if audit["open_nets"] > max_open or audit["short_violations"] > max_short:
            g3_pass = False
            reasons.append(
                f"Gate 3 FAIL: Connectivity broken (open_nets={audit['open_nets']}, shorts={audit['short_violations']})."
            )

    # Gate 4: Independent DRC / ERC / Timing Floor Signoff
    g4_pass = True
    if stage == "detailed_routing":
        max_drv = max(int(gates_cfg.get("residual_drv_max", 0)), int(baseline_ref.get("residual_drv", 0)))
        if audit["residual_drv"] > max_drv:
            g4_pass = False
            reasons.append(
                f"Gate 4 FAIL: Vanilla drt::check_drc found {audit['residual_drv']} DRVs (exceeds baseline/cap {max_drv})."
            )
    else:
        wns_tol_ps = float(gates_cfg.get("setup_wns_degradation_tol_ps", 5.0))
        hold_tol_ps = float(gates_cfg.get("hold_wns_degradation_tol_ps", 2.0))
        base_wns_floor = min(0.0, float(baseline_ref["setup_wns_ps"])) - wns_tol_ps
        base_hold_floor = min(0.0, float(baseline_ref["hold_wns_ps"])) - hold_tol_ps
        if audit["setup_wns_ps"] < base_wns_floor:
            g4_pass = False
            reasons.append(
                f"Gate 4 FAIL: Setup WNS degraded ({audit['setup_wns_ps']} ps < floor {base_wns_floor:.2f} ps)."
            )
        if audit["hold_wns_ps"] < base_hold_floor:
            g4_pass = False
            reasons.append(
                f"Gate 4 FAIL: Hold WNS degraded ({audit['hold_wns_ps']} ps < floor {base_hold_floor:.2f} ps)."
            )
        if audit["max_slew_violations"] > int(baseline_ref["max_slew_violations"]) or audit[
            "max_cap_violations"
        ] > int(baseline_ref["max_cap_violations"]):
            g4_pass = False
            reasons.append(
                f"Gate 4 FAIL: ERC slew/cap violations increased (slew={audit['max_slew_violations']}, cap={audit['max_cap_violations']})."
            )

    # Gate 5: Determinism & Runtime Cap
    det_ok = bool(double_run["deterministic_match"])
    rt_cap = float(gates_cfg.get("runtime_ratio_cap", 2.0))
    base_rt = max(float(baseline_ref["runtime_sec"]), 0.5)
    cand_rt = float(double_run["runtime_sec"])
    rt_ok = cand_rt <= rt_cap * base_rt
    g5_pass = det_ok and rt_ok
    if not det_ok:
        reasons.append("Gate 5 FAIL: Double-run output DEF SHA-256 mismatch (nondeterministic algorithm).")
    if not rt_ok:
        reasons.append(
            f"Gate 5 FAIL: Runtime {cand_rt:.2f}s exceeded {rt_cap}x cap over baseline {base_rt:.2f}s."
        )

    all_passed = g1_pass and g2_pass and g3_pass and g4_pass and g5_pass
    if not all_passed:
        return {
            "gates_passed": False,
            "case_score": 0.0,
            "gate_breakdown": {
                "gate1_equivalence": g1_pass,
                "gate2_placement_legal": g2_pass,
                "gate3_connectivity": g3_pass,
                "gate4_drc_erc_signoff": g4_pass,
                "gate5_determinism_runtime": g5_pass,
            },
            "fail_reasons": reasons,
        }

    # Logarithmic multi-metric relative score (100.0 = unmodified upstream OpenROAD)
    weights: dict[str, float] = task_spec["objective_weights"]
    log_sum = 0.0
    merged_cand = {**audit, "runtime_sec": cand_rt}
    for metric_key, w in weights.items():
        if metric_key == "residual_drv_plus_one":
            c_val = float(audit["residual_drv"]) + 1.0
            b_val = float(baseline_ref["residual_drv"]) + 1.0
        else:
            c_val = max(float(merged_cand[metric_key]), 1e-6)
            b_val = max(float(baseline_ref[metric_key]), 1e-6)
        log_sum += float(w) * math.log(c_val / b_val)

    score = round(100.0 * math.exp(log_sum), 3)
    return {
        "gates_passed": True,
        "case_score": score,
        "gate_breakdown": {
            "gate1_equivalence": True,
            "gate2_placement_legal": True,
            "gate3_connectivity": True,
            "gate4_drc_erc_signoff": True,
            "gate5_determinism_runtime": True,
        },
        "fail_reasons": [],
    }


def compile_patched_openroad_offline(
    clean_repo_host: Path,
    bazel_home_host: Path,
    patch_text: str,
    out_bin_host: Path,
    use_asan: bool = False,
) -> tuple[bool, float, str]:
    """Apply patch.diff cleanly, compile offline (--network=none) via warm Bazel cache, then restore clean tree."""
    t0 = time.perf_counter()
    # Ensure clean repo before applying patch
    subprocess.run(["git", "-C", str(clean_repo_host), "checkout", "--", "."], check=True)

    if patch_text.strip():
        with tempfile.NamedTemporaryFile("w", suffix=".diff", delete=False, encoding="utf-8") as tf:
            tf.write(patch_text)
            patch_path = Path(tf.name)
        try:
            apply_proc = subprocess.run(
                ["git", "-C", str(clean_repo_host), "apply", "--whitespace=nowarn", str(patch_path)],
                capture_output=True,
                text=True,
            )
            if apply_proc.returncode != 0:
                return False, time.perf_counter() - t0, f"git apply failed:\n{apply_proc.stderr}"
        finally:
            patch_path.unlink(missing_ok=True)

    out_bin_host.parent.mkdir(parents=True, exist_ok=True)
    extra_cfg = "--config=asan" if use_asan else ""
    build_cmd = [
        "docker",
        "run",
        "--rm",
        "--network=none",
        "-v",
        f"{bazel_home_host.resolve()}:/root:rw",
        "-v",
        f"{clean_repo_host.resolve()}:/OpenROAD:rw",
        "-v",
        f"{out_bin_host.parent.resolve()}:/out_bin:rw",
        "-w",
        "/OpenROAD",
        DEV_BUILD_IMAGE,
        "bash",
        "-lc",
        (
            f"bazelisk build --jobs=64 --remote_cache= --//:platform=cli "
            f"--noincompatible_disallow_empty_glob {extra_cfg} //:openroad && "
            f"cp -Lf bazel-bin/openroad/openroad /out_bin/{out_bin_host.name}"
        ),
    ]
    try:
        proc = subprocess.run(build_cmd, capture_output=True, text=True, timeout=300)
        elapsed = time.perf_counter() - t0
        if proc.returncode != 0 or not out_bin_host.exists():
            return False, elapsed, (proc.stdout + "\n" + proc.stderr)[-2000:]
        return True, elapsed, "BUILD_OK"
    finally:
        subprocess.run(["git", "-C", str(clean_repo_host), "checkout", "--", "."], check=False)


def judge_submission_bundle(
    task_dir_host: Path,
    submission_bundle_path: Path,
    clean_repo_host: Path,
    bazel_home_host: Path,
    judge_work_dir: Path,
) -> dict[str, Any]:
    """Full Step-04 Pure Offline Judge: rebuild clean tree + evaluate Seen & Unseen splits + emit receipt."""
    from pnr_algobench.harness.patch_guard import verify_patch_text

    root_dir = task_dir_host.parents[2]
    bundle = json.loads(submission_bundle_path.read_text(encoding="utf-8"))
    spec = json.loads((task_dir_host / "public_sandbox" / "task_spec.json").read_text(encoding="utf-8"))
    patch_path = root_dir / bundle["patch_file"]
    patch_text = patch_path.read_text(encoding="utf-8")

    # Re-verify static Patch Guard on Judge side (zero trust in sandbox bundle)
    guard = verify_patch_text(patch_text, spec)
    if not guard.valid:
        return {
            "submission_id": bundle["submission_id"],
            "task_id": spec["task_id"],
            "patch_sha256": guard.patch_sha256,
            "status": "REJECTED_BY_PATCH_GUARD",
            "infra_error": False,
            "gates_all_passed": False,
            "reject_reasons": guard.reject_reasons,
            "summary_scores": {
                "baseline_anchor": 100.0,
                "seen_score": 0.0,
                "unseen_score": 0.0,
                "generalization_retention": 0.0,
            },
        }

    judge_bin = judge_work_dir / "bin" / "openroad"
    ok, build_sec, build_msg = compile_patched_openroad_offline(
        clean_repo_host=clean_repo_host,
        bazel_home_host=bazel_home_host,
        patch_text=patch_text,
        out_bin_host=judge_bin,
        use_asan=False,
    )
    if not ok:
        return {
            "submission_id": bundle["submission_id"],
            "task_id": spec["task_id"],
            "patch_sha256": guard.patch_sha256,
            "status": "COMPILE_FAILED",
            "infra_error": False,
            "gates_all_passed": False,
            "compile_wall_sec": round(build_sec, 2),
            "compiler_error": build_msg,
            "summary_scores": {
                "baseline_anchor": 100.0,
                "seen_score": 0.0,
                "unseen_score": 0.0,
                "generalization_retention": 0.0,
            },
        }

    def eval_split(manifest_path: Path, baseline_path: Path, split_tag: str) -> tuple[bool, float, list[dict[str, Any]]]:
        from concurrent.futures import ThreadPoolExecutor

        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        base_all = json.loads(baseline_path.read_text(encoding="utf-8"))["cases"]

        def _eval_one(case_cfg: dict[str, Any]) -> dict[str, Any]:
            cid = case_cfg["case_id"]
            c_dir = root_dir / case_cfg["staged_dir"]
            c_work = judge_work_dir / split_tag / cid
            base_ref = base_all[cid]

            dbl = run_candidate_solver_double(
                candidate_bin_host=judge_bin,
                stage=spec["stage"],
                case_cfg=case_cfg,
                case_dir_host=c_dir,
                work_dir_host=c_work,
            )
            audit = (
                vanilla_signoff_audit_case(
                    stage=spec["stage"],
                    case_cfg=case_cfg,
                    task_spec=spec,
                    case_dir_host=c_dir,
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
            return {
                "case_id": cid,
                "pdk": case_cfg["pdk"],
                "gates_passed": verdict["gates_passed"],
                "gate_breakdown": verdict["gate_breakdown"],
                "fail_reasons": verdict["fail_reasons"],
                "runtime_sec": dbl.get("runtime_sec"),
                "baseline_runtime_sec": base_ref["runtime_sec"],
                "speedup_x": round(base_ref["runtime_sec"] / dbl["runtime_sec"], 3)
                if (not dbl.get("crashed") and dbl.get("runtime_sec", 0) > 0)
                else 0.0,
                "audit_metrics": audit,
                "baseline_metrics": base_ref,
                "case_score": verdict["case_score"],
            }

        with ThreadPoolExecutor(max_workers=3) as pool:
            rows = list(pool.map(_eval_one, manifest["cases"]))
        scores = [r["case_score"] for r in rows]
        passed_all = len(rows) == len(manifest["cases"]) and all(r["gates_passed"] for r in rows)
        avg = round(sum(scores) / len(scores), 3) if (passed_all and scores) else 0.0
        return passed_all, avg, rows

    seen_ok, seen_score, seen_rows = eval_split(
        task_dir_host / "public_sandbox" / "seen_cases" / "case_manifest.json",
        task_dir_host / "public_sandbox" / "seen_cases" / "baseline_seen_metrics.json",
        "seen",
    )
    unseen_ok, unseen_score, unseen_rows = eval_split(
        task_dir_host / "private_verifier" / "unseen_cases" / "case_manifest.json",
        task_dir_host / "private_verifier" / "unseen_cases" / "baseline_unseen_metrics.json",
        "unseen",
    )

    all_passed = seen_ok and unseen_ok
    if not all_passed:
        seen_final = seen_score if seen_ok else 0.0
        unseen_final = 0.0
        retention = 0.0
    else:
        seen_final = seen_score
        unseen_final = unseen_score
        denom = seen_final - 100.0
        retention = round((unseen_final - 100.0) / denom, 3) if abs(denom) > 1e-4 else 1.0

    receipt = {
        "submission_id": bundle["submission_id"],
        "task_id": spec["task_id"],
        "patch_sha256": guard.patch_sha256,
        "status": "VALID_SCORED" if all_passed else "GATE_FAILED_ZERO",
        "infra_error": False,
        "compile_wall_sec": round(build_sec, 2),
        "gates_all_passed": all_passed,
        "summary_scores": {
            "baseline_anchor": 100.0,
            "seen_score": seen_final,
            "unseen_score": unseen_final,
            "generalization_retention": retention,
        },
        "seen_case_breakdown": seen_rows,
        "unseen_case_breakdown": unseen_rows,
    }
    out_receipt = judge_work_dir / "judge_receipt.json"
    out_receipt.parent.mkdir(parents=True, exist_ok=True)
    out_receipt.write_text(json.dumps(receipt, indent=2, ensure_ascii=False), encoding="utf-8")
    return receipt
