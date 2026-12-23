import secrets
import hashlib
from collections.abc import Iterator
from typing import Any, Literal

from api_client import APIClient


class NavidromeClient(APIClient):
    def __init__(
        self, url: str, user: str, password: str, api_version: str = "1.16.1", **kwargs
    ):
        super().__init__(url, **kwargs)

        self.user = user
        self.password = password
        self.api_version = api_version

    def _auth_params(self):
        salt = secrets.token_urlsafe(16)
        token = hashlib.md5((self.password + salt).encode()).hexdigest()
        params = {
            "u": self.user,
            "t": token,
            "s": salt,
            "v": self.api_version,
            "c": self.client_name,
            "f": "json",
        }
        return params

    def _request(self, method: str, params: dict | None = None):
        request_params = (params or {}) | self._auth_params()
        response = self._get_json(f"rest/{method}.view", request_params)
        result = response["subsonic-response"]

        if result["status"] != "ok":
            error = result.get("error", {})
            raise RuntimeError(
                f"Navidrome error: {error.get('message', 'Unknown error')}"
            )
        return result

    def ping(self):
        return self._request("ping")

    def search3(self, query: str, **kwargs) -> dict[str, Any]:
        return self._request("search3", {"query": query, **kwargs})

    def _iter_search_results(
        self,
        entity: Literal["artist", "album", "song"],
        page_size: int = 500,
    ) -> Iterator[dict[str, Any]]:
        if page_size <= 0:
            raise ValueError("Page size must be greater than zero")

        params = {
            "artistCount": 0,
            "albumCount": 0,
            "songCount": 0,
        }

        params[f"{entity}Count"] = page_size
        offset = 0

        while True:
            params[f"{entity}Offset"] = offset

            response = self.search3("", **params)
            results = response["searchResult3"].get(entity) or []

            if not results:
                break

            yield from results

            offset += len(results)

    def iter_artists(self, artist_count: int = 500) -> Iterator[dict[str, Any]]:
        yield from self._iter_search_results("artist", artist_count)

    def iter_albums(self, album_count: int = 500) -> Iterator[dict[str, Any]]:
        yield from self._iter_search_results("album", album_count)

    def iter_songs(self, song_count: int = 500) -> Iterator[dict[str, Any]]:
        yield from self._iter_search_results("song", song_count)

    def get_artist(self, artist_id: str) -> dict[str, Any]:
        response = self._request("getArtist", {"id": artist_id})
        return response["artist"]

    def get_album(self, album_id: str) -> dict[str, Any]:
        response = self._request("getAlbum", {"id": album_id})
        return response["album"]

    def get_song(self, song_id: str) -> dict[str, Any]:
        response = self._request("getSong", {"id": song_id})
        return response["song"]
