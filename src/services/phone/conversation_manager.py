"""
Multi-turn conversation state management.

Tracks the full conversation for a single phone call,
enabling context-aware AI responses and handoff context building.
"""

from dataclasses import dataclass, field
from datetime import datetime, timezone

from src.config.constants import CallIntent


@dataclass
class ConversationMessage:
    """A single message in the conversation."""

    role: str  # "caller" or "assistant"
    content: str
    timestamp: datetime = field(default_factory=lambda: datetime.now(timezone.utc))


class ConversationManager:
    """
    Manages multi-turn conversation state for a single phone call.

    Stores messages, tracks intents, and builds context for handoffs.
    """

    def __init__(self, call_sid: str, office_id: str, from_number: str):
        self.call_sid = call_sid
        self.office_id = office_id
        self.from_number = from_number
        self.messages: list[dict] = []
        self.intents: list[CallIntent] = []
        self.current_intent: CallIntent | None = None
        self.patient_id: str | None = None
        self.patient_name: str | None = None
        self.started_at = datetime.now(timezone.utc)

    def add_message(self, role: str, content: str) -> None:
        """Add a message to the conversation history."""
        self.messages.append({
            "role": role,
            "content": content,
            "timestamp": datetime.now(timezone.utc).isoformat(),
        })

    def set_current_intent(self, intent_result: "IntentResult") -> None:
        """Update the current detected intent."""
        self.current_intent = intent_result.intent
        if intent_result.intent not in self.intents:
            self.intents.append(intent_result.intent)

    def get_context(self) -> dict:
        """Get conversation context for intent classification and AI response."""
        return {
            "call_sid": self.call_sid,
            "office_id": self.office_id,
            "from_number": self.from_number,
            "patient_id": self.patient_id,
            "patient_name": self.patient_name,
            "message_count": len(self.messages),
            "intents_detected": [i.value for i in self.intents],
            "current_intent": self.current_intent.value if self.current_intent else None,
        }

    def build_handoff_summary(self) -> str:
        """
        Build a structured context summary for staff handoff.

        This is what appears on the staff member's screen when they receive a handoff.
        """
        # Summarize the conversation
        caller_messages = [m["content"] for m in self.messages if m["role"] == "caller"]
        conversation_points = []
        for msg in caller_messages:
            # Truncate long messages
            if len(msg) > 200:
                msg = msg[:200] + "..."
            conversation_points.append(f"  - Patient said: \"{msg}\"")

        intents_str = ", ".join(i.value.replace("_", " ").title() for i in self.intents)

        summary = (
            f"Caller: {self.patient_name or 'Unknown'}\n"
            f"Phone: {self.from_number}\n"
            f"Calling about: {intents_str}\n"
            f"\nConversation Summary:\n"
            + "\n".join(conversation_points)
        )

        if self.current_intent:
            summary += f"\n\nPrimary Intent: {self.current_intent.value.replace('_', ' ').title()}"

        return summary
