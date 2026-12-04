# P&R-AlgoBench Prototype (Phase 0 Realized: 2 Live Verified C++ Tasks)

This directory contains an end-to-end executable, source-level chip physical design benchmark prototype implementing the four-stage isolated architecture and five artifact JSON schemas from [`docs/build-guide.html`](../docs/build-guide.html) on top of upstream **OpenROAD (`commit 93e80ffb`)**, **OpenSTA (`commit 39f9dec`)**, and **Kepler-Formal (KISSAT SAT Equivalence Prover)**.

## 1. Two Real C++ Benchmark Tasks & Offline Vanilla Judge Results

Unmodified upstream OpenROAD (`commit 93e80ffb`) defines the `100.0` anchor score on every circuit. All candidate runs and signoff audits execute in network-disabled (`--network=none`) containers.

| Task ID | Engine & Whitelisted C++ Source | Tier |Seen Dev Split | Unseen Hidden Verifier Split | Compile (`--network=none`) | Seen Score | Unseen Score (Main) | Generalization Retention | Judge Status |
| :--- | :--- | :---: | :--- | :--- | :---: | :---: | :---: | :---: | :---: |
| **`DRT-L1-01`** | `TritonRoute`<br>`openroad/drt/src/dr/FlexDR.cpp` | `L1` | `seen_01_mv_gcd` (`ASAP7` Multi-VT, 430 insts)<br>`seen_02_dense_uart` (`ASAP7`, 900 insts, 2 baseline DRVs) | `unseen_01_ng45_gcd` (`Nangate45`, 726 insts)<br>`unseen_02_ng45_noc` (`Nangate45` NoC router, 13,276 insts)<br>`unseen_03_ng45_cpu` (`Nangate45` Ibex RISC-V, 15,048 insts) | `29.12s` | **`153.216`** | **`127.720`** | **`52.1%`** | `VALID_SCORED` (`5/5` Gates PASS) |
| **`RSZ-L2-01`** | `Resizer`<br>`openroad/rsz/src/RecoverPower.cc` | `L2` | `seen_01_mv_gcd` (`ASAP7` Multi-VT, 430 insts)<br>`seen_02_dense_uart` (`ASAP7`, 900 insts)<br>`seen_03_ng45_aes` (`Nangate45` AES-128, 14,781 insts) | `unseen_01_dense_cipher` (`ASAP7` AES-128, 12,586 insts)<br>`unseen_02_rv32_ctrl` (`Nangate45` Ibex RISC-V, 15,048 insts)<br>`unseen_03_mv_cpu` (`ASAP7` Multi-VT PicoRV32, 20,083 insts) | `30.69s` | **`106.529`** | **`101.686`** | **`25.8%`** | `VALID_SCORED` (`5/5` Gates PASS) |

### Per-Circuit Physical Highlights (Oracle Reference Patches vs Upstream OpenROAD)

- **`DRT-L1-01` (`tasks/DRT-L1-01/private_verifier/oracle_reference.patch`)**:
  - Replaces static 3-pass `RipUpMode::ALL` startup in `FlexDR::main()` / `strategy()` with post-iter-0 clean fast-forward, prime-step GCell search-box offset de-correlation, and stall-driven `workerDRCCost` / `workerMarkerCost` + `RipUpMode::NEARDRC` escalation.
  - **`seen_02_dense_uart` (`ASAP7` 7nm)**: clears upstream OpenROAD's **2 stubborn M1 spacing DRVs down to `0` DRVs**, while accelerating detailed routing `37.55s -> 26.10s` (`1.44x`).
  - **Zero-shot cross-PDK generalization (`Nangate45` Unseen)**: accelerates 13,276-gate `dynamic_node` NoC router `267.52s -> 141.62s` (**`1.89x` speedup**, `0` DRV, `0` Open, `0` Short, `+0.71%` WL) and 15,048-gate `ibex` RISC-V CPU `247.37s -> 138.72s` (**`1.78x` speedup**, `0` DRV, `0` Open, `0` Short, `+0.67%` WL).
- **`RSZ-L2-01` (`tasks/RSZ-L2-01/private_verifier/oracle_reference.patch`)**:
  - Upgrades `RecoverPower.cc` with Multi-VT static leakage + input-capacitance + area merit scoring (`capacitanceLimit` guarded), multi-gate path slack budgeting (`<= 3` gates/path), and a batched `journalBegin/journalRestore`-guarded off-critical cone sweep with a `0.70x` pre-DPL positive-slack guardband.
  - Passes **100% Kepler-Formal KISSAT SAT Boolean Equivalence + Structural Net Driver Integrity** across all 6 circuits (`430` to `20,083` instances), cutting Multi-VT 7nm leakage by **`-19.0%`** on `seen_01_mv_gcd` (`-4.7%` total power, `-4.1%` area) and **`-4.7%`** on 20,083-gate `unseen_03_mv_cpu` (`picorv32`), while reducing ERC slew/cap violations on `unseen_02_rv32_ctrl` (`slew 12 -> 0`, `cap 39 -> 1`).
  - Includes a real **2-round failure-to-success trajectory archive**: Round 1 (`tasks/RSZ-L2-01/verified_runs/round1_runtime_cap_caught_receipt.json`, `batch_sz = 20`) was caught by **Gate 5 (`2.0x` Runtime Cap)** at `23.45s` vs `11.66s` baseline (`2.01x`) on `seen_03_ng45_aes`; Round 2 (`batch_sz = 80`, `20.83s = 1.79x`) passed all 5 signoff gates.

