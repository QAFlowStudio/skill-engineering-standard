import hashlib
import importlib.util
import json
import shutil
from pathlib import Path
import pytest

ROOT = Path(__file__).resolve().parents[1]
MODULE = ROOT / "scripts" / "resolve_assets.py"
spec = importlib.util.spec_from_file_location("resolve_assets", MODULE)
resolver = importlib.util.module_from_spec(spec)
spec.loader.exec_module(resolver)

def write_json(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data), encoding="utf-8")

def fixture_root(tmp_path):
    (tmp_path / "schemas").mkdir(parents=True, exist_ok=True)
    for name in ["asset-resolution-request.schema.json", "asset-lock.schema.json", "asset-registry.schema.json", "asset-manifest.schema.json"]:
        shutil.copy(ROOT / "schemas" / name, tmp_path / "schemas" / name)
    source = tmp_path / "scripts" / "asset.py"
    source.parent.mkdir(parents=True, exist_ok=True)
    source.write_text("VALUE = 1\n", encoding="utf-8")
    commit = "a" * 40
    source_digest = hashlib.sha256(source.read_bytes()).hexdigest()
    manifest = {
        "schema_version":"1.0","asset_id":"workflow.demo","name":"Demo approved asset","version":"1.0.0","status":"approved",
        "purpose":"Test fixture","non_goals":[],
        "interface":{"inputs":[],"outputs":[],"failure_modes":[{"code":"INVALID","behavior":"block"}]},
        "dependencies":[],
        "host_compatibility":[{"host":"Codex CLI","status":"tested"}],
        "provenance":{"source_type":"original","sources":[{"repository":"local","commit":commit,"path":"scripts/asset.py","file_sha":source_digest}],"license_review":"not_applicable"},
        "verification":{"test_status":"passed","tests":["tests/test_asset.py"],"limitations":[]},
        "owner":"test"
    }
    write_json(tmp_path / "assets/manifests/workflow.demo.json", manifest)
    registry = {
        "schema_version":"1.0","catalog_version":"1.0.0","catalog_status":"approved_for_use","policy":"fixture",
        "reference_repositories":[{"repository":"local","ref":"main","commit":commit,"license_file":None,"license_review":"approved","note":"fixture"}],
        "assets":[{
            "asset_id":"workflow.demo","name":"Demo approved asset","version":"1.0.0","status":"approved","purpose":"fixture",
            "source":{"repository":"local","commit":commit,"paths":["scripts/asset.py"]},
            "reuse_gate":{"license_review":"not_applicable","source_code_reuse":"allowed","independent_reimplementation":"not_required","status":"approved"},
            "candidate_contract":{"inputs":[],"outputs":[],"failure_modes":["invalid_input_blocks"]},
            "dependencies":[],"hosts":["Codex CLI"],"verification":{"status":"passed","tests":["tests/test_asset.py"]},
            "manifest":"manifests/workflow.demo.json","source_tests":["tests/test_asset.py"]
        }]
    }
    write_json(tmp_path / "assets/registry.json", registry)
    return tmp_path

def test_unapproved_reference_asset_is_rejected():
    request = {"host":"codex","assets":[{"asset_id":"interaction.evidence-decision-ledger","version":"0.1.0"}]}
    with pytest.raises(ValueError, match="not approved"):
        resolver.resolve_assets(ROOT, request)

def test_approved_asset_resolves_with_manifest_and_source_digests(tmp_path):
    root = fixture_root(tmp_path)
    lock = resolver.resolve_assets(root, {"host":"codex","assets":[{"asset_id":"workflow.demo","version":"1.0.0"}]})
    assert lock["assets"][0]["manifest_sha256"] == hashlib.sha256((root / "assets/manifests/workflow.demo.json").read_bytes()).hexdigest()
    assert lock["assets"][0]["source_files"][0]["sha256"] == hashlib.sha256((root / "scripts/asset.py").read_bytes()).hexdigest()

def test_unverified_host_is_rejected(tmp_path):
    root = fixture_root(tmp_path)
    manifest_path = root / "assets/manifests/workflow.demo.json"
    manifest = json.loads(manifest_path.read_text())
    manifest["host_compatibility"].append({"host":"Claude Code CLI","status":"target"})
    write_json(manifest_path, manifest)
    request = {"host":"claude-code","assets":[{"asset_id":"workflow.demo","version":"1.0.0"}]}
    with pytest.raises(ValueError, match="not tested/supported"):
        resolver.resolve_assets(root, request)

def test_missing_source_file_is_rejected(tmp_path):
    root = fixture_root(tmp_path)
    (root / "scripts/asset.py").unlink()
    with pytest.raises(ValueError, match="source file is missing"):
        resolver.resolve_assets(root, {"host":"codex","assets":[{"asset_id":"workflow.demo","version":"1.0.0"}]})

