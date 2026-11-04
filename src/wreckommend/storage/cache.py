import hashlib
import json
from datetime import UTC, datetime, timedelta
from typing import Callable

DEFAULT_TTL = timedelta(days=30)

# Rows fetched in the same bulk run (e.g. initial discovery) would otherwise
# all expire at the same instant, turning routine cache refresh into a
# thundering herd of live API calls. Jitter spreads that expiry out per-key.
_JITTER_SPREAD = 0.3


class BudgetExhausted(Exception):
    """Raised when a FetchBudget has no live API calls left to spend."""


class FetchBudget:
    """Caps how many live (cache-miss) API calls one operation may make, so a
    bulk cache expiry can't turn a single discovery run into a multi-minute
    chain of throttled requests. Cache hits are always free."""

    def __init__(self, max_calls: int):
        self.remaining = max_calls

    def spend(self) -> None:
        if self.remaining <= 0:
            raise BudgetExhausted("API call budget exhausted for this run")
        self.remaining -= 1


def _jittered_ttl(ttl: timedelta, key: str) -> timedelta:
    digest = hashlib.sha256(key.encode()).digest()
    unit = int.from_bytes(digest[:4], "big") / 0xFFFFFFFF  # 0.0-1.0, stable per key
    return ttl * (1 + _JITTER_SPREAD * (unit - 0.5))

# Last.fm's similar-artist/track graph and top-tracks lists shift over time,
# so short TTLs here are what let `discover` surface new candidates instead
# of replaying the same cached response forever. Tags and MusicBrainz search
# results are far more stable, so they get longer TTLs to avoid needless
# refetching.
TTL_BY_ENDPOINT: dict[tuple[str, str], timedelta] = {
    ("lastfm", "artist.getSimilar"): timedelta(days=14),
    ("lastfm", "track.getSimilar"): timedelta(days=14),
    ("lastfm", "artist.getTopTracks"): timedelta(days=14),
    ("lastfm", "artist.getTopTags"): timedelta(days=90),
    ("lastfm", "track.getTopTags"): timedelta(days=90),
    ("musicbrainz", "artist.search"): timedelta(days=180),
    ("deezer", "search"): timedelta(days=7),
}


def params_key(*parts: str) -> str:
    return "|".join(part.strip().lower() for part in parts)


def get(conn, provider: str, endpoint: str, params_key: str) -> dict | None:
    row = conn.execute(
        """
        SELECT response_json, status, fetched_at FROM api_response_cache
        WHERE provider = %s AND endpoint = %s AND params_key = %s
        """,
        (provider, endpoint, params_key),
    ).fetchone()
    if row is None or row[1] != "ok":
        return None

    ttl = TTL_BY_ENDPOINT.get((provider, endpoint), DEFAULT_TTL)
    ttl = _jittered_ttl(ttl, params_key)
    fetched_at = datetime.fromisoformat(row[2])
    if datetime.now(UTC) - fetched_at > ttl:
        return None

    return json.loads(row[0])


def put(
    conn,
    provider: str,
    endpoint: str,
    params_key: str,
    response: dict,
    status: str = "ok",
) -> None:
    cache_dict = {
        "provider": provider,
        "endpoint": endpoint,
        "params_key": params_key,
        "response_json": json.dumps(response),
        "status": status,
        "fetched_at": datetime.now(UTC).isoformat(),
    }
    sql = """
        INSERT INTO api_response_cache (
            provider, endpoint, params_key, response_json, status, fetched_at
        )
        VALUES (
            %(provider)s, %(endpoint)s, %(params_key)s, %(response_json)s, %(status)s, %(fetched_at)s
        )
        ON CONFLICT(provider, endpoint, params_key) DO UPDATE SET
            response_json = excluded.response_json,
            status = excluded.status,
            fetched_at = excluded.fetched_at
    """
    conn.execute(sql, cache_dict)


def get_or_fetch(
    conn,
    provider: str,
    endpoint: str,
    params: tuple[str, ...],
    fetch: Callable[[], dict],
    budget: FetchBudget | None = None,
) -> dict:
    """Returns the cached response for params, or calls fetch(), caches, and
    returns it. If `budget` is given and exhausted, raises BudgetExhausted
    instead of making the live call."""
    key = params_key(*params)
    cached = get(conn, provider, endpoint, key)
    if cached is not None:
        return cached

    if budget is not None:
        budget.spend()

    response = fetch()
    with conn:
        put(conn, provider, endpoint, key, response)
    return response
