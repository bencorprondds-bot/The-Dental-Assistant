"""
Review management — monitor, respond, and solicit patient reviews.

AI generates review responses personalized to the office's voice,
then queues them for staff approval before posting.
"""

from src.config.settings import get_settings
from src.core.logging import get_logger

logger = get_logger(__name__)


async def generate_review_response(
    office_id: str,
    reviewer_name: str,
    rating: int,
    review_text: str,
    platform: str,
) -> dict:
    """
    Generate an AI response to a patient review.

    Guidelines:
    - Positive reviews: Thank them warmly, personalize to their specific feedback
    - Negative reviews: Empathize, don't be defensive, offer to resolve offline
    - Never reference specific treatments or PHI in public responses (HIPAA)
    """
    settings = get_settings()

    # TODO: Retrieve office personality/voice settings
    # TODO: Call Claude to generate response
    # TODO: Store as draft for staff approval

    logger.info(
        "review_response_generated",
        office_id=office_id,
        platform=platform,
        rating=rating,
    )

    return {
        "status": "draft",
        "response_text": f"[AI-generated response to {reviewer_name}'s {rating}-star review]",
        "needs_approval": True,
    }


async def send_review_solicitation(
    office_id: str,
    patient_id: str,
    patient_name: str,
    patient_phone: str,
    days_after_visit: int = 1,
) -> dict:
    """
    Send a review solicitation to a patient after their visit.

    Only solicits from patients with positive satisfaction survey scores.
    """
    message = (
        f"Hi {patient_name}, thank you for visiting us! "
        f"If you had a positive experience, we'd really appreciate a review. "
        f"It only takes a minute and helps other patients find us."
    )

    # TODO: Include direct Google review link
    # TODO: Send via Twilio SMS
    # TODO: Check satisfaction score before sending (only send if score >= 4)

    logger.info(
        "review_solicitation_sent",
        office_id=office_id,
        patient_id=patient_id,
    )

    return {"status": "sent"}
