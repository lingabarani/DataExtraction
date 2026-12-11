"""
DataExtraction — Production Data Lifecycle & Orphan Cleanup Service
====================================================================
Idempotent, transactional, and configurable cleanup routines for:
  1. Stale email enrichment jobs stuck in RUNNING past EMAIL_JOB_STALE_HOURS
  2. Resolved/Discarded DLQ entries past DLQ_RETENTION_DAYS
  3. Already-uploaded lakehouse queue rows past LAKEHOUSE_QUEUE_RETENTION_DAYS
  4. Expired discovery_cache TTL entries
  5. Verified orphan child records whose parent no longer exists
"""

from __future__ import annotations

from typing import Any, Dict, Optional

from packages.infrastructure.config_manager import config_manager
from packages.infrastructure.db_connector import get_db_cursor
from packages.infrastructure.structured_logger import get_structured_logger

logger = get_structured_logger("infrastructure.cleanup_service")


def reap_stale_enrichment_jobs(
    stale_hours: Optional[int] = None,
    *,
    dry_run: bool = False,
) -> Dict[str, Any]:
    """Mark RUNNING email enrichment jobs older than stale_hours as FAILED."""
    cfg = config_manager.get_cleanup_retention_config()
    hours = int(stale_hours if stale_hours is not None else cfg["email_job_stale_hours"])

    with get_db_cursor() as (conn, cur):
        if dry_run:
            cur.execute(
                """
                SELECT COUNT(*) FROM staging_dataextraction.email_enrichment_jobs
                WHERE status = 'RUNNING'
                  AND created_at < NOW() - (%s || ' hours')::interval
                """,
                (hours,),
            )
            count = int(cur.fetchone()[0])
            return {"dry_run": True, "stale_hours": hours, "affected": count}

        cur.execute(
            """
            UPDATE staging_dataextraction.email_enrichment_jobs
            SET status = 'FAILED'
            WHERE status = 'RUNNING'
              AND created_at < NOW() - (%s || ' hours')::interval
            """,
            (hours,),
        )
        affected = cur.rowcount
        conn.commit()
    logger.info("Reaped %d stale RUNNING email_enrichment_jobs (threshold=%dh)", affected, hours)
    return {"dry_run": False, "stale_hours": hours, "affected": affected}


def prune_resolved_dlq(
    retention_days: Optional[int] = None,
    *,
    dry_run: bool = False,
) -> Dict[str, Any]:
    """Delete RESOLVED/DISCARDED DLQ rows older than retention_days (never touches PENDING)."""
    cfg = config_manager.get_cleanup_retention_config()
    days = int(retention_days if retention_days is not None else cfg["dlq_retention_days"])

    with get_db_cursor() as (conn, cur):
        if dry_run:
            cur.execute(
                """
                SELECT COUNT(*) FROM staging_dataextraction.dead_letter_queue
                WHERE status IN ('RESOLVED', 'DISCARDED')
                  AND created_at < NOW() - (%s || ' days')::interval
                """,
                (days,),
            )
            count = int(cur.fetchone()[0])
            return {"dry_run": True, "retention_days": days, "affected": count}

        cur.execute(
            """
            DELETE FROM staging_dataextraction.dead_letter_queue
            WHERE status IN ('RESOLVED', 'DISCARDED')
              AND created_at < NOW() - (%s || ' days')::interval
            """,
            (days,),
        )
        affected = cur.rowcount
        conn.commit()
    logger.info("Pruned %d resolved/discarded DLQ rows (retention=%dd)", affected, days)
    return {"dry_run": False, "retention_days": days, "affected": affected}


def prune_uploaded_lakehouse_queue(
    retention_days: Optional[int] = None,
    *,
    dry_run: bool = False,
) -> Dict[str, Any]:
    """Delete UPLOADED rows from pending_lakehouse_uploads older than retention_days."""
    cfg = config_manager.get_cleanup_retention_config()
    days = int(retention_days if retention_days is not None else cfg["lakehouse_queue_retention_days"])

    with get_db_cursor() as (conn, cur):
        if dry_run:
            cur.execute(
                """
                SELECT COUNT(*) FROM kg_observation.pending_lakehouse_uploads
                WHERE status = 'UPLOADED'
                  AND created_at < NOW() - (%s || ' days')::interval
                """,
                (days,),
            )
            count = int(cur.fetchone()[0])
            return {"dry_run": True, "retention_days": days, "affected": count}

        cur.execute(
            """
            DELETE FROM kg_observation.pending_lakehouse_uploads
            WHERE status = 'UPLOADED'
              AND created_at < NOW() - (%s || ' days')::interval
            """,
            (days,),
        )
        affected = cur.rowcount
        conn.commit()
    logger.info("Pruned %d UPLOADED lakehouse queue rows (retention=%dd)", affected, days)
    return {"dry_run": False, "retention_days": days, "affected": affected}


