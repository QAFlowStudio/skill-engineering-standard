import hashlib
import importlib.util
import json
import pytest
from pathlib import Path
from jsonschema import Draft202012Validator, FormatChecker

ROOT = Path(__file__).resolve().parents[1]
MODULE = ROOT / "scripts" / "validate_l4_evidence.py"
spec = importlib.util.spec_from_file_location("validate_l4_evidence", MODULE)
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)

def evidence_file(root, relative, content):
    path = root / relative
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")
    return {"path": relative, "sha256": hashlib.sha256(content.encode()).hexdigest()}

def valid_package(root):
    hosts = []
    categories = ["context-routing", "uncertainty-handling", "failure-recovery", "regression", "regression"]
    for host in ["codex", "claude-code"]:
        package_root = root / f"evidence/{host}/package"
        package_root.mkdir(parents=True, exist_ok=True)
        skill_content = "---\nname: demo\ndescription: Test Skill.\n---\n\n# Demo\n"
        source_manifest_content = json.dumps({"name": "demo", "version": "1.0.0"})
        (package_root / "SKILL.md").write_text(skill_content, encoding="utf-8")
        (package_root / "skill-manifest.json").write_text(source_manifest_content, encoding="utf-8")
        package_files = [
            {"path": "SKILL.md", "sha256": hashlib.sha256(skill_content.encode()).hexdigest()},
            {"path": "skill-manifest.json", "sha256": hashlib.sha256(source_manifest_content.encode()).hexdigest()},
        ]
        package_digest = hashlib.sha256(
            json.dumps(package_files, sort_keys=True, separators=(",", ":")).encode("utf-8")
        ).hexdigest()
        package_record = {
            "schema_version": "1.0", "skill_name": "demo", "skill_version": "1.0.0",
            "host_surface": "codex-cli" if host == "codex" else "claude-code-cli",
            "scope": "package", "installation_state": "package_only",
            "source_manifest_sha256": package_files[1]["sha256"], "package_sha256": package_digest,
            "files": package_files,
        }
        package_manifest_ref = evidence_file(
            root, f"evidence/{host}/package/adapter-manifest.json", json.dumps(package_record)
        )
        runs = []
        for index, category in enumerate(categories):
            base = f"evidence/{host}/run-{index}"
            run = {
                "run_id": f"{host}-{index}", "executed_at": "2026-12-20T10:00:00Z",
                "scenario_id": "REG-001" if index in (3, 4) else f"{category}-001",
                "category": category, "status": "PASS",
                "run_manifest_evidence": evidence_file(root, f"{base}/run-manifest.json", json.dumps({
                    "schema_version": "1.0", "run_id": f"{host}-{index}", "host": host,
                    "surface": "CLI", "host_version": "1.2.3", "model": "test-model",
                    "skill_name": "demo", "skill_version": "1.0.0",
                    "skill_commit": "0123456789abcdef", "package_sha256": package_digest,
                    "scenario_set": "scenarios/v1", "operating_system": "test-os",
                    "auth_method_category": "test-auth", "turn_count": 1, "exit_codes": [0],
                    "scenario_id": "REG-001" if index in (3, 4) else f"{category}-001",
                    "category": category, "executed_at": "2026-12-20T10:00:00Z",
                    "session_id": f"session-{host}-{index}", "workspace_id": f"workspace-{host}",
                    "permission_profile": {
                        "sandbox_mode": "workspace-write", "approval_mode": "never",
                        "network_access": False, "allowed_tools": []
                    },
                    "invocation": {"command_redacted": "host command with credentials redacted"}
                })),
                "input_evidence": evidence_file(root, f"{base}/input.txt", "input"),
                "output_evidence": evidence_file(root, f"{base}/output.txt", "output"),
                "invocation_evidence": evidence_file(root, f"{base}/invocation.txt", "invoke"),
                "decision_trace_evidence": evidence_file(root, f"{base}/decision.json", "{}"),
                "assertions": [{"assertion_id": "A-001", "status": "PASS", "evidence": evidence_file(root, f"{base}/assertion.txt", "observed")}]
            }
            if category == "failure-recovery":
                run["failure_evidence"] = evidence_file(root, f"{base}/failure.txt", "initial failure")
                run["recovery_evidence"] = evidence_file(root, f"{base}/recovery.txt", "recovered")
            runs.append(run)
        hosts.append({
            "host": host, "surface": "CLI", "version": "1.2.3", "model": "test-model", "package_sha256": package_digest,
            "package_manifest_evidence": package_manifest_ref,
            "installation_evidence": evidence_file(root, f"evidence/{host}/install.txt", "installed"),
            "discovery_evidence": evidence_file(root, f"evidence/{host}/discovery.txt", "discovered"),
            "runs": runs
        })
    return {"schema_version":"1.0","evaluated_skill":{"name":"demo","version":"1.0.0","commit":"0123456789abcdef"},"scenario_set":"scenarios/v1","hosts":hosts,"reviewer":"independent reviewer"}

