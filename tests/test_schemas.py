import json
from pathlib import Path
from jsonschema import Draft202012Validator, FormatChecker
ROOT=Path(__file__).resolve().parents[1]

def load(path): return json.loads((ROOT/path).read_text(encoding="utf-8"))

def test_manifest_template_valid():
    Draft202012Validator(load("schemas/skill-manifest.schema.json"),format_checker=FormatChecker()).validate(load("templates/skill-manifest.json"))

def test_evaluation_template_valid():
    Draft202012Validator(load("schemas/evaluation-result.schema.json"),format_checker=FormatChecker()).validate(load("templates/evaluation-result.json"))

def test_manifest_rejects_unknown_property():
    schema=load("schemas/skill-manifest.schema.json"); example=load("templates/skill-manifest.json")
    example["unexpected"]=True
    assert list(Draft202012Validator(schema).iter_errors(example))

def test_factory_request_template_valid():
    Draft202012Validator(load("schemas/factory-request.schema.json"),format_checker=FormatChecker()).validate(load("templates/factory-request.json"))

def test_factory_request_rejects_invalid_risk():
    schema=load("schemas/factory-request.schema.json"); example=load("templates/factory-request.json")
    example["risk_level"]="unknown"
    assert list(Draft202012Validator(schema).iter_errors(example))
