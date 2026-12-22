import requests

from api_client import APIClient


class ListenBrainzClient(APIClient):
    def __init__(self, token: str):
        super().__init__(url="https://api.listenbrainz.org")
        self.session.headers["Authorization"] = f"Token {token}"

    def similar_users(self):
        return self._get(f"/1/user/{self.user}/similar-users")
