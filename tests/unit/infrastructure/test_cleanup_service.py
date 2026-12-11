"""Unit tests for CleanupService and ConfigManager.get_cleanup_retention_config."""

from contextlib import contextmanager

from packages.infrastructure import cleanup_service
from packages.infrastructure.config_manager import config_manager


def test_cleanup_retention_config_defaults():
    cfg = config_manager.get_cleanup_retention_config()
    assert cfg["email_job_stale_hours"] >= 1
    assert cfg["dlq_retention_days"] >= 1
    assert cfg["lakehouse_queue_retention_days"] >= 1
    assert isinstance(cfg["discovery_cache_cleanup_enabled"], bool)


def test_cleanup_service_dry_run_never_commits(monkeypatch):
    executed = []

    class FakeCursor:
        rowcount = 0

        def execute(self, sql, params=None):
            executed.append((sql.strip().splitlines()[0], params))

        def fetchone(self):
            return (5,)

    class FakeConn:
        commits = 0

        def commit(self):
            self.commits += 1

    conn = FakeConn()
    cur = FakeCursor()

    @contextmanager
    def fake_ctx():
        yield conn, cur

    monkeypatch.setattr(cleanup_service, "get_db_cursor", fake_ctx)

    summary = cleanup_service.run_all_maintenance(dry_run=True)
    assert conn.commits == 0
    assert summary["stale_jobs"]["affected"] == 5
    assert summary["dlq_pruned"]["affected"] == 5
    assert summary["lakehouse_pruned"]["affected"] == 5
    assert summary["orphans"]["deleted"]["employment_relationships"] == 5
