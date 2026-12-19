#!/usr/bin/env python3
"""Validate structure and integrity of a real-Agent L4 evidence package.

This checks completeness and file digests. It cannot prove transcript authenticity
or that a reviewer interpreted the evidence correctly.
"""
from __future__ import annotations
import argparse
import hashlib
import json
import sys
from collections import Counter
from pathlib import Path
from jsonschema import Draft202012Validator, FormatChecker

ROOT = Path(__file__).resolve().parents[1]
SCHEMA = ROOT / "schemas" / "l4-evidence.schema.json"
REQUIRED_HOSTS = {"codex", "claude-code"}
REQUIRED_CATEGORIES = {"context-routing", "uncertainty-handling", "failure-recovery", "regression"}

def _inside(path: Path, root: Path) -> bool:
    try:
        path.relative_to(root)
        return True
    except ValueError:
        return False

def validate(root: Path, evidence_file: Path) -> list[str]:
    root = root.resolve()
    evidence_file = (root / evidence_file).resolve() if not evidence_file.is_absolute() else evidence_file.resolve()
    if not _inside(evidence_file, root) or not evidence_file.is_file():
        return ["L4 evidence manifest must exist inside the project root"]
    try:
        data = json.loads(evidence_file.read_text(encoding="utf-8"))
        schema = json.loads(SCHEMA.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        return [f"cannot read L4 evidence or schema: {exc}"]
    errors = [
        f"schema: {'/'.join(map(str, error.absolute_path)) or '<root>'}: {error.message}"
        for error in Draft202012Validator(schema, format_checker=FormatChecker()).iter_errors(data)
    ]
    if errors:
        return errors
    host_names = [item["host"] for item in data["hosts"]]
    if set(host_names) != REQUIRED_HOSTS or len(host_names) != len(REQUIRED_HOSTS):
        errors.append("L4 requires exactly one evaluated Codex host and one Claude Code host")
    evidence_items = []
    def collect(item):
        if isinstance(item, dict):
            if set(item) == {"path", "sha256"}:
                evidence_items.append(item)
            else:
                for value in item.values():
                    collect(value)
        elif isinstance(item, list):
            for value in item:
                collect(value)
    collect(data)
    for item in evidence_items:
        relative = Path(item["path"])
        target = (root / relative).resolve()
        if relative.is_absolute() or not _inside(target, root):
            errors.append(f"evidence path escapes project root: {item['path']}")
            continue
        if not target.is_file():
            errors.append(f"evidence file does not exist: {item['path']}")
            continue
        digest = hashlib.sha256(target.read_bytes()).hexdigest()
        if digest != item["sha256"]:
            errors.append(f"evidence digest mismatch: {item['path']}")
    for host in data["hosts"]:
        categories = {run["category"] for run in host["runs"]}
        missing = sorted(REQUIRED_CATEGORIES - categories)
        if missing:
            errors.append(f"{host['host']}: missing scenario categories: {', '.join(missing)}")
        counts = Counter(run["scenario_id"] for run in host["runs"])
        if not any(count >= 2 for count in counts.values()):
            errors.append(f"{host['host']}: at least one scenario must be repeated to assess run variability")
        for run in host["runs"]:
            label = f"{host['host']}/{run['scenario_id']}/{run['run_id']}"
            if run["status"] != "PASS":
                errors.append(f"{label}: run status is {run['status']}, not PASS")
            for assertion in run["assertions"]:
                if assertion["status"] != "PASS":
                    errors.append(f"{label}/{assertion['assertion_id']}: assertion status is {assertion['status']}")
    return errors

def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", default=".", help="Evaluated project root")
    parser.add_argument("--evidence", required=True, help="L4 evidence JSON relative to root")
    args = parser.parse_args(argv)
    errors = validate(Path(args.root), Path(args.evidence))
    if errors:
        print("\n".join(f"FAIL: {error}" for error in errors), file=sys.stderr)
        return 1
    print("PASS: L4 evidence package is structurally complete and all referenced digests match")
    print("REVIEW REQUIRED: verify transcript authenticity, decision quality, scenario validity and reviewer conclusions.")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
