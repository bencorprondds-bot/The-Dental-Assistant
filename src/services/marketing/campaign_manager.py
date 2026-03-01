"""
Marketing campaign management — recall, reactivation, and promotional campaigns.

AI generates targeted campaign content based on patient segments
and office marketing goals.
"""

from datetime import datetime

from src.core.logging import get_logger

logger = get_logger(__name__)


async def create_recall_campaign(
    office_id: str,
    months_overdue: int = 6,
) -> dict:
    """
    Create a recall campaign targeting patients overdue for their cleaning/exam.

    Segments patients by how overdue they are and customizes messaging accordingly.
    """
    # TODO: Query patients where last_visit > months_overdue months ago
    # TODO: Generate personalized messages for each segment
    # TODO: Schedule send via Twilio

    logger.info(
        "recall_campaign_created",
        office_id=office_id,
        months_overdue=months_overdue,
    )

    return {
        "campaign_type": "recall",
        "status": "draft",
        "estimated_recipients": 0,
    }


async def create_reactivation_campaign(
    office_id: str,
    months_inactive: int = 18,
) -> dict:
    """
    Create a reactivation campaign targeting patients who haven't visited
    in over 18 months (or custom threshold).
    """
    # TODO: Identify inactive patients
    # TODO: AI-generate win-back messaging

    logger.info(
        "reactivation_campaign_created",
        office_id=office_id,
        months_inactive=months_inactive,
    )

    return {
        "campaign_type": "reactivation",
        "status": "draft",
        "estimated_recipients": 0,
    }
