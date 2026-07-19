from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_env: str = "development"
    api_prefix: str = "/api/v1"
    project_name: str = "AuditIQ"
    app_base_url: str = "http://localhost:5173"
    database_url: str = "sqlite:///./auditiq.db"
    redis_url: str = "redis://localhost:6379/0"
    supabase_url: str = ""
    supabase_anon_key: str = ""
    supabase_service_role_key: str = ""

    # AI provider configuration
    openai_api_key: str = ""
    gemini_api_key: str = ""
    ai_primary_provider: str = "openai"
    ai_fallback_provider: str = "gemini"
    # When true (or when no provider API keys are configured), the AI pipeline
    # returns a deterministic mock analysis instead of calling a real provider.
    # Useful for local development, demos, and end-to-end tests.
    ai_mock_mode: bool = False
    ai_model_primary: str = "gpt-4o-mini"
    ai_model_fallback: str = "gemini-1.5-flash"
    ai_request_timeout_seconds: int = 60
    ai_max_retries: int = 3

    # Rate limiting thresholds (requests per window)
    rate_limit_free_requests: int = 60
    rate_limit_free_window_seconds: int = 60
    rate_limit_pro_requests: int = 600
    rate_limit_pro_window_seconds: int = 60
    rate_limit_enterprise_requests: int = 3000
    rate_limit_enterprise_window_seconds: int = 60

    # Email / SMTP configuration
    smtp_host: str = ""
    smtp_port: int = 587
    smtp_user: str = ""
    smtp_password: str = ""
    smtp_from: str = "noreply@auditiq.com"

    # Stripe billing configuration
    stripe_secret_key: str = ""
    stripe_webhook_secret: str = ""
    stripe_price_pro: str = ""
    stripe_price_enterprise: str = ""

    # Observability: PostHog (product analytics) and Sentry (error monitoring)
    posthog_api_key: str = ""
    posthog_host: str = "https://us.i.posthog.com"
    sentry_dsn: str = ""

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", case_sensitive=False)


settings = Settings()