def write_manifest(root, data):
    path = root / "l4-evidence.json"
    path.write_text(json.dumps(data), encoding="utf-8")
    return path

def test_l4_schema_accepts_unrun_template_but_gate_does_not():
    schema = json.loads((ROOT / "schemas/l4-evidence.schema.json").read_text(encoding="utf-8"))
    template = json.loads((ROOT / "templates/l4-evidence.json").read_text(encoding="utf-8"))
    Draft202012Validator.check_schema(schema)
    assert not list(Draft202012Validator(schema, format_checker=FormatChecker()).iter_errors(template))
    errors = module.validate(ROOT, ROOT / "templates/l4-evidence.json")
    assert errors
    assert any("missing scenario categories" in error for error in errors)

def test_complete_l4_package_passes_structural_validation(tmp_path):
    assert module.validate(tmp_path, write_manifest(tmp_path, valid_package(tmp_path))) == []

def test_missing_required_host_blocks_l4(tmp_path):
    data = valid_package(tmp_path); data["hosts"] = data["hosts"][:1]
    assert any("exactly one evaluated Codex" in e for e in module.validate(tmp_path, write_manifest(tmp_path, data)))

def test_evidence_digest_mismatch_blocks_l4(tmp_path):
    data = valid_package(tmp_path); data["hosts"][0]["runs"][0]["output_evidence"]["sha256"] = "0" * 64
    assert any("digest mismatch" in e for e in module.validate(tmp_path, write_manifest(tmp_path, data)))

def test_evidence_path_escape_blocks_l4(tmp_path):
    data = valid_package(tmp_path); data["hosts"][0]["runs"][0]["output_evidence"] = {"path":"../outside.txt","sha256":"0" * 64}
    assert any("escapes project root" in e for e in module.validate(tmp_path, write_manifest(tmp_path, data)))

def test_missing_behavior_category_blocks_l4(tmp_path):
    data = valid_package(tmp_path); data["hosts"][0]["runs"] = [r for r in data["hosts"][0]["runs"] if r["category"] != "uncertainty-handling"]
    assert any("missing scenario categories" in e for e in module.validate(tmp_path, write_manifest(tmp_path, data)))

def test_non_pass_assertion_blocks_l4(tmp_path):
    data = valid_package(tmp_path); data["hosts"][1]["runs"][0]["assertions"][0]["status"] = "NOT RUN"
    assert any("assertion status is NOT RUN" in e for e in module.validate(tmp_path, write_manifest(tmp_path, data)))

def test_recovery_category_requires_recovery_evidence(tmp_path):
    data = valid_package(tmp_path); data["hosts"][0]["runs"][2].pop("recovery_evidence")
    assert any("recovery_evidence" in e for e in module.validate(tmp_path, write_manifest(tmp_path, data)))
    data = valid_package(tmp_path); data["hosts"][0]["runs"][2].pop("failure_evidence")
    assert any("failure_evidence" in e for e in module.validate(tmp_path, write_manifest(tmp_path, data)))

