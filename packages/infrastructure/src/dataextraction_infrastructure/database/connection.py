"""Bounded PostgreSQL connection pooling for target-platform workloads."""

from __future__ import annotations

from collections.abc import Iterator
from contextlib import contextmanager
from dataclasses import dataclass, field
from threading import Lock
from typing import Any, Protocol

from psycopg2 import extensions
from psycopg2.pool import ThreadedConnectionPool


class DatabaseConfigurationError(ValueError):
    """Raised when database pool configuration is unsafe or invalid."""


class DatabasePoolClosedError(RuntimeError):
    """Raised when a caller attempts to use a closed connection pool."""


class _Pool(Protocol):
    def getconn(self, key: object | None = None) -> Any: ...

    def putconn(
        self,
        conn: Any | None = None,
        key: object | None = None,
        close: bool = False,
    ) -> None: ...

    def closeall(self) -> None: ...


class _PoolFactory(Protocol):
    def __call__(
        self,
        minimum: int,
        maximum: int,
        **kwargs: Any,
    ) -> _Pool: ...


@dataclass(frozen=True, slots=True)
class ConnectionPoolConfig:
    """Validated process-local pool limits and PostgreSQL session bounds."""

    dsn: str = field(repr=False)
    minimum_size: int = 1
    maximum_size: int = 10
    connect_timeout_seconds: int = 10
    statement_timeout_ms: int = 30_000
    lock_timeout_ms: int = 5_000
    application_name: str = "dataextraction"

    def __post_init__(self) -> None:
        if not self.dsn.strip():
            raise DatabaseConfigurationError("PostgreSQL DSN is required")
        if not 1 <= self.minimum_size <= self.maximum_size <= 100:
            raise DatabaseConfigurationError(
                "Pool sizes must satisfy 1 <= minimum_size <= maximum_size <= 100"
            )
        if not 1 <= self.connect_timeout_seconds <= 300:
            raise DatabaseConfigurationError("connect_timeout_seconds must be between 1 and 300")
        if not 1 <= self.statement_timeout_ms <= 3_600_000:
            raise DatabaseConfigurationError("statement_timeout_ms must be between 1 and 3600000")
        if not 1 <= self.lock_timeout_ms <= self.statement_timeout_ms:
            raise DatabaseConfigurationError(
                "lock_timeout_ms must be positive and no greater than statement_timeout_ms"
            )
        if not self.application_name.strip() or len(self.application_name) > 63:
            raise DatabaseConfigurationError("application_name must contain 1 to 63 characters")
        if any(character.isspace() for character in self.application_name):
            raise DatabaseConfigurationError("application_name cannot contain whitespace")


class PostgresConnectionPool:
    """Own a bounded thread-safe pool and sanitize sessions before reuse."""

    def __init__(
        self,
        config: ConnectionPoolConfig,
        *,
        pool_factory: _PoolFactory = ThreadedConnectionPool,
    ) -> None:
        self._config = config
        self._state_lock = Lock()
        self._closed = False
        options = (
            f"-c statement_timeout={config.statement_timeout_ms} "
            f"-c lock_timeout={config.lock_timeout_ms}"
        )
        self._pool = pool_factory(
            config.minimum_size,
            config.maximum_size,
            dsn=config.dsn,
            connect_timeout=config.connect_timeout_seconds,
            application_name=config.application_name,
            options=options,
        )

    @property
    def closed(self) -> bool:
        with self._state_lock:
            return self._closed

    @contextmanager
    def connection(self) -> Iterator[Any]:
        """Borrow a connection and always return a transaction-clean session."""
        with self._state_lock:
            if self._closed:
                raise DatabasePoolClosedError("PostgreSQL connection pool is closed")
            connection = self._pool.getconn()

        discard = bool(getattr(connection, "closed", False))
        try:
            if discard:
                raise ConnectionError("PostgreSQL pool returned a closed connection")
            yield connection
        finally:
            if not discard:
                try:
                    if connection.status != extensions.STATUS_READY:
                        connection.rollback()
                except Exception:
                    discard = True
            self._pool.putconn(connection, close=discard)

    def close(self) -> None:
        """Close every pooled connection; repeated calls are harmless."""
        with self._state_lock:
            if self._closed:
                return
            self._closed = True
            self._pool.closeall()

    def __enter__(self) -> PostgresConnectionPool:
        return self

    def __exit__(self, *_: object) -> None:
        self.close()
