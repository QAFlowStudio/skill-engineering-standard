#!/usr/bin/env python3
"""Validate standard JSON Schemas and their positive examples."""
import json, sys
from pathlib import Path
from jsonschema import Draft202012Validator, FormatChecker
ROOT=Path(__file__).resolve().parents[1]
PAIRS=[
 ("schemas/skill-manifest.schema.json","templates/skill-manifest.json"),
 ("schemas/evaluation-result.schema.json","templates/evaluation-result.json"),
 ("schemas/factory-request.schema.json","templates/factory-request.json"),
 ("schemas/asset-manifest.schema.json","templates/asset-manifest.json"),
 ("schemas/asset-registry.schema.json","assets/registry.json"),
 ("schemas/factory-task.schema.json","templates/factory-task.json"),
 ("schemas/decision-ledger.schema.json","templates/decision-ledger.json"),
 ("schemas/architecture-decision.schema.json","templates/architecture-decision.json"),
 ("schemas/host-package.schema.json","templates/host-package.json"),
 ("schemas/capability-boundary.schema.json","templates/capability-boundary.json"),
 ("schemas/run-manifest.schema.json","templates/run-manifest.json"),
]
def main():
 errors=[]
 for sp,ep in PAIRS:
  schema=json.loads((ROOT/sp).read_text(encoding="utf-8"))
  example=json.loads((ROOT/ep).read_text(encoding="utf-8"))
  Draft202012Validator.check_schema(schema)
  problems=list(Draft202012Validator(schema,format_checker=FormatChecker()).iter_errors(example))
  if problems: errors.extend(f"{ep}: {p.message}" for p in problems)
  else: print(f"PASS: {ep}")
 asset_schema=json.loads((ROOT/"schemas/asset-manifest.schema.json").read_text(encoding="utf-8"))
 Draft202012Validator.check_schema(asset_schema)
 for manifest_path in sorted((ROOT/"assets/manifests").glob("*.json")):
  manifest=json.loads(manifest_path.read_text(encoding="utf-8"))
  problems=list(Draft202012Validator(asset_schema,format_checker=FormatChecker()).iter_errors(manifest))
  if problems: errors.extend(f"{manifest_path.relative_to(ROOT)}: {p.message}" for p in problems)
  else: print(f"PASS: {manifest_path.relative_to(ROOT)}")
 if errors: print("\n".join(errors),file=sys.stderr); return 1
 return 0
if __name__=="__main__": raise SystemExit(main())
