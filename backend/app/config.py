from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    database_url: str = "postgresql+asyncpg://postgres:postgres@localhost:5433/subsai"
    redis_url: str = "redis://localhost:6380/0"
    secret_key: str = "change-me-in-production"
    jwt_algorithm: str = "HS256"
    jwt_expire_minutes: int = 1440
    anthropic_api_key: str = ""
    dashscope_api_key: str = ""
    aliyun_oss_endpoint: str = ""
    aliyun_oss_bucket: str = ""
    aliyun_oss_access_key: str = ""
    aliyun_oss_secret_key: str = ""
    bill_file_retention_days: int = 7
    environment: str = "development"

    model_config = {"env_prefix": "SUBSAI_", "env_file": ".env"}


settings = Settings()
