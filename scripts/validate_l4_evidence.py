#!/usr/bin/env python3
"""Validate structure and integrity of a real-Agent L4 evidence package.

This checks completeness and file digests. It cannot prove transcript authenticity
or that a reviewer interpreted the evidence correctly.
"""
from __future__ import annotations
import argparse
import hashlib
import json
import re
import sys
from collections import Counter
from pathlib import Path, PurePosixPath
from urllib.parse import unquote
from jsonschema import Draft202012Validator, FormatChecker

ROOT = Path(__file__).resolve().parents[1]
SCHEMA = ROOT / "schemas" / "l4-evidence.schema.json"
RUN_MANIFEST_SCHEMA = ROOT / "schemas" / "run-manifest.schema.json"
PACKAGE_SCHEMA = ROOT / "schemas" / "host-package.schema.json"
REQUIRED_HOSTS = {"codex", "claude-code"}
REQUIRED_CATEGORIES = {"context-routing", "uncertainty-handling", "failure-recovery", "regression"}

def _inside(path: Path, root: Path) -> bool:
    try:
        path.relative_to(root)
        return True
    except ValueError:
        return False

def _safe_evidence_file(root: Path, relative: Path) -> Path | None:
    if relative.is_absolute() or ".." in relative.parts:
        return None
    candidate = root / relative
    cursor = root
    for part in relative.parts:
        cursor = cursor / part
        if cursor.is_symlink():
            return None
    resolved = candidate.resolve()
    if not _inside(resolved, root) or not resolved.is_file():
        return None
    return candidate