def test_exact_version_is_required(tmp_path):
    root = fixture_root(tmp_path)
    with pytest.raises(ValueError, match="version mismatch"):
        resolver.resolve_assets(root, {"host":"codex","assets":[{"asset_id":"workflow.demo","version":"1.0.1"}]})

def test_duplicate_asset_ids_are_rejected(tmp_path):
    root = fixture_root(tmp_path)
    request = {"host":"codex","assets":[{"asset_id":"workflow.demo","version":"1.0.0"},{"asset_id":"workflow.demo","version":"1.0.0"}]}
    with pytest.raises(ValueError, match="must be unique"):
        resolver.resolve_assets(root, request)

def test_source_file_must_match_pinned_provenance_digest(tmp_path):
    root = fixture_root(tmp_path)
    (root / "scripts/asset.py").write_text("VALUE = 2\\n", encoding="utf-8")
    with pytest.raises(ValueError, match="source digest mismatch"):
        resolver.resolve_assets(root, {"host":"codex","assets":[{"asset_id":"workflow.demo","version":"1.0.0"}]})

def test_duplicate_registry_ids_are_rejected(tmp_path):
    root = fixture_root(tmp_path)
    registry_path = root / "assets/registry.json"
    registry = json.loads(registry_path.read_text())
    registry["assets"].append(dict(registry["assets"][0]))
    write_json(registry_path, registry)
    with pytest.raises(ValueError, match="duplicate asset_id"):
        resolver.resolve_assets(root, {"host":"codex","assets":[{"asset_id":"workflow.demo","version":"1.0.0"}]})


def test_ambiguous_host_compatibility_is_rejected(tmp_path):
    root = fixture_root(tmp_path)
    manifest_path = root / "assets/manifests/workflow.demo.json"
    manifest = json.loads(manifest_path.read_text())
    manifest["host_compatibility"].append({"host":"Codex CLI","status":"supported"})
    write_json(manifest_path, manifest)
    with pytest.raises(ValueError, match="missing or ambiguous"):
        resolver.resolve_assets(root, {"host":"codex","assets":[{"asset_id":"workflow.demo","version":"1.0.0"}]})

def test_symlinked_source_file_is_rejected(tmp_path):
    root = fixture_root(tmp_path)
    source = root / "scripts/asset.py"
    actual = root / "scripts/actual.py"
    source.rename(actual)
    try:
        source.symlink_to(actual)
    except OSError:
        return
    with pytest.raises(ValueError, match="asset source path must not traverse symlinks"):
        resolver.resolve_assets(root, {"host": "codex", "assets": [{"asset_id": "workflow.demo", "version": "1.0.0"}]})

def test_symlinked_manifest_is_rejected(tmp_path):
    root = fixture_root(tmp_path)
    manifest = root / "assets/manifests/workflow.demo.json"
    actual = root / "assets/manifests/actual.json"
    manifest.rename(actual)
    try:
        manifest.symlink_to(actual)
    except OSError:
        return
    with pytest.raises(ValueError, match="asset manifest path must not traverse symlinks"):
        resolver.resolve_assets(root, {"host": "codex", "assets": [{"asset_id": "workflow.demo", "version": "1.0.0"}]})

def test_symlinked_registry_is_rejected(tmp_path):
    root = fixture_root(tmp_path)
    registry = root / "assets/registry.json"
    actual = root / "assets/registry-real.json"
    registry.rename(actual)
    try:
        registry.symlink_to(actual)
    except OSError:
        return
    with pytest.raises(ValueError, match="asset registry path must not traverse symlinks"):
        resolver.resolve_assets(root, {"host": "codex", "assets": [{"asset_id": "workflow.demo", "version": "1.0.0"}]})

def test_cli_rejects_symlinked_request_path(tmp_path):
    root = fixture_root(tmp_path)
    request = root / "request.json"
    request.write_text(json.dumps({"host": "codex", "assets": [{"asset_id": "workflow.demo", "version": "1.0.0"}]}), encoding="utf-8")
    link = root / "request-link.json"
    try:
        link.symlink_to(request)
    except OSError:
        return
    result = resolver.main(["--root", str(root), "--request", "request-link.json", "--output", "asset-lock.json"])
    assert result == 2
    assert not (root / "asset-lock.json").exists()

def test_cli_rejects_symlinked_output_path(tmp_path):
    root = fixture_root(tmp_path)
    request = root / "request.json"
    request.write_text(json.dumps({"host": "codex", "assets": [{"asset_id": "workflow.demo", "version": "1.0.0"}]}), encoding="utf-8")
    target = root / "existing-lock.json"
    target.write_text("preserve", encoding="utf-8")
    link = root / "asset-lock.json"
    try:
        link.symlink_to(target)
    except OSError:
        return
    result = resolver.main(["--root", str(root), "--request", "request.json", "--output", "asset-lock.json"])
    assert result == 2
    assert target.read_text(encoding="utf-8") == "preserve"
