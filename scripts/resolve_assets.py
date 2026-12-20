#!/usr/bin/env python3
"""Resolve only approved, compatible assets and emit a deterministic content lock."""
from __future__ import annotations
import argparse
import hashlib
import json
import sys
import os
import tempfile
from pathlib import Path
from jsonschema import Draft202012Validator, FormatChecker

HOST_LABELS = {"codex": "Codex CLI", "claude-code": "Claude Code CLI"}

def inside(path: Path, root: Path) -> bool:
    try:
        path.relative_to(root)
        return True
    except ValueError:
        return False

def load_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))

def safe_file(root: Path, relative: Path, label: str) -> Path:
    relative = Path(relative)
    if relative.is_absolute() or ".." in relative.parts:
        raise ValueError(f"{label} path must be repository-relative and must not traverse parents: {relative}")
    candidate = root / relative
    cursor = root
    for part in relative.parts:
        cursor = cursor / part
        if cursor.is_symlink():
            raise ValueError(f"{label} path must not traverse symlinks: {relative}")
    resolved = candidate.resolve()
    if not inside(resolved, root) or not resolved.is_file():
        raise ValueError(f"{label} file is missing or escapes repository: {relative}")
    return candidate

def safe_target(root: Path, relative: Path, label: str) -> Path:
    relative = Path(relative)
    if relative.is_absolute() or ".." in relative.parts:
        raise ValueError(f"{label} path must be repository-relative and must not traverse parents: {relative}")
    candidate = root / relative
    cursor = root
    for part in relative.parts:
        cursor = cursor / part
        if cursor.is_symlink():
            raise ValueError(f"{label} path must not traverse symlinks: {relative}")
    if not inside(candidate.resolve(strict=False), root):
        raise ValueError(f"{label} path must remain inside repository root")
    return candidate

def validate(data: dict, schema_path: Path, label: str) -> None:
    schema = load_json(schema_path)
    Draft202012Validator.check_schema(schema)
    errors = list(Draft202012Validator(schema, format_checker=FormatChecker()).iter_errors(data))
    if errors:
        raise ValueError(f"{label} is invalid: " + "; ".join(e.message for e in errors))

def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()

