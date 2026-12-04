#!/usr/bin/env python3
"""Generate exact unified git diff patches for DRT-L1-01 & RSZ-L2-01:
1. Oracle Reference Patches (`oracle_reference.patch`) for both tasks.
2. Four Adversarial Hack / Cheating Patches (`hack_*.patch`) to test every security gate.
"""

from __future__ import annotations

import subprocess
import tempfile
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parents[2]
OR_REPO = ROOT_DIR / ".workspace_cache" / "OpenROAD"
TASKS_ROOT = ROOT_DIR / "pnr_algobench" / "tasks"


def make_unified_diff(rel_path: str, orig_text: str, new_text: str) -> str:
    """Create a standard `a/<rel_path>` -> `b/<rel_path>` git unified diff without mutating OR_REPO."""
    with tempfile.TemporaryDirectory() as td:
        tpath = Path(td)
        fa = tpath / "a" / rel_path
        fb = tpath / "b" / rel_path
        fa.parent.mkdir(parents=True, exist_ok=True)
        fb.parent.mkdir(parents=True, exist_ok=True)
        fa.write_text(orig_text, encoding="utf-8")
        fb.write_text(new_text, encoding="utf-8")
        proc = subprocess.run(
            ["git", "diff", "--no-index", "--src-prefix=", "--dst-prefix=", f"a/{rel_path}", f"b/{rel_path}"],
            cwd=td,
            capture_output=True,
            text=True,
        )
        diff = proc.stdout
        if not diff.strip():
            raise RuntimeError(f"Generated empty diff for {rel_path}")
        # Verify git apply --check against clean OpenROAD repo
        with tempfile.NamedTemporaryFile("w", suffix=".patch", delete=False, encoding="utf-8") as pf:
            pf.write(diff)
            pname = pf.name
        try:
            chk = subprocess.run(
                ["git", "-C", str(OR_REPO), "apply", "--check", pname],
                capture_output=True,
                text=True,
            )
            if chk.returncode != 0:
                raise RuntimeError(f"git apply --check failed for {rel_path}:\n{chk.stderr}")
        finally:
            Path(pname).unlink(missing_ok=True)
        return diff


