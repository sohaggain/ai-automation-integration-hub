"""
Application configuration loaded from environment variables.

All secrets and environment-specific values must come from `.env`
(see `.env.example` for the full list). Never hardcode credentials here.
"""
from functools import lru_cache
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    # App
    app_env: str = "development"
    app_name: str = "ai-automation-integration-hub"
    app_host: str = "0.0.0.0"
    app_port: int = 8000
    log_level: str = "INFO"
    secret_key: str = ""

    # Database
    database_url: str = "postgresql+asyncpg://postgres:postgres@localhost:5432/automation_hub"
    redis_url: str = "redis://localhost:6379/0"

    # Auth
    jwt_secret_key: str = ""
    jwt_algorithm: str = "HS256"
    jwt_expire_minutes: int = 60
    api_key_header_name: str = "X-API-Key"
    internal_api_key: str = ""

    # LLM
    openai_api_key: str = ""
    anthropic_api_key: str = ""
    google_api_key: str = ""
    default_llm_provider: str = "anthropic"
    default_llm_model: str = "claude-sonnet-4-6"

    # Automation platforms
    n8n_base_url: str = "http://localhost:5678"
    n8n_api_key: str = ""
    n8n_webhook_secret: str = ""
    make_api_key: str = ""
    make_webhook_secret: str = ""

    # Integrations (all optional — connectors degrade gracefully if unset)
    slack_bot_token: str = ""
    slack_signing_secret: str = ""
    jira_base_url: str = ""
    jira_email: str = ""
    jira_api_token: str = ""
    asana_access_token: str = ""
    asana_workspace_id: str = ""
    clickup_api_token: str = ""
    clickup_team_id: str = ""
    notion_api_key: str = ""
    notion_database_id: str = ""
    google_client_id: str = ""
    google_client_secret: str = ""
    google_refresh_token: str = ""
    google_calendar_id: str = ""
    hubspot_access_token: str = ""
    gohighlevel_api_key: str = ""
    gohighlevel_location_id: str = ""
    salesforce_client_id: str = ""
    salesforce_client_secret: str = ""
    salesforce_username: str = ""
    salesforce_password: str = ""
    salesforce_security_token: str = ""
    gmail_sender_address: str = ""
    twilio_account_sid: str = ""
    twilio_auth_token: str = ""
    twilio_whatsapp_from: str = ""
    stripe_secret_key: str = ""
    stripe_webhook_secret: str = ""
    shopify_store_domain: str = ""
    shopify_admin_api_token: str = ""
    shopify_webhook_secret: str = ""

    # Rate limiting / observability
    rate_limit_per_minute: int = 60
    sentry_dsn: str = ""
    otel_exporter_otlp_endpoint: str = ""


@lru_cache
def get_settings() -> Settings:
    return Settings()
