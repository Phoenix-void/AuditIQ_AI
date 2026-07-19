import os
from unittest.mock import patch

from app.config import Settings


def test_supabase_config_loads_from_environment() -> None:
    with patch.dict(
        os.environ,
        {
            "DATABASE_URL": "postgresql://test:test@localhost:5432/test",
            "SUPABASE_URL": "https://test.supabase.co",
            "SUPABASE_ANON_KEY": "test-anon-key",
            "SUPABASE_SERVICE_ROLE_KEY": "test-service-key",
        },
    ):
        settings = Settings()
        assert settings.database_url == "postgresql://test:test@localhost:5432/test"
        assert settings.supabase_url == "https://test.supabase.co"
        assert settings.supabase_anon_key == "test-anon-key"
        assert settings.supabase_service_role_key == "test-service-key"


def test_supabase_config_defaults() -> None:
    with patch.dict(os.environ, {}, clear=True):
        settings = Settings()
        assert settings.database_url == "sqlite:///./auditiq.db"
        assert settings.supabase_url == ""
        assert settings.supabase_anon_key == ""
        assert settings.supabase_service_role_key == ""