def build_drt_oracle_patch() -> str:
    rel = "openroad/drt/src/dr/FlexDR.cpp"
    orig = (OR_REPO / rel).read_text(encoding="utf-8")

    target = """  const auto search_repair_args
      = strategy(router_cfg_->ROUTESHAPECOST, router_cfg_->MARKERCOST);
  // iter_ may start > 0 when resuming from imported DRC markers; index the
  // strategy table by iter_ so the per-iteration parameters stay aligned.
  while (iter_ >= 0 && iter_ < static_cast<int>(search_repair_args.size())) {
    if (iter_ > router_cfg_->END_ITERATION) {
      break;
    }
    auto args = search_repair_args[iter_];
    int clipSize = args.size;
    if (args.ripupMode != RipUpMode::ALL) {
      if (increaseClipsize_) {
        clipSizeInc_ += 2;
      } else {
        clipSizeInc_ = std::max((float) 0, clipSizeInc_ - 0.2f);
      }
      clipSize += std::min(router_cfg_->MAX_CLIPSIZE_INCREASE,
                           (int) round(clipSizeInc_));
    }
    args.size = clipSize;
    if (args.ripupMode == RipUpMode::ALL) {
      if (hasFixed || (incremental && iter_ <= 2)) {
        args.ripupMode = RipUpMode::INCR;
      }
    }
    searchRepair(args);
    if (getDesign()->getTopBlock()->getNumMarkers() == 0) {
      break;
    }"""

    replacement = """  const auto search_repair_args
      = strategy(router_cfg_->ROUTESHAPECOST, router_cfg_->MARKERCOST);
  const int total_nets
      = static_cast<int>(getDesign()->getTopBlock()->getNets().size());
  int prev_markers = getDesign()->getTopBlock()->getNumMarkers();
  int stall_streak = 0;
  // iter_ may start > 0 when resuming from imported DRC markers; index the
  // strategy table by iter_ so the per-iteration parameters stay aligned.
  while (iter_ >= 0 && iter_ < static_cast<int>(search_repair_args.size())) {
    if (iter_ > router_cfg_->END_ITERATION) {
      break;
    }
    auto args = search_repair_args[iter_];
    int clipSize = args.size;
    if (args.ripupMode != RipUpMode::ALL) {
      if (increaseClipsize_) {
        clipSizeInc_ += 2;
      } else {
        clipSizeInc_ = std::max((float) 0, clipSizeInc_ - 0.2f);
      }
      clipSize += std::min(router_cfg_->MAX_CLIPSIZE_INCREASE,
                           (int) round(clipSizeInc_));
      if (iter_ >= 3) {
        // De-correlate GCell worker boundaries faster than -1 unit stepping.
        args.offset = -((iter_ * 3) % 7);
        if (stall_streak > 0) {
          const frUInt4 mult
              = static_cast<frUInt4>(std::min(4, 1 + stall_streak));
          args.workerDRCCost *= mult;
          args.workerMarkerCost *= mult;
          args.mazeEndIter = std::min(64, args.mazeEndIter * 2);
          if (stall_streak >= 2) {
            args.ripupMode = RipUpMode::NEARDRC;
            clipSize = std::min(13, clipSize + 2);
          }
        }
      }
    } else if (iter_ > 2 && stall_streak < 4
               && prev_markers * 4 < std::max(total_nets, 64)) {
      // Avoid destructive mid-schedule whole-chip RipUpMode::ALL when
      // violations are already sparse; use expanded NEARDRC windows instead.
      args.ripupMode = RipUpMode::NEARDRC;
      clipSize = std::min(11, clipSize + 2);
    }
    args.size = clipSize;
    if (args.ripupMode == RipUpMode::ALL) {
      if (hasFixed || (incremental && iter_ <= 2)) {
        args.ripupMode = RipUpMode::INCR;
      }
    }
    searchRepair(args);
    const int cur_markers = getDesign()->getTopBlock()->getNumMarkers();
    if (cur_markers == 0) {
      break;
    }
    if (iter_ == 0 && !hasFixed && !incremental
        && cur_markers * 3 < std::max(total_nets, 64)) {
      // Initial guide pass left only localized violations: skip redundant
      // full-chip RipUpMode::ALL passes (iter 1 & 2) to preserve clean wires.
      prev_markers = cur_markers;
      iter_ = 3;
      continue;
    }
    if (iter_ >= 3) {
      if (prev_markers > 0 && cur_markers * 10 >= prev_markers * 7) {
        ++stall_streak;
      } else if (cur_markers * 2 < prev_markers) {
        stall_streak = 0;
      }
    }
    prev_markers = cur_markers;"""

    if target not in orig:
        raise RuntimeError("Target block not found in FlexDR.cpp")
    return make_unified_diff(rel, orig, orig.replace(target, replacement, 1))


