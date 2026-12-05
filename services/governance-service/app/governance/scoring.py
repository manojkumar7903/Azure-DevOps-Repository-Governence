SEVERITY_DEDUCTION = {"critical": 30, "high": 20, "medium": 12, "low": 5}

WEIGHTS = {
    "MAIN_BRANCH_EXISTS": 30,
    "BRANCH_PROTECTION": 30,
    "MINIMUM_REVIEWERS": 25,
    "BUILD_VALIDATION": 20,
    "POLICY_BYPASS": 25,
}


def score_findings(findings: list[dict]) -> tuple[float, str, str]:
    if findings and "status" not in findings[0]:
        score = max(0.0, 100.0 - sum(SEVERITY_DEDUCTION.get(item.get("severity", "low"), 5) for item in findings))
        grade = "A" if score >= 90 else "B" if score >= 75 else "C" if score >= 50 else "D"
        status = "PASS" if not findings else "FAIL"
        return round(score, 1), grade, status
    score, grade, status, _summary = score_assessment(findings)
    return score, grade, status


def score_assessment(findings: list[dict]) -> tuple[float, str, str, dict]:
    evaluated = [item for item in findings if item["status"] != "NEEDS_REVIEW"]
    passed = [item for item in evaluated if item["status"] == "PASS"]
    failed = [item for item in evaluated if item["status"] == "FAIL"]
    review = [item for item in findings if item["status"] == "NEEDS_REVIEW"]
    applicable_weight = sum(WEIGHTS.get(item["rule_id"], 0) for item in evaluated)
    earned_weight = sum(WEIGHTS.get(item["rule_id"], 0) for item in passed)
    score = round((earned_weight / applicable_weight * 100.0) if applicable_weight else 0.0, 1)
    if review:
        status = "NEEDS_REVIEW"
    elif failed:
        status = "FAIL"
    else:
        status = "PASS"
    grade = "A" if score >= 90 else "B" if score >= 75 else "C" if score >= 50 else "D"
    summary = {
        "evaluated_rules": len(evaluated),
        "passed_rules": len(passed),
        "failed_rules": len(failed),
        "rules_requiring_review": len(review),
        "provisional": bool(review),
    }
    return score, grade, status, summary
