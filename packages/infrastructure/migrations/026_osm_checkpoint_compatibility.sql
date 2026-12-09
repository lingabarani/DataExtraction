-- Append-only upgrade for OSM checkpoint tables introduced by migration 006
-- and relocated to staging_dataextraction by migration 007.
-- Existing timestamps remain unknown; do not invent collection history.
ALTER TABLE staging_dataextraction.osm_chunks
    ADD COLUMN IF NOT EXISTS raw_path TEXT,
    ADD COLUMN IF NOT EXISTS proc_path TEXT;

ALTER TABLE staging_dataextraction.osm_progress
    ADD COLUMN IF NOT EXISTS state_code VARCHAR(10),
    ADD COLUMN IF NOT EXISTS field_group VARCHAR(50),
    ADD COLUMN IF NOT EXISTS split_chunks INT NOT NULL DEFAULT 0,
    ADD COLUMN IF NOT EXISTS records_collected INT NOT NULL DEFAULT 0,
    ADD COLUMN IF NOT EXISTS started_at TIMESTAMPTZ,
    ADD COLUMN IF NOT EXISTS completed_at TIMESTAMPTZ;

ALTER TABLE staging_dataextraction.osm_progress
    ALTER COLUMN started_at SET DEFAULT NOW();