def prune_expired_discovery_cache(*, dry_run: bool = False) -> Dict[str, Any]:
    """Delete expired TTL entries from discovery_dataextraction.discovery_cache."""
    cfg = config_manager.get_cleanup_retention_config()
    if not cfg["discovery_cache_cleanup_enabled"]:
        return {"dry_run": dry_run, "skipped": True, "affected": 0}

    with get_db_cursor() as (conn, cur):
        if dry_run:
            cur.execute("SELECT COUNT(*) FROM discovery_dataextraction.discovery_cache WHERE expires_at < NOW()")
            count = int(cur.fetchone()[0])
            return {"dry_run": True, "affected": count}

        cur.execute("DELETE FROM discovery_dataextraction.discovery_cache WHERE expires_at < NOW()")
        affected = cur.rowcount
        conn.commit()
    logger.info("Pruned %d expired discovery_cache rows", affected)
    return {"dry_run": False, "affected": affected}


def cleanup_orphaned_records(*, dry_run: bool = False) -> Dict[str, Any]:
    """
    Remove verified orphan child rows where the parent record is absent from
    both kg_core and master_dataextraction (or chat_sessions).
    """
    results: Dict[str, int] = {}
    statements = [
        (
            "employment_relationships",
            """
            DELETE FROM kg_graph.employment_relationships er
            WHERE er.person_id IS NOT NULL
              AND NOT EXISTS (SELECT 1 FROM kg_core.persons p WHERE p.person_id = er.person_id)
              AND NOT EXISTS (SELECT 1 FROM master_dataextraction.persons mp WHERE mp.person_id = er.person_id)
            """,
            """
            SELECT COUNT(*) FROM kg_graph.employment_relationships er
            WHERE er.person_id IS NOT NULL
              AND NOT EXISTS (SELECT 1 FROM kg_core.persons p WHERE p.person_id = er.person_id)
              AND NOT EXISTS (SELECT 1 FROM master_dataextraction.persons mp WHERE mp.person_id = er.person_id)
            """,
        ),
        (
            "contact_emails",
            """
            DELETE FROM kg_core.contact_emails ce
            WHERE ce.person_id IS NOT NULL
              AND NOT EXISTS (SELECT 1 FROM kg_core.persons p WHERE p.person_id = ce.person_id)
              AND NOT EXISTS (SELECT 1 FROM master_dataextraction.persons mp WHERE mp.person_id = ce.person_id)
            """,
            """
            SELECT COUNT(*) FROM kg_core.contact_emails ce
            WHERE ce.person_id IS NOT NULL
              AND NOT EXISTS (SELECT 1 FROM kg_core.persons p WHERE p.person_id = ce.person_id)
              AND NOT EXISTS (SELECT 1 FROM master_dataextraction.persons mp WHERE mp.person_id = ce.person_id)
            """,
        ),
        (
            "chat_review_items",
            """
            DELETE FROM chat_dataextraction.chat_review_items c
            WHERE c.session_id IS NOT NULL
              AND NOT EXISTS (SELECT 1 FROM chat_dataextraction.chat_sessions s WHERE s.id = c.session_id)
            """,
            """
            SELECT COUNT(*) FROM chat_dataextraction.chat_review_items c
            WHERE c.session_id IS NOT NULL
              AND NOT EXISTS (SELECT 1 FROM chat_dataextraction.chat_sessions s WHERE s.id = c.session_id)
            """,
        ),
    ]

    with get_db_cursor() as (conn, cur):
        for name, del_sql, count_sql in statements:
            if dry_run:
                cur.execute(count_sql)
                results[name] = int(cur.fetchone()[0])
            else:
                cur.execute(del_sql)
                results[name] = cur.rowcount
        if not dry_run:
            conn.commit()
    logger.info("Orphan cleanup (%s): %s", "dry_run" if dry_run else "executed", results)
    return {"dry_run": dry_run, "deleted": results}


def run_all_maintenance(*, dry_run: bool = False) -> Dict[str, Any]:
    """Execute all idempotent maintenance and orphan cleanup tasks."""
    return {
        "stale_jobs": reap_stale_enrichment_jobs(dry_run=dry_run),
        "dlq_pruned": prune_resolved_dlq(dry_run=dry_run),
        "lakehouse_pruned": prune_uploaded_lakehouse_queue(dry_run=dry_run),
        "discovery_cache": prune_expired_discovery_cache(dry_run=dry_run),
        "orphans": cleanup_orphaned_records(dry_run=dry_run),
    }
