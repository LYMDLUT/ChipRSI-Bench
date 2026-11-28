"""Global configuration and Track A physical design knob whitelist."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Any

PROJECT_ROOT = Path(__file__).resolve().parent.parent
TASKS_DIR = PROJECT_ROOT / "tasks"
RUNS_DIR = PROJECT_ROOT / "runs"

DEFAULT_DOCKER_IMAGE = "openroad/orfs:latest"
CONTAINER_ORFS_ROOT = "/OpenROAD-flow-scripts"
CONTAINER_FLOW_DIR = "/OpenROAD-flow-scripts/flow"

DEFAULT_MAX_ITERATIONS = 15
DEFAULT_MAX_WALL_CLOCK_SEC = 3600
DEFAULT_STAGE_TIMEOUT_SEC = 1200


@dataclass(frozen=True)
class KnobSpec:
    """Declarative specification for a single Track A backend EDA knob."""

    name: str
    stage: str
    value_type: str  # "float", "int", "bool01", "enum"
    min_val: float | None = None
    max_val: float | None = None
    choices: tuple[str, ...] = ()
    orfs_var: str | None = None  # None means special-handled (e.g. CLOCK_PERIOD_NS)
    description: str = ""

    def to_doc_dict(self) -> dict[str, Any]:
        info: dict[str, Any] = {
            "name": self.name,
            "stage": self.stage,
            "type": self.value_type,
            "description": self.description,
        }
        if self.min_val is not None:
            info["min"] = self.min_val
        if self.max_val is not None:
            info["max"] = self.max_val
        if self.choices:
            info["choices"] = list(self.choices)
        return info


# Curated Track A physical implementation knobs covering the full RTL-to-GDS flow.
# Every knob maps strictly to a validated ORFS variable or SDC clock period,
# preventing arbitrary Makefile/shell/SDC injection.
ALLOWED_KNOBS: dict[str, KnobSpec] = {
    # --- Timing Target (safely injected into locked SDC template) ---
    "CLOCK_PERIOD_NS": KnobSpec(
        name="CLOCK_PERIOD_NS",
        stage="constraint",
        value_type="float",
        min_val=0.2,
        max_val=100.0,
        orfs_var=None,
        description=(
            "Target clock period in ns (tighter period pushes synthesis & P&R harder for "
            "performance, subject to per-task min/max guardrails)."
        ),
    ),
    # --- Stage 1: Logic Synthesis (Yosys + ABC) ---
    "ABC_AREA": KnobSpec(
        name="ABC_AREA",
        stage="synth",
        value_type="bool01",
        orfs_var="ABC_AREA",
        description="1 prioritizes area-driven ABC technology mapping; 0 prioritizes delay/speed.",
    ),
    "SYNTH_HIERARCHICAL": KnobSpec(
        name="SYNTH_HIERARCHICAL",
        stage="synth",
        value_type="bool01",
        orfs_var="SYNTH_HIERARCHICAL",
        description="1 preserves module hierarchy during synthesis; 0 flattens the design.",
    ),
    "SYNTH_MINIMUM_KEEP_SIZE": KnobSpec(
        name="SYNTH_MINIMUM_KEEP_SIZE",
        stage="synth",
        value_type="int",
        min_val=0,
        max_val=100000,
        orfs_var="SYNTH_MINIMUM_KEEP_SIZE",
        description="Minimum instance count to keep a submodule unflattened when SYNTH_HIERARCHICAL=1.",
    ),
    "ABC_CLOCK_PERIOD_IN_PS": KnobSpec(
        name="ABC_CLOCK_PERIOD_IN_PS",
        stage="synth",
        value_type="float",
        min_val=100.0,
        max_val=100000.0,
        orfs_var="ABC_CLOCK_PERIOD_IN_PS",
        description="Override ABC synthesis timing target in picoseconds (over-constraining synth can improve Fmax).",
    ),
    "SYNTH_GUT": KnobSpec(
        name="SYNTH_GUT",
        stage="synth",
        value_type="bool01",
        orfs_var="SYNTH_GUT",
        description="Reserved disabled knob placeholder; excluded in security validator if unsafe.",
    ),
    # --- Stage 2: Floorplan ---
    "CORE_UTILIZATION": KnobSpec(
        name="CORE_UTILIZATION",
        stage="floorplan",
        value_type="float",
        min_val=15.0,
        max_val=85.0,
        orfs_var="CORE_UTILIZATION",
        description="Target standard-cell core utilization percentage (higher shrinks area, lower eases routing/timing).",
    ),
    "CORE_ASPECT_RATIO": KnobSpec(
        name="CORE_ASPECT_RATIO",
        stage="floorplan",
        value_type="float",
        min_val=0.3,
        max_val=3.0,
        orfs_var="CORE_ASPECT_RATIO",
        description="Height-to-width aspect ratio of the core floorplan.",
    ),
    "CORE_MARGIN": KnobSpec(
        name="CORE_MARGIN",
        stage="floorplan",
        value_type="float",
        min_val=0.5,
        max_val=20.0,
        orfs_var="CORE_MARGIN",
        description="Margin between die boundary and core boundary in microns.",
    ),
    "MACRO_PLACE_HALO_X": KnobSpec(
        name="MACRO_PLACE_HALO_X",
        stage="floorplan",
        value_type="float",
        min_val=0.0,
        max_val=50.0,
        orfs_var=None,  # Combined with MACRO_PLACE_HALO_Y -> MACRO_PLACE_HALO
        description="Horizontal keep-out halo around macros in microns (used with MACRO_PLACE_HALO_Y).",
    ),
    "MACRO_PLACE_HALO_Y": KnobSpec(
        name="MACRO_PLACE_HALO_Y",
        stage="floorplan",
        value_type="float",
        min_val=0.0,
        max_val=50.0,
        orfs_var=None,
        description="Vertical keep-out halo around macros in microns.",
    ),
    # --- Stage 3: Placement ---
    "PLACE_DENSITY": KnobSpec(
        name="PLACE_DENSITY",
        stage="place",
        value_type="float",
        min_val=0.20,
        max_val=0.95,
        orfs_var="PLACE_DENSITY",
        description="Target global placement density (must generally be >= core utilization / 100).",
    ),
    "PLACE_DENSITY_LB_ADDON": KnobSpec(
        name="PLACE_DENSITY_LB_ADDON",
        stage="place",
        value_type="float",
        min_val=0.0,
        max_val=0.50,
        orfs_var="PLACE_DENSITY_LB_ADDON",
        description="Addon above lower-bound placement density when PLACE_DENSITY is not explicitly fixed.",
    ),
    "CELL_PAD_IN_SITES_GLOBAL_PLACEMENT": KnobSpec(
        name="CELL_PAD_IN_SITES_GLOBAL_PLACEMENT",
        stage="place",
        value_type="int",
        min_val=0,
        max_val=8,
        orfs_var="CELL_PAD_IN_SITES_GLOBAL_PLACEMENT",
        description="Extra horizontal padding (in sites) added to cells during global placement to relieve routing congestion.",
    ),
    "CELL_PAD_IN_SITES_DETAIL_PLACEMENT": KnobSpec(
        name="CELL_PAD_IN_SITES_DETAIL_PLACEMENT",
        stage="place",
        value_type="int",
        min_val=0,
        max_val=4,
        orfs_var="CELL_PAD_IN_SITES_DETAIL_PLACEMENT",
        description="Extra horizontal padding (in sites) during detailed placement legalization.",
    ),
    "GPL_TIMING_DRIVEN": KnobSpec(
        name="GPL_TIMING_DRIVEN",
        stage="place",
        value_type="bool01",
        orfs_var="GPL_TIMING_DRIVEN",
        description="1 enables timing-driven global placement.",
    ),
    "GPL_ROUTABILITY_DRIVEN": KnobSpec(
        name="GPL_ROUTABILITY_DRIVEN",
        stage="place",
        value_type="bool01",
        orfs_var="GPL_ROUTABILITY_DRIVEN",
        description="1 enables routability-driven global placement.",
    ),
    "ENABLE_DPO": KnobSpec(
        name="ENABLE_DPO",
        stage="place",
        value_type="bool01",
        orfs_var="ENABLE_DPO",
        description="1 enables Detailed Placement Optimization (cell swapping/reordering to cut wirelength).",
    ),
    "DPO_MAX_DISPLACEMENT_X": KnobSpec(
        name="DPO_MAX_DISPLACEMENT_X",
        stage="place",
        value_type="int",
        min_val=1,
        max_val=50,
        orfs_var=None,
        description="Max horizontal displacement for DPO (paired with DPO_MAX_DISPLACEMENT_Y).",
    ),
    "DPO_MAX_DISPLACEMENT_Y": KnobSpec(
        name="DPO_MAX_DISPLACEMENT_Y",
        stage="place",
        value_type="int",
        min_val=1,
        max_val=20,
        orfs_var=None,
        description="Max vertical displacement for DPO.",
    ),
    # --- Stage 4: Clock Tree Synthesis (CTS) & Timing Repair ---
    "CTS_CLUSTER_SIZE": KnobSpec(
        name="CTS_CLUSTER_SIZE",
        stage="cts",
        value_type="int",
        min_val=5,
        max_val=100,
        orfs_var="CTS_CLUSTER_SIZE",
        description="Max number of sinks per TritonCTS clock buffer cluster.",
    ),
    "CTS_CLUSTER_DIAMETER": KnobSpec(
        name="CTS_CLUSTER_DIAMETER",
        stage="cts",
        value_type="float",
        min_val=20.0,
        max_val=300.0,
        orfs_var="CTS_CLUSTER_DIAMETER",
        description="Max spatial diameter (microns) of a CTS sink cluster.",
    ),
    "CTS_BUF_DISTANCE": KnobSpec(
        name="CTS_BUF_DISTANCE",
        stage="cts",
        value_type="float",
        min_val=20.0,
        max_val=400.0,
        orfs_var="CTS_BUF_DISTANCE",
        description="Max wire distance between clock tree buffers in microns.",
    ),
    "TNS_END_PERCENT": KnobSpec(
        name="TNS_END_PERCENT",
        stage="cts",
        value_type="int",
        min_val=0,
        max_val=100,
        orfs_var="TNS_END_PERCENT",
        description="Percentage of violating endpoints repaired by Resizer (100 = repair all violating paths).",
    ),
    "SETUP_SLACK_MARGIN": KnobSpec(
        name="SETUP_SLACK_MARGIN",
        stage="cts",
        value_type="float",
        min_val=0.0,
        max_val=2.0,
        orfs_var="SETUP_SLACK_MARGIN",
        description="Extra setup slack margin (ns) targeted during timing repair.",
    ),
    "HOLD_SLACK_MARGIN": KnobSpec(
        name="HOLD_SLACK_MARGIN",
        stage="cts",
        value_type="float",
        min_val=0.0,
        max_val=1.0,
        orfs_var="HOLD_SLACK_MARGIN",
        description="Extra hold slack margin (ns) targeted during hold repair.",
    ),
    "RECOVER_POWER": KnobSpec(
        name="RECOVER_POWER",
        stage="cts",
        value_type="int",
        min_val=0,
        max_val=100,
        orfs_var="RECOVER_POWER",
        description="Percentage of non-critical paths downsized by Resizer to save power and area (0-100).",
    ),
    "SKIP_PIN_SWAP": KnobSpec(
        name="SKIP_PIN_SWAP",
        stage="cts",
        value_type="bool01",
        orfs_var="SKIP_PIN_SWAP",
        description="0 enables equivalent pin swapping during timing repair; 1 skips it.",
    ),
    "SKIP_GATE_CLONING": KnobSpec(
        name="SKIP_GATE_CLONING",
        stage="cts",
        value_type="bool01",
        orfs_var="SKIP_GATE_CLONING",
        description="0 enables gate cloning for high-fanout critical nets; 1 disables it.",
    ),
    "SKIP_VT_SWAP": KnobSpec(
        name="SKIP_VT_SWAP",
        stage="cts",
        value_type="bool01",
        orfs_var="SKIP_VT_SWAP",
        description="0 enables multi-Vt cell swapping if library supports it; 1 disables it.",
    ),
    # --- Stage 5: Global & Detailed Routing ---
    "GRT_ADJUSTMENT": KnobSpec(
        name="GRT_ADJUSTMENT",
        stage="route",
        value_type="float",
        min_val=0.0,
        max_val=0.8,
        orfs_var="GRT_ADJUSTMENT",
        description="Global routing capacity reduction factor (higher reserves routing margin to avoid DRCs).",
    ),
    "GRT_OVERFLOW_ITERS": KnobSpec(
        name="GRT_OVERFLOW_ITERS",
        stage="route",
        value_type="int",
        min_val=20,
        max_val=200,
        orfs_var="GRT_OVERFLOW_ITERS",
        description="Maximum global routing overflow resolution iterations.",
    ),
    "DETAILED_ROUTE_END_ITERATION": KnobSpec(
        name="DETAILED_ROUTE_END_ITERATION",
        stage="route",
        value_type="int",
        min_val=10,
        max_val=64,
        orfs_var="DETAILED_ROUTE_END_ITERATION",
        description="Max TritonRoute detailed routing iterations (more iterations can clean stubborn DRCs).",
    ),
    "ENABLE_ANTENNA_REPAIR": KnobSpec(
        name="ENABLE_ANTENNA_REPAIR",
        stage="route",
        value_type="bool01",
        orfs_var="ENABLE_ANTENNA_REPAIR",
        description="1 enables antenna violation repair (diode insertion / layer jumping).",
    ),
}

# Remove dangerous/reserved knobs from exposure right away
ALLOWED_KNOBS.pop("SYNTH_GUT", None)

ORFS_STAGE_TARGETS: dict[str, str] = {
    "synth": "synth",
    "floorplan": "floorplan",
    "place": "place",
    "cts": "cts",
    "route": "route",
    "final": "finish",
}
