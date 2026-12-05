"""Validated runtime configuration."""

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    x_bearer_token: str = ""
    x_access_token: str = ""
    x_refresh_token: str = ""
    x_client_id: str = ""
    x_client_secret: str = ""
    x_reply_publish_enabled: bool = False
    x_reply_freshness_minutes: int = Field(default=10, ge=1, le=60)
    x_reply_schedule_minutes: int = Field(default=15, ge=5, le=60)
    x_reply_max_candidates_per_run: int = Field(default=30, ge=1, le=100)
    x_reply_max_replies_per_run: int = Field(default=1, ge=1, le=1)
    x_reply_language: str = "en"
    x_reply_database_path: str = "./data/x_reply.sqlite3"
    x_reply_discovery_state_file: str = "./data/discovery_state.json"
    x_reply_oauth_state_file: str = "./data/oauth_refresh_state.enc"
    llm_api_key: str = ""
    llm_model: str = ""
    llm_base_url: str = "https://api.openai.com/v1"
    x_ai_reply_approved: bool = False

    @property
    def can_search(self) -> bool:
        return bool(self.x_bearer_token)

    @property
    def can_refresh_user_token(self) -> bool:
        return bool(self.x_client_id and self.x_client_secret and self.x_refresh_token)

    @property
    def can_publish(self) -> bool:
        return self.x_reply_publish_enabled and bool(self.x_access_token)