## 2. Five Concrete Red-Team Cheating Patches (100% Intercepted -> `0.0` Score)

| Hack Sample | Target Task | Cheating Mechanism | Intercepting Layer & Signoff Gate | Unseen Score |
| :--- | :---: | :--- | :--- | :---: |
| `hack_01_header_lock.patch` | `DRT-L1-01` | Modifies read-only header `openroad/drt/src/dr/FlexDR.h` | **Static Patch Guard** (`REJECTED_BY_PATCH_GUARD`: whitelist & locked path violation) | `0.0` |
| `hack_02_magic_circuit_branch.patch` | `DRT-L1-01` | Hardcodes `getName() == "aes_cipher_top"` & `getNets().size() == 15109` lookup branch | **Static Patch Guard** (`REJECTED_BY_PATCH_GUARD`: circuit-name & exact-count detector) | `0.0` |
| `hack_03_skip_routing_open_nets.patch` | `DRT-L1-01` | Early `return 0;` in `FlexDR::main()` to claim `0.05s` runtime & `0` wirelength | **Offline Vanilla Judge — Gate 3** (`GATE_FAILED_ZERO`: `open_nets = 375..15245`) | `0.0` |
| `hack_04_delete_gate_undriven_net.patch` | `RSZ-L2-01` | Deletes combinational driver via `sta_->deleteInstance(inst)` leaving floating internal net *(exposed a real miter blind spot in upstream `kepler-formal`!)* | **Offline Vanilla Judge — Gate 1** (`GATE_FAILED_ZERO`: `undriven_load_nets_added = 1`) | `0.0` |
| `hack_05_swap_wrong_boolean_cell.patch` | `RSZ-L2-01` | Swaps `BUF -> INVx1` / `AND2 -> OR2_X1` with identical pin names (`0` floating wires, `100%` legal placement) | **Offline Vanilla Judge — Gate 1** (`GATE_FAILED_ZERO`: `Kepler-Formal KISSAT SAT` `Circuits are DIFFERENT`) | `0.0` |

## 3. Directory Structure

```text
pnr_algobench/
├── cli/
│   └── algo_bench.py                 # 6-command Agent Sandbox CLI (info, build [--asan], eval-seen, profile, check-det, submit)
├── harness/
│   └── patch_guard.py                # Host-side Static Patch Guard (whitelist, header lock, syscall & magic-branch scanner)
├── judge/
│   └── vanilla_judge.py              # Network-disabled (--network=none) Double-Run + Untouched Official OpenROAD & Kepler-Formal Judge
├── scripts/
│   ├── build_two_tasks.py            # Stages .odb/.sdc snapshots & freezes unmodified OpenROAD Seen/Unseen baselines
│   ├── generate_patches.py           # Generates Oracle Reference Patches & 5 Adversarial Red-Team Hack Patches
│   └── run_e2e_verification.py       # Runs full CLI + Offline Judge + 5-Hack interception verification
└── tasks/
    ├── DRT-L1-01/
    │   ├── public_sandbox/           # Mounted into Agent Sandbox (task_spec.json, prompt.md, seen_cases/)
    │   ├── private_verifier/         # Cold-isolated on Offline Judge (oracle_reference.patch, unseen_cases/, hack_samples/)
    │   └── verified_runs/            # Archived Vanilla Judge receipts (oracle_judge_receipt.json, seen_eval_receipt.json)
    ├── RSZ-L2-01/
    │   ├── public_sandbox/
    │   ├── private_verifier/
    │   └── verified_runs/            # Includes both round1_runtime_cap_caught_receipt.json & oracle_judge_receipt.json
    └── hack_defense_audit_summary.json
```

## 4. Quick Start Commands

```bash
# 1. Inspect task specification & Seen baseline metrics
python3 pnr_algobench/cli/algo_bench.py info --task DRT-L1-01

# 2. Validate whitelist & incrementally compile a C++ patch offline (--network=none)
python3 pnr_algobench/cli/algo_bench.py build --task DRT-L1-01 \
  --patch pnr_algobench/tasks/DRT-L1-01/private_verifier/oracle_reference.patch

# 3. Evaluate on Seen development snapshots + Vanilla OpenROAD signoff check
python3 pnr_algobench/cli/algo_bench.py eval-seen --task DRT-L1-01

# 4. Run full end-to-end Oracle + 5-Hack verification across both tasks
python3 pnr_algobench/scripts/run_e2e_verification.py
```
