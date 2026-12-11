"""Unified Temporal Worker Pool Registry."""
from packages.temporal.config import WORKER_MAX_ACTIVITIES, get_task_queues
__all__ = ["WORKER_MAX_ACTIVITIES", "get_task_queues"]
"""Common target worker runtime interfaces."""

from .bootstrap import WorkerBootstrap
from .health import HealthSnapshot, HealthState
from .registry import PoolProfile, PoolRegistry, WorkerConfigurationError

__all__ = [
    "HealthSnapshot",
    "HealthState",
    "PoolProfile",
    "PoolRegistry",
    "WorkerBootstrap",
    "WorkerConfigurationError",
]
