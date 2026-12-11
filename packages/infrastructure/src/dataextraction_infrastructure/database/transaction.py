"""Explicit PostgreSQL transaction boundary helpers."""

from __future__ import annotations

from collections.abc import Iterator
from contextlib import contextmanager
from typing import Any

from .connection import PostgresConnectionPool


@contextmanager
def transaction(
    pool: PostgresConnectionPool,
    *,
    readonly: bool = False,
) -> Iterator[Any]:
    """Commit successful work and roll back every exceptional exit."""
    with pool.connection() as connection:
        connection.set_session(readonly=readonly, autocommit=False)
        try:
            yield connection
            connection.commit()
        except BaseException:
            connection.rollback()
            raise
