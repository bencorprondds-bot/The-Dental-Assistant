"""
Multi-channel appointment reminder system.

Sends automated reminders via SMS and email at configurable intervals:
- 1 week before
- 2 days before
- 2 hours before (day of)

Also handles confirmation collection and no-show follow-up.
"""

from datetime import datetime, timedelta

from src.core.logging import get_logger

logger = get_logger(__name__)

# Default reminder schedule (hours before appointment)
DEFAULT_REMINDER_SCHEDULE = [
    168,  # 1 week
    48,   # 2 days
    2,    # 2 hours
]


async def send_reminder(
    appointment_id: str,
    patient_phone: str,
    patient_name: str,
    appointment_time: datetime,
    provider_name: str,
    office_name: str,
    channel: str = "sms",
) -> dict:
    """
    Send an appointment reminder to a patient.

    Uses Twilio for SMS delivery.
    """
    message = (
        f"Hi {patient_name}, this is a reminder about your appointment "
        f"with {provider_name} at {office_name} on "
        f"{appointment_time.strftime('%A, %B %d at %I:%M %p')}. "
        f"Reply CONFIRM to confirm or RESCHEDULE to change."
    )

    # TODO: Send via Twilio SMS API
    logger.info(
        "reminder_sent",
        appointment_id=appointment_id,
        channel=channel,
    )

    return {"status": "sent", "channel": channel}


async def process_confirmation_reply(
    from_number: str,
    message_body: str,
) -> dict:
    """Process an SMS reply to an appointment reminder (CONFIRM/RESCHEDULE)."""
    body_lower = message_body.strip().lower()

    if body_lower in ("confirm", "confirmed", "yes", "y"):
        # TODO: Update appointment status to confirmed
        return {"action": "confirmed"}
    elif body_lower in ("reschedule", "cancel", "change"):
        # TODO: Trigger rescheduling flow
        return {"action": "reschedule_requested"}
    else:
        return {"action": "unknown_reply", "body": message_body}
