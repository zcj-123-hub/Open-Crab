from core.safety import SafetyMiddleware

def test_high_risk_actions():
    safety = SafetyMiddleware(["delete", "format"])
    assert safety.is_high_risk("delete") is True
    assert safety.is_high_risk("format") is True
    assert safety.is_high_risk("read") is False