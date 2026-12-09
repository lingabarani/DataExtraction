"""Regression tests for migration history integrity; no database is required."""

from unittest.mock import Mock

import pytest

from packages.infrastructure import migration_manager as manager


@pytest.fixture
def migration_environment(monkeypatch, tmp_path):
    connection = Mock()
    cursor = connection.cursor.return_value
    monkeypatch.setattr(manager, "get_connection", lambda: connection)
    monkeypatch.setattr(manager, "release_connection", Mock())
    monkeypatch.setattr(manager, "DATABASE_TYPE", "postgresql")
    monkeypatch.setattr(manager, "_acquire_migration_lock", Mock())
    monkeypatch.setattr(manager, "_release_migration_lock", Mock())
    monkeypatch.setattr(manager, "_MIGRATIONS_DIR", tmp_path)
    ledger = Mock(return_value={})
    monkeypatch.setattr(manager, "get_applied_migrations", ledger)
    return tmp_path, cursor, ledger


def test_unchanged_migration_is_skipped(migration_environment):
    directory, cursor, ledger = migration_environment
    sql = "SELECT 1;"
    (directory / "001_initial.sql").write_text(sql, encoding="utf-8")
    ledger.return_value = {"001": manager._compute_checksum(sql)}
    assert manager.run_all_migrations()[0]["status"] == "ALREADY_APPLIED"
    cursor.execute.assert_not_called()


def test_checksum_drift_blocks_pending_sql(migration_environment):
    directory, cursor, ledger = migration_environment
    (directory / "001_pending.sql").write_text("SELECT 1;", encoding="utf-8")
    (directory / "002_changed.sql").write_text("SELECT 2;", encoding="utf-8")
    ledger.return_value = {"002": manager._compute_checksum("SELECT 3;")}
    with pytest.raises(RuntimeError, match="Checksum mismatch"):
        manager.run_all_migrations()
    cursor.execute.assert_not_called()


def test_duplicate_versions_block_sql(migration_environment):
    directory, cursor, _ = migration_environment
    (directory / "001_a.sql").write_text("SELECT 1;", encoding="utf-8")
    (directory / "001_b.sql").write_text("SELECT 2;", encoding="utf-8")
    with pytest.raises(RuntimeError, match="Duplicate migration version"):
        manager.run_all_migrations()
    cursor.execute.assert_not_called()


def test_missing_applied_migration_blocks_sql(migration_environment):
    directory, cursor, ledger = migration_environment
    (directory / "002_pending.sql").write_text("SELECT 2;", encoding="utf-8")
    ledger.return_value = {"001": manager._compute_checksum("SELECT 1;")}
    with pytest.raises(RuntimeError, match="Applied migrations missing"):
        manager.run_all_migrations()
    cursor.execute.assert_not_called()


def test_missing_directory_fails_closed(monkeypatch, tmp_path):
    monkeypatch.setattr(manager, "_MIGRATIONS_DIR", tmp_path / "missing")
    with pytest.raises(RuntimeError, match="Migration directory does not exist"):
        manager.get_migration_files()


def test_pending_migration_applies(migration_environment):
    directory, cursor, _ = migration_environment
    sql = "SELECT 1;"
    (directory / "001_pending.sql").write_text(sql, encoding="utf-8")
    assert manager.run_all_migrations()[0]["status"] == "APPLIED"
    assert cursor.execute.call_args_list[0].args == (sql,)


def test_lock_contention_fails_before_reading_ledger(migration_environment, monkeypatch):
    _, cursor, ledger = migration_environment
    acquire = Mock(side_effect=RuntimeError("Another migration runner holds the database migration lock"))
    monkeypatch.setattr(manager, "_acquire_migration_lock", acquire)
    with pytest.raises(RuntimeError, match="Another migration runner"):
        manager.run_all_migrations()
    ledger.assert_not_called()
    manager._release_migration_lock.assert_not_called()
    cursor.close.assert_called_once()
    manager.release_connection.assert_called_once()


def test_lock_released_after_preflight_failure(migration_environment):
    directory, _, ledger = migration_environment
    ledger.return_value = {"001": "missing"}
    with pytest.raises(RuntimeError, match="Applied migrations missing"):
        manager.run_all_migrations()
    manager._release_migration_lock.assert_called_once()
    manager.release_connection.assert_called_once()


def test_unlock_failure_discards_session():
    connection, cursor = Mock(), Mock()
    cursor.fetchone.return_value = (False,)
    with pytest.raises(RuntimeError, match="ownership lost"):
        manager._release_migration_lock(connection, cursor)
    connection.close.assert_called_once()
