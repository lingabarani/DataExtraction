"""Exercise the V2 repository against real PostgreSQL migrations 024 and 025.

Opt in with V2_TEST_POSTGRES_DSN pointing to a disposable test database.
The fixture rolls back its DDL and DML; it must never target production.
"""
from contextlib import contextmanager
from dataclasses import replace
from datetime import datetime, timedelta, timezone
import os
from pathlib import Path
from uuid import uuid4

import pytest

from packages.enterprise_v2.models import Observation
from packages.enterprise_v2.policy import ValidationPolicy
from packages.enterprise_v2.stages import execute_stages

MIGRATIONS = Path(__file__).resolve().parents[3] / "packages" / "infrastructure" / "migrations"


@pytest.fixture
def postgres_repository(monkeypatch):
    dsn = os.getenv("V2_TEST_POSTGRES_DSN")
    if not dsn:
        pytest.skip("Set V2_TEST_POSTGRES_DSN to a disposable PostgreSQL database")
    import psycopg2
    from psycopg2.extras import RealDictCursor

    from packages.enterprise_v2 import repository

    connection = psycopg2.connect(dsn)
    try:
        with connection.cursor() as cur:
            # Avoid accidental execution in a database that already holds V2 data.
            cur.execute("SELECT to_regnamespace('enterprise_v2')")
            if cur.fetchone()[0] is not None:
                pytest.fail("Use a fresh disposable database without enterprise_v2")
            for name in (
                "024_v2_observation_master_search.sql",
                "025_v2_company_observation_order.sql",
            ):
                cur.execute((MIGRATIONS / name).read_text(encoding="utf-8"))

        @contextmanager
        def transaction(dict_cursor=False):
            with connection.cursor(cursor_factory=RealDictCursor if dict_cursor else None) as cur:
                yield connection, cur

        monkeypatch.setattr(repository, "DATABASE_TYPE", "postgresql")
        monkeypatch.setattr(repository, "get_db_cursor", transaction)
        yield repository
    finally:
        connection.rollback()
        connection.close()


def _sample(**changes):
    now = datetime.now(timezone.utc)
    return replace(
        Observation(
            source_id="test-registry", external_id="company-1",
            company_name="Example Clinic", country="US", domain="example.org",
            industry="Healthcare", evidence={"source_url": "https://example.org"},
            collected_at=now,
        ),
        **changes,
    )


def _process(tenant, observation, policy=None):
    return execute_stages(
        tenant, observation, policy=policy or ValidationPolicy(),
        as_of=datetime.now(timezone.utc),
    )


def test_newer_observation_wins_and_replay_is_idempotent(postgres_repository):
    repo = postgres_repository
    tenant = uuid4().hex
    newer = _sample(industry="New classification")
    older = replace(newer, collected_at=newer.collected_at - timedelta(days=1), industry="Old")
    assert repo.publish(_process(tenant, older))["status"] == "published"
    assert repo.publish(_process(tenant, newer))["status"] == "published"
    before = repo.search(tenant, "Example")[0]
    assert repo.publish(_process(tenant, older))["status"] == "ignored_stale"
    assert repo.publish(_process(tenant, newer))["status"] == "ignored_stale"
    after = repo.search(tenant, "Example")[0]
    assert before == after
    assert after["industry"] == "New classification"


def test_rejected_observation_cannot_be_promoted_by_policy_replay(postgres_repository):
    repo = postgres_repository
    tenant = uuid4().hex
    snapshot = _sample(evidence={})
    rejected = _process(tenant, snapshot)
    assert not rejected.accepted
    assert repo.publish(rejected)["status"] == "quarantined"
    relaxed = _process(tenant, snapshot, ValidationPolicy(require_evidence_url=False))
    assert relaxed.accepted
    assert repo.publish(relaxed)["status"] == "quarantined"
    assert repo.search(tenant, "Example") == []


def test_equal_timestamp_does_not_overwrite_approved_state(postgres_repository):
    repo = postgres_repository
    tenant = uuid4().hex
    observation = _sample()
    assert repo.publish(_process(tenant, observation))["status"] == "published"
    conflict = replace(observation, industry="Conflicting value")
    assert repo.publish(_process(tenant, conflict))["status"] == "ignored_stale"
    assert repo.search(tenant, "Example")[0]["industry"] == observation.industry


def test_search_scopes_tenant_and_escapes_wildcards(postgres_repository):
    repo = postgres_repository
    tenant_a, tenant_b = uuid4().hex, uuid4().hex
    for name in ("Literal %_ Clinic", "Other Clinic", "Literal \\ Clinic"):
        repo.publish(_process(tenant_a, _sample(company_name=name, external_id=name)))
    repo.publish(_process(tenant_b, _sample(company_name="Private Clinic")))
    assert repo.search(tenant_a, "Private") == []
    assert repo.search(tenant_b, "Literal") == []
    assert [r["name"] for r in repo.search(tenant_a, "%_")] == ["Literal %_ Clinic"]
    assert [r["name"] for r in repo.search(tenant_a, "\\")] == ["Literal \\ Clinic"]
