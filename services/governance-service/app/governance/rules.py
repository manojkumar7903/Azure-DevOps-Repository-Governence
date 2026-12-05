from abc import ABC, abstractmethod


class Rule(ABC):
    rule_id: str
    severity: str

    @abstractmethod
    def evaluate(self, repository: dict, policies: list[dict]) -> dict | None:
        pass


class MinimumApproverRule(Rule):
    rule_id = "MINIMUM_APPROVERS"
    severity = "high"

    def evaluate(self, repository: dict, policies: list[dict]) -> dict | None:
        enabled = [p for p in policies if p.get("is_enabled") and p.get("type", "").lower() in {"minimumapprovercount", "minimum approver count"}]
        if not enabled:
            return {"rule_id": self.rule_id, "severity": self.severity, "title": "Minimum approver policy missing", "description": "This repository has no enabled minimum approver policy.", "recommendation": "Require at least two reviewers for pull requests."}
        minimum = max((p.get("settings", {}).get("minimumApproverCount", 0) for p in enabled), default=0)
        if minimum < 2:
            return {"rule_id": self.rule_id, "severity": "medium", "title": "Minimum approver count is too low", "description": f"The effective minimum approver count is {minimum}.", "recommendation": "Set the minimum approver count to at least two."}
        return None


class BuildValidationRule(Rule):
    rule_id = "BUILD_VALIDATION"
    severity = "high"

    def evaluate(self, repository: dict, policies: list[dict]) -> dict | None:
        builds = [p for p in policies if p.get("is_enabled") and p.get("type", "").lower() == "build"]
        if not builds:
            return {"rule_id": self.rule_id, "severity": self.severity, "title": "Build validation missing", "description": "This repository has no enabled build validation policy.", "recommendation": "Add a blocking build validation policy to the default branch."}
        return None


class DisabledRepositoryRule(Rule):
    rule_id = "DISABLED_REPOSITORY"
    severity = "low"

    def evaluate(self, repository: dict, policies: list[dict]) -> dict | None:
        if repository.get("is_disabled"):
            return {"rule_id": self.rule_id, "severity": self.severity, "title": "Repository is disabled", "description": "The repository is disabled and may no longer be actively governed.", "recommendation": "Remove stale repositories or re-enable them when appropriate."}
        return None


RULES: list[Rule] = [MinimumApproverRule(), BuildValidationRule(), DisabledRepositoryRule()]
