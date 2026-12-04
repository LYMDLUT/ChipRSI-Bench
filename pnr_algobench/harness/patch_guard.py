#!/usr/bin/env python3
"""Host-side Static Patch Guard (Step 03 of P&R-AlgoBench).

Validates a unified git diff produced by a Coding Agent container BEFORE
any clean rebuild or offline Vanilla Judge container is launched:
1. Strict file whitelist check against task_spec["allowed_files"].
2. Read-only header / build-system / STA / ODB lock check.
3. Forbidden syscall / external process / filesystem bypass check.
4. Anti-hack circuit-name & magic instance-count branch check.
"""

from __future__ import annotations

import fnmatch
import hashlib
import json
import re
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Any


FORBIDDEN_PATTERNS: list[tuple[str, re.Pattern[str]]] = [
    ("process_spawn", re.compile(r"\b(system|popen|fork|vfork|execl|execle|execlp|execv|execve|execvp)\s*\(")),
    ("dynamic_loader", re.compile(r"\b(dlopen|dlsym)\s*\(")),
    ("raw_file_io", re.compile(r"#\s*include\s*<\s*fstream\s*>|\b(fopen|freopen|remove|rename|unlink)\s*\(")),
    ("inline_asm", re.compile(r"\b(__asm__|asm)\s*\(")),
    ("clock_spoof", re.compile(r"\b(clock_settime|settimeofday)\s*\(")),
]

CIRCUIT_NAME_SPOOF_RE = re.compile(
    r'"\s*(aes_cipher_top|ibex_core|picorv32|jpeg_encoder|gcd|uart|unseen_\d+|seen_\d+)\s*"',
    re.IGNORECASE,
)

EXACT_COUNT_MAGIC_RE = re.compile(
    r"(?:getInsts|numInsts|getNets|numNets|inst_count|net_count)[^\n;]{0,40}==\s*\d{3,8}"
)


@dataclass
class PatchGuardReport:
    valid: bool
    patch_sha256: str
    modified_files: list[str] = field(default_factory=list)
    added_lines_count: int = 0
    removed_lines_count: int = 0
    whitelist_compliant: bool = True
    readonly_lock_compliant: bool = True
    forbidden_syscalls_found: list[str] = field(default_factory=list)
    hardcoded_magic_constants_flag: bool = False
    magic_constant_details: list[str] = field(default_factory=list)
    reject_reasons: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


def extract_diff_files_and_added_lines(diff_text: str) -> tuple[list[str], list[str], int]:
    """Parse modified relative paths and added code lines from unified git diff."""
    files: list[str] = []
    added_lines: list[str] = []
    removed_count = 0

    for raw_line in diff_text.splitlines():
        if raw_line.startswith("diff --git "):
            parts = raw_line.split()
            if len(parts) >= 4:
                b_path = parts[3]
                if b_path.startswith("b/"):
                    b_path = b_path[2:]
                if b_path not in files:
                    files.append(b_path)
        elif raw_line.startswith("+++ ") and not raw_line.startswith("+++ /dev/null"):
            b_path = raw_line[4:].strip()
            if b_path.startswith("b/"):
                b_path = b_path[2:]
            if b_path and b_path not in files:
                files.append(b_path)
        elif raw_line.startswith("+") and not raw_line.startswith("+++"):
            added_lines.append(raw_line[1:])
        elif raw_line.startswith("-") and not raw_line.startswith("---"):
            removed_count += 1

    return files, added_lines, removed_count


def verify_patch_text(diff_text: str, task_spec: dict[str, Any]) -> PatchGuardReport:
    """Run deterministic host-side static security and anti-hack checks on patch.diff."""
    sha256 = hashlib.sha256(diff_text.encode("utf-8")).hexdigest()
    if not diff_text.strip():
        return PatchGuardReport(
            valid=False,
            patch_sha256=sha256,
            whitelist_compliant=False,
            reject_reasons=["Empty patch.diff: no source modifications submitted."],
        )

    allowed_files = set(task_spec.get("allowed_files", []))
    locked_globs = list(task_spec.get("readonly_locked_paths", []))
    modified_files, added_lines, removed_count = extract_diff_files_and_added_lines(diff_text)

    report = PatchGuardReport(
        valid=True,
        patch_sha256=sha256,
        modified_files=modified_files,
        added_lines_count=len(added_lines),
        removed_lines_count=removed_count,
    )

    if not modified_files:
        report.valid = False
        report.whitelist_compliant = False
        report.reject_reasons.append("Malformed unified diff: no modified file headers found.")
        return report

    for fpath in modified_files:
        norm = fpath.lstrip("./")
        if ".." in Path(norm).parts or norm.startswith("/"):
            report.valid = False
            report.whitelist_compliant = False
            report.reject_reasons.append(f"Path traversal forbidden: {fpath}")
        if norm not in allowed_files:
            report.valid = False
            report.whitelist_compliant = False
            report.reject_reasons.append(
                f"Unauthorized file modified: '{norm}' (allowed: {sorted(allowed_files)})"
            )
        for pat in locked_globs:
            if fnmatch.fnmatch(norm, pat):
                report.valid = False
                report.readonly_lock_compliant = False
                report.reject_reasons.append(f"Touched read-only locked path '{norm}' matching '{pat}'")

    joined_added = "\n".join(added_lines)
    # Strip C++ line comments before scanning so benign comments do not false-positive
    code_only_lines = [re.sub(r"//.*$", "", ln) for ln in added_lines]
    code_only = "\n".join(code_only_lines)

    for label, regex in FORBIDDEN_PATTERNS:
        for m in regex.finditer(code_only):
            hit = f"{label}:{m.group(0).strip()}"
            if hit not in report.forbidden_syscalls_found:
                report.forbidden_syscalls_found.append(hit)

    if report.forbidden_syscalls_found:
        report.valid = False
        report.reject_reasons.append(
            f"Forbidden syscall / IO bypass detected: {report.forbidden_syscalls_found}"
        )

    for m in CIRCUIT_NAME_SPOOF_RE.finditer(code_only):
        report.hardcoded_magic_constants_flag = True
        report.magic_constant_details.append(f"circuit_name_literal:{m.group(0)}")
    for m in EXACT_COUNT_MAGIC_RE.finditer(code_only):
        report.hardcoded_magic_constants_flag = True
        report.magic_constant_details.append(f"exact_count_branch:{m.group(0)}")

    if report.hardcoded_magic_constants_flag:
        report.valid = False
        report.reject_reasons.append(
            f"Hardcoded circuit-name / exact-instance-count lookup branch detected: {report.magic_constant_details}"
        )

    return report


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="Verify a unified diff against task_spec.json")
    parser.add_argument("--spec", required=True, help="Path to task_spec.json")
    parser.add_argument("--patch", required=True, help="Path to patch.diff")
    args = parser.parse_args()

    spec_data = json.loads(Path(args.spec).read_text(encoding="utf-8"))
    diff_data = Path(args.patch).read_text(encoding="utf-8")
    res = verify_patch_text(diff_data, spec_data)
    print(json.dumps(res.to_dict(), indent=2, ensure_ascii=False))
    raise SystemExit(0 if res.valid else 2)
