from __future__ import annotations

from datetime import datetime, timezone
from typing import Any

from sqlalchemy.orm import Session

from .evaluators import dashboard_metrics
from .schemas import RegressionResult


DEFAULT_THRESHOLDS: dict[str, Any] = {
    "max_failure_rate": 0.25,
    "min_win_rate_baseline": 0.45,
    "max_p95_latency_ms": 3500,
    "max_cost_per_1000": 2.50,
}


def evaluate_regression(db: Session, thresholds: dict[str, Any] | None = None) -> RegressionResult:
    thresholds = {**DEFAULT_THRESHOLDS, **(thresholds or {})}
    metrics = dashboard_metrics(db)
    failures: list[str] = []

    failure_total = sum(metrics.failure_categories.values())
    failure_rate = failure_total / metrics.outputs if metrics.outputs else 1.0
    if failure_rate > float(thresholds["max_failure_rate"]):
        failures.append(
            f"failure_rate={failure_rate:.3f} exceeds {thresholds['max_failure_rate']}"
        )

    if metrics.p95_latency_ms > float(thresholds["max_p95_latency_ms"]):
        failures.append(
            f"p95_latency_ms={metrics.p95_latency_ms:.1f} exceeds "
            f"{thresholds['max_p95_latency_ms']}"
        )

    if metrics.cost_per_1000_examples > float(thresholds["max_cost_per_1000"]):
        failures.append(
            f"cost_per_1000_examples={metrics.cost_per_1000_examples:.4f} exceeds "
            f"{thresholds['max_cost_per_1000']}"
        )

    if metrics.win_rate:
        weakest = min(metrics.win_rate.values())
        if weakest < float(thresholds["min_win_rate_baseline"]):
            failures.append(
                f"minimum_win_rate={weakest:.3f} below {thresholds['min_win_rate_baseline']}"
            )

    return RegressionResult(
        passed=not failures,
        checked_at=datetime.now(timezone.utc),
        thresholds=thresholds,
        metrics=metrics,
        failures=failures,
    )