def resolve_assets(root: Path, request: dict) -> dict:
    root = root.resolve()
    validate(request, root / "schemas/asset-resolution-request.schema.json", "resolution request")
    registry_path = safe_file(root, Path("assets/registry.json"), "asset registry")
    registry = load_json(registry_path)
    validate(registry, root / "schemas/asset-registry.schema.json", "asset registry")
    manifest_schema = root / "schemas/asset-manifest.schema.json"
    host_label = HOST_LABELS[request["host"]]
    registry_ids = [item["asset_id"] for item in registry["assets"]]
    if len(registry_ids) != len(set(registry_ids)):
        raise ValueError("asset registry contains duplicate asset_id values")
    requested_ids = [item["asset_id"] for item in request["assets"]]
    if len(requested_ids) != len(set(requested_ids)):
        raise ValueError("asset_id values in one resolution request must be unique")
    locked = []
    for requested in sorted(request["assets"], key=lambda item: item["asset_id"]):
        entry = next((item for item in registry["assets"] if item["asset_id"] == requested["asset_id"]), None)
        if entry is None:
            raise ValueError(f"asset is not registered: {requested['asset_id']}")
        if entry["status"] != "approved" or entry["reuse_gate"]["status"] != "approved":
            raise ValueError(f"asset is not approved for production selection: {requested['asset_id']} ({entry['status']})")
        if entry["reuse_gate"]["license_review"] not in {"approved", "not_applicable"}:
            raise ValueError(f"asset rights gate is not cleared: {requested['asset_id']}")
        if entry["version"] != requested["version"]:
            raise ValueError(f"asset version mismatch for {requested['asset_id']}: requested {requested['version']}, registry has {entry['version']}")
        manifest_relative = Path("assets") / entry["manifest"]
        manifest_path = safe_file(root, manifest_relative, "asset manifest")
        manifest = load_json(manifest_path)
        validate(manifest, manifest_schema, f"manifest {requested['asset_id']}")
        if manifest["asset_id"] != entry["asset_id"] or manifest["version"] != requested["version"]:
            raise ValueError(f"registry/manifest identity mismatch: {requested['asset_id']}")
        if manifest["status"] != "approved":
            raise ValueError(f"manifest is not approved: {requested['asset_id']}")
        if manifest["verification"]["test_status"] != "passed":
            raise ValueError(f"asset verification has not passed: {requested['asset_id']}")
        if manifest["provenance"]["license_review"] not in {"approved", "not_applicable"}:
            raise ValueError(f"manifest rights are not cleared: {requested['asset_id']}")
        host_matches = [item["status"] for item in manifest["host_compatibility"] if item["host"] == host_label]
        if len(host_matches) != 1:
            raise ValueError(f"host compatibility record is missing or ambiguous for {host_label}: {requested['asset_id']}")
        host_status = host_matches[0]
        if host_status not in {"tested", "supported"}:
            raise ValueError(f"asset is not tested/supported on {host_label}: {requested['asset_id']}")
        source = entry["source"]
        if len(source["paths"]) != len(set(source["paths"])):
            raise ValueError(f"asset source path list contains duplicates: {requested['asset_id']}")
        source_files = []
        for source_name in sorted(source["paths"]):
            relative = Path(source_name)
            source_path = safe_file(root, relative, "asset source")
            provenance = [
                item for item in manifest["provenance"]["sources"]
                if item["repository"] == source["repository"]
                and item["commit"] == source["commit"]
                and item["path"] == source_name
                and item.get("file_sha")
            ]
            if len(provenance) != 1:
                raise ValueError(f"pinned source provenance digest is missing or ambiguous: {source_name}")
            actual_digest = digest(source_path)
            if actual_digest != provenance[0]["file_sha"]:
                raise ValueError(f"source digest mismatch against pinned provenance: {source_name}")
            source_files.append({"path": relative.as_posix(), "sha256": actual_digest})
        locked.append({
            "asset_id": entry["asset_id"],
            "version": manifest["version"],
            "manifest_path": manifest_relative.as_posix(),
            "manifest_sha256": digest(manifest_path),
            "source_repository": source["repository"],
            "source_commit": source["commit"],
            "source_files": source_files,
            "dependencies": sorted(manifest["dependencies"], key=lambda item: (item["name"], item["kind"])),
        })
    lock = {"schema_version":"1.0","host":request["host"],"assets":locked}
    validate(lock, root / "schemas/asset-lock.schema.json", "resolved asset lock")
    return lock

def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", default=".", help="Repository root")
    parser.add_argument("--request", required=True, help="Resolution request JSON")
    parser.add_argument("--output", required=True, help="Lock file path relative to repository root")
    args = parser.parse_args(argv)
    root = Path(args.root).resolve()
    try:
        request_path = safe_file(root, Path(args.request), "asset resolution request")
        output_path = safe_target(root, Path(args.output), "asset lock output")
        lock = resolve_assets(root, load_json(request_path))
        output_path.parent.mkdir(parents=True, exist_ok=True)
        temporary = None
        try:
            with tempfile.NamedTemporaryFile(
                mode="w", encoding="utf-8", dir=output_path.parent,
                prefix=output_path.name + ".", suffix=".tmp", delete=False
            ) as handle:
                temporary = Path(handle.name)
                handle.write(json.dumps(lock, ensure_ascii=False, indent=2) + "\n")
            os.replace(temporary, output_path)
        finally:
            if temporary is not None:
                temporary.unlink(missing_ok=True)
        print(f"PASS: resolved {len(lock['assets'])} approved asset(s) for {lock['host']}")
        return 0
    except (OSError, ValueError, json.JSONDecodeError) as exc:
        print(f"FAIL: {exc}", file=sys.stderr)
        return 2

if __name__ == "__main__":
    raise SystemExit(main())
