from pathlib import Path
from math import inf

import pytest

from dataextraction_infrastructure.networking.retry import RetryPolicy, is_retryable_status
from dataextraction_infrastructure.networking.circuit_breaker import CircuitBreaker, CircuitState
from dataextraction_infrastructure.networking.http_client import (
    UnsafeUrlError,
    validate_http_url,
    validate_resolved_addresses,
)
from dataextraction_infrastructure.networking.rate_limiter import TokenBucket
from dataextraction_infrastructure.security.redaction import REDACTED, redact
from dataextraction_infrastructure.security.secret_provider import EnvironmentSecretProvider, SecretConfigurationError
from dataextraction_infrastructure.storage.checksum import sha256_bytes, sha256_file


def test_redaction_is_recursive_and_does_not_mutate_input() -> None:
    value = {"token": "secret", "nested": [{"password": "hidden", "ok": 1}]}
    result = redact(value)
    assert result == {"token": REDACTED, "nested": [{"password": REDACTED, "ok": 1}]}
    assert value["token"] == "secret"


def test_secret_provider_requires_non_empty_values() -> None:
    provider = EnvironmentSecretProvider({"PRESENT": "value", "EMPTY": ""})
    assert provider.get_required("PRESENT") == "value"
    assert provider.get_optional("EMPTY") is None
    with pytest.raises(SecretConfigurationError):
        provider.get_required("MISSING")


def test_retry_policy_is_bounded() -> None:
    policy = RetryPolicy(max_attempts=4, initial_delay_seconds=1, max_delay_seconds=2)
    assert policy.delay_for_retry(1) == 1
    assert policy.delay_for_retry(3) == 2
    with pytest.raises(ValueError):
        policy.delay_for_retry(4)
    with pytest.raises(ValueError):
        RetryPolicy(backoff_multiplier=inf)
    assert is_retryable_status(503)
    assert not is_retryable_status(404)


def test_checksums_support_bytes_and_files(tmp_path: Path) -> None:
    path = tmp_path / "artifact.bin"
    path.write_bytes(b"data")
    assert sha256_file(path) == sha256_bytes(b"data")


def test_network_boundaries_are_bounded() -> None:
    breaker = CircuitBreaker(failure_threshold=2, recovery_timeout_seconds=5)
    breaker.record_failure(1)
    breaker.record_failure(2)
    assert breaker.state is CircuitState.OPEN
    assert not breaker.allow_request(3)
    assert breaker.allow_request(7)
    assert not breaker.allow_request(7)
    breaker.record_failure(7)
    assert breaker.state is CircuitState.OPEN
    assert breaker.allow_request(12)
    breaker.record_success()
    assert breaker.state is CircuitState.CLOSED
    bucket = TokenBucket(capacity=1, refill_per_second=1)
    assert bucket.try_acquire(0)
    assert not bucket.try_acquire(0)
    assert bucket.try_acquire(1)
    with pytest.raises(ValueError):
        bucket.try_acquire(0)
    with pytest.raises(ValueError):
        TokenBucket(capacity=1, refill_per_second=inf)
    assert validate_http_url("https://example.com/a")
    with pytest.raises(UnsafeUrlError):
        validate_http_url("http://127.0.0.1")
    for unsafe in (
        "http://localhost",
        "http://localhost.",
        "http://2130706433",
        "http://127.1",
        "http://0x7f000001",
        "http://example.com:99999",
        "http://example.com\\@127.0.0.1",
    ):
        with pytest.raises(UnsafeUrlError):
            validate_http_url(unsafe)
    assert validate_resolved_addresses(["8.8.8.8"]) == ("8.8.8.8",)
    with pytest.raises(UnsafeUrlError):
        validate_resolved_addresses(["8.8.8.8", "127.0.0.1"])
