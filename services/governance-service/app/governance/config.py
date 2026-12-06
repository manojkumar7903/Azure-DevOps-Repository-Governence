import json
from enum import Enum
from pathlib import Path
from typing import Any

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator


class Severity(str, Enum):
    CRITICAL = "CRITICAL"
    HIGH = "HIGH"
    MEDIUM = "MEDIUM"
    LOW = "LOW"


class GovernanceRuleConfig(BaseModel):
    model_config = ConfigDict(extra="forbid")

    id: str = Field(min_length=1)
    name: str = Field(min_length=1)
    severity: Severity
    enabled: bool


class GovernanceConfig(BaseModel):
    model_config = ConfigDict(extra="forbid", populate_by_name=True)

    version: str = Field(min_length=1)
    weights: dict[str, float] = Field(min_length=1)
    rules: list[GovernanceRuleConfig] = Field(min_length=1)
    minimum_reviewer_count: int = Field(default=1, ge=1, alias="minimumReviewerCount")
    creator_vote_counts_allowed: bool = Field(default=False, alias="creatorVoteCountsAllowed")

    @field_validator("weights")
    @classmethod
    def validate_weights(cls, weights: dict[str, float]) -> dict[str, float]:
        if any(weight < 0 for weight in weights.values()):
            raise ValueError("weights must be non-negative")
        return weights

    @model_validator(mode="after")
    def validate_rule_weights(self) -> "GovernanceConfig":
        ids = [rule.id for rule in self.rules]
        if len(ids) != len(set(ids)):
            raise ValueError("rule ids must be unique")
        missing = [rule_id for rule_id in ids if rule_id not in self.weights]
        if missing:
            raise ValueError(f"missing weights for rules: {', '.join(missing)}")
        return self


_DEFAULT_CONFIG = {
    "version": "1.1",
    "weights": {
        "MAIN_BRANCH_EXISTS": 30,
        "BRANCH_PROTECTION": 30,
        "MINIMUM_REVIEWERS": 25,
        "BUILD_VALIDATION": 20,
        "POLICY_BYPASS": 25,
    },
    "rules": [
        {"id": "MAIN_BRANCH_EXISTS", "name": "Default branch exists", "severity": "CRITICAL", "enabled": True},
        {"id": "BRANCH_PROTECTION", "name": "Default branch protection", "severity": "HIGH", "enabled": True},
        {"id": "MINIMUM_REVIEWERS", "name": "Minimum reviewers", "severity": "HIGH", "enabled": True},
        {"id": "BUILD_VALIDATION", "name": "Build validation", "severity": "HIGH", "enabled": True},
        {"id": "POLICY_BYPASS", "name": "Policy bypass permissions", "severity": "MEDIUM", "enabled": True},
    ],
    "minimumReviewerCount": 1,
    "creatorVoteCountsAllowed": False,
}


def get_config_path() -> Path:
    candidates = [
        Path("config/governance-rules.json"),
        Path("/config/governance-rules.json"),
    ]
    workspace = Path(__file__).resolve()
    for parent in workspace.parents:
        candidate = parent / "config" / "governance-rules.json"
        candidates.append(candidate)
    for candidate in candidates:
        if candidate.is_file():
            return candidate.resolve()
    raise FileNotFoundError("governance-rules.json not found")


_config: GovernanceConfig | None = None


def load_governance_config(path: str | Path | None = None) -> GovernanceConfig:
    global _config
    if path is None:
        try:
            path = get_config_path()
        except FileNotFoundError:
            _config = GovernanceConfig.model_validate(_DEFAULT_CONFIG)
            return _config
    with Path(path).open("r", encoding="utf-8") as file:
        data: Any = json.load(file)
    _config = GovernanceConfig.model_validate(data)
    return _config


def get_governance_config() -> GovernanceConfig:
    if _config is None:
        return load_governance_config()
    return _config


def reset_governance_config() -> None:
    global _config
    _config = None
