"""Regression for the legacy OSM checkpoint schema upgrade."""
import os
from pathlib import Path

import pytest

MIGRATIONS = Path(__file__).resolve().parents[3] / "packages" / "infrastructure" / "migrations"


def test_osm_checkpoint_upgrade_preserves_existing_records():
    dsn = os.getenv("V2_TEST_POSTGRES_DSN")
    if not dsn:
        pytest.skip("Requires a disposable PostgreSQL database")
    import psycopg2

    conn = psycopg2.connect(dsn)
    try:
        with conn.cursor() as cur:
            cur.execute("SELECT to_regnamespace('staging_dataextraction'), to_regnamespace('staging')")
            if any(value is not None for value in cur.fetchone()):
                pytest.fail("Use a fresh disposable database without legacy schemas")
            cur.execute("CREATE SCHEMA staging_dataextraction")
            # Extract the original definitions directly from immutable migration 006.
            original = (MIGRATIONS / "006_sqlite_to_postgresql_enterprise_migration.sql").read_text(encoding="utf-8")
            for name in ("osm_chunks", "osm_progress"):
                marker = f"CREATE TABLE IF NOT EXISTS staging.{name} ("
                ddl = original[original.index(marker):].split(";", 1)[0]
                cur.execute(ddl.replace("staging.", "staging_dataextraction.", 1))
            cur.execute("""
                INSERT INTO staging_dataextraction.osm_progress
                    (state_name, field_name, total_chunks, completed_chunks)
                VALUES ('Fixture', 'clinic', 4, 2)
            """)
            upgrade = (MIGRATIONS / "026_osm_checkpoint_compatibility.sql").read_text(encoding="utf-8")
            cur.execute(upgrade)
            cur.execute(upgrade)
            cur.execute("""
                SELECT total_chunks, completed_chunks, state_code, field_group,
                       split_chunks, records_collected, started_at, completed_at
                FROM staging_dataextraction.osm_progress
                WHERE state_name = 'Fixture'
            """)
            assert cur.fetchone() == (4, 2, None, None, 0, 0, None, None)
            cur.execute("SELECT raw_path, proc_path FROM staging_dataextraction.osm_chunks")
            assert cur.fetchall() == []
    finally:
        conn.rollback()
        conn.close()
