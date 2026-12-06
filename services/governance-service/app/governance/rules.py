from abc import ABC, abstractmethod

from app.governance.config import get_governance_config

from app.governance.config import get_governance_config


class Rule(ABC):
    rule_id: str
    name: str
    severity: str

    @abstractmethod
    def evaluate(self, repository: dict, policies: list[dict]) -> dict:
        pass

    def config(self):
        config = get_governance_config()
        return next((rule for rule in config.rules if rule.id == self.rule_id), None)

    def finding(self, repository: dict, status: str, description: str, recommendation: str) -> dict:
        config = get_governance_config()
        rule_config = next((rule for rule in config.rules if rule.id == self.rule_id), None)
        severity = rule_config.severity.value if rule_config else self.severity
        rule_config = self.config()
        name = rule_config.name if rule_config else self.name
        severity = rule_config.severity.value.lower() if rule_config else self.severity
        return {
            "rule_id": self.rule_id,
            "rule_name": name,
            "repository_name": repository.get("name", "Unknown repository"),
            "status": status,
            "severity": severity,
            "title": name,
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
        config = get_governance_config()
        required = config.minimum_reviewer_count
        creator_votes_allowed = config.creator_vote_counts_allowed
        enabled = [p for p in policies if p.get("is_enabled") and p.get("type", "").lower().replace(" ", "") in {"minimumapprovercount", "minimumreviewers", "requiredreviewer"}]
        if not enabled:
            return self.finding(repository, "FAIL", "No enabled minimum reviewer policy was found.", f"Configure at least {required} required reviewer(s) for pull requests.")
        minimum = max((p.get("settings", {}).get("minimumApproverCount", p.get("settings", {}).get("minimumReviewerCount", 0)) for p in enabled), default=0)
        creator_votes = any(p.get("settings", {}).get("creatorVoteCounts") is True for p in enabled)
        if minimum >= required and (creator_votes_allowed or not creator_votes):
            return self.finding(repository, "PASS", f"The minimum reviewer count is {minimum}; creator vote counting is {'allowed' if creator_votes_allowed else 'not counted'}.", "Maintain the configured pull-request reviewer requirement.")
        if minimum < required:
            return self.finding(repository, "FAIL", f"The effective minimum reviewer count is {minimum}; at least {required} is required.", f"Set the minimum reviewer count to at least {required}.")
        return self.finding(repository, "FAIL", "The pull-request policy allows the creator's vote to count.", "Disable creator vote counting so at least one external reviewer is required.")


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
            return self.finding(repository, "NEEDS_REVIEW", "Policy bypass and force-push configuration could not be retrieved.", "Verify branch policy and permissions access, then retry.")
        for policy in policies:
            settings = policy.get("settings") or {}
            unrestricted = settings.get("allowBypass") is True or settings.get("allowForcePush") is True or settings.get("forcePushAllowed") is True
            if unrestricted:
                return self.finding(repository, "FAIL", "Force push or policy bypass is permitted.", "Restrict force pushes and require review before bypassing branch protections.")
            restriction_fields = ("allowBypass", "allowForcePush", "forcePushAllowed")
            if any(field in settings for field in restriction_fields):
                return self.finding(repository, "PASS", "Force push and policy bypass restrictions are explicitly configured.", "Periodically review branch permissions and bypass identities.")
        return self.finding(repository, "NEEDS_REVIEW", "Force push and policy bypass restrictions could not be verified from policy configuration.", "Verify Azure DevOps permissions and enforce restricted force push and bypass access.")


RULES: list[Rule] = [MainBranchRule(), BranchProtectionRule(), MinimumApproverRule(), BuildValidationRule(), PolicyBypassRule()]
