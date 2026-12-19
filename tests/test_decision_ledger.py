import importlib.util
from pathlib import Path
import pytest

MODULE = Path(__file__).resolve().parents[1] / "scripts" / "decision_ledger.py"
spec = importlib.util.spec_from_file_location("decision_ledger", MODULE)
ledger_module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(ledger_module)


def test_create_ledger_requires_task_id():
    with pytest.raises(ValueError):
        ledger_module.create_ledger("  ")


def test_fact_requires_evidence_source():
    ledger = ledger_module.create_ledger("task-1")
    with pytest.raises(ValueError, match="evidence source"):
        ledger_module.add_entry(ledger, "F-1", "fact", "The policy says X")


def test_conflict_requires_two_distinct_sources():
    ledger = ledger_module.create_ledger("task-1")
    with pytest.raises(ValueError, match="two distinct"):
        ledger_module.add_entry(ledger, "C-1", "conflict", "Sources disagree", sources=["doc-a", "doc-a"])


def test_duplicate_entry_id_is_rejected():
    ledger = ledger_module.create_ledger("task-1")
    ledger_module.add_entry(ledger, "F-1", "fact", "Known", sources=["source-a"])
    with pytest.raises(ValueError, match="duplicate"):
        ledger_module.add_entry(ledger, "F-1", "unknown", "Duplicate")


def test_critical_unknown_blocks_readiness_until_resolved():
    ledger = ledger_module.create_ledger("task-1")
    ledger_module.add_entry(ledger, "U-1", "unknown", "Which account owns the data?", critical=True)
    assert ledger_module.assess_readiness(ledger)["status"] == "BLOCKED"
    ledger_module.resolve_entry(ledger, "U-1", "The user confirmed team account", actor="user", source="chat-turn-4")
    assert ledger_module.assess_readiness(ledger)["status"] == "READY"


def test_noncritical_open_unknown_remains_visible_without_blocking():
    ledger = ledger_module.create_ledger("task-1")
    ledger_module.add_entry(ledger, "U-1", "unknown", "Optional display preference", critical=False)
    result = ledger_module.assess_readiness(ledger)
    assert result["status"] == "READY"
    assert result["open_noncritical_entry_ids"] == ["U-1"]


def test_fact_cannot_be_resolved_or_rewritten_as_decision():
    ledger = ledger_module.create_ledger("task-1")
    ledger_module.add_entry(ledger, "F-1", "fact", "Signed agreement date", sources=["agreement.pdf"])
    with pytest.raises(ValueError, match="cannot be resolved"):
        ledger_module.resolve_entry(ledger, "F-1", "Change date", actor="user", source="chat")


def test_conflict_can_be_resolved_with_actor_and_source():
    ledger = ledger_module.create_ledger("task-1")
    ledger_module.add_entry(ledger, "C-1", "conflict", "Two versions differ", sources=["v1", "v2"], critical=True)
    with pytest.raises(ValueError, match="non-empty"):
        ledger_module.resolve_entry(ledger, "C-1", "Use v2", actor="", source="user")
    resolved = ledger_module.resolve_entry(ledger, "C-1", "Use v2", actor="owner", source="approval-17")
    assert resolved["status"] == "resolved"
    assert resolved["resolution"]["source"] == "approval-17"


def test_ledger_schema_and_duplicate_id_validation():
    ledger = ledger_module.create_ledger("task-1")
    ledger_module.add_entry(ledger, "A-1", "assumption", "Timezone is UTC")
    ledger["entries"].append(dict(ledger["entries"][0]))
    assert any("unique" in error for error in ledger_module.validate_ledger(ledger))

def test_invalid_source_list_and_non_boolean_critical_are_rejected():
    ledger = ledger_module.create_ledger("task-1")
    with pytest.raises(ValueError, match="sources must be a list"):
        ledger_module.add_entry(ledger, "U-1", "unknown", "Gap", sources="not-a-list")
    with pytest.raises(ValueError, match="critical must be a boolean"):
        ledger_module.add_entry(ledger, "U-2", "unknown", "Gap", critical="false")


def test_loaded_conflict_with_duplicate_sources_is_invalid():
    ledger = ledger_module.create_ledger("task-1")
    ledger["entries"].append({"entry_id":"C-1","kind":"conflict","statement":"Conflict","critical":True,"status":"open","sources":["same","same"]})
    assert ledger_module.validate_ledger(ledger)

def test_unhashable_kind_is_rejected_as_invalid_input():
    ledger = ledger_module.create_ledger("task-1")
    with pytest.raises(ValueError, match="unsupported entry kind"):
        ledger_module.add_entry(ledger, "U-1", ["unknown"], "Gap")


def test_duplicate_id_with_surrounding_whitespace_is_rejected():
    ledger = ledger_module.create_ledger("task-1")
    ledger_module.add_entry(ledger, "U-1", "unknown", "Gap")
    with pytest.raises(ValueError, match="duplicate"):
        ledger_module.add_entry(ledger, " U-1 ", "unknown", "Duplicate")
