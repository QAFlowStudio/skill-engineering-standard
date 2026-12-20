import hashlib
import importlib.util
import json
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
        runs = []
        for index, category in enumerate(categories):
            base = f"evidence/{host}/run-{index}"
            run = {
                "run_id": f"{host}-{index}", "executed_at": "2026-12-20T10:00:00Z",
                "scenario_id": "REG-001" if index in (3, 4) else f"{category}-001",
                "category": category, "status": "PASS",
                "run_manifest_evidence": evidence_file(root, f"{base}/run-manifest.json", json.dumps({"host": host, "scenario": category})),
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
            "host": host, "surface": "CLI", "version": "1.2.3", "model": "test-model",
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
