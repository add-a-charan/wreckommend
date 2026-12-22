import secrets
import hashlib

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

    def search3(self, query, **kwargs):
        return self._request("search3", {"query": query, **kwargs})

    def iter_songs(self, song_count: int = 500):
        offset = 0
        while True:
            response = self.search3(
                "", artistCount=1, albumCount=0, songCount=song_count, songOffset=offset
            )
            songs = response["searchResult3"].get("song", [])
            print(response["searchResult3"].get("artist", []))
            if not songs:
                break
            yield from songs
            offset += len(songs)
