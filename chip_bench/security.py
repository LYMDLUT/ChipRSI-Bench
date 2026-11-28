"""Anti-cheating / Reward-Hacking verification and safe ORFS config generation."""

from __future__ import annotations

import hashlib
import math
import re
from pathlib import Path
from typing import Any

from chip_bench.config import ALLOWED_KNOBS
from chip_bench.schema import TaskSpec

# Characters forbidden in any Makefile override value to eliminate shell/make injection
_FORBIDDEN_VALUE_CHARS = re.compile(r"[$`;|&><\r\n\\'\"(){}]")

# Tcl commands explicitly forbidden if macro/custom placement snippets are ever allowed
_FORBIDDEN_TCL_PATTERNS = [
    re.compile(r"\bexec\b", re.IGNORECASE),
    re.compile(r"\beval\b", re.IGNORECASE),
    re.compile(r"\buplevel\b", re.IGNORECASE),
    re.compile(r"\bsource\b", re.IGNORECASE),
    re.compile(r"\bopen\b", re.IGNORECASE),
    re.compile(r"\bfile\b", re.IGNORECASE),
    re.compile(r"\bcreate_clock\b", re.IGNORECASE),
    re.compile(r"\bset_clock_uncertainty\b", re.IGNORECASE),
    re.compile(r"\bset_false_path\b", re.IGNORECASE),
    re.compile(r"\bset_multicycle_path\b", re.IGNORECASE),
    re.compile(r"\bset_max_delay\b", re.IGNORECASE),
    re.compile(r"\bset_disable_timing\b", re.IGNORECASE),
    re.compile(r"\bremove_clock\b", re.IGNORECASE),
]


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def compute_dir_hashes(root: Path) -> dict[str, str]:
    """Compute sorted relative-path -> SHA-256 map for all regular files under root."""
    hashes: dict[str, str] = {}
    if not root.exists():
        return hashes
    for p in sorted(root.rglob("*")):
        if p.is_file():
            rel = p.relative_to(root).as_posix()
            hashes[rel] = sha256_file(p)
    return hashes


def verify_locked_hashes(locked_dir: Path, expected_hashes: dict[str, str]) -> tuple[bool, list[str]]:
    """Verify that locked RTL/SDC/platform files have not been tampered with."""
    errors: list[str] = []
    actual = compute_dir_hashes(locked_dir)
    for rel, exp_hash in sorted(expected_hashes.items()):
        if rel not in actual:
            errors.append(f"Missing locked file: {rel}")
        elif actual[rel] != exp_hash:
            errors.append(f"Tampered locked file: {rel} (hash mismatch)")
    extra = set(actual.keys()) - set(expected_hashes.keys())
    if extra:
        errors.append(f"Unexpected extra files in locked/: {sorted(extra)}")
    return (len(errors) == 0), errors


def validate_knobs(knobs: dict[str, Any], task: TaskSpec) -> tuple[bool, dict[str, Any], list[str]]:
    """Validate and normalize candidate Track A knobs against strict whitelist & bounds."""
    errors: list[str] = []
    normalized: dict[str, Any] = {}

    if not isinstance(knobs, dict):
        return False, {}, ["knobs must be a JSON object/dictionary"]

    for key, raw_val in knobs.items():
        if key not in ALLOWED_KNOBS:
            errors.append(f"Disallowed knob '{key}' (not in Track A whitelist)")
            continue

        spec = ALLOWED_KNOBS[key]
        if raw_val is None:
            continue

        # Reject strings containing shell/Makefile metacharacters
        if isinstance(raw_val, str) and _FORBIDDEN_VALUE_CHARS.search(raw_val):
            errors.append(f"Knob '{key}' contains forbidden characters")
            continue

        if spec.value_type == "bool01":
            if isinstance(raw_val, bool):
                val = 1 if raw_val else 0
            elif isinstance(raw_val, int) and raw_val in (0, 1):
                val = raw_val
            elif isinstance(raw_val, str) and raw_val in ("0", "1"):
                val = int(raw_val)
            else:
                errors.append(f"Knob '{key}' must be 0 or 1 (got {raw_val!r})")
                continue
            normalized[key] = val

        elif spec.value_type == "int":
            if isinstance(raw_val, bool):
                errors.append(f"Knob '{key}' must be an integer (got bool)")
                continue
            try:
                val = int(raw_val)
                if isinstance(raw_val, float) and not raw_val.is_integer():
                    errors.append(f"Knob '{key}' must be an integer (got {raw_val!r})")
                    continue
            except (TypeError, ValueError):
                errors.append(f"Knob '{key}' must be an integer (got {raw_val!r})")
                continue
            if spec.min_val is not None and val < spec.min_val:
                errors.append(f"Knob '{key}'={val} below min {int(spec.min_val)}")
                continue
            if spec.max_val is not None and val > spec.max_val:
                errors.append(f"Knob '{key}'={val} above max {int(spec.max_val)}")
                continue
            normalized[key] = val

        elif spec.value_type == "float":
            if isinstance(raw_val, bool):
                errors.append(f"Knob '{key}' must be a float (got bool)")
                continue
            try:
                val = float(raw_val)
            except (TypeError, ValueError):
                errors.append(f"Knob '{key}' must be a number (got {raw_val!r})")
                continue
            if not math.isfinite(val):
                errors.append(f"Knob '{key}' must be finite")
                continue

            lo = spec.min_val
            hi = spec.max_val
            if key == "CLOCK_PERIOD_NS":
                lo = task.min_clock_period_ns
                hi = task.max_clock_period_ns

            if lo is not None and val < lo:
                errors.append(f"Knob '{key}'={val} below allowed minimum {lo}")
                continue
            if hi is not None and val > hi:
                errors.append(f"Knob '{key}'={val} above allowed maximum {hi}")
                continue
            normalized[key] = round(val, 6)

        elif spec.value_type == "enum":
            sval = str(raw_val)
            if sval not in spec.choices:
                errors.append(f"Knob '{key}'={sval!r} not in allowed choices {spec.choices}")
                continue
            normalized[key] = sval

    # Cross-knob physical sanity checks
    if "CORE_UTILIZATION" in normalized and "PLACE_DENSITY" in normalized:
        util_frac = normalized["CORE_UTILIZATION"] / 100.0
        if normalized["PLACE_DENSITY"] < util_frac:
            errors.append(
                f"PLACE_DENSITY ({normalized['PLACE_DENSITY']}) cannot be less than "
                f"CORE_UTILIZATION/100 ({util_frac:.2f}); OpenROAD global placement will fail."
            )

    if ("MACRO_PLACE_HALO_X" in normalized) != ("MACRO_PLACE_HALO_Y" in normalized):
        errors.append("MACRO_PLACE_HALO_X and MACRO_PLACE_HALO_Y must both be set together.")

    if ("DPO_MAX_DISPLACEMENT_X" in normalized) != ("DPO_MAX_DISPLACEMENT_Y" in normalized):
        errors.append("DPO_MAX_DISPLACEMENT_X and DPO_MAX_DISPLACEMENT_Y must both be set together.")

    return (len(errors) == 0), normalized, errors


