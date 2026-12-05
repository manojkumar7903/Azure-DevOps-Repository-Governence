from app.governance.rules import MinimumApproverRule, BuildValidationRule, MainBranchRule, PolicyBypassRule
from app.governance.scoring import score_findings


def test_approval_rule_reports_missing_policy():
    finding = MinimumApproverRule().evaluate({}, [])
    assert finding["rule_id"] == "MINIMUM_REVIEWERS"
    assert finding["status"] == "FAIL"


def test_approval_rule_accepts_two_approvers():
    policies = [{"is_enabled": True, "type": "minimumApproverCount", "settings": {"minimumApproverCount": 2}}]
    assert MinimumApproverRule().evaluate({}, policies)["status"] == "PASS"


def test_one_approver_is_required():
    policies = [{"is_enabled": True, "type": "minimumApproverCount", "settings": {"minimumApproverCount": 1}}]
    assert MinimumApproverRule().evaluate({}, policies)["status"] == "PASS"


def test_creator_vote_counts_as_optional_review_is_rejected():
    policies = [{"is_enabled": True, "type": "minimumApproverCount", "settings": {"minimumApproverCount": 1, "creatorVoteCounts": True}}]
    assert MinimumApproverRule().evaluate({}, policies)["status"] == "FAIL"


def test_force_push_is_rejected():
    policies = [{"is_enabled": True, "type": "permissions", "settings": {"allowForcePush": True}}]
    assert PolicyBypassRule().evaluate({}, policies)["status"] == "FAIL"


def test_build_rule_reports_missing_build():
    assert BuildValidationRule().evaluate({}, []) is not None


def test_main_branch_uses_default_branch():
    finding = MainBranchRule().evaluate({"name": "repo", "default_branch": "refs/heads/main"}, [])
    assert finding["status"] == "PASS"


def test_missing_policy_is_reviewed():
    finding = BuildValidationRule().evaluate({"name": "repo"}, [])
    assert finding["status"] == "NEEDS_REVIEW"


def test_scoring():
    score, grade, status = score_findings([{"severity": "high"}])
    assert score == 80.0
    assert grade == "B"
    assert status == "FAIL"