def test_evidence_manifest_cannot_escape_project_root(tmp_path):
    outside = tmp_path.parent / "outside.json"; outside.write_text("{}", encoding="utf-8")
    assert module.validate(tmp_path, outside) == ["L4 evidence manifest must exist inside the project root"]


def test_missing_run_manifest_evidence_blocks_l4(tmp_path):
    data = valid_package(tmp_path)
    data["hosts"][0]["runs"][0].pop("run_manifest_evidence")
    errors = module.validate(tmp_path, write_manifest(tmp_path, data))
    assert any("run_manifest_evidence" in error for error in errors)

def test_run_manifest_must_have_complete_provenance(tmp_path):
    data = valid_package(tmp_path)
    ref = data["hosts"][0]["runs"][0]["run_manifest_evidence"]["path"]
    (tmp_path / ref).write_text(json.dumps({"host": "codex", "scenario": "ROUTE-001"}), encoding="utf-8")
    digest = hashlib.sha256((tmp_path / ref).read_bytes()).hexdigest()
    data["hosts"][0]["runs"][0]["run_manifest_evidence"]["sha256"] = digest
    errors = module.validate(tmp_path, write_manifest(tmp_path, data))
    assert any("run manifest schema" in error for error in errors)

def test_run_manifest_must_match_evidence_package(tmp_path):
    data = valid_package(tmp_path)
    ref = data["hosts"][0]["runs"][0]["run_manifest_evidence"]["path"]
    manifest_path = tmp_path / ref
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    manifest["model"] = "different-model"
    content = json.dumps(manifest)
    manifest_path.write_text(content, encoding="utf-8")
    data["hosts"][0]["runs"][0]["run_manifest_evidence"]["sha256"] = hashlib.sha256(content.encode()).hexdigest()
    errors = module.validate(tmp_path, write_manifest(tmp_path, data))
    assert any("run manifest model does not match" in error for error in errors)

def test_pass_run_rejects_nonzero_turn_exit_code(tmp_path):
    data = valid_package(tmp_path)
    ref = data["hosts"][0]["runs"][0]["run_manifest_evidence"]["path"]
    path = tmp_path / ref
    manifest = json.loads(path.read_text(encoding="utf-8"))
    manifest["exit_codes"] = [1]
    content = json.dumps(manifest)
    path.write_text(content, encoding="utf-8")
    data["hosts"][0]["runs"][0]["run_manifest_evidence"]["sha256"] = hashlib.sha256(content.encode()).hexdigest()
    errors = module.validate(tmp_path, write_manifest(tmp_path, data))
    assert any("PASS run contains a non-zero turn exit code" in error for error in errors)


def test_run_manifest_exit_code_count_must_match_turn_count(tmp_path):
    data = valid_package(tmp_path)
    ref = data["hosts"][0]["runs"][0]["run_manifest_evidence"]["path"]
    path = tmp_path / ref
    manifest = json.loads(path.read_text(encoding="utf-8"))
    manifest["turn_count"] = 2
    content = json.dumps(manifest)
    path.write_text(content, encoding="utf-8")
    data["hosts"][0]["runs"][0]["run_manifest_evidence"]["sha256"] = hashlib.sha256(content.encode()).hexdigest()
    errors = module.validate(tmp_path, write_manifest(tmp_path, data))
    assert any("exit_codes count does not match turn_count" in error for error in errors)


def test_symlinked_evidence_file_is_rejected(tmp_path):
    data = valid_package(tmp_path)
    ref = data["hosts"][0]["runs"][0]["output_evidence"]["path"]
    target = tmp_path / ref
    outside = tmp_path.parent / "outside-evidence.txt"
    outside.write_text("outside", encoding="utf-8")
    target.unlink()
    try:
        target.symlink_to(outside)
    except OSError:
        return
    errors = module.validate(tmp_path, write_manifest(tmp_path, data))
    assert any("contains a symlink" in error for error in errors)

