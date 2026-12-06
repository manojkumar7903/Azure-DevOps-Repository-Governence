from functools import lru_cache

from pydantic import field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "Azure DevOps Integration Service"
    app_mode: str = "mock"
    azure_devops_org_url: str = ""
    azure_devops_project: str = ""
    azure_devops_pat: str = ""
    azure_devops_api_timeout_seconds: float = 10.0
    cors_origins: str = "http://localhost:3000,http://127.0.0.1:3000"

    model_config = SettingsConfigDict(env_file=".env", case_sensitive=False, extra="ignore")

    @field_validator("app_mode")
    @classmethod
    def validate_app_mode(cls, value: str) -> str:
        mode = value.strip().lower()
        if mode not in {"mock", "azure"}:
            raise ValueError("APP_MODE must be 'mock' or 'azure'")
        return mode

    @field_validator("azure_devops_org_url")
    @classmethod
    def validate_org_url(cls, value: str) -> str:
        url = value.strip().rstrip("/")
        if url and not url.startswith("https://"):
            raise ValueError("AZURE_DEVOPS_ORG_URL must use HTTPS")
        return url

    @field_validator("azure_devops_api_timeout_seconds")
    @classmethod
    def validate_timeout(cls, value: float) -> float:
        if value <= 0:
            raise ValueError("AZURE_DEVOPS_API_TIMEOUT_SECONDS must be positive")
        return value

    @property
    def cors_origin_list(self) -> list[str]:
        return [origin.strip() for origin in self.cors_origins.split(",") if origin.strip()]


@lru_cache
def get_settings() -> Settings:
    return Settings()
