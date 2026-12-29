"""Application settings, read from environment variables or .env."""

from functools import lru_cache

from pydantic import SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    entsoe_api_key: SecretStr = SecretStr("")
    default_country: str = "RS"

    postgres_host: str = "localhost"
    postgres_port: int = 5432
    postgres_user: str = "forecasting"
    postgres_password: SecretStr = SecretStr("forecasting")
    postgres_db: str = "forecasting"

    s3_endpoint_url: str | None = None  # unset on AWS
    s3_bucket: str = "electricity-forecasting"
    aws_access_key_id: SecretStr = SecretStr("")
    aws_secret_access_key: SecretStr = SecretStr("")
    aws_default_region: str = "eu-central-1"


@lru_cache
def get_settings() -> Settings:
    return Settings()
