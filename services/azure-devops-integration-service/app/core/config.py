from functools import lru_cache

from pydantic import field_validator, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "Azure DevOps Integration Service"
    app_mode: str = "mock"
    app_environment: str = "development"
    entra_client_id: str = ""
    entra_client_secret: str = ""
    entra_tenant: str = "organizations"
    entra_redirect_uri: str = "http://localhost:3000/auth/callback"
    entra_azure_devops_scope: str = "https://app.vssps.visualstudio.com/.default"
    public_app_url: str = "http://localhost:3000"
    session_cookie_secure: bool = False
    session_ttl_seconds: int = 2700
    azure_devops_api_timeout_seconds: float = 10.0
    cors_origins: str = "http://localhost:3000,http://127.0.0.1:3000"

    model_config = SettingsConfigDict(env_file=".env", case_sensitive=False, extra="ignore")

    @field_validator("app_mode")
    @classmethod
    def validate_app_mode(cls, value: str) -> str:
        mode = value.strip().lower()
        if mode not in {"mock", "entra"}:
            raise ValueError("APP_MODE must be 'mock' or 'entra'")
        return mode

    @field_validator("azure_devops_api_timeout_seconds")
    @classmethod
    def validate_timeout(cls, value: float) -> float:
        if value <= 0:
            raise ValueError("AZURE_DEVOPS_API_TIMEOUT_SECONDS must be positive")
        return value

    @field_validator("app_environment")
    @classmethod
    def normalize_environment(cls, value: str) -> str:
        return value.strip().lower()

    @field_validator("session_ttl_seconds")
    @classmethod
    def validate_session_ttl(cls, value: int) -> int:
        if not 300 <= value <= 28800:
            raise ValueError("SESSION_TTL_SECONDS must be between 300 and 28800")
        return value

    @property
    def entra_configured(self) -> bool:
        return bool(self.entra_client_id and self.entra_client_secret and self.entra_redirect_uri)

    @model_validator(mode="after")
    def validate_public_deployment(self):
        is_public_https = self.public_app_url.startswith("https://")
        if self.app_environment == "production" or is_public_https:
            if self.app_mode != "entra":
                raise ValueError("APP_MODE must be 'entra' for a production/HTTPS deployment")
            if not self.entra_configured:
                raise ValueError("Entra client ID, secret, and callback URL are required for a production/HTTPS deployment")
            if not self.session_cookie_secure:
                raise ValueError("SESSION_COOKIE_SECURE must be true in production")
            if not self.public_app_url.startswith("https://") or not self.entra_redirect_uri.startswith("https://"):
                raise ValueError("Public app and Entra callback URLs must use HTTPS in production")
        return self

    @property
    def cors_origin_list(self) -> list[str]:
        return [origin.strip() for origin in self.cors_origins.split(",") if origin.strip()]


@lru_cache
def get_settings() -> Settings:
    return Settings()
