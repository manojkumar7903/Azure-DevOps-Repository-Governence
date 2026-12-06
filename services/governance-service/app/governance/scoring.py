from app.governance.config import GovernanceConfig, get_governance_config


def score_assessment(findings: list[dict], weights: dict[str, float] | None = None) -> dict:
    config = get_governance_config()
    applied_weights = weights if weights is not None else dict(config.weights)
    evaluated = [item for item in findings if item.get("status") != "NEEDS_REVIEW"]
    passed = [item for item in evaluated if item.get("status") == "PASS"]
    failed = [item for item in evaluated if item.get("status") == "FAIL"]
    review = [item for item in findings if item.get("status") == "NEEDS_REVIEW"]

    rule_contributions = {}
    for item in findings:
        rule_id = item["rule_id"]
        weight = float(applied_weights.get(rule_id, 0))
        status = item.get("status")
        contribution = weight if status == "PASS" else 0.0
        rule_contributions[rule_id] = {
            "rule_id": rule_id,
            "rule_name": item.get("rule_name", rule_id),
            "status": status,
            "severity": item.get("severity"),
            "weight": weight,
            "contribution": contribution,
        }

    total_applicable_weight = float(sum(item["weight"] for item in rule_contributions.values() if item["status"] != "NEEDS_REVIEW"))
    earned_weight = float(sum(item["contribution"] for item in rule_contributions.values()))
    total_score = round((earned_weight / total_applicable_weight * 100.0) if total_applicable_weight else 0.0, 1)
    provisional = bool(review)
    if failed:
        overall_status = "FAIL"
    elif review:
        overall_status = "NEEDS_REVIEW"
    else:
        overall_status = "PASS"
    grade = "A" if total_score >= 90 else "B" if total_score >= 75 else "C" if total_score >= 50 else "D"

    return {
        "total_score": total_score,
        "grade": grade,
        "total_applicable_weight": total_applicable_weight,
        "earned_weight": earned_weight,
        "passed_rules": len(passed),
        "failed_rules": len(failed),
        "rules_requiring_review": len(review),
        "evaluated_rules": len(evaluated),
        "rule_contributions": rule_contributions,
        "overall_status": overall_status,
        "status": overall_status,
        "provisional": provisional,
        "methodology": "Earned weight is the sum of weights for PASS findings. NEEDS_REVIEW findings are excluded from applicable weight and make the assessment provisional.",
        "explanation": f"Earned {earned_weight:g} of {total_applicable_weight:g} applicable weight points.",
    }


def score_findings(findings: list[dict], weights: dict[str, float] | None = None) -> tuple[float, str, str]:
    if findings and "status" not in findings[0]:
        severity_weights = {"CRITICAL": 30, "HIGH": 20, "MEDIUM": 12, "LOW": 5}
        score = max(0.0, 100.0 - sum(severity_weights.get(str(item.get("severity", "LOW")).upper(), 5) for item in findings))
        grade = "A" if score >= 90 else "B" if score >= 75 else "C" if score >= 50 else "D"
        return round(score, 1), grade, "FAIL"
    result = score_assessment(findings, weights)
    return result["total_score"], result["grade"], result["overall_status"]
