from pathlib import Path

import psycopg

from wreckommend import config


def _migrate(conn):
    # useful for adding new columns to existing tables
    conn.execute("ALTER TABLE artists ADD COLUMN IF NOT EXISTS musicbrainz_id TEXT")
    conn.execute("ALTER TABLE artists ADD COLUMN IF NOT EXISTS latin_name TEXT")

    conn.execute(
        "ALTER TABLE track_artists ADD COLUMN IF NOT EXISTS position INTEGER NOT NULL DEFAULT 0"
    )

    conn.execute("ALTER TABLE candidate_tracks ADD COLUMN IF NOT EXISTS tag_score REAL")
    conn.execute(
        "ALTER TABLE candidate_tracks ADD COLUMN IF NOT EXISTS tag_score_nearest_track_id TEXT"
    )
    conn.execute(
        "ALTER TABLE candidate_tracks ADD COLUMN IF NOT EXISTS tag_score_computed_at TEXT"
    )
    conn.execute(
        "ALTER TABLE candidate_tracks ADD COLUMN IF NOT EXISTS preview_url TEXT"
    )
    conn.execute(
        "ALTER TABLE candidate_tracks ADD COLUMN IF NOT EXISTS preview_fetched_at TEXT"
    )
    conn.execute(
        "ALTER TABLE candidate_tracks ADD COLUMN IF NOT EXISTS preview_path TEXT"
    )
    conn.execute(
        "ALTER TABLE candidate_tracks ADD COLUMN IF NOT EXISTS preview_downloaded_at TEXT"
    )
    conn.execute("ALTER TABLE candidate_tracks ADD COLUMN IF NOT EXISTS rank_score REAL")
    conn.execute(
        "ALTER TABLE candidate_tracks ADD COLUMN IF NOT EXISTS last_shown_at TEXT"
    )


def get_connection():
    schema = (Path(__file__).parent / "schema.sql").read_text()
    statements = [s.strip() for s in schema.split(";") if s.strip()]

    conn = psycopg.connect(config.DATABASE_URL)
    with conn:
        for statement in statements:
            conn.execute(statement)
        _migrate(conn)
    return conn
