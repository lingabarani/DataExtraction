"""Target configuration regression tests."""
from pathlib import Path

import pytest

from dataextraction_core import ConfigurationError
from dataextraction_core.configuration import Environment, load_settings

ROOT = Path(__file__).resolve().parents[5] / "configuration"


@pytest.fixture
def env():
    return {
        "DEX_ENVIRONMENT": "testing",
        "DEX_DATABASE_DSN": "dbname=fixture",
        "DEX_TEMPORAL_ADDRESS": "localhost:7233",
        "DEX_TEMPORAL_NAMESPACE": "fixture",
        "DEX_OBJECT_STORE_BUCKET": "fixture-evidence",
        "DEX_AWS_REGION": "us-east-1",
        "DEX_AUTH_ISSUER": "http://localhost:8080/issuer",
        "DEX_AUTH_AUDIENCE": "fixture",
    }


def test_load_defaults_and_overrides(env):
    env["DEX_WORKER_CONCURRENCY"] = "12"
    settings = load_settings(ROOT, env)
    assert settings.environment == Environment.TESTING
    assert settings.worker_concurrency == 12
    assert settings.request_timeout_seconds == 30
    assert "dbname=fixture" not in repr(settings)


@pytest.mark.parametrize("key", ["DEX_ENVIRONMENT", "DEX_DATABASE_DSN", "DEX_AUTH_AUDIENCE"])
def test_missing_required_value(env, key):
    del env[key]
    with pytest.raises(ConfigurationError):
        load_settings(ROOT, env)


@pytest.mark.parametrize("value", ["0", "-1", "not-an-int", "1001"])
def test_invalid_concurrency(env, value):
    env["DEX_WORKER_CONCURRENCY"] = value
    with pytest.raises(ConfigurationError):
        load_settings(ROOT, env)


def test_production_rejects_insecure_identity_endpoint(env):
    env["DEX_ENVIRONMENT"] = "production"
    with pytest.raises(ConfigurationError, match="auth_issuer"):
        load_settings(ROOT, env)


def test_yaml_secret_is_rejected(env, tmp_path):
    (tmp_path / "defaults.yaml").write_text("database_dsn: fixture")
    with pytest.raises(ConfigurationError, match="Secrets"):
        load_settings(tmp_path, env)


def test_unknown_yaml_key_is_rejected(env, tmp_path):
    (tmp_path / "defaults.yaml").write_text("unknown_setting: 1")
    with pytest.raises(ConfigurationError, match="Invalid configuration keys"):
        load_settings(tmp_path, env)
