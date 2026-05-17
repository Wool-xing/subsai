import pytest
from app.config import Settings


class TestSettings:
    def test_default_database_url(self):
        s = Settings()
        assert len(s.database_url) > 0

    def test_env_prefix(self):
        assert "SUBSAI_" in Settings.model_config.get("env_prefix", "")

    def test_jwt_default_expire(self):
        s = Settings()
        assert s.jwt_expire_minutes == 1440

    def test_default_environment(self):
        s = Settings()
        assert s.environment == "development"

    def test_secret_key_not_default_in_production(self):
        """The default secret key should be changed in production. This test is a reminder."""
        s = Settings()
        if s.environment == "production":
            assert s.secret_key != "change-me-in-production"
        # In development, the default is acceptable
        assert len(s.secret_key) > 0

    def test_bill_retention_days_default(self):
        s = Settings()
        assert s.bill_file_retention_days == 7
