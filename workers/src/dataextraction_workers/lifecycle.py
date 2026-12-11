"""Admission and shutdown lifecycle for worker processes."""

from __future__ import annotations

from enum import StrEnum


class LifecycleState(StrEnum):
    STARTING = "starting"
    RUNNING = "running"
    DRAINING = "draining"
    STOPPED = "stopped"


class WorkerLifecycle:
    """Small explicit state machine; activities own their own cancellation."""

    def __init__(self) -> None:
        self._state = LifecycleState.STARTING

    @property
    def state(self) -> LifecycleState:
        return self._state

    def mark_running(self) -> None:
        if self._state is not LifecycleState.STARTING:
            raise RuntimeError(f"Cannot start worker from {self._state}")
        self._state = LifecycleState.RUNNING

    def begin_draining(self) -> None:
        if self._state is LifecycleState.STOPPED:
            return
        if self._state not in {LifecycleState.RUNNING, LifecycleState.STARTING}:
            raise RuntimeError(f"Cannot drain worker from {self._state}")
        self._state = LifecycleState.DRAINING

    def mark_stopped(self) -> None:
        if self._state not in {LifecycleState.DRAINING, LifecycleState.STARTING}:
            raise RuntimeError(f"Cannot stop worker from {self._state}")
        self._state = LifecycleState.STOPPED
