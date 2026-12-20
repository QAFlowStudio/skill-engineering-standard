import json
from pathlib import Path
from jsonschema import Draft202012Validator, FormatChecker
ROOT=Path(__file__).resolve().parents[1]
def load(path): return json.loads((ROOT/path).read_text(encoding="utf-8"))
def validate(schema_path, instance):
 schema=load(schema_path); Draft202012Validator.check_schema(schema)
 Draft202012Validator(schema,format_checker=FormatChecker()).validate(instance)
def test_manifest_template_valid(): validate("schemas/skill-manifest.schema.json",load("templates/skill-manifest.json"))
def test_evaluation_template_valid(): validate("schemas/evaluation-result.schema.json",load("templates/evaluation-result.json"))
def test_manifest_rejects_unknown_property():
 schema=load("schemas/skill-manifest.schema.json"); example=load("templates/skill-manifest.json"); example["unexpected"]=True
 assert list(Draft202012Validator(schema).iter_errors(example))
def test_factory_request_template_valid(): validate("schemas/factory-request.schema.json",load("templates/factory-request.json"))
def test_factory_request_rejects_invalid_risk():
 schema=load("schemas/factory-request.schema.json"); example=load("templates/factory-request.json"); example["risk_level"]="unknown"
 assert list(Draft202012Validator(schema).iter_errors(example))
def test_asset_manifest_template_valid(): validate("schemas/asset-manifest.schema.json",load("templates/asset-manifest.json"))
def test_asset_manifest_rejects_unpinned_version():
 schema=load("schemas/asset-manifest.schema.json"); example=load("templates/asset-manifest.json"); example["version"]="latest"
 assert list(Draft202012Validator(schema).iter_errors(example))
def test_asset_registry_valid_and_candidates_not_promoted():
 registry=load("assets/registry.json"); validate("schemas/asset-registry.schema.json",registry)
 assert all(item["status"] != "approved" for item in registry["assets"])
 assert all(item["verification"]["status"] == "not_run" for item in registry["assets"] if item["asset_id"] not in {"interaction.evidence-decision-ledger", "workflow.domain-neutral-adaptive-routing"})
 assert all(item["verification"]["status"] == "passed" for item in registry["assets"] if item["asset_id"] in {"interaction.evidence-decision-ledger", "workflow.domain-neutral-adaptive-routing"})
def test_asset_registry_rejects_missing_provenance():
 schema=load("schemas/asset-registry.schema.json"); registry=load("assets/registry.json"); registry["assets"][0]["source"].pop("commit")
 assert list(Draft202012Validator(schema).iter_errors(registry))
def test_approved_asset_requires_rights_tests_and_host_evidence():
 schema=load("schemas/asset-manifest.schema.json")
 example=load("templates/asset-manifest.json")
 example["status"]="approved"
 example["verification"]["test_status"]="passed"
 example["host_compatibility"][0]["status"]="tested"
 example["provenance"]["sources"]=[{"repository":"local","commit":"abcdef01234567","path":"scripts/example.py","file_sha":"a"*64}]
 assert not list(Draft202012Validator(schema).iter_errors(example))
 example["provenance"]["sources"][0].pop("file_sha")
 assert list(Draft202012Validator(schema).iter_errors(example))
 example["provenance"]["license_review"]="restricted"
 assert list(Draft202012Validator(schema).iter_errors(example))
def test_factory_task_template_valid(): validate("schemas/factory-task.schema.json",load("templates/factory-task.json"))
def test_decision_ledger_template_valid(): validate("schemas/decision-ledger.schema.json",load("templates/decision-ledger.json"))
def test_resolved_question_requires_answer_and_source():
 schema=load("schemas/decision-ledger.schema.json"); example=load("templates/decision-ledger.json"); example["open_questions"][0]["status"]="resolved"
 assert list(Draft202012Validator(schema).iter_errors(example))
def test_all_asset_manifests_match_the_shared_contract():
 schema=load("schemas/asset-manifest.schema.json"); manifests=sorted((ROOT/"assets/manifests").glob("*.json")); assert len(manifests)==11
 for path in manifests: Draft202012Validator(schema,format_checker=FormatChecker()).validate(json.loads(path.read_text(encoding="utf-8")))
def test_registry_links_every_asset_manifest_and_source_test():
 registry=load("assets/registry.json")
 for item in registry["assets"]:
  assert item["manifest"] and (ROOT/"assets"/item["manifest"]).is_file()
  if item["asset_id"] != "documentation.project-homepage-readme": assert item["source_tests"]
def test_routing_request_template_valid(): validate("schemas/routing-request.schema.json",load("templates/routing-request.json"))
def test_asset_resolution_request_template_valid(): validate("schemas/asset-resolution-request.schema.json",load("templates/asset-resolution-request.json"))
def test_architecture_decision_template_valid(): validate("schemas/architecture-decision.schema.json",load("templates/architecture-decision.json"))
def test_accepted_architecture_decision_requires_approval():
 schema=load("schemas/architecture-decision.schema.json"); example=load("templates/architecture-decision.json")
 example["status"]="accepted"; example["decided_at"]="2026-12-20T01:00:00+00:00"; example["decision_record"]={"actor":"owner","source":"review"}
 assert list(Draft202012Validator(schema,format_checker=FormatChecker()).iter_errors(example))


def test_host_package_template_valid(): validate("schemas/host-package.schema.json",load("templates/host-package.json"))


def test_capability_boundary_template_valid():
 validate("schemas/capability-boundary.schema.json",load("templates/capability-boundary.json"))

def test_confirmed_boundary_requires_actor_source_and_timestamp():
 schema=load("schemas/capability-boundary.schema.json"); example=load("templates/capability-boundary.json")
 example["items"][0]["status"]="confirmed"
 assert list(Draft202012Validator(schema,format_checker=FormatChecker()).iter_errors(example))


def test_boundary_supersession_requires_linked_history():
 schema=load("schemas/capability-boundary.schema.json")
 example=load("templates/capability-boundary.json")
 example["items"][0].update({"status":"superseded","superseded_by":"B004","superseded_at":"2026-12-20T01:00:00Z","actor":"requester","source":"explicit confirmation","decided_at":"2026-12-20T00:00:00Z"})
 assert not list(Draft202012Validator(schema,format_checker=FormatChecker()).iter_errors(example))
 example["items"][0].pop("superseded_at")
 assert list(Draft202012Validator(schema,format_checker=FormatChecker()).iter_errors(example))

def test_run_manifest_template_valid():
 validate("schemas/run-manifest.schema.json",load("templates/run-manifest.json"))

def test_run_manifest_rejects_missing_permission_provenance():
 schema=load("schemas/run-manifest.schema.json")
 example=load("templates/run-manifest.json")
 example["permission_profile"].pop("approval_mode")
 assert list(Draft202012Validator(schema,format_checker=FormatChecker()).iter_errors(example))

def test_schema_validation_cli_entrypoint_returns_success():
 import importlib.util
 module_path=ROOT/"scripts/validate_schemas.py"
 spec=importlib.util.spec_from_file_location("validate_schemas",module_path)
 module=importlib.util.module_from_spec(spec)
 spec.loader.exec_module(module)
 assert module.main()==0