def validate_macro_placement_tcl(content: str) -> tuple[bool, list[str]]:
    """Scan optional macro placement script for forbidden Tcl/timing-cheating commands."""
    errors: list[str] = []
    for idx, line in enumerate(content.splitlines(), start=1):
        stripped = line.strip()
        if not stripped or stripped.startswith("#"):
            continue
        for pat in _FORBIDDEN_TCL_PATTERNS:
            if pat.search(stripped):
                errors.append(f"Line {idx}: forbidden Tcl command matching '{pat.pattern}'")
    return (len(errors) == 0), errors


def render_safe_sdc(base_sdc_text: str, clock_period_ns: float, sdc_clock_name: str = "") -> str:
    """Safely rewrite ONLY the clock period in a locked SDC file without altering any other constraints."""
    period_str = f"{clock_period_ns:.4f}".rstrip("0").rstrip(".")

    # Pattern 1: standard ORFS style `set clk_period 10.0` or `set clk_period 10`
    pat_var = re.compile(r"^(\s*set\s+clk_period\s+)([0-9]+(?:\.[0-9]+)?)(.*)$", re.MULTILINE)
    if pat_var.search(base_sdc_text):
        return pat_var.sub(rf"\g<1>{period_str}\g<3>", base_sdc_text, count=1)

    # Pattern 2: `create_clock ... -period 10.0 ...` (literal numeric period)
    pat_inline = re.compile(r"(create_clock[^\n]*?-period\s+)([0-9]+(?:\.[0-9]+)?)")
    if pat_inline.search(base_sdc_text):
        return pat_inline.sub(rf"\g<1>{period_str}", base_sdc_text, count=1)

    raise ValueError(
        "Unable to safely locate clock period definition (`set clk_period ...` or "
        "`create_clock ... -period <num>`) in locked SDC file."
    )


def extract_clock_period_from_sdc(sdc_text: str) -> tuple[float, str]:
    """Extract default clock period (ns) and clock name from an ORFS SDC file."""
    clk_name = "clk"
    m_name = re.search(r"^\s*set\s+clk_name\s+(\S+)", sdc_text, re.MULTILINE)
    if m_name:
        clk_name = m_name.group(1)
    else:
        m_cname = re.search(r"create_clock[^\n]*?-name\s+(\S+)", sdc_text)
        if m_cname:
            clk_name = m_cname.group(1)

    m_var = re.search(r"^\s*set\s+clk_period\s+([0-9]+(?:\.[0-9]+)?)", sdc_text, re.MULTILINE)
    if m_var:
        return float(m_var.group(1)), clk_name

    m_inline = re.search(r"create_clock[^\n]*?-period\s+([0-9]+(?:\.[0-9]+)?)", sdc_text)
    if m_inline:
        return float(m_inline.group(1)), clk_name

    raise ValueError("Could not parse numeric clock period from SDC file.")


def render_safe_override_mk(normalized_knobs: dict[str, Any]) -> str:
    """Generate a clean, injection-free Makefile fragment from validated Track A knobs."""
    lines = [
        "# Auto-generated by chip_bench.security (DO NOT EDIT MANUALLY IN JUDGE)",
    ]
    for key, val in sorted(normalized_knobs.items()):
        spec = ALLOWED_KNOBS[key]
        if spec.orfs_var:
            lines.append(f"export {spec.orfs_var} = {val}")

    if "MACRO_PLACE_HALO_X" in normalized_knobs and "MACRO_PLACE_HALO_Y" in normalized_knobs:
        hx = normalized_knobs["MACRO_PLACE_HALO_X"]
        hy = normalized_knobs["MACRO_PLACE_HALO_Y"]
        lines.append(f"export MACRO_PLACE_HALO = {hx} {hy}")

    if "DPO_MAX_DISPLACEMENT_X" in normalized_knobs and "DPO_MAX_DISPLACEMENT_Y" in normalized_knobs:
        dx = normalized_knobs["DPO_MAX_DISPLACEMENT_X"]
        dy = normalized_knobs["DPO_MAX_DISPLACEMENT_Y"]
        lines.append(f"export DPO_MAX_DISPLACEMENT = {dx} {dy}")

    return "\n".join(lines) + "\n"
