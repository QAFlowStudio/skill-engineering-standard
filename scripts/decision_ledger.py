"""Domain-neutral, evidence-aware clarification and decision ledger.
Deterministic and side-effect free; stores evidence references but does not read
source files, judge evidence truth, infer policy, or persist records.
"""
from __future__ import annotations
from copy import deepcopy
import json
from pathlib import Path
from jsonschema import Draft202012Validator, FormatChecker

SCHEMA_PATH = Path(__file__).resolve().parents[1] / "schemas" / "decision-ledger-record.schema.json"
KINDS = {"fact", "assumption", "unknown", "conflict", "proposal"}
RESOLVABLE = {"assumption", "unknown", "conflict", "proposal"}

def _schema() -> dict:
    return json.loads(SCHEMA_PATH.read_text(encoding="utf-8"))

def validate_ledger(ledger: dict) -> list[str]:
    errors = [f"{'/'.join(map(str, e.absolute_path)) or '<root>'}: {e.message}"
              for e in Draft202012Validator(_schema(), format_checker=FormatChecker()).iter_errors(ledger)]
    if errors:
        return errors
    ids = [entry["entry_id"] for entry in ledger["entries"]]
    if len(ids) != len(set(ids)):
        errors.append("entry_id values must be unique")
    for entry in ledger["entries"]:
        if entry["kind"] == "conflict" and len(set(entry["sources"])) < 2:
            errors.append(f"{entry['entry_id']}: conflict requires two distinct sources")
    return errors

def create_ledger(task_id: str) -> dict:
    if not isinstance(task_id, str) or not task_id.strip():
        raise ValueError("task_id must be a non-empty string")
    return {"schema_version":"1.0","task_id":task_id.strip(),"entries":[]}

def add_entry(ledger: dict, entry_id: str, kind: str, statement: str, *,
              sources: list[str] | None = None, critical: bool = False) -> dict:
    if validate_ledger(ledger):
        raise ValueError("ledger is invalid; repair it before adding an entry")
    if not isinstance(entry_id, str) or not entry_id.strip():
        raise ValueError("entry_id must be non-empty")
    if not isinstance(statement, str) or not statement.strip():
        raise ValueError("statement must be non-empty")
    if not isinstance(kind, str) or kind not in KINDS:
        raise ValueError(f"unsupported entry kind: {kind}")
    if not isinstance(critical, bool):
        raise ValueError("critical must be a boolean")
    if sources is None:
        source_list = []
    elif not isinstance(sources, list) or any(not isinstance(s, str) or not s.strip() for s in sources):
        raise ValueError("sources must be a list of non-empty strings")
    else:
        source_list = [s.strip() for s in sources]
    if kind == "fact" and not source_list:
        raise ValueError("a fact requires at least one evidence source")
    if kind == "conflict" and len(set(source_list)) < 2:
        raise ValueError("a conflict requires at least two distinct evidence sources")
    entry_id = entry_id.strip()
    if any(item["entry_id"] == entry_id for item in ledger["entries"]):
        raise ValueError(f"duplicate entry_id: {entry_id}")
    entry = {"entry_id":entry_id.strip(),"kind":kind,"statement":statement.strip(),
             "critical":critical,"status":"confirmed" if kind=="fact" else "open","sources":source_list}
    ledger["entries"].append(entry)
    errors = validate_ledger(ledger)
    if errors:
        ledger["entries"].pop()
        raise ValueError("entry violates ledger contract: " + "; ".join(errors))
    return deepcopy(entry)

def resolve_entry(ledger: dict, entry_id: str, decision: str, *, actor: str,
                  source: str, rejected: bool = False) -> dict:
    errors = validate_ledger(ledger)
    if errors:
        raise ValueError("ledger is invalid: " + "; ".join(errors))
    entry = next((item for item in ledger["entries"] if item["entry_id"] == entry_id), None)
    if entry is None:
        raise ValueError(f"unknown entry_id: {entry_id}")
    if entry["kind"] not in RESOLVABLE:
        raise ValueError(f"entry kind cannot be resolved: {entry['kind']}")
    if entry["status"] != "open":
        raise ValueError(f"entry is not open: {entry_id}")
    if not all(isinstance(v, str) and v.strip() for v in (decision, actor, source)):
        raise ValueError("decision, actor and source must be non-empty")
    if not isinstance(rejected, bool):
        raise ValueError("rejected must be a boolean")
    entry["status"] = "rejected" if rejected else "resolved"
    entry["resolution"] = {"decision":decision.strip(),"actor":actor.strip(),"source":source.strip()}
    errors = validate_ledger(ledger)
    if errors:
        entry["status"] = "open"
        entry.pop("resolution", None)
        raise ValueError("resolution violates ledger contract: " + "; ".join(errors))
    return deepcopy(entry)

def assess_readiness(ledger: dict) -> dict:
    errors = validate_ledger(ledger)
    if errors:
        raise ValueError("ledger is invalid: " + "; ".join(errors))
    blocking = [e["entry_id"] for e in ledger["entries"] if e["critical"] and e["status"]=="open"]
    return {"status":"BLOCKED" if blocking else "READY",
            "open_critical_entry_ids":blocking,
            "open_noncritical_entry_ids":[e["entry_id"] for e in ledger["entries"] if not e["critical"] and e["status"]=="open"]}
