from app.governance.rules import MinimumApproverRule, BuildValidationRule
from app.governance.scoring import score_findings


def test_approval_rule_reports_missing_policy():
    finding = MinimumApproverRule().evaluate({}, [])
    assert finding is not None
    assert finding["rule_id"] == "MINIMUM_APPROVERS"


def test_approval_rule_accepts_two_approvers():
    policies = [{"is_enabled": True, "type": "minimumApproverCount", "settings": {"minimumApproverCount": 2}}]
    assert MinimumApproverRule().evaluate({}, policies) is None


def test_build_rule_reports_missing_build():
    assert BuildValidationRule().evaluate({}, []) is not None


def test_scoring():
    score, grade, status = score_findings([{"severity": "high"}])
    assert score == 80.0
    assert grade == "B"
    assert status == "mostly-compliant"
