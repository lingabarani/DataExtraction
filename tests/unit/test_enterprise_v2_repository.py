"""Persistence-boundary tests that do not require a live database."""

from dataclasses import replace
from datetime import datetime, timezone

import pytest

from packages.enterprise_v2 import repository
from packages.enterprise_v2.models import Observation
from packages.enterprise_v2.stages import execute_stages


def valid_result():
    observation = Observation(
        source_id="registry",
        external_id="company-1",
        company_name="Example Company",
        country="US",
        domain="example.org",
        evidence={"source_url": "https://example.org"},
        collected_at=datetime(2026, 12, 9, tzinfo=timezone.utc),
    )
    return execute_stages(
        "tenant-a",
        observation,
        as_of=datetime(2026, 12, 9, tzinfo=timezone.utc),
    )


def test_publish_rejects_invalid_result_before_database_access(monkeypatch):
    monkeypatch.setattr(repository, "DATABASE_TYPE", "sqlite")
    result = valid_result()

    with pytest.raises(ValueError, match="Tenant"):
        repository.publish(replace(result, tenant_id=" "))
    with pytest.raises(ValueError, match="company identity"):
        repository.publish(replace(result, company_id="not-a-hash"))
    with pytest.raises(ValueError, match="content hash"):
        repository.publish(replace(result, content_hash="not-a-hash"))


def test_empty_search_does_not_acquire_database(monkeypatch):
    monkeypatch.setattr(repository, "DATABASE_TYPE", "sqlite")
    assert repository.search("tenant-a", "   ") == []


def test_search_rejects_missing_tenant_before_database_access(monkeypatch):
    monkeypatch.setattr(repository, "DATABASE_TYPE", "sqlite")
    with pytest.raises(ValueError, match="Tenant"):
        repository.search(" ", "Example")


def test_literal_search_pattern_escapes_all_like_metacharacters():
    assert repository._literal_search_pattern("50%_\\") == r"%50\%\_\\%"
