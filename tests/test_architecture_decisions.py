import importlib.util
from pathlib import Path
import pytest

ROOT = Path(__file__).resolve().parents[1]
MODULE = ROOT / "scripts" / "architecture_decisions.py"
spec = importlib.util.spec_from_file_location("architecture_decisions", MODULE)
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)

def sample():
    import json
    return json.loads((ROOT / "templates/architecture-decision.json").read_text(encoding="utf-8"))

def test_template_is_a_valid_proposal():
    assert module.validate_decision(sample()) == []

def test_acceptance_requires_explicit_approval_or_not_required():
    record = sample()
    with pytest.raises(ValueError, match="explicit"):
        module.transition_decision(record, "accepted", actor="owner", source="approval-1", decided_at="2026-12-20T01:00:00+00:00")
    accepted = module.transition_decision(record, "accepted", actor="owner", source="approval-1", decided_at="2026-12-20T01:00:00+00:00", approval_status="approved")
    assert accepted["status"] == "accepted"
    assert accepted["approval"]["approver"] == "owner"

def test_not_required_approval_is_explicitly_attributed():
    accepted = module.transition_decision(sample(), "accepted", actor="agent", source="risk-review: no external side effects", decided_at="2026-12-20T01:00:00+00:00", approval_status="not_required")
    assert accepted["approval"] == {"status": "not_required", "reason": "risk-review: no external side effects"}

def test_proposed_decision_can_be_rejected_with_attribution():
    rejected = module.transition_decision(sample(), "rejected", actor="requester", source="decision-review-2", decided_at="2026-12-20T01:00:00+00:00")
    assert rejected["status"] == "rejected"
    assert rejected["decision_record"] == {"actor": "requester", "source": "decision-review-2"}

def test_only_accepted_decision_can_be_superseded():
    with pytest.raises(ValueError, match="invalid decision transition"):
        module.transition_decision(sample(), "superseded", actor="owner", source="ADR-002", decided_at="2026-12-20T01:00:00+00:00", supersedes="ADR-002")
    accepted = module.transition_decision(sample(), "accepted", actor="owner", source="approval-1", decided_at="2026-12-20T01:00:00+00:00", approval_status="not_required")
    with pytest.raises(ValueError, match="different supersedes"):
        module.transition_decision(accepted, "superseded", actor="owner", source="ADR-002", decided_at="2026-12-20T02:00:00+00:00", supersedes="ADR-001")
    superseded = module.transition_decision(accepted, "superseded", actor="owner", source="ADR-002", decided_at="2026-12-20T02:00:00+00:00", supersedes="ADR-002")
    assert superseded["status"] == "superseded"

def test_terminal_decisions_cannot_be_reopened():
    rejected = module.transition_decision(sample(), "rejected", actor="owner", source="review", decided_at="2026-12-20T01:00:00+00:00")
    with pytest.raises(ValueError, match="invalid decision transition"):
        module.transition_decision(rejected, "accepted", actor="owner", source="new", decided_at="2026-12-20T02:00:00+00:00", approval_status="not_required")

def test_duplicate_alternative_ids_are_rejected():
    record = sample()
    record["alternatives"][1]["option_id"] = record["alternatives"][0]["option_id"]
    assert any("option_id values must be unique" in error for error in module.validate_decision(record))
