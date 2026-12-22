import requests


class APIClient:
    def __init__(
        self,
        url: str,
        client_name: str | None = "wreckommend",
        client_version: str | None = "0.1.0",
        contact_email: str | None = None,
    ):
        self.url = url
        self.client_name = client_name
        self.client_version = client_version
        self.contact_email = contact_email
        self.session = requests.Session()
        self.session.headers.update(self._default_headers())

    def _default_headers(self):
        return {
            "User-Agent": f"{self.client_name}/{self.client_version} ( {self.contact_email} )",
        }

    def _get(self, path: str, params: dict | None, headers: dict | None = None):
        return self.session.get(
            self.url + path, params=params, headers=headers, timeout=10
        )

    def _get_json(self, path: str, params: dict | None, headers: dict | None = None):
        response = self._get(path, params, headers)
        response.raise_for_status()
        return response.json()
