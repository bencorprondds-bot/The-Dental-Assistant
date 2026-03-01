"""
Threshold-based alerting system.

Fires alerts when platform metrics cross configured thresholds.
Delivers via dashboard notification, email, and SMS.
"""

from dataclasses import dataclass

from src.core.logging import get_logger

logger = get_logger(__name__)


@dataclass
class AlertThreshold:
    """A configured alert threshold."""

    metric_name: str
    condition: str  # "below", "above"
    threshold_value: float
    severity: str  # "info", "warning", "critical"
    message_template: str


# Default alert thresholds
DEFAULT_THRESHOLDS = [
    AlertThreshold(
        metric_name="phone.ai_resolution_rate",
        condition="below",
        threshold_value=0.75,
        severity="warning",
        message_template="AI call resolution rate dropped to {value:.1%} (threshold: 75%)",
    ),
    AlertThreshold(
        metric_name="phone.calls.answer_rate",
        condition="below",
        threshold_value=0.99,
        severity="critical",
        message_template="Call answer rate dropped to {value:.1%} — calls may be going unanswered",
    ),
    AlertThreshold(
        metric_name="scheduling.no_show_rate",
        condition="above",
        threshold_value=0.15,
        severity="warning",
        message_template="No-show rate increased to {value:.1%} (threshold: 15%)",
    ),
    AlertThreshold(
        metric_name="phone.missed_escalations",
        condition="above",
        threshold_value=0,
        severity="critical",
        message_template="Missed escalation detected — a call that needed staff was not handed off",
    ),
]


async def check_thresholds(office_id: str, metric_name: str, value: float) -> list[dict]:
    """
    Check a metric value against configured thresholds and fire alerts if needed.
    """
    alerts_fired = []

    for threshold in DEFAULT_THRESHOLDS:
        if threshold.metric_name != metric_name:
            continue

        triggered = False
        if threshold.condition == "below" and value < threshold.threshold_value:
            triggered = True
        elif threshold.condition == "above" and value > threshold.threshold_value:
            triggered = True

        if triggered:
            alert = {
                "office_id": office_id,
                "metric_name": metric_name,
                "metric_value": value,
                "threshold_value": threshold.threshold_value,
                "severity": threshold.severity,
                "message": threshold.message_template.format(value=value),
            }
            alerts_fired.append(alert)

            # TODO: Persist to AlertModel
            # TODO: Send notification (dashboard push, email, SMS based on severity)

            logger.warning(
                "alert_fired",
                office_id=office_id,
                severity=threshold.severity,
                metric=metric_name,
                value=value,
                threshold=threshold.threshold_value,
            )

    return alerts_fired
