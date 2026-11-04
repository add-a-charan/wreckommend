"""One-time copy of an existing wreckommend SQLite DB into the Postgres
DATABASE_URL configured in .env. Safe to re-run: rows are upserted, not
duplicated.

Usage:
    python scripts/migrate_sqlite_to_postgres.py path/to/wreckommend.db
"""

import sqlite3
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from wreckommend.storage.db import get_connection  # noqa: E402


def _rows(sqlite_conn, table: str) -> list[sqlite3.Row]:
    sqlite_conn.row_factory = sqlite3.Row
    return sqlite_conn.execute(f"SELECT * FROM {table}").fetchall()


def _copy_table(pg_conn, rows: list[sqlite3.Row], table: str, conflict_key: str) -> int:
    if not rows:
        return 0
    columns = rows[0].keys()
    col_list = ", ".join(columns)
    placeholders = ", ".join(f"%({c})s" for c in columns)
    updates = ", ".join(f"{c} = excluded.{c}" for c in columns if c != conflict_key)
    sql = f"""
        INSERT INTO {table} ({col_list})
        VALUES ({placeholders})
        ON CONFLICT({conflict_key}) DO UPDATE SET {updates}
    """
    with pg_conn.cursor() as cur:
        cur.executemany(sql, [dict(row) for row in rows])
    return len(rows)


def _copy_track_artists(sqlite_conn, pg_conn) -> int:
    # SQLite has no `position` column; rowid gives us the original
    # insertion order, which is what `position` is meant to preserve.
    sqlite_conn.row_factory = sqlite3.Row
    rows = sqlite_conn.execute(
        "SELECT track_id, artist_id, role, rowid FROM track_artists ORDER BY rowid"
    ).fetchall()
    if not rows:
        return 0

    counters: dict[tuple[str, str], int] = {}
    records = []
    for row in rows:
        key = (row["track_id"], row["role"])
        position = counters.get(key, 0)
        counters[key] = position + 1
        records.append(
            {
                "track_id": row["track_id"],
                "artist_id": row["artist_id"],
                "role": row["role"],
                "position": position,
            }
        )

    sql = """
        INSERT INTO track_artists (track_id, artist_id, role, position)
        VALUES (%(track_id)s, %(artist_id)s, %(role)s, %(position)s)
        ON CONFLICT(track_id, artist_id, role) DO UPDATE SET position = excluded.position
    """
    with pg_conn.cursor() as cur:
        cur.executemany(sql, records)
    return len(records)


def _copy_track_tags(sqlite_conn, pg_conn) -> int:
    rows = _rows(sqlite_conn, "track_tags")
    if not rows:
        return 0
    sql = """
        INSERT INTO track_tags (entity_type, entity_id, tag, weight, source)
        VALUES (%(entity_type)s, %(entity_id)s, %(tag)s, %(weight)s, %(source)s)
        ON CONFLICT(entity_type, entity_id, tag, source) DO UPDATE SET weight = excluded.weight
    """
    with pg_conn.cursor() as cur:
        cur.executemany(sql, [dict(row) for row in rows])
    return len(rows)


def _copy_api_response_cache(sqlite_conn, pg_conn) -> int:
    rows = _rows(sqlite_conn, "api_response_cache")
    if not rows:
        return 0
    sql = """
        INSERT INTO api_response_cache (provider, endpoint, params_key, response_json, status, fetched_at)
        VALUES (%(provider)s, %(endpoint)s, %(params_key)s, %(response_json)s, %(status)s, %(fetched_at)s)
        ON CONFLICT(provider, endpoint, params_key) DO UPDATE SET
            response_json = excluded.response_json,
            status = excluded.status,
            fetched_at = excluded.fetched_at
    """
    with pg_conn.cursor() as cur:
        cur.executemany(sql, [dict(row) for row in rows])
    return len(rows)


def main(sqlite_path: str) -> None:
    sqlite_conn = sqlite3.connect(sqlite_path)
    pg_conn = get_connection()  # also creates the schema if missing

    try:
        with pg_conn:
            n = _copy_table(pg_conn, _rows(sqlite_conn, "artists"), "artists", "id")
            print(f"artists: {n}")

            n = _copy_table(pg_conn, _rows(sqlite_conn, "albums"), "albums", "id")
            print(f"albums: {n}")

            n = _copy_table(pg_conn, _rows(sqlite_conn, "tracks"), "tracks", "id")
            print(f"tracks: {n}")

            n = _copy_track_artists(sqlite_conn, pg_conn)
            print(f"track_artists: {n}")

            n = _copy_track_tags(sqlite_conn, pg_conn)
            print(f"track_tags: {n}")

            n = _copy_table(
                pg_conn, _rows(sqlite_conn, "candidate_tracks"), "candidate_tracks", "id"
            )
            print(f"candidate_tracks: {n}")

            n = _copy_api_response_cache(sqlite_conn, pg_conn)
            print(f"api_response_cache: {n}")
    finally:
        sqlite_conn.close()
        pg_conn.close()

    print("Done.")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        print("Usage: python scripts/migrate_sqlite_to_postgres.py path/to/wreckommend.db")
        sys.exit(1)
    main(sys.argv[1])
