# Task DRT-L1-01: Adaptive Rip-up and Reroute Schedule in TritonRoute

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
