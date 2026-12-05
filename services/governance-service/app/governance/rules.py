from abc import ABC, abstractmethod


class Rule(ABC):
    rule_id: str
    name: str
    severity: str

    @abstractmethod
    def evaluate(self, repository: dict, policies: list[dict]) -> dict:
        pass

    def finding(self, repository: dict, status: str, description: str, recommendation: str) -> dict:
        return {
            "rule_id": self.rule_id,
            "rule_name": self.name,
            "repository_name": repository.get("name", "Unknown repository"),
            "status": status,
            "severity": self.severity,
            "title": self.name,
            "description": description,
            "recommendation": recommendation,
        }


class MainBranchRule(Rule):
    rule_id = "MAIN_BRANCH_EXISTS"
    name = "Default branch exists"
    severity = "critical"

    def evaluate(self, repository: dict, policies: list[dict]) -> dict:
        branch = repository.get("default_branch")
        if not branch:
            return self.finding(repository, "NEEDS_REVIEW", "The repository default branch could not be retrieved.", "Verify the repository default branch and run the assessment again.")
        return self.finding(repository, "PASS", f"The repository default branch is {branch}.", "Continue to assess branch policies on this default branch.")


class BranchProtectionRule(Rule):
    rule_id = "BRANCH_PROTECTION"
    name = "Default branch protection"
    severity = "high"

    def evaluate(self, repository: dict, policies: list[dict]) -> dict:
        if not policies:
            return self.finding(repository, "NEEDS_REVIEW", "Branch policy information was unavailable.", "Verify Azure DevOps branch policy access and retry.")
        protected = any(p.get("is_enabled") and p.get("is_blocking") for p in policies)
        if protected:
            return self.finding(repository, "PASS", "At least one blocking policy protects the default branch.", "Keep branch protections enabled and periodically reviewed.")
        return self.finding(repository, "FAIL", "No blocking policy was found on the default branch.", "Configure blocking branch protection policies for the default branch.")


class MinimumApproverRule(Rule):
    rule_id = "MINIMUM_REVIEWERS"
    name = "Minimum reviewers"
    severity = "high"

    def evaluate(self, repository: dict, policies: list[dict]) -> dict:
        enabled = [p for p in policies if p.get("is_enabled") and p.get("type", "").lower().replace(" ", "") in {"minimumapprovercount", "minimumreviewers", "requiredreviewer"}]
        if not enabled:
            return self.finding(repository, "FAIL", "No enabled minimum reviewer policy was found.", "Configure at least two required reviewers for pull requests.")
        minimum = max((p.get("settings", {}).get("minimumApproverCount", p.get("settings", {}).get("minimumReviewerCount", 0)) for p in enabled), default=0)
        if minimum >= 2:
            return self.finding(repository, "PASS", f"The minimum reviewer count is {minimum}.", "Maintain the configured reviewer requirement.")
        return self.finding(repository, "FAIL", f"The effective minimum reviewer count is {minimum}.", "Set the minimum reviewer count to at least two.")


class BuildValidationRule(Rule):
    rule_id = "BUILD_VALIDATION"
    name = "Build validation"
    severity = "high"

    def evaluate(self, repository: dict, policies: list[dict]) -> dict:
        if policies == []:
            return self.finding(repository, "NEEDS_REVIEW", "Branch policy information was unavailable.", "Verify policy API access and retry the assessment.")
        builds = [p for p in policies if p.get("is_enabled") and p.get("type", "").lower() == "build"]
        if builds:
            return self.finding(repository, "PASS", "An enabled build validation policy is configured.", "Keep build validation configured for the default branch.")
        return self.finding(repository, "FAIL", "No enabled build validation policy was found.", "Add a blocking build validation policy to the default branch.")


class PolicyBypassRule(Rule):
    rule_id = "POLICY_BYPASS"
    name = "Policy bypass permissions"
    severity = "medium"

    def evaluate(self, repository: dict, policies: list[dict]) -> dict:
        if policies == []:
            return self.finding(repository, "NEEDS_REVIEW", "Policy bypass configuration could not be retrieved.", "Verify branch policy and permissions access, then retry.")
        for policy in policies:
            settings = policy.get("settings") or {}
            if settings.get("allowBypass") is True:
                return self.finding(repository, "NEEDS_REVIEW", "Policy bypass permissions may allow users to bypass protections.", "Review bypass identities and restrict bypass permissions.")
        return self.finding(repository, "PASS", "No unrestricted policy bypass configuration was detected.", "Periodically review bypass permissions.")


RULES: list[Rule] = [MainBranchRule(), BranchProtectionRule(), MinimumApproverRule(), BuildValidationRule(), PolicyBypassRule()]
