"""Domain-neutral, evidence-aware clarification and decision ledger.

This module is deliberately deterministic and side-effect free. It stores
references to evidence; it does not read user files or infer missing facts.
"""
from __future__ import annotations

from copy import deepcopy
from pathlib import Path
import json

from jsonschema import Draft202012Validator, FormatChecker

SCHEMA_PATH = Path(__file__).resolve().parents[1] / "schemas" / "decision-ledger-record.schema.json"
KINDS = {"fact", "assumption", "unknown", "conflict", "proposal"}
RESOLVABLE = {"assumption", "unknown", "conflict", "proposal"}


def _schema() -> dict:
    return json.loads(SCHEMA_PATH.read_text(encoding="utf-8"))


def validate_ledger(ledger: dict) -> list[str]:
    errors = [
        f"{'/'.join(map(str, error.absolute_path)) or '<root>'}: {error.message}"
        for error in Draft202012Validator(_schema(), format_checker=FormatChecker()).iter_errors(ledger)
    ]
    if errors:
        return errors
    ids = [entry["entry_id"] for entry in ledger["entries"]]
    if len(ids) != len(set(ids)):
        errors.append("entry_id values must be unique")
    return errors


def create_ledger(task_id: str) -> dict:
    if not isinstance(task_id, str) or not task_id.strip():
        raise ValueError("task_id must be a non-empty string")
    return {"schema_version": "1.0", "task_id": task_id.strip(), "entries": []}


def add_entry(
    ledger: dict,
    entry_id: str,
    kind: str,
    statement: str,
    *,
    sources: list[str] | None = None,
    critical: bool = False,
) -> dict:
    if validate_ledger(ledger):
        raise ValueError("ledger is invalid; repair it before adding an entry")
    if not isinstance(entry_id, str) or not entry_id.strip():
        raise ValueError("entry_id must be non-empty")
    if not isinstance(statement, str) or not statement.strip():
        raise ValueError("statement must be non-empty")
    if kind not in KINDS:
        raise ValueError(f"unsupported entry kind: {kind}")
    source_list = [item.strip() for item in (sources or []) if isinstance(item, str) and item.strip()]
    if kind == "fact" and not source_list:
        raise ValueError("a fact requires at least one evidence source")
    if kind == "conflict" and len(set(source_list)) < 2:
        raise ValueError("a conflict requires at least two distinct evidence sources")
    if any(item["entry_id"] == entry_id for item in ledger["entries"]):
        raise ValueError(f"duplicate entry_id: {entry_id}")
    entry = {
        "entry_id": entry_id.strip(),
        "kind": kind,
        "statement": statement.strip(),
        "critical": bool(critical),
        "status": "confirmed" if kind == "fact" else "open",
        "sources": source_list,
    }
    ledger["entries"].append(entry)
    errors = validate_ledger(ledger)
    if errors:
        ledger["entries"].pop()
        raise ValueError("entry violates ledger contract: " + "; ".join(errors))
    return deepcopy(entry)


def resolve_entry(
    ledger: dict,
    entry_id: str,
    decision: str,
    *,
    actor: str,
    source: str,
    rejected: bool = False,
) -> dict:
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
    if not all(isinstance(value, str) and value.strip() for value in (decision, actor, source)):
        raise ValueError("decision, actor and source must be non-empty")
    entry["status"] = "rejected" if rejected else "resolved"
    entry["resolution"] = {
        "decision": decision.strip(),
        "actor": actor.strip(),
        "source": source.strip(),
    }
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
    blocking = [
        item["entry_id"]
        for item in ledger["entries"]
        if item["critical"] and item["status"] == "open"
    ]
    return {
        "status": "BLOCKED" if blocking else "READY",
        "open_critical_entry_ids": blocking,
        "open_noncritical_entry_ids": [
            item["entry_id"]
            for item in ledger["entries"]
            if not item["critical"] and item["status"] == "open"
        ],
    }