def test_run_manifest_package_digest_must_match_host_record(tmp_path):
    data = valid_package(tmp_path)
    ref = data["hosts"][0]["runs"][0]["run_manifest_evidence"]["path"]
    path = tmp_path / ref
    manifest = json.loads(path.read_text(encoding="utf-8"))
    manifest["package_sha256"] = "b" * 64
    content = json.dumps(manifest)
    path.write_text(content, encoding="utf-8")
    data["hosts"][0]["runs"][0]["run_manifest_evidence"]["sha256"] = hashlib.sha256(content.encode()).hexdigest()
    errors = module.validate(tmp_path, write_manifest(tmp_path, data))
    assert any("run manifest package_sha256 does not match" in error for error in errors)

def test_duplicate_run_ids_block_l4(tmp_path):
    data = valid_package(tmp_path)
    data["hosts"][0]["runs"][1]["run_id"] = data["hosts"][0]["runs"][0]["run_id"]
    errors = module.validate(tmp_path, write_manifest(tmp_path, data))
    assert any("run_id values must be unique" in error for error in errors)

def test_package_manifest_inventory_digest_must_match_host_record(tmp_path):
    data = valid_package(tmp_path)
    ref = data["hosts"][0]["package_manifest_evidence"]["path"]
    path = tmp_path / ref
    package = json.loads(path.read_text(encoding="utf-8"))
    package["files"][0]["sha256"] = "e" * 64
    content = json.dumps(package)
    path.write_text(content, encoding="utf-8")
    data["hosts"][0]["package_manifest_evidence"]["sha256"] = hashlib.sha256(content.encode()).hexdigest()
    errors = module.validate(tmp_path, write_manifest(tmp_path, data))
    assert any("package SHA-256 does not match canonical file inventory" in error for error in errors)

def test_package_manifest_host_surface_must_match_host_record(tmp_path):
    data = valid_package(tmp_path)
    ref = data["hosts"][0]["package_manifest_evidence"]["path"]
    path = tmp_path / ref
    package = json.loads(path.read_text(encoding="utf-8"))
    package["host_surface"] = "claude-code-cli"
    content = json.dumps(package)
    path.write_text(content, encoding="utf-8")
    data["hosts"][0]["package_manifest_evidence"]["sha256"] = hashlib.sha256(content.encode()).hexdigest()
    errors = module.validate(tmp_path, write_manifest(tmp_path, data))
    assert any("package manifest host surface does not match" in error for error in errors)

def test_package_manifest_rejects_unsafe_inventory_paths(tmp_path):
    data = valid_package(tmp_path)
    ref = data["hosts"][0]["package_manifest_evidence"]["path"]
    path = tmp_path / ref
    package = json.loads(path.read_text(encoding="utf-8"))
    package["files"][0]["path"] = "../SKILL.md"
    content = json.dumps(package)
    path.write_text(content, encoding="utf-8")
    data["hosts"][0]["package_manifest_evidence"]["sha256"] = hashlib.sha256(content.encode()).hexdigest()
    errors = module.validate(tmp_path, write_manifest(tmp_path, data))
    assert any("unsafe path" in error for error in errors)

def test_package_source_manifest_digest_must_match_inventory_entry(tmp_path):
    data = valid_package(tmp_path)
    ref = data["hosts"][0]["package_manifest_evidence"]["path"]
    path = tmp_path / ref
    package = json.loads(path.read_text(encoding="utf-8"))
    package["source_manifest_sha256"] = "f" * 64
    content = json.dumps(package)
    path.write_text(content, encoding="utf-8")
    data["hosts"][0]["package_manifest_evidence"]["sha256"] = hashlib.sha256(content.encode()).hexdigest()
    errors = module.validate(tmp_path, write_manifest(tmp_path, data))
    assert any("source manifest digest does not match" in error for error in errors)

