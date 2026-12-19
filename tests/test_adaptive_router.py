import importlib.util
from pathlib import Path
import pytest

MODULE = Path(__file__).resolve().parents[1] / "scripts" / "adaptive_router.py"
spec = importlib.util.spec_from_file_location("adaptive_router", MODULE)
router = importlib.util.module_from_spec(spec)
spec.loader.exec_module(router)

def request(**overrides):
    value = {"task_id":"task-1","complexity":"low","risk":"low","uncertainty":"none","critical_gaps":0,"external_side_effects":False}
    value.update(overrides)
    return value

def test_low_risk_simple_task_uses_fast_route():
    result = router.route_request(request())
    assert result["route"] == "FAST"
    assert result["status"] == "READY"

def test_medium_complexity_uses_standard_route():
    assert router.route_request(request(complexity="medium"))["route"] == "STANDARD"

def test_high_risk_overrides_low_complexity():
    result = router.route_request(request(risk="high"))
    assert result["route"] == "DEEP"
    assert "security_review" in result["required_controls"]

def test_high_uncertainty_uses_deep_route():
    assert router.route_request(request(uncertainty="high"))["route"] == "DEEP"

def test_critical_gap_blocks_even_low_risk_task():
    result = router.route_request(request(critical_gaps=1))
    assert result["route"] == "CLARIFY"
    assert result["status"] == "BLOCKED"

def test_external_side_effect_requires_approval_and_recovery_plan():
    result = router.route_request(request(external_side_effects=True))
    assert result["route"] == "STANDARD"
    assert result["approval_required"] is True
    assert "human_approval" in result["required_controls"]
    assert "failure_recovery_plan" in result["required_controls"]

def test_invalid_or_missing_risk_signal_is_rejected():
    value = request()
    value["risk"] = "unknown"
    with pytest.raises(ValueError, match="invalid routing request"):
        router.route_request(value)
    value = request()
    value.pop("risk")
    with pytest.raises(ValueError, match="invalid routing request"):
        router.route_request(value)
