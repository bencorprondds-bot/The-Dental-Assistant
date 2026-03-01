"""
Phone system endpoints — Twilio webhooks and call management.

Handles inbound calls via Twilio, routes through the AI voice pipeline,
and manages staff handoffs.
"""

from fastapi import APIRouter, Form, Header, HTTPException, Request
from pydantic import BaseModel

router = APIRouter()


class CallStatus(BaseModel):
    call_sid: str
    status: str
    duration: int | None = None
    direction: str
    from_number: str
    to_number: str
    ai_resolved: bool
    intent: str | None = None
    handoff_to: str | None = None


# ===========================================================================
# Twilio Webhook Endpoints
# ===========================================================================


@router.post("/inbound")
async def handle_inbound_call(
    request: Request,
    CallSid: str = Form(...),
    From: str = Form(...),
    To: str = Form(...),
    CallStatus: str = Form(default="ringing"),
):
    """
    Twilio webhook for inbound calls.

    This is the entry point for all incoming phone calls. The AI voice pipeline:
    1. Greets the caller with the office-specific greeting
    2. Classifies intent (scheduling, insurance question, emergency, etc.)
    3. Handles autonomously if possible (80-90% of calls)
    4. Escalates to staff with full context if needed

    Returns TwiML response to control call flow.
    """
    from src.services.phone.call_handler import handle_inbound

    # Resolve which office this phone number belongs to
    # TODO: Look up office by Twilio phone number

    twiml_response = await handle_inbound(
        call_sid=CallSid,
        from_number=From,
        to_number=To,
    )

    return twiml_response


@router.post("/gather")
async def handle_speech_input(
    request: Request,
    CallSid: str = Form(...),
    SpeechResult: str = Form(default=""),
    Confidence: float = Form(default=0.0),
):
    """
    Twilio webhook for speech recognition results.

    Called when the caller speaks during a <Gather> verb.
    Routes speech through Claude for intent classification and response generation.
    """
    from src.services.phone.call_handler import handle_speech

    twiml_response = await handle_speech(
        call_sid=CallSid,
        speech_text=SpeechResult,
        confidence=Confidence,
    )

    return twiml_response


@router.post("/status-callback")
async def call_status_callback(
    CallSid: str = Form(...),
    CallStatus: str = Form(...),
    CallDuration: int = Form(default=0),
):
    """Twilio status callback — logs call completion for metrics."""
    from src.services.phone.call_handler import handle_call_complete

    await handle_call_complete(
        call_sid=CallSid,
        status=CallStatus,
        duration=CallDuration,
    )

    return {"status": "received"}


# ===========================================================================
# Staff Handoff Endpoints
# ===========================================================================


@router.post("/handoff/{call_sid}")
async def initiate_handoff(
    call_sid: str,
    x_office_id: str = Header(...),
):
    """
    Initiate a warm handoff from AI to staff.

    Builds the context package and notifies available staff members.
    """
    from src.services.phone.handoff_manager import initiate_handoff as do_handoff

    result = await do_handoff(call_sid=call_sid, office_id=x_office_id)
    return result


@router.post("/handoff/{call_sid}/accept")
async def accept_handoff(
    call_sid: str,
    staff_id: str,
    x_office_id: str = Header(...),
):
    """Staff member accepts a handoff — bridges the call to their line."""
    from src.services.phone.handoff_manager import accept_handoff as do_accept

    result = await do_accept(
        call_sid=call_sid, staff_id=staff_id, office_id=x_office_id
    )
    return result


# ===========================================================================
# Call History & Analytics
# ===========================================================================


@router.get("/calls")
async def list_calls(
    x_office_id: str = Header(...),
    page: int = 1,
    page_size: int = 50,
):
    """List call records for an office with AI handling details."""
    return {"calls": [], "total": 0, "page": page}


@router.get("/calls/{call_sid}")
async def get_call_details(
    call_sid: str,
    x_office_id: str = Header(...),
):
    """Get detailed call record including transcript and AI conversation log."""
    raise HTTPException(status_code=501, detail="Call detail retrieval not yet implemented.")


@router.get("/metrics")
async def get_phone_metrics(
    x_office_id: str = Header(...),
):
    """
    Get phone system performance metrics.

    Returns: AI resolution rate, avg handle time, handoff rate, satisfaction scores.
    """
    return {
        "office_id": x_office_id,
        "metrics": {
            "total_calls": 0,
            "ai_resolved": 0,
            "ai_resolution_rate": 0.0,
            "avg_handle_time_seconds": 0,
            "handoff_rate": 0.0,
            "avg_satisfaction": 0.0,
        },
    }