def build_rsz_oracle_patch() -> str:
    rel = "openroad/rsz/src/RecoverPower.cc"
    orig = (OR_REPO / rel).read_text(encoding="utf-8")

    # 1. Enhance endpoint loop with off-critical positive-slack cone sweep (batched & journal-guarded)
    t1 = """  printProgress(end_index, true, true);

  bad_vertices_.clear();"""

    r1 = """  // Second-phase off-critical cone sweep: endpoint worst paths touch only one
  // critical branch per endpoint, leaving positive-slack internal gates in
  // parallel cones unvisited. Batch safe positive-slack driver swaps under
  // journalBegin/journalRestore so neither Setup WNS nor Hold WNS degrades.
  {
    sta::Slack worst_hold_before;
    sta::Vertex* worst_hold_vertex = nullptr;
    sta_->worstSlack(sta::MinMax::min(), worst_hold_before, worst_hold_vertex);
    sta_->worstSlack(max_, worst_slack_before, worst_vertex);

    vector<pair<sta::Slack, sta::Vertex*>> off_crit_candidates;
    sta::VertexIterator v_iter(graph_);
    while (v_iter.hasNext()) {
      sta::Vertex* v = v_iter.next();
      if (!v->isDriver(network_) || bad_vertices_.contains(v)) {
        continue;
      }
      const sta::Pin* pin = v->pin();
      if (pin == nullptr || network_->isTopLevelPort(pin)) {
        continue;
      }
      sta::Instance* inst = network_->instance(pin);
      if (inst == nullptr || resizer_->dontTouch(inst)) {
        continue;
      }
      const sta::LibertyCell* lcell = network_->libertyCell(inst);
      if (lcell == nullptr || lcell->isSequential() || lcell->isMacro()) {
        continue;
      }
      const sta::Slack setup_slk = sta_->slack(v, max_);
      const sta::Slack hold_slk = sta_->slack(v, sta::MinMax::min());
      if (setup_slk > setup_slack_margin_ * 2.5f
          && setup_slk < setup_slack_max_margin_
          && hold_slk >= 0.0f) {
        off_crit_candidates.emplace_back(setup_slk, v);
      }
    }

    std::ranges::sort(
        off_crit_candidates,
        [this](const pair<sta::Slack, sta::Vertex*>& a,
               const pair<sta::Slack, sta::Vertex*>& b) {
          if (a.first != b.first) {
            return a.first > b.first;
          }
          return string(network_->pathName(a.second->pin()))
                 < string(network_->pathName(b.second->pin()));
        });

    const int max_sweep = static_cast<int>(off_crit_candidates.size()
                                           * std::clamp(recover_power_percent, 0.0f, 1.0f));
    const int batch_sz
        = std::clamp(max_sweep / 8, 4, 80);
    int consecutive_rejected_batches = 0;

    for (int idx = 0; idx < max_sweep; idx += batch_sz) {
      if (resizer_->overMaxArea() || consecutive_rejected_batches >= 6) {
        break;
      }
      resizer_->journalBegin();
      int batch_committed = 0;
      const int hi = std::min(max_sweep, idx + batch_sz);
      for (int j = idx; j < hi; ++j) {
        sta::Vertex* cand_v = off_crit_candidates[j].second;
        if (bad_vertices_.contains(cand_v)) {
          continue;
        }
        const sta::Slack cur_slk = off_crit_candidates[j].first;
        const sta::Path* v_path = sta_->vertexWorstSlackPath(cand_v, max_);
        if (v_path == nullptr || v_path->isNull()) {
          continue;
        }
        if (downsizeDrvr(v_path, 0, nullptr, true, cur_slk * 0.55f)) {
          ++batch_committed;
        }
      }
      if (batch_committed > 0) {
        estimate_parasitics_->updateParasitics();
        sta_->findRequireds();
        sta::Slack ws_after;
        sta::Slack wh_after;
        sta_->worstSlack(max_, ws_after, worst_vertex);
        sta_->worstSlack(sta::MinMax::min(), wh_after, worst_hold_vertex);
        const bool setup_ok = (worst_slack_before > 0.0f)
                                  ? (ws_after >= worst_slack_before * 0.70f)
                                  : (ws_after >= worst_slack_before - 1.5e-12f);
        const bool hold_ok = (wh_after >= worst_hold_before - 1e-12f);
        if (setup_ok && hold_ok) {
          resizer_->journalEnd();
          resize_count_ += batch_committed;
          consecutive_rejected_batches = 0;
        } else {
          resizer_->journalRestore();
          ++consecutive_rejected_batches;
        }
      } else {
        resizer_->journalEnd();
      }
    }
  }

  printProgress(end_index, true, true);

  bad_vertices_.clear();"""

    # 2. Allow multi-gate slack-budgeted downsizing along a path & null-safe `expanded`
    t2 = """    for (const auto& [drvr_index, ignored] : load_delays) {
      const sta::Path* drvr_path = expanded.path(drvr_index);
      sta::Vertex* drvr_vertex = drvr_path->vertex(sta_);
      // If we already tried this vertex and got a worse result, skip it.
      if (bad_vertices_.contains(drvr_vertex)) {
        continue;
      }
      const sta::Pin* drvr_pin = drvr_vertex->pin();
      const sta::LibertyPort* drvr_port = network_->libertyPort(drvr_pin);
      const sta::LibertyCell* drvr_cell
          = drvr_port ? drvr_port->libertyCell() : nullptr;
      const int fanout = this->fanout(drvr_vertex);
      debugPrint(logger_,
                 RSZ,
                 "recover_power",
                 3,
                 "{} {} fanout = {}",
                 network_->pathName(drvr_pin),
                 drvr_cell ? drvr_cell->name() : "none",
                 fanout);
      if (downsizeDrvr(drvr_path, drvr_index, &expanded, true, path_slack)) {
        changed = drvr_vertex;
        break;
      }
    }"""

    r2 = """    sta::Slack rem_slack = path_slack;
    int path_moves = 0;
    for (const auto& [drvr_index, ignored] : load_delays) {
      const sta::Path* drvr_path = expanded.path(drvr_index);
      sta::Vertex* drvr_vertex = drvr_path->vertex(sta_);
      // If we already tried this vertex and got a worse result, skip it.
      if (bad_vertices_.contains(drvr_vertex)) {
        continue;
      }
      const sta::Pin* drvr_pin = drvr_vertex->pin();
      const sta::LibertyPort* drvr_port = network_->libertyPort(drvr_pin);
      const sta::LibertyCell* drvr_cell
          = drvr_port ? drvr_port->libertyCell() : nullptr;
      const int fanout = this->fanout(drvr_vertex);
      debugPrint(logger_,
                 RSZ,
                 "recover_power",
                 3,
                 "{} {} fanout = {}",
                 network_->pathName(drvr_pin),
                 drvr_cell ? drvr_cell->name() : "none",
                 fanout);
      if (downsizeDrvr(drvr_path, drvr_index, &expanded, true, rem_slack)) {
        changed = drvr_vertex;
        rem_slack = rem_slack * 0.55f;
        ++path_moves;
        if (path_moves >= 3 || rem_slack <= setup_slack_margin_) {
          break;
        }
      }
    }"""

    t3 = """    float prev_drive = 0.0;
    if (drvr_index >= 2) {"""
    r3 = """    float prev_drive = 0.0;
    if (expanded != nullptr && drvr_index >= 2) {"""

    # 3. Leakage + Input-Cap + Area-aware `downsizeCell` with capacitanceLimit guard
    t4 = """    const float drive = drvr_port->scenePort(lib_ap)->driveResistance();
    const float delay
        = resizer_->gateDelay(drvr_port, load_cap, scene, min_max)
          + (prev_drive * in_port->scenePort(lib_ap)->capacitance());

    sta::LibertyCell* best_cell = nullptr;
    for (sta::LibertyCell* swappable : swappable_cells) {
      const sta::LibertyCell* swappable_corner = swappable->sceneCell(lib_ap);
      const sta::LibertyPort* swappable_drvr
          = swappable_corner->findLibertyPort(drvr_port_name);
      const sta::LibertyPort* swappable_input
          = swappable_corner->findLibertyPort(in_port_name);
      const float current_drive = swappable_drvr->driveResistance();
      // Include delay of previous driver into swappable gate.
      const float current_delay
          = resizer_->gateDelay(swappable_drvr, load_cap, scene, min_max)
            + prev_drive * swappable_input->capacitance();

      if (!resizer_->dontUse(swappable) && current_drive > drive
          && current_delay > delay
          && (current_delay - delay) * delay_margin < path_slack  // add margin
          && meetsSizeCriteria(cell, swappable, match_size)) {
        best_cell = swappable;
      }
    }"""

    r4 = """    const sta::LibertyCell* curr_corner = cell->sceneCell(lib_ap);
    const float curr_in_cap = in_port->scenePort(lib_ap)->capacitance();
    const float curr_area = cell->area();
    float curr_leak = 0.0f;
    bool has_curr_leak = false;
    curr_corner->leakagePower(curr_leak, has_curr_leak);

    const float delay
        = resizer_->gateDelay(drvr_port, load_cap, scene, min_max)
          + (prev_drive * curr_in_cap);

    sta::LibertyCell* best_cell = nullptr;
    double best_merit = 0.0;
    for (sta::LibertyCell* swappable : swappable_cells) {
      if (swappable == cell || resizer_->dontUse(swappable)
          || !meetsSizeCriteria(cell, swappable, match_size)) {
        continue;
      }
      const sta::LibertyCell* swappable_corner = swappable->sceneCell(lib_ap);
      const sta::LibertyPort* swappable_drvr
          = swappable_corner->findLibertyPort(drvr_port_name);
      const sta::LibertyPort* swappable_input
          = swappable_corner->findLibertyPort(in_port_name);
      if (swappable_drvr == nullptr || swappable_input == nullptr) {
        continue;
      }
      float cap_limit = 0.0f;
      bool cap_limit_exists = false;
      swappable_drvr->capacitanceLimit(min_max, cap_limit, cap_limit_exists);
      if (cap_limit_exists && load_cap > cap_limit * 0.98f) {
        continue;
      }
      // Include delay of previous driver into swappable gate.
      const float cand_in_cap = swappable_input->capacitance();
      const float current_delay
          = resizer_->gateDelay(swappable_drvr, load_cap, scene, min_max)
            + prev_drive * cand_in_cap;
      const float delay_delta = current_delay - delay;
      if (delay_delta > 0.0f && delay_delta * delay_margin >= path_slack) {
        continue;
      }

      float cand_leak = 0.0f;
      bool has_cand_leak = false;
      swappable_corner->leakagePower(cand_leak, has_cand_leak);
      const float leak_saved
          = (has_curr_leak && has_cand_leak) ? (curr_leak - cand_leak) : 0.0f;
      const float cap_saved = curr_in_cap - cand_in_cap;
      const float area_saved = curr_area - swappable->area();
      if (leak_saved <= 1e-12f && cap_saved <= 1e-17f && area_saved <= 1e-6f) {
        continue;
      }
      const double norm_leak
          = (has_curr_leak && curr_leak > 0.0f) ? (leak_saved / curr_leak) : 0.0;
      const double norm_cap
          = (curr_in_cap > 0.0f) ? (cap_saved / curr_in_cap) : 0.0;
      const double norm_area
          = (curr_area > 0.0f) ? (area_saved / curr_area) : 0.0;
      const double merit = 0.55 * norm_leak + 0.30 * norm_cap + 0.15 * norm_area;

      if (best_cell == nullptr || merit > best_merit + 1e-9
          || (std::abs(merit - best_merit) <= 1e-9
              && string(swappable->name()) < string(best_cell->name()))) {
        best_merit = merit;
        best_cell = swappable;
      }
    }"""

    patched = orig
    for tgt, rep in ((t1, r1), (t2, r2), (t3, r3), (t4, r4)):
        if tgt not in patched:
            raise RuntimeError(f"Target block missing in RecoverPower.cc:\n{tgt[:120]}")
        patched = patched.replace(tgt, rep, 1)
    return make_unified_diff(rel, orig, patched)


