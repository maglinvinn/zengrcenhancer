"""Thin authenticated HTTP client for the ZenGRC REST API.

Handles auth (HTTP Basic, base64(key_id:key_secret)) and basic request plumbing. Kept
deliberately small and dependency-light so it's easy to mock in tests — see
tests/test_client.py.

Pagination, retry/backoff, and error-schema handling are left as TODOs until the real
OpenAPI spec is available (see docs/api/zengrc-api-overview.md, "Open questions for
Phase 2") — don't guess at those shapes, confirm them against the live API first.
"""

from __future__ import annotations

import base64
from typing import Any, Optional

import requests

from .config import ZenGRCConfig

DEFAULT_TIMEOUT_SECONDS = 30
API_VERSION_PATH = "api/v2"


class ZenGRCAPIError(RuntimeError):
    """Raised when the ZenGRC API returns an error response."""

    def __init__(self, status_code: int, message: str, response_body: Any = None):
        super().__init__(f"ZenGRC API error {status_code}: {message}")
        self.status_code = status_code
        self.response_body = response_body


class ZenGRCClient:
    """Minimal authenticated client for the ZenGRC REST API.

    Example:
        config = ZenGRCConfig.from_env()
        client = ZenGRCClient(config)
        programs = client.get("programs", params={"limit": 10})
    """

    def __init__(self, config: ZenGRCConfig, session: Optional[requests.Session] = None):
        self._config = config
        self._session = session or requests.Session()
        self._session.headers.update(
            {
                "Authorization": f"Basic {self._encoded_credentials()}",
                "Accept": "application/json",
                "Content-Type": "application/json",
            }
        )

    def _encoded_credentials(self) -> str:
        pair = f"{self._config.key_id}:{self._config.key_secret}"
        return base64.b64encode(pair.encode("utf-8")).decode("ascii")

    def _url(self, path: str) -> str:
        path = path.lstrip("/")
        return f"{self._config.base_url}/{API_VERSION_PATH}/{path}"

    def _request(self, method: str, path: str, **kwargs) -> Any:
        url = self._url(path)
        kwargs.setdefault("timeout", DEFAULT_TIMEOUT_SECONDS)
        response = self._session.request(method, url, **kwargs)
        if not response.ok:
            body: Any
            try:
                body = response.json()
            except ValueError:
                body = response.text
            raise ZenGRCAPIError(response.status_code, response.reason, body)
        if response.status_code == 204 or not response.content:
            return None
        return response.json()

    def get(self, path: str, params: Optional[dict] = None) -> Any:
        return self._request("GET", path, params=params)

    def post(self, path: str, json_body: Optional[dict] = None) -> Any:
        return self._request("POST", path, json=json_body)

    def put(self, path: str, json_body: Optional[dict] = None) -> Any:
        return self._request("PUT", path, json=json_body)

    def delete(self, path: str) -> Any:
        return self._request("DELETE", path)
