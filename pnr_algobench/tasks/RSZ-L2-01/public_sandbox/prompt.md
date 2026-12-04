# Task RSZ-L2-01: Leakage, Capacitance & Slack-Aware Power Recovery in Resizer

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
