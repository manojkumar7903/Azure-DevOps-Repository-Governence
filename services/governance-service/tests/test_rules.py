import json

import pytest

from app.governance.config import GovernanceConfig, load_governance_config, reset_governance_config
from app.governance.rules import MinimumApproverRule, BuildValidationRule, MainBranchRule, PolicyBypassRule
from app.governance.scoring import score_assessment, score_findings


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


def test_invalid_config_is_rejected(tmp_path):
    path = tmp_path / "governance-rules.json"
    path.write_text(json.dumps({
        "version": "1.1",
        "weights": {"MAIN_BRANCH_EXISTS": -1},
        "rules": [{"id": "MAIN_BRANCH_EXISTS", "name": "Main", "severity": "UNKNOWN", "enabled": True}],
    }), encoding="utf-8")
    with pytest.raises(Exception):
        load_governance_config(path)
    reset_governance_config()


def test_dynamic_weights_and_review_scoring():
    findings = [
        {"rule_id": "MAIN_BRANCH_EXISTS", "rule_name": "Main", "status": "PASS", "severity": "critical"},
        {"rule_id": "BRANCH_PROTECTION", "rule_name": "Protection", "status": "FAIL", "severity": "high"},
        {"rule_id": "BUILD_VALIDATION", "rule_name": "Build", "status": "NEEDS_REVIEW", "severity": "high"},
    ]
    result = score_assessment(findings, {"MAIN_BRANCH_EXISTS": 40, "BRANCH_PROTECTION": 60, "BUILD_VALIDATION": 100})
    assert result["total_score"] == 40.0
    assert result["total_applicable_weight"] == 100
    assert result["earned_weight"] == 40
    assert result["passed_rules"] == 1
    assert result["failed_rules"] == 1
    assert result["rules_requiring_review"] == 1
    assert result["provisional"] is True
    assert result["overall_status"] == "FAIL"
    assert result["rule_contributions"]["BUILD_VALIDATION"]["contribution"] == 0


def test_dynamic_minimum_reviewer_config(tmp_path):
    path = tmp_path / "governance-rules.json"
    path.write_text(json.dumps({
        "version": "1.1-test",
        "weights": {"MINIMUM_REVIEWERS": 25},
        "rules": [{"id": "MINIMUM_REVIEWERS", "name": "Minimum reviewers", "severity": "HIGH", "enabled": True}],
        "minimumReviewerCount": 2,
        "creatorVoteCountsAllowed": False,
    }), encoding="utf-8")
    load_governance_config(path)
    policies = [{"is_enabled": True, "type": "minimumApproverCount", "settings": {"minimumApproverCount": 1}}]
    assert MinimumApproverRule().evaluate({}, policies)["status"] == "FAIL"
    reset_governance_config()
