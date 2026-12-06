import json
from datetime import datetime

from pydantic import BaseModel, ConfigDict, field_validator


class RepositoryRead(BaseModel):
    id: str
    name: str
    project_id: str
    project_name: str
    default_branch: str | None = None
    is_disabled: bool = False
    web_url: str | None = None
    updated_at: datetime | None = None


class FindingRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    rule_id: str
    rule_name: str
    repository_name: str
    status: str
    severity: str
    title: str
    description: str
    recommendation: str
    weight: float | None = None
    contribution: float | None = None


class AssessmentRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    repository_id: str
    score: float
    grade: str
    status: str
    assessed_at: datetime
    policy_count: int
    evaluated_rules: int = 0
    passed_rules: int = 0
    failed_rules: int = 0
    rules_requiring_review: int = 0
    provisional: bool = False
    rule_config_version: str | None = None
    applied_weights: dict | str | None = None
    rule_contributions: dict | str | list | None = None
    total_applicable_weight: float | None = None
    earned_weight: float | None = None
    methodology: str | None = None
    explanation: str | None = None
    findings: list[FindingRead] = []

    @field_validator("applied_weights", "rule_contributions", mode="before")
    @classmethod
    def parse_json_snapshot(cls, value):
        if isinstance(value, str):
            try:
                return json.loads(value)
            except json.JSONDecodeError:
                return value
        return value


class Health(BaseModel):
    status: str
    database: str
