"""Deterministic, domain-neutral workflow-depth router."""
from __future__ import annotations
import json
from pathlib import Path
from jsonschema import Draft202012Validator, FormatChecker

ROOT = Path(__file__).resolve().parents[1]
REQUEST_SCHEMA = json.loads((ROOT / "schemas/routing-request.schema.json").read_text(encoding="utf-8"))
DECISION_SCHEMA = json.loads((ROOT / "schemas/routing-decision.schema.json").read_text(encoding="utf-8"))

def route_request(request: dict) -> dict:
    errors = list(Draft202012Validator(REQUEST_SCHEMA, format_checker=FormatChecker()).iter_errors(request))
    if errors:
        raise ValueError("invalid routing request: " + "; ".join(e.message for e in errors))
    complexity = request["complexity"]
    risk = request["risk"]
    uncertainty = request["uncertainty"]
    gaps = request["critical_gaps"]
    side_effects = request["external_side_effects"]
    reasons = []
    controls = ["evidence_trace"]
    approval_required = risk == "critical" or side_effects

    if gaps:
        route, status = "CLARIFY", "BLOCKED"
        reasons.append("critical_gap_present")
        controls.append("human_clarification")
    elif risk in {"high", "critical"} or complexity == "high" or uncertainty == "high":
        route, status = "DEEP", "READY"
        if risk in {"high", "critical"}: reasons.append("elevated_risk")
        if complexity == "high": reasons.append("high_complexity")
        if uncertainty == "high": reasons.append("high_uncertainty")
    elif complexity == "medium" or risk == "medium" or uncertainty == "medium" or side_effects:
        route, status = "STANDARD", "READY"
        if complexity == "medium": reasons.append("medium_complexity")
        if risk == "medium": reasons.append("medium_risk")
        if uncertainty == "medium": reasons.append("medium_uncertainty")
        if side_effects: reasons.append("external_side_effects")
    else:
        route, status = "FAST", "READY"
        reasons.append("low_complexity_low_risk_low_uncertainty")

    if route in {"STANDARD", "DEEP"}:
        controls.append("regression_checks")
    if risk in {"high", "critical"}:
        controls.append("security_review")
    if side_effects or risk in {"high", "critical"}:
        controls.append("failure_recovery_plan")
    if approval_required:
        controls.append("human_approval")

    decision = {
        "schema_version": "1.0",
        "task_id": request["task_id"],
        "route": route,
        "status": status,
        "approval_required": approval_required,
        "required_controls": sorted(set(controls)),
        "reason_codes": reasons,
    }
    output_errors = list(Draft202012Validator(DECISION_SCHEMA).iter_errors(decision))
    if output_errors:
        raise RuntimeError("router produced an invalid decision: " + "; ".join(e.message for e in output_errors))
    return decision
