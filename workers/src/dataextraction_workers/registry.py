"""Common target worker-pool registry with fail-closed configuration."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Any

import yaml

from .resource_limits import ResourceLimitError, ResourceLimits

REQUIRED_POOLS = frozenset(
    {
        "acquisition",
        "browser",
        "enrichment",
        "resolution",
        "contact",
        "validation",
        "publication",
        "projection",
        "freshness",
    }
)


class WorkerConfigurationError(ValueError):
    """Raised when pool configuration cannot safely start workers."""


@dataclass(frozen=True, slots=True)
class PoolProfile:
    name: str
    queue: str
    limits: ResourceLimits


@dataclass(frozen=True, slots=True)
class PoolRegistry:
    profiles: tuple[PoolProfile, ...]

    def __post_init__(self) -> None:
        names = {profile.name for profile in self.profiles}
        if names != REQUIRED_POOLS:
            missing = sorted(REQUIRED_POOLS - names)
            extra = sorted(names - REQUIRED_POOLS)
            raise WorkerConfigurationError(
                f"Worker pools must match target registry; missing={missing}, extra={extra}"
            )
        queues = [profile.queue for profile in self.profiles]
        if any(not queue.strip() for queue in queues) or len(set(queues)) != len(queues):
            raise WorkerConfigurationError("Worker queues must be non-empty and unique")

    @classmethod
    def from_yaml(cls, path: Path) -> "PoolRegistry":
        try:
            payload = yaml.safe_load(path.read_text(encoding="utf-8"))
        except (OSError, UnicodeError, yaml.YAMLError) as exc:
            raise WorkerConfigurationError(f"Cannot load worker pool configuration: {path}") from exc
        if not isinstance(payload, dict) or not isinstance(payload.get("pools"), dict):
            raise WorkerConfigurationError("Worker pool configuration must contain a pools mapping")
        profiles: list[PoolProfile] = []
        for name, raw in payload["pools"].items():
            if not isinstance(name, str) or not isinstance(raw, dict):
                raise WorkerConfigurationError("Each worker pool must be a named mapping")
            queue = raw.get("queue")
            if not isinstance(queue, str) or not queue.strip():
                raise WorkerConfigurationError(f"Pool {name!r} has an invalid queue")
            try:
                limits = ResourceLimits(
                    max_concurrent_activities=raw["max_concurrent_activities"],
                    max_batch_size=raw.get("max_batch_size", 100),
                    memory_limit_mb=raw.get("memory_limit_mb"),
                )
            except (KeyError, TypeError, ResourceLimitError) as exc:
                raise WorkerConfigurationError(f"Pool {name!r} has invalid resource limits") from exc
            profiles.append(PoolProfile(name=name, queue=queue.strip(), limits=limits))
        return cls(tuple(sorted(profiles, key=lambda profile: profile.name)))

    def get(self, name: str) -> PoolProfile:
        for profile in self.profiles:
            if profile.name == name:
                return profile
        raise KeyError(name)
