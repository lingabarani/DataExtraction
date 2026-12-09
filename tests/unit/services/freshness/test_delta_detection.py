"""Regression tests for conservative field-level freshness."""
from datetime import datetime, timedelta, timezone

import pytest

from packages.domain.freshness_engine import DECAY_RATES, FreshnessEngine


NOW = datetime(2026, 1, 1, tzinfo=timezone.utc)


def test_general_verification_does_not_certify_missing_fields():
    result = FreshnessEngine().evaluate_organization_freshness(
        {"last_verified_at": NOW}, now=NOW
    )
    assert result["composite_freshness"] == 0.0
    assert set(result["unknown_dimensions"]) == set(DECAY_RATES)
    assert set(result["overdue_dimensions"]) == set(DECAY_RATES)
    assert result["is_overdue"]


def test_verified_fields_are_scored_independently():
    result = FreshnessEngine().evaluate_organization_freshness(
        {"website_last_verified_at": NOW, "last_verified_at": NOW}, now=NOW
    )
    assert result["dimension_scores"]["website"] == 1.0
    assert result["dimension_scores"]["email"] == 0.0
    assert "website" not in result["unknown_dimensions"]
    assert "email" in result["unknown_dimensions"]


def test_future_timestamp_is_not_fresh():
    assert FreshnessEngine().calculate_decay(
        "website", NOW + timedelta(days=1), NOW
    ) == 0.0


def test_unknown_dimension_is_not_silently_scored():
    with pytest.raises(ValueError, match="Unknown freshness dimension"):
        FreshnessEngine().calculate_decay("unknown", NOW, NOW)


def test_half_life_is_preserved():
    assert FreshnessEngine().calculate_decay(
        "website", NOW - timedelta(days=30), NOW
    ) == 0.5