def validate(root: Path, evidence_file: Path) -> list[str]:
    root = root.resolve()
    relative_evidence = evidence_file
    if evidence_file.is_absolute():
        try:
            relative_evidence = evidence_file.relative_to(root)
        except ValueError:
            return ["L4 evidence manifest must exist inside the project root"]
    safe_evidence = _safe_evidence_file(root, relative_evidence)
    if safe_evidence is None:
        return ["L4 evidence manifest must be a regular, non-symlink file inside the project root"]
    evidence_file = safe_evidence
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
        if relative.is_absolute() or ".." in relative.parts:
            errors.append(f"evidence path escapes project root: {item['path']}")
            continue
        candidate = root / relative
        cursor = root
        symlink_found = False
        for part in relative.parts:
            cursor = cursor / part
            if cursor.is_symlink():
                symlink_found = True
                break
        if symlink_found:
            errors.append(f"evidence path contains a symlink: {item['path']}")
            continue
        target = candidate.resolve()
        if not _inside(target, root):
            errors.append(f"evidence path escapes project root: {item['path']}")
            continue
        if not target.is_file():
            errors.append(f"evidence file does not exist: {item['path']}")
            continue
        digest = hashlib.sha256(target.read_bytes()).hexdigest()
        if digest != item["sha256"]:
            errors.append(f"evidence digest mismatch: {item['path']}")
    for host in data["hosts"]:
        package_relative = Path(host["package_manifest_evidence"]["path"])
        package_path = _safe_evidence_file(root, package_relative)
        if package_path is None:
            errors.append(f"{host['host']}: package manifest evidence is missing, unsafe or symlinked")
        else:
            try:
                package_record = json.loads(package_path.read_text(encoding="utf-8"))
                package_schema = json.loads(PACKAGE_SCHEMA.read_text(encoding="utf-8"))
                package_errors = list(Draft202012Validator(package_schema, format_checker=FormatChecker()).iter_errors(package_record))
                for issue in package_errors:
                    errors.append(f"{host['host']}: package manifest schema: {issue.message}")
                if not package_errors:
                    expected_surface = {"codex": "codex-cli", "claude-code": "claude-code-cli"}[host["host"]]
                    if package_record["host_surface"] != expected_surface:
                        errors.append(f"{host['host']}: package manifest host surface does not match")
                    if package_record["skill_name"] != data["evaluated_skill"]["name"]:
                        errors.append(f"{host['host']}: package manifest Skill name does not match")
                    if package_record["skill_version"] != data["evaluated_skill"]["version"]:
                        errors.append(f"{host['host']}: package manifest Skill version does not match")
                    if package_record["package_sha256"] != host["package_sha256"]:
                        errors.append(f"{host['host']}: package manifest digest does not match host record")
                    paths = [item["path"] for item in package_record["files"]]
                    if len(paths) != len(set(paths)):
                        errors.append(f"{host['host']}: package manifest contains duplicate file paths")
                    if paths != sorted(paths):
                        errors.append(f"{host['host']}: package manifest file inventory is not sorted")
                    normalized_paths = []
                    for package_path in paths:
                        decoded_path = unquote(package_path)
                        normalized = PurePosixPath(decoded_path)
                        if (
                            normalized.is_absolute()
                            or ".." in normalized.parts
                            or "\\" in package_path
                            or re.match(r"^[A-Za-z]:", decoded_path)
                        ):
                            errors.append(f"{host['host']}: package manifest contains an unsafe path: {package_path}")
                        normalized_paths.append(normalized.as_posix().casefold())
                    if len(normalized_paths) != len(set(normalized_paths)):
                        errors.append(f"{host['host']}: package manifest contains colliding normalized paths")
                    if not {"SKILL.md", "skill-manifest.json"}.issubset(paths):
                        errors.append(f"{host['host']}: package manifest omits required Skill entrypoint files")
                    manifest_entries = [item for item in package_record["files"] if item["path"] == "skill-manifest.json"]
                    if manifest_entries and manifest_entries[0]["sha256"] != package_record["source_manifest_sha256"]:
                        errors.append(f"{host['host']}: source manifest digest does not match packaged skill-manifest.json")
                    inventory_digest = hashlib.sha256(
                        json.dumps(package_record["files"], sort_keys=True, separators=(",", ":")).encode("utf-8")
                    ).hexdigest()
                    if inventory_digest != host["package_sha256"]:
                        errors.append(f"{host['host']}: package SHA-256 does not match canonical file inventory")
                    package_root = package_relative.parent
                    package_directory = root / package_root
                    actual_package_paths = []
                    for member in package_directory.rglob("*"):
                        if member.is_symlink():
                            errors.append(f"{host['host']}: package contains a symlink: {member.relative_to(package_directory).as_posix()}")
                        elif member.is_file():
                            member_name = member.relative_to(package_directory).as_posix()
                            if member_name != "adapter-manifest.json":
                                actual_package_paths.append(member_name)
                    declared_package_paths = [item["path"] for item in package_record["files"]]
                    for unlisted in sorted(set(actual_package_paths) - set(declared_package_paths)):
                        errors.append(f"{host['host']}: package contains an unlisted file: {unlisted}")
                    for entry in package_record["files"]:
                        raw_path = entry["path"]
                        decoded_path = unquote(raw_path)
                        normalized = PurePosixPath(decoded_path)
                        unsafe = (
                            normalized.is_absolute()
                            or ".." in normalized.parts
                            or "\\" in raw_path
                            or re.match(r"^[A-Za-z]:", decoded_path)
                        )
                        if unsafe:
                            continue
                        member_relative = package_root / Path(*normalized.parts)
                        member_path = _safe_evidence_file(root, member_relative)
                        if member_path is None:
                            errors.append(f"{host['host']}: packaged file is missing, unsafe or symlinked: {raw_path}")
                            continue
                        actual_digest = hashlib.sha256(member_path.read_bytes()).hexdigest()
                        if actual_digest != entry["sha256"]:
                            errors.append(f"{host['host']}: packaged file digest mismatch: {raw_path}")
            except (OSError, json.JSONDecodeError) as exc:
                errors.append(f"{host['host']}: cannot read package manifest: {exc}")
        categories = {run["category"] for run in host["runs"]}
        missing = sorted(REQUIRED_CATEGORIES - categories)
        if missing:
            errors.append(f"{host['host']}: missing scenario categories: {', '.join(missing)}")
        counts = Counter(run["scenario_id"] for run in host["runs"])
        if not any(count >= 2 for count in counts.values()):
            errors.append(f"{host['host']}: at least one scenario must be repeated to assess run variability")
        run_ids = [run["run_id"] for run in host["runs"]]
        if len(run_ids) != len(set(run_ids)):
            errors.append(f"{host['host']}: run_id values must be unique")
        for run in host["runs"]:
            label = f"{host['host']}/{run['scenario_id']}/{run['run_id']}"
            manifest_relative = Path(run["run_manifest_evidence"]["path"])
            manifest_path = root / manifest_relative
            manifest_safe = not manifest_relative.is_absolute() and ".." not in manifest_relative.parts
            cursor = root
            for part in manifest_relative.parts:
                cursor = cursor / part
                if cursor.is_symlink():
                    manifest_safe = False
                    break
            manifest_safe = manifest_safe and _inside(manifest_path.resolve(), root) and manifest_path.is_file()
            if manifest_safe:
                try:
                    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
                    run_schema = json.loads(RUN_MANIFEST_SCHEMA.read_text(encoding="utf-8"))
                    manifest_errors = list(Draft202012Validator(run_schema, format_checker=FormatChecker()).iter_errors(manifest))
                    for issue in manifest_errors:
                        errors.append(f"{label}: run manifest schema: {issue.message}")
                    if not manifest_errors:
                        expected = {
                            "run_id": run["run_id"], "host": host["host"],
                            "scenario_id": run["scenario_id"], "category": run["category"],
                            "executed_at": run["executed_at"], "surface": host["surface"],
                            "host_version": host["version"], "model": host["model"],
                            "package_sha256": host["package_sha256"],
                            "scenario_set": data["scenario_set"],
                            "skill_name": data["evaluated_skill"]["name"],
                            "skill_version": data["evaluated_skill"]["version"],
                            "skill_commit": data["evaluated_skill"]["commit"],
                        }
                        for key, value in expected.items():
                            if manifest.get(key) != value:
                                errors.append(f"{label}: run manifest {key} does not match evidence package")
                        # A PASS claim must be consistent with the recorded process outcome.
                        exit_codes = manifest["exit_codes"]
                        if len(exit_codes) != manifest["turn_count"]:
                            errors.append(f"{label}: run manifest exit_codes count does not match turn_count")
                        if run["status"] == "PASS" and any(code != 0 for code in exit_codes):
                            errors.append(f"{label}: PASS run contains a non-zero turn exit code")
                except (OSError, json.JSONDecodeError) as exc:
                    errors.append(f"{label}: cannot read run manifest: {exc}")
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
