import secrets
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    database_url: str = "sqlite+aiosqlite:///./demo.db"
    redis_url: str = "redis://localhost:6380/0"
    secret_key: str = ""
    jwt_algorithm: str = "HS256"
    jwt_expire_minutes: int = 15
    refresh_token_expire_days: int = 7
    anthropic_api_key: str = ""
    dashscope_api_key: str = ""
    aliyun_oss_endpoint: str = ""
    aliyun_oss_bucket: str = ""
    aliyun_oss_access_key: str = ""
    aliyun_oss_secret_key: str = ""
    bill_file_retention_days: int = 7
    redis_password: str = ""
    environment: str = "development"

    demo_phone: str = "13800000000"
    demo_password: str = secrets.token_urlsafe(12)

    model_config = {"env_prefix": "SUBSAI_", "env_file": ".env"}


settings = Settings()
