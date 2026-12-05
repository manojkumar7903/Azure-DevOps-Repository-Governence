from datetime import datetime
from pydantic import BaseModel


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
    id: int
    rule_id: str
    rule_name: str
    repository_name: str
    status: str
    severity: str
    title: str
    description: str
    recommendation: str


class AssessmentRead(BaseModel):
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
    findings: list[FindingRead] = []


class Health(BaseModel):
    status: str
    database: str
