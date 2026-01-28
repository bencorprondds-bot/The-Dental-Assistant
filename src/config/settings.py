"""
Application settings and configuration management.

Uses Pydantic Settings for type-safe configuration with environment variable support.
"""

from functools import lru_cache
from pathlib import Path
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
    app_name: str = "Dental Insurance Verifier"
    app_version: str = "0.1.0"
    debug: bool = Field(default=False, description="Enable debug mode")
    log_level: Literal["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"] = "INFO"

    # ==========================================================================
    # Database Settings
    # ==========================================================================
    database_path: Path = Field(
        default=Path("data/dental_verifier.db"),
        description="Path to SQLite database file",
    )
    database_encryption_key: SecretStr | None = Field(
        default=None,
        description="Encryption key for database (stored in OS keyring in production)",
    )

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
    browser_user_data_dir: Path = Field(
        default=Path("browser_data"),
        description="Directory for browser session persistence",
    )
    captcha_solver_api_key: SecretStr | None = None
    captcha_solver_provider: Literal["2captcha", "capsolver", "none"] = "none"

    # ==========================================================================
    # Proxy Settings (for cloud deployment)
    # ==========================================================================
    proxy_enabled: bool = False
    proxy_url: str | None = None
    proxy_username: str | None = None
    proxy_password: SecretStr | None = None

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
    # MFA Email Polling Settings
    # ==========================================================================
    mfa_email_enabled: bool = False
    mfa_email_imap_server: str = ""
    mfa_email_username: str = ""
    mfa_email_password: SecretStr | None = None

    # ==========================================================================
    # UI Settings
    # ==========================================================================
    ui_theme: Literal["light", "dark", "system"] = "system"
    ui_font_size: int = 12
    minimize_to_tray: bool = True

    def get_database_path(self) -> Path:
        """Get absolute path to database, creating parent directories if needed."""
        path = self.database_path
        if not path.is_absolute():
            path = Path.cwd() / path
        path.parent.mkdir(parents=True, exist_ok=True)
        return path

    def get_browser_data_dir(self) -> Path:
        """Get absolute path to browser data directory."""
        path = self.browser_user_data_dir
        if not path.is_absolute():
            path = Path.cwd() / path
        path.mkdir(parents=True, exist_ok=True)
        return path


@lru_cache
def get_settings() -> Settings:
    """
    Get cached application settings.

    Uses LRU cache to avoid re-reading environment on every access.
    """
    return Settings()
