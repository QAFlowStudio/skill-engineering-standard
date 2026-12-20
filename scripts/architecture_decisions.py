"""Deterministic validation and guarded lifecycle for architecture decision records."""
from __future__ import annotations
from copy import deepcopy
import json
from pathlib import Path
from jsonschema import Draft202012Validator, FormatChecker

ROOT = Path(__file__).resolve().parents[1]
SCHEMA_PATH = ROOT / "schemas" / "architecture-decision.schema.json"
SCHEMA = json.loads(SCHEMA_PATH.read_text(encoding="utf-8"))
TERMINAL = {"rejected", "superseded"}

def validate_decision(record: dict) -> list[str]:
    errors = [
        f"{'/'.join(map(str, error.absolute_path)) or '<root>'}: {error.message}"
        for error in Draft202012Validator(SCHEMA, format_checker=FormatChecker()).iter_errors(record)
    ]
    if errors:
        return errors
    option_ids = [item["option_id"] for item in record["alternatives"]]
    if len(option_ids) != len(set(option_ids)):
        errors.append("alternative option_id values must be unique")
    if record["status"] == "superseded" and record["supersedes"] == record["decision_id"]:
        errors.append("a decision cannot supersede itself")
    return errors

def transition_decision(
    record: dict,
    target_status: str,
    *,
    actor: str,
    source: str,
    decided_at: str,
    approval_status: str | None = None,
    supersedes: str | None = None,
) -> dict:
    errors = validate_decision(record)
    if errors:
        raise ValueError("decision record is invalid: " + "; ".join(errors))
    if not all(isinstance(value, str) and value.strip() for value in (actor, source, decided_at)):
        raise ValueError("actor, source and decided_at must be non-empty strings")
    current = record["status"]
    allowed = {"proposed": {"accepted", "rejected"}, "accepted": {"superseded"}}
    if target_status not in allowed.get(current, set()):
        raise ValueError(f"invalid decision transition: {current} -> {target_status}")
    updated = deepcopy(record)
    updated["status"] = target_status
    updated["decided_at"] = decided_at
    updated["decision_record"] = {"actor": actor.strip(), "source": source.strip()}
    if target_status == "accepted":
        if approval_status not in {"approved", "not_required"}:
            raise ValueError("acceptance requires explicit approved or not_required approval status")
        if approval_status == "approved":
            updated["approval"] = {"status": "approved", "approver": actor.strip(), "source": source.strip()}
        else:
            updated["approval"] = {"status": "not_required", "reason": source.strip()}
    elif target_status == "superseded":
        if not isinstance(supersedes, str) or not supersedes.strip() or supersedes.strip() == record["decision_id"]:
            raise ValueError("superseded decisions require a different supersedes decision ID")
        updated["supersedes"] = supersedes.strip()
    errors = validate_decision(updated)
    if errors:
        raise ValueError("transition violates decision contract: " + "; ".join(errors))
    return updated