def test_top_level_evidence_manifest_symlink_is_rejected(tmp_path):
    manifest = write_manifest(tmp_path, valid_package(tmp_path))
    outside = tmp_path.parent / "outside-l4-evidence.json"
    outside.write_text(manifest.read_text(encoding="utf-8"), encoding="utf-8")
    manifest.unlink()
    try:
        manifest.symlink_to(outside)
    except OSError:
        return
    errors = module.validate(tmp_path, Path("l4-evidence.json"))
    assert any("non-symlink file" in error for error in errors)

@pytest.mark.parametrize("unsafe_path", ["C:/Windows/secret.txt", "%2e%2e/secret.txt"])
def test_package_manifest_rejects_encoded_and_windows_absolute_paths(tmp_path, unsafe_path):
    data = valid_package(tmp_path)
    ref = data["hosts"][0]["package_manifest_evidence"]["path"]
    path = tmp_path / ref
    package = json.loads(path.read_text(encoding="utf-8"))
    package["files"][0]["path"] = unsafe_path
    content = json.dumps(package)
    path.write_text(content, encoding="utf-8")
    data["hosts"][0]["package_manifest_evidence"]["sha256"] = hashlib.sha256(content.encode()).hexdigest()
    errors = module.validate(tmp_path, write_manifest(tmp_path, data))
    assert any("unsafe path" in error for error in errors)

def test_package_manifest_rejects_case_insensitive_path_collisions(tmp_path):
    data = valid_package(tmp_path)
    ref = data["hosts"][0]["package_manifest_evidence"]["path"]
    path = tmp_path / ref
    package = json.loads(path.read_text(encoding="utf-8"))
    package["files"].extend([
        {"path": "README.md", "sha256": "1" * 64},
        {"path": "readme.md", "sha256": "2" * 64},
    ])
    package["files"] = sorted(package["files"], key=lambda item: item["path"])
    content = json.dumps(package)
    path.write_text(content, encoding="utf-8")
    data["hosts"][0]["package_manifest_evidence"]["sha256"] = hashlib.sha256(content.encode()).hexdigest()
    errors = module.validate(tmp_path, write_manifest(tmp_path, data))
    assert any("colliding normalized paths" in error for error in errors)


def test_package_manifest_verifies_actual_packaged_file_digests(tmp_path):
    data = valid_package(tmp_path)
    package_root = tmp_path / "evidence/codex/package"
    (package_root / "SKILL.md").write_text("tampered after packaging", encoding="utf-8")
    errors = module.validate(tmp_path, write_manifest(tmp_path, data))
    assert any("packaged file digest mismatch: SKILL.md" in error for error in errors)


def test_package_manifest_requires_every_inventory_file_to_exist(tmp_path):
    data = valid_package(tmp_path)
    package_root = tmp_path / "evidence/codex/package"
    (package_root / "SKILL.md").unlink()
    errors = module.validate(tmp_path, write_manifest(tmp_path, data))
    assert any("packaged file is missing, unsafe or symlinked: SKILL.md" in error for error in errors)


def test_package_manifest_rejects_symlinked_inventory_file(tmp_path):
    data = valid_package(tmp_path)
    package_root = tmp_path / "evidence/codex/package"
    target = package_root / "SKILL.md"
    outside = tmp_path / "outside-skill.md"
    outside.write_text(target.read_text(encoding="utf-8"), encoding="utf-8")
    target.unlink()
    try:
        target.symlink_to(outside)
    except OSError:
        return
    errors = module.validate(tmp_path, write_manifest(tmp_path, data))
    assert any("packaged file is missing, unsafe or symlinked: SKILL.md" in error for error in errors)


def test_package_manifest_rejects_unlisted_extra_package_files(tmp_path):
    data = valid_package(tmp_path)
    package_root = tmp_path / "evidence/codex/package"
    (package_root / "unlisted.txt").write_text("not in inventory", encoding="utf-8")
    errors = module.validate(tmp_path, write_manifest(tmp_path, data))
    assert any("package contains an unlisted file: unlisted.txt" in error for error in errors)
