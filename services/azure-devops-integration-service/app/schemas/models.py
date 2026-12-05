from pydantic import BaseModel, Field


class Project(BaseModel):
    id: str
    name: str
    description: str | None = None


class Repository(BaseModel):
    id: str
    name: str
    project_id: str
    project_name: str
    default_branch: str | None = None
    is_disabled: bool = False
    web_url: str | None = None


class Policy(BaseModel):
    id: str
    repository_id: str
    type: str
    display_name: str
    is_enabled: bool = True
    is_blocking: bool = True
    settings: dict = Field(default_factory=dict)


class Health(BaseModel):
    status: str
    mode: str
