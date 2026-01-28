"""
HIPAA-compliant audit logging.

Maintains an immutable audit trail of all PHI access and system actions.
This is a regulatory requirement under HIPAA Security Rule § 164.312(b).

IMPORTANT: Audit logs must be:
- Immutable (append-only)
- Timestamped with accurate time
- Include user identification
- Retained for minimum 6 years (HIPAA requirement)
"""

import json
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import structlog

from src.config.constants import AuditAction


class AuditLogger:
    """
    HIPAA-compliant audit logger for tracking PHI access and system actions.

    Writes to both structured log files and the database audit_log table.
    """

    def __init__(
        self,
        log_dir: Path | None = None,
        db_logger: Any | None = None,
        encryption_service: Any | None = None,
    ):
        """
        Initialize the audit logger.

        Args:
            log_dir: Directory for audit log files. If None, only logs to database.
            db_logger: Database audit log writer (injected to avoid circular imports).
            encryption_service: For encrypting sensitive details in logs.
        """
        self.log_dir = log_dir
        self.db_logger = db_logger
        self.encryption_service = encryption_service
        self._current_user: str | None = None
        self._session_id: str | None = None

        # Setup structured logger for audit events
        self._logger = structlog.get_logger("audit")

        if log_dir:
            log_dir.mkdir(parents=True, exist_ok=True)

    def set_user_context(self, user_id: str, session_id: str | None = None) -> None:
        """
        Set the current user context for audit logging.

        Should be called after user authentication.

        Args:
            user_id: Unique identifier for the current user.
            session_id: Optional session identifier.
        """
        self._current_user = user_id
        self._session_id = session_id or str(uuid.uuid4())

    def clear_user_context(self) -> None:
        """Clear user context on logout."""
        self._current_user = None
        self._session_id = None

    def log(
        self,
        action: AuditAction,
        resource_type: str | None = None,
        resource_id: str | None = None,
        details: dict[str, Any] | None = None,
        success: bool = True,
        ip_address: str | None = None,
    ) -> str:
        """
        Log an auditable action.

        Args:
            action: Type of action being performed.
            resource_type: Type of resource being accessed (e.g., "patient", "verification").
            resource_id: Unique identifier of the resource.
            details: Additional context (will be encrypted if contains PHI).
            success: Whether the action succeeded.
            ip_address: Client IP address if available.

        Returns:
            Audit log entry ID.
        """
        entry_id = str(uuid.uuid4())
        timestamp = datetime.now(timezone.utc)

        # Build audit entry
        entry = {
            "id": entry_id,
            "timestamp": timestamp.isoformat(),
            "user_id": self._current_user or "system",
            "session_id": self._session_id,
            "action": action.value,
            "resource_type": resource_type,
            "resource_id": resource_id,
            "success": success,
            "ip_address": ip_address,
        }

        # Log to structured logger
        self._logger.info(
            "audit_event",
            **entry,
            has_details=details is not None,
        )

        # Write to file if configured
        if self.log_dir:
            self._write_to_file(entry, details, timestamp)

        # Write to database if configured
        if self.db_logger:
            encrypted_details = None
            if details and self.encryption_service:
                encrypted_details = self.encryption_service.encrypt(json.dumps(details))
            elif details:
                encrypted_details = json.dumps(details).encode("utf-8")

            self.db_logger.write(
                entry_id=entry_id,
                timestamp=timestamp,
                user_id=entry["user_id"],
                action=action.value,
                resource_type=resource_type,
                resource_id=resource_id,
                ip_address=ip_address,
                details_encrypted=encrypted_details,
                success=success,
            )

        return entry_id

    def _write_to_file(
        self,
        entry: dict[str, Any],
        details: dict[str, Any] | None,
        timestamp: datetime,
    ) -> None:
        """
        Write audit entry to daily log file.

        Uses append-only mode for immutability.
        """
        # Daily log file
        date_str = timestamp.strftime("%Y-%m-%d")
        log_file = self.log_dir / f"audit_{date_str}.jsonl"

        # Add details to entry for file logging (encrypted separately in DB)
        file_entry = {**entry}
        if details:
            # Redact potentially sensitive fields for file logging
            file_entry["details_summary"] = self._redact_sensitive(details)

        # Append to file (creates if doesn't exist)
        with open(log_file, "a", encoding="utf-8") as f:
            f.write(json.dumps(file_entry) + "\n")

    def _redact_sensitive(self, details: dict[str, Any]) -> dict[str, Any]:
        """
        Redact sensitive fields from details for file logging.

        The full details are encrypted in the database; file logs get redacted version.
        """
        sensitive_fields = {
            "ssn",
            "social_security",
            "dob",
            "date_of_birth",
            "subscriber_id",
            "member_id",
            "password",
            "token",
        }

        redacted = {}
        for key, value in details.items():
            if any(sf in key.lower() for sf in sensitive_fields):
                redacted[key] = "[REDACTED]"
            elif isinstance(value, dict):
                redacted[key] = self._redact_sensitive(value)
            else:
                redacted[key] = value

        return redacted

    # =========================================================================
    # Convenience methods for common audit actions
    # =========================================================================

    def log_login(self, user_id: str, success: bool, ip_address: str | None = None) -> str:
        """Log a login attempt."""
        return self.log(
            action=AuditAction.LOGIN,
            resource_type="user",
            resource_id=user_id,
            success=success,
            ip_address=ip_address,
        )

    def log_logout(self) -> str:
        """Log a logout."""
        return self.log(
            action=AuditAction.LOGOUT,
            resource_type="user",
            resource_id=self._current_user,
        )

    def log_patient_view(self, patient_id: str) -> str:
        """Log viewing patient information."""
        return self.log(
            action=AuditAction.VIEW_PATIENT,
            resource_type="patient",
            resource_id=patient_id,
        )

    def log_verification(
        self,
        patient_id: str,
        payer_name: str,
        source: str,
        success: bool,
    ) -> str:
        """Log a verification attempt."""
        return self.log(
            action=AuditAction.VERIFY_ELIGIBILITY,
            resource_type="verification",
            resource_id=patient_id,
            details={
                "payer": payer_name,
                "source": source,
            },
            success=success,
        )

    def log_export(self, export_type: str, record_count: int) -> str:
        """Log data export."""
        return self.log(
            action=AuditAction.EXPORT_DATA,
            resource_type="export",
            details={
                "export_type": export_type,
                "record_count": record_count,
            },
        )

    def log_scrape(self, payer_name: str, success: bool, error: str | None = None) -> str:
        """Log portal scraping attempt."""
        return self.log(
            action=AuditAction.SCRAPE_PORTAL,
            resource_type="payer_portal",
            resource_id=payer_name,
            details={"error": error} if error else None,
            success=success,
        )
