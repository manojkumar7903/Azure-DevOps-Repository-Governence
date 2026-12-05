SEVERITY_DEDUCTION = {"critical": 30, "high": 20, "medium": 12, "low": 5}


def score_findings(findings: list[dict]) -> tuple[float, str, str]:
    score = max(0.0, 100.0 - sum(SEVERITY_DEDUCTION.get(item["severity"], 5) for item in findings))
    if score >= 90:
        grade, status = "A", "compliant"
    elif score >= 75:
        grade, status = "B", "mostly-compliant"
    elif score >= 50:
        grade, status = "C", "needs-attention"
    else:
        grade, status = "D", "non-compliant"
    return round(score, 1), grade, status
