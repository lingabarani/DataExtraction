"""Load explicit environment configuration with deterministic precedence."""
import os
from collections.abc import Mapping
from dataclasses import fields
from pathlib import Path

import yaml

from ..exceptions import ConfigurationError
from .settings import Environment, Settings
from .validation import validate_settings

_ALLOWED = {item.name for item in fields(Settings)} - {"environment"}
_SECRETS = {"database_dsn"}
_INTEGERS = {"request_timeout_seconds", "worker_concurrency"}
_PREFIX = "DEX_"


def _read_yaml(path: Path) -> dict:
    try:
        with path.open(encoding="utf-8") as stream:
            value = yaml.safe_load(stream)
    except (OSError, yaml.YAMLError):
        raise ConfigurationError(f"Cannot load configuration file: {path.name}") from None
    if not isinstance(value, dict) or any(key not in _ALLOWED for key in value):
        raise ConfigurationError(f"Invalid configuration keys: {path.name}")
    if _SECRETS.intersection(value):
        raise ConfigurationError("Secrets must be supplied through the environment")
    return value


def load_settings(
    configuration_dir: Path,
    environ: Mapping[str, str] | None = None,
) -> Settings:
    """Precedence: defaults, environment YAML, explicit DEX_ variables."""
    env = os.environ if environ is None else environ
    try:
        environment = Environment(env.get("DEX_ENVIRONMENT", ""))
    except ValueError:
        raise ConfigurationError("DEX_ENVIRONMENT must select a supported environment") from None
    values = _read_yaml(configuration_dir / "defaults.yaml")
    values.update(_read_yaml(configuration_dir / "environments" / f"{environment.value}.yaml"))
    for key in _ALLOWED:
        env_key = f"{_PREFIX}{key.upper()}"
        if env_key in env:
            values[key] = env[env_key]
    for key in sorted(_ALLOWED):
        if key not in values:
            raise ConfigurationError(f"Missing configuration: {key}")
        value = values[key]
        if key in _INTEGERS:
            try:
                if isinstance(value, bool) or not isinstance(value, (str, int)):
                    raise ValueError
                values[key] = int(value)
            except ValueError:
                raise ConfigurationError(f"Expected integer: {key}") from None
        elif key == "object_store_endpoint" and value is None:
            continue
        elif not isinstance(value, str):
            raise ConfigurationError(f"Expected string: {key}")
    return validate_settings(Settings(environment=environment, **values))
