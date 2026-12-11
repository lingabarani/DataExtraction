"""Pure-core V2 acceptance tests, requiring no database or network."""

from datetime import datetime, timedelta, timezone

import pytest

from packages.enterprise_v2.models import Observation
from packages.enterprise_v2.policy import ValidationPolicy
from packages.enterprise_v2.stages import execute_stages


def sample(**overrides):
    values = {
        "source_id": "registry",
        "external_id": "test-123",
        "company_name": "  Example   Health ",
        "country": "US",
        "domain": "https://example.org",
        "contact_email": "contact@example.org",
        "collected_at": datetime.now(timezone.utc),
        "evidence": {"source_url": "https://example.org"},
    }
    values.update(overrides)
    return Observation(**values)


def test_valid_snapshot_passes_basic_gate():
    result = execute_stages("tenant-a", sample())
    assert result.accepted is True
    assert result.normalized_name == "Example Health"
    assert result.normalized_domain == "example.org"
    assert result.contact_status == "syntax_valid"
    assert len(result.stage_versions) == 7


def test_stale_snapshot_is_quarantined():
    result = execute_stages(
        "tenant-a", sample(collected_at=datetime.now(timezone.utc) - timedelta(days=91))
    )
    assert not result.accepted
    assert "stale_observation" in result.reasons


def test_bad_optional_email_does_not_block_company():
    result = execute_stages("tenant-a", sample(contact_email="invalid"))
    assert result.accepted
    assert result.contact_email is None
    assert result.contact_status == "syntax_invalid"


def test_same_normalized_name_has_stable_id():
    a = execute_stages("tenant-a", sample(company_name="Example Health"))
    b = execute_stages("tenant-a", sample(company_name=" Example    Health "))
    assert a.company_id == b.company_id


def test_missing_source_id_rejected():
    with pytest.raises(ValueError, match="Source"):
        execute_stages("tenant-a", sample(source_id=""))


def test_missing_tenant_id_rejected():
    with pytest.raises(ValueError, match="Tenant"):
        execute_stages("", sample())


def test_naive_timestamp_rejected():
    with pytest.raises(ValueError, match="timezone"):
        execute_stages("tenant-a", sample(collected_at=datetime(2026, 1, 1)))


def test_domain_with_credentials_rejected():
    with pytest.raises(ValueError, match="credentials"):
        execute_stages("tenant-a", sample(domain="https://user:pass@example.org"))


def test_missing_domain_not_published():
    result = execute_stages("tenant-a", sample(domain=None))
    assert not result.accepted
    assert "missing_domain" in result.reasons


def test_freshness_has_reproducible_evaluation_clock():
    fixed_time = datetime(2026, 12, 9, 0, 0, tzinfo=timezone.utc)
    snapshot = sample(collected_at=fixed_time - timedelta(days=30))
    first = execute_stages("tenant-a", snapshot, as_of=fixed_time)
    second = execute_stages("tenant-a", snapshot, as_of=fixed_time)
    assert first == second
    assert first.accepted


def test_naive_evaluation_clock_is_rejected():
    with pytest.raises(ValueError, match="Evaluation timestamp"):
        execute_stages("tenant-a", sample(), as_of=datetime(2026, 12, 9))


def test_any_future_timestamp_receives_no_freshness_credit():
    as_of = datetime(2026, 12, 9, tzinfo=timezone.utc)
    result = execute_stages(
        "tenant-a",
        sample(collected_at=as_of + timedelta(microseconds=1)),
        as_of=as_of,
    )
    assert not result.accepted
    assert "future_observation" in result.reasons



def test_missing_evidence_url_is_quarantined():
    result = execute_stages("tenant-a", sample(evidence={}))
    assert not result.accepted
    assert "missing_source_evidence_url" in result.reasons


def test_freshness_policy_is_configurable():
    as_of = datetime(2026, 12, 9, tzinfo=timezone.utc)
    snapshot = sample(collected_at=as_of - timedelta(days=40))
    assert execute_stages("tenant-a", snapshot, as_of=as_of).accepted
    strict = ValidationPolicy(max_age_days=30)
    result = execute_stages("tenant-a", snapshot, as_of=as_of, policy=strict)
    assert not result.accepted
    assert "stale_observation" in result.reasons


def test_invalid_quality_config_is_rejected():
    with pytest.raises(ValueError):
        ValidationPolicy(min_confidence=1.5)
    with pytest.raises(ValueError):
        ValidationPolicy(max_age_days=0)


@pytest.mark.parametrize(
    "environment",
    [
        {"V2_MAX_AGE_DAYS": "invalid"},
        {"V2_MAX_FUTURE_SKEW_SECONDS": "invalid"},
        {"V2_MIN_CONFIDENCE": "invalid"},
        {"V2_REQUIRE_EVIDENCE_URL": "yes"},
    ],
)
def test_invalid_environment_policy_fails_closed(environment):
    with pytest.raises(ValueError, match="V2"):
        ValidationPolicy.from_environment(environment)


def test_missing_evidence_allowed_only_by_explicit_policy():
    policy = ValidationPolicy(require_evidence_url=False)
    assert execute_stages("tenant-a", sample(evidence={}), policy=policy).accepted

@pytest.mark.parametrize("domain", ["ftp://example.org", "https://exam\nple.org", "https://exam ple.org"])
def test_non_web_or_malformed_company_domain_rejected(domain):
    with pytest.raises(ValueError, match="domain"):
        execute_stages("tenant-a", sample(domain=domain))


@pytest.mark.parametrize(
    "domain",
    ["https://example.org/path", "https://example.org?query=1", "https://example.org/#fragment"],
)
def test_company_domain_rejects_url_components(domain):
    with pytest.raises(ValueError, match="path, query, or fragment"):
        execute_stages("tenant-a", sample(domain=domain))


@pytest.mark.parametrize("url", ["https://example.org:bad", "https://example.org:99999", "https://exam\nple.org"])
def test_malformed_evidence_url_quarantined(url):
    result = execute_stages("tenant-a", sample(evidence={"source_url": url}))
    assert not result.accepted
    assert "invalid_source_evidence_url" in result.reasons


def test_non_ascii_country_code_rejected():
    result = execute_stages("tenant-a", sample(country="éñ"))
    assert not result.accepted
    assert "invalid_country_code" in result.reasons


def test_optional_contact_does_not_bypass_company_validation():
    result = execute_stages("tenant-a", sample(contact_email="invalid", evidence={}))
    assert not result.accepted
    assert result.contact_status == "syntax_invalid"
