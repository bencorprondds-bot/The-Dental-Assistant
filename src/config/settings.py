"""
Application settings and configuration management.

Uses Pydantic Settings for type-safe configuration with environment variable support.
"""

from functools import lru_cache
from typing import Literal

from pydantic import Field, SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """
    Application settings loaded from environment variables and .env files.

    SECURITY NOTE: Sensitive values use SecretStr to prevent accidental logging.
    """

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    # ==========================================================================
    # Application Settings
    # ==========================================================================
    app_name: str = "The Dental Assistant"
    app_version: str = "0.2.0"
    debug: bool = Field(default=False, description="Enable debug mode")
    log_level: Literal["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"] = "INFO"

    # ==========================================================================
    # API Server Settings
    # ==========================================================================
    api_host: str = "0.0.0.0"
    api_port: int = 8000
    api_workers: int = 4
    cors_origins: str = Field(
        default="http://localhost:3000",
        description="Comma-separated list of allowed CORS origins",
    )
    secret_key: SecretStr = Field(
        default=SecretStr("CHANGE-ME-IN-PRODUCTION"),
        description="Secret key for JWT token signing",
    )
    access_token_expire_minutes: int = 60

    # ==========================================================================
    # Database Settings
    # ==========================================================================
    database_url: str = Field(
        default="sqlite+aiosqlite:///data/dental_assistant.db",
        description="Async database URL (PostgreSQL recommended for production)",
    )
    database_encryption_key: SecretStr | None = Field(
        default=None,
        description="Encryption key for database (stored in OS keyring in production)",
    )

    # ==========================================================================
    # Redis Settings
    # ==========================================================================
    redis_url: str = "redis://localhost:6379/0"

    # ==========================================================================
    # Security Settings
    # ==========================================================================
    encryption_algorithm: str = "AES-256-GCM"
    audit_log_enabled: bool = True
    session_timeout_minutes: int = Field(
        default=30,
        description="Auto-logout after inactivity (HIPAA requirement)",
    )

    # ==========================================================================
    # Anthropic Claude Settings
    # ==========================================================================
    anthropic_api_key: SecretStr | None = Field(
        default=None,
        description="Anthropic API key for Claude",
    )
    anthropic_model: str = "claude-sonnet-4-20250514"
    anthropic_max_tokens: int = 4096

    # ==========================================================================
    # Twilio Settings (Telephony)
    # ==========================================================================
    twilio_account_sid: str = ""
    twilio_auth_token: SecretStr | None = None
    twilio_phone_number: str = ""
    twilio_tts_voice: str = "Polly.Joanna"
    twilio_stt_language: str = "en-US"

    # ==========================================================================
    # EDI / Clearinghouse Settings
    # ==========================================================================
    edi_provider: Literal["dentalxchange", "change_healthcare", "mock"] = "mock"
    edi_api_url: str = ""
    edi_api_key: SecretStr | None = None
    edi_timeout_seconds: int = 30
    edi_retry_attempts: int = 3

    # ==========================================================================
    # Browser Automation Settings
    # ==========================================================================
    browser_headless: bool = Field(
        default=True,
        description="Run browser in headless mode",
    )
    browser_timeout_seconds: int = 60

    # ==========================================================================
    # PMS Integration Settings
    # ==========================================================================
    pms_type: Literal["open_dental", "dentrix", "eaglesoft", "none"] = "none"
    pms_host: str = "localhost"
    pms_port: int = 3306
    pms_database: str = ""
    pms_username: str = ""
    pms_password: SecretStr | None = None

    # ==========================================================================
    # Multi-Tenant Settings
    # ==========================================================================
    multi_tenant_enabled: bool = True
    default_office_id: str | None = None


@lru_cache
def get_settings() -> Settings:
    """
    Get cached application settings.

    Uses LRU cache to avoid re-reading environment on every access.
    """
    return Settings()
