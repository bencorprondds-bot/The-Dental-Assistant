"""
Metrics collection and aggregation.

Every significant action in the platform emits a metric event.
This module collects, aggregates, and stores them for dashboards and alerting.
"""

from datetime import datetime, timezone

from src.core.logging import get_logger

logger = get_logger(__name__)


class MetricsCollector:
    """
    Centralized metrics collection.

    In production, backed by Redis for real-time counters
    and PostgreSQL for persistent time-series storage.
    """

    def __init__(self):
        # In-memory counters (production: Redis)
        self._counters: dict[str, float] = {}

    async def record(
        self,
        office_id: str,
        metric_name: str,
        value: float,
        unit: str | None = None,
        dimension: str | None = None,
    ) -> None:
        """
        Record a metric data point.

        Args:
            office_id: Office this metric belongs to
            metric_name: e.g., "phone.calls.total", "phone.ai_resolution_rate"
            value: Metric value
            unit: Optional unit (percent, seconds, count)
            dimension: Optional dimension for grouping (e.g., intent type)
        """
        key = f"{office_id}:{metric_name}"
        if dimension:
            key += f":{dimension}"

        self._counters[key] = self._counters.get(key, 0) + value

        # TODO: Persist to BenchmarkMetricModel
        # TODO: Check against thresholds for alerting

        logger.debug(
            "metric_recorded",
            office_id=office_id,
            metric=metric_name,
            value=value,
        )

    async def increment(
        self,
        office_id: str,
        metric_name: str,
        dimension: str | None = None,
    ) -> None:
        """Increment a counter metric by 1."""
        await self.record(office_id, metric_name, 1.0, "count", dimension)

    async def get_summary(self, office_id: str) -> dict:
        """
        Get aggregated metric summary for an office.

        Returns current values of all tracked metrics.
        """
        prefix = f"{office_id}:"
        metrics = {}
        for key, value in self._counters.items():
            if key.startswith(prefix):
                metric_name = key[len(prefix):]
                metrics[metric_name] = value
        return metrics


# Module-specific metric recording helpers

async def record_call_metric(collector: MetricsCollector, office_id: str, event: str, **kwargs):
    """Record a phone system metric."""
    metric_map = {
        "call_answered": "phone.calls.answered",
        "call_ai_resolved": "phone.calls.ai_resolved",
        "call_handoff": "phone.calls.handoff",
        "call_abandoned": "phone.calls.abandoned",
    }
    if event in metric_map:
        await collector.increment(office_id, metric_map[event])


async def record_scheduling_metric(collector: MetricsCollector, office_id: str, event: str, **kwargs):
    """Record a scheduling metric."""
    metric_map = {
        "appointment_booked": "scheduling.appointments.booked",
        "appointment_cancelled": "scheduling.appointments.cancelled",
        "appointment_no_show": "scheduling.appointments.no_show",
        "appointment_completed": "scheduling.appointments.completed",
        "waitlist_filled": "scheduling.waitlist.filled",
    }
    if event in metric_map:
        await collector.increment(office_id, metric_map[event], dimension=kwargs.get("source"))
