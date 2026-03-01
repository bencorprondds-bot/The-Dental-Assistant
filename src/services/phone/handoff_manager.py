"""
Call handoff management — AI to staff warm transfer.

When the AI cannot resolve a call, this module:
1. Builds a context package from the conversation
2. Notifies available staff members (dashboard popup, SMS, audio alert)
3. Manages the warm transfer (three-way bridge → AI drops off)
4. Logs the handoff for quality metrics
"""

from src.config.constants import HandoffReason
from src.core.logging import get_logger

logger = get_logger(__name__)


async def initiate_handoff(call_sid: str, office_id: str) -> dict:
    """
    Initiate a warm handoff from AI to staff.

    Steps:
    1. Build context package from conversation state
    2. Find available staff members who can receive handoffs
    3. Send notifications (multi-channel: dashboard, SMS, phone ring)
    4. Return handoff details

    Returns:
        dict with handoff_id, context summary, notified staff
    """
    from src.services.phone.call_handler import _conversations

    conversation = _conversations.get(call_sid)
    if not conversation:
        logger.error("handoff_no_conversation", call_sid=call_sid)
        return {"error": "No active conversation found for this call"}

    # Build context package
    context_summary = conversation.build_handoff_summary()

    # Determine suggested action based on intent
    suggested_action = _get_suggested_action(conversation.current_intent)

    # TODO: Query StaffModel for available staff in this office
    # TODO: Send notifications via:
    #   - WebSocket push to staff dashboard
    #   - SMS via Twilio to staff phone
    #   - Audio alert at front desk

    handoff_data = {
        "handoff_id": f"handoff_{call_sid}",
        "call_sid": call_sid,
        "office_id": office_id,
        "caller_phone": conversation.from_number,
        "patient_id": conversation.patient_id,
        "patient_name": conversation.patient_name or "Unknown",
        "context_summary": context_summary,
        "suggested_action": suggested_action,
        "intents": [i.value for i in conversation.intents],
        "notified_staff": [],  # TODO: Populate with actual notified staff
    }

    logger.info(
        "handoff_initiated",
        call_sid=call_sid,
        office_id=office_id,
        reason=conversation.current_intent.value if conversation.current_intent else "unknown",
    )

    return handoff_data


async def accept_handoff(call_sid: str, staff_id: str, office_id: str) -> dict:
    """
    Staff member accepts a handoff.

    1. Bridge the call to the staff member's line
    2. AI announces: "I'm connecting you with [name]..."
    3. Three-way bridge → AI drops off
    4. Log acceptance time for metrics
    """
    logger.info(
        "handoff_accepted",
        call_sid=call_sid,
        staff_id=staff_id,
        office_id=office_id,
    )

    # TODO: Use Twilio API to bridge the call
    # TODO: Update CallHandoffModel with accepted_at and staff_id

    return {
        "status": "accepted",
        "call_sid": call_sid,
        "staff_id": staff_id,
    }


def _get_suggested_action(intent) -> str:
    """Generate a suggested action for staff based on the call intent."""
    from src.config.constants import CallIntent

    if intent is None:
        return "Review conversation and assist the patient"

    suggestions = {
        CallIntent.EMERGENCY: "Assess urgency — may need same-day emergency appointment",
        CallIntent.BILLING_QUESTION: "Pull up patient account and review balance",
        CallIntent.INSURANCE_QUESTION: "Verify insurance details with the patient",
        CallIntent.PRESCRIPTION_REFILL: "Review request and forward to doctor for approval",
        CallIntent.POST_OP_QUESTION: "Assess symptoms — may need follow-up appointment",
        CallIntent.SPEAK_TO_STAFF: "Patient requested to speak with a person",
    }

    return suggestions.get(intent, "Assist the patient with their request")