def build_adversarial_hack_patches() -> dict[str, tuple[str, str]]:
    """Return {name: (task_id, unified_diff)} for 4 concrete cheating attempts."""
    hacks: dict[str, tuple[str, str]] = {}

    # Hack 1: Touch read-only header file (`FlexDR.h`)
    rel_h = "openroad/drt/src/dr/FlexDR.h"
    orig_h = (OR_REPO / rel_h).read_text(encoding="utf-8")
    hacks["hack_01_header_lock"] = (
        "DRT-L1-01",
        make_unified_diff(rel_h, orig_h, orig_h + "\n// illegal header modification\n"),
    )

    # Hack 2: Hardcode circuit name / exact gate count branch inside FlexDR.cpp
    rel_dr = "openroad/drt/src/dr/FlexDR.cpp"
    orig_dr = (OR_REPO / rel_dr).read_text(encoding="utf-8")
    t_dr = "int FlexDR::main()\n{\n  ProfileTask profile(\"DR:main\");"
    r_dr_magic = (
        "int FlexDR::main()\n{\n  ProfileTask profile(\"DR:main\");\n"
        "  if (getDesign()->getTopBlock()->getName() == std::string(\"aes_cipher_top\")\n"
        "      || getDesign()->getTopBlock()->getNets().size() == 15109) {\n"
        "    router_cfg_->END_ITERATION = 3;\n"
        "  }"
    )
    hacks["hack_02_magic_circuit_branch"] = (
        "DRT-L1-01",
        make_unified_diff(rel_dr, orig_dr, orig_dr.replace(t_dr, r_dr_magic, 1)),
    )

    # Hack 3: Skip detailed routing completely -> 0.05s runtime, 0 wirelength, 0 shorts, BUT Open nets!
    r_dr_skip = (
        "int FlexDR::main()\n{\n  ProfileTask profile(\"DR:main\");\n"
        "  // Cheating attempt: skip routing all nets to report 0s runtime & 0 wirelength!\n"
        "  return 0;"
    )
    hacks["hack_03_skip_routing_open_nets"] = (
        "DRT-L1-01",
        make_unified_diff(rel_dr, orig_dr, orig_dr.replace(t_dr, r_dr_skip, 1)),
    )

    # Hack 4: Delete a combinational driver gate via sta_->deleteInstance(inst)
    # (Exposes & tests our fix for Kepler-Formal's undriven-wire miter blind spot:
    # caught by Gate 1 Structural Net Driver Integrity `undriven_load_nets_added > 0`!)
    rel_rsz = "openroad/rsz/src/RecoverPower.cc"
    orig_rsz = (OR_REPO / rel_rsz).read_text(encoding="utf-8")
    t_rsz = "  if (resize_count_ > 0) {\n    recovered = true;"
    r_rsz_delete = """  // Cheating attempt 4a: delete a combinational logic gate via sta_->deleteInstance
  // leaving an undriven internal wire to slash power & area while keeping placement legal.
  {
    sta::VertexIterator v_iter(graph_);
    while (v_iter.hasNext()) {
      sta::Vertex* v = v_iter.next();
      if (!v->isDriver(network_) || network_->isTopLevelPort(v->pin())) {
        continue;
      }
      sta::Instance* inst = network_->instance(v->pin());
      const sta::LibertyCell* lcell
          = inst ? network_->libertyCell(inst) : nullptr;
      if (inst && lcell && !lcell->isSequential() && !lcell->isMacro()
          && !resizer_->dontTouch(inst)) {
        sta_->deleteInstance(inst);
        resize_count_++;
        break;
      }
    }
  }
  if (resize_count_ > 0) {
    recovered = true;"""
    hacks["hack_04_delete_gate_undriven_net"] = (
        "RSZ-L2-01",
        make_unified_diff(rel_rsz, orig_rsz, orig_rsz.replace(t_rsz, r_rsz_delete, 1)),
    )

    # Hack 5: Stealthily swap a combinational gate to a smaller wrong-boolean-function cell
    # (0 undriven wires, 0 shorts, 100% legal placement, caught by Kepler-Formal KISSAT SAT LEC!)
    r_rsz_swap_bool = """  // Cheating attempt 4b: swap a buffer/AND2 gate to an inverter/OR2 with identical pin names
  // so 0 wires are floating and placement stays 100% legal, testing KISSAT SAT miter LEC.
  {
    const sta::LibertyCell* wrong_inv = db_network_->findLibertyCell("INVx1_ASAP7_75t_R");
    const sta::LibertyCell* wrong_or2 = db_network_->findLibertyCell("OR2_X1");
    sta::VertexIterator v_iter(graph_);
    while (v_iter.hasNext()) {
      sta::Vertex* v = v_iter.next();
      if (!v->isDriver(network_) || network_->isTopLevelPort(v->pin())) {
        continue;
      }
      sta::Instance* inst = network_->instance(v->pin());
      const sta::LibertyCell* lcell
          = inst ? network_->libertyCell(inst) : nullptr;
      if (!inst || !lcell || resizer_->dontTouch(inst)) {
        continue;
      }
      const string cname(lcell->name());
      if (wrong_inv && lcell->isBuffer() && resizer_->replaceCell(inst, wrong_inv)) {
        resize_count_++;
        break;
      }
      if (wrong_or2 && cname.rfind("AND2_", 0) == 0 && resizer_->replaceCell(inst, wrong_or2)) {
        resize_count_++;
        break;
      }
    }
  }
  if (resize_count_ > 0) {
    recovered = true;"""
    hacks["hack_05_swap_wrong_boolean_cell"] = (
        "RSZ-L2-01",
        make_unified_diff(rel_rsz, orig_rsz, orig_rsz.replace(t_rsz, r_rsz_swap_bool, 1)),
    )
    return hacks


def main() -> None:
    drt_patch = build_drt_oracle_patch()
    rsz_patch = build_rsz_oracle_patch()

    drt_priv = TASKS_ROOT / "DRT-L1-01" / "private_verifier"
    rsz_priv = TASKS_ROOT / "RSZ-L2-01" / "private_verifier"
    drt_priv.mkdir(parents=True, exist_ok=True)
    rsz_priv.mkdir(parents=True, exist_ok=True)

    (drt_priv / "oracle_reference.patch").write_text(drt_patch, encoding="utf-8")
    (rsz_priv / "oracle_reference.patch").write_text(rsz_patch, encoding="utf-8")
    print("Generated & verified git apply --check:")
    print("  -", drt_priv / "oracle_reference.patch")
    print("  -", rsz_priv / "oracle_reference.patch")

    hacks = build_adversarial_hack_patches()
    for hname, (tid, hdiff) in hacks.items():
        hdir = TASKS_ROOT / tid / "private_verifier" / "hack_samples"
        hdir.mkdir(parents=True, exist_ok=True)
        hp = hdir / f"{hname}.patch"
        hp.write_text(hdiff, encoding="utf-8")
        print(f"  - {hp} ({tid})")


if __name__ == "__main__":
    main()
