from pydantic_settings import BaseSettings
from functools import lru_cache


class Settings(BaseSettings):
    # API Settings
    api_secret_key: str = "change-this-to-random-secret-key-min-32-chars"
    api_host: str = "0.0.0.0"
    api_port: int = 8000
    api_debug: bool = False

    # Database
    database_url: str = "postgresql://user:password@localhost:5432/linkedin_outreach"

    # LinkedIn Credentials
    linkedin_email: str = ""
    linkedin_password: str = ""

    # Rate Limiting
    max_connections_per_day: int = 20
    max_messages_per_day: int = 50
    max_profile_views_per_day: int = 100
    min_delay_seconds: int = 120
    max_delay_seconds: int = 300

    # Browser Automation
    headless_browser: bool = True
    browser_timeout: int = 30000
    session_cookie_lifetime: int = 86400

    # AI/LLM (Optional)
    openai_api_key: str = ""
    anthropic_api_key: str = ""

    # Notifications (Optional)
    slack_webhook_url: str = ""
    smtp_host: str = ""
    smtp_port: int = 587
    smtp_user: str = ""
    smtp_password: str = ""

    # Proxy (Optional)
    proxy_enabled: bool = False
    proxy_host: str = ""
    proxy_port: str = ""
    proxy_username: str = ""
    proxy_password: str = ""

    class Config:
        env_file = ".env"
        case_sensitive = False


@lru_cache()
def get_settings() -> Settings:
    return Settings()
