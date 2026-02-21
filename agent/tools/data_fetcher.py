"""External API data fetching tool."""

from __future__ import annotations

from dataclasses import dataclass

import httpx


@dataclass
class APIResponse:
    """Response from an external API call."""

    url: str
    status_code: int
    data: dict | list | str
    headers: dict[str, str]


class DataFetcher:
    """Fetches data from external REST APIs."""

    def __init__(self, timeout: int = 30):
        self._client = httpx.Client(
            timeout=timeout,
            follow_redirects=True,
            headers={"Accept": "application/json"},
        )

    def get(
        self,
        url: str,
        params: dict[str, str] | None = None,
        headers: dict[str, str] | None = None,
    ) -> APIResponse:
        """Send a GET request to an API endpoint.

        Args:
            url: API endpoint URL.
            params: Query parameters.
            headers: Additional HTTP headers.

        Returns:
            APIResponse with the response data.
        """
        try:
            response = self._client.get(url, params=params, headers=headers or {})
            response.raise_for_status()
        except httpx.HTTPError as e:
            raise ConnectionError(f"API request failed for {url}: {e}") from e

        try:
            data = response.json()
        except ValueError:
            data = response.text

        return APIResponse(
            url=str(response.url),
            status_code=response.status_code,
            data=data,
            headers=dict(response.headers),
        )

    def post(
        self,
        url: str,
        json_body: dict | None = None,
        headers: dict[str, str] | None = None,
    ) -> APIResponse:
        """Send a POST request to an API endpoint.

        Args:
            url: API endpoint URL.
            json_body: JSON request body.
            headers: Additional HTTP headers.

        Returns:
            APIResponse with the response data.
        """
        try:
            response = self._client.post(
                url, json=json_body, headers=headers or {}
            )
            response.raise_for_status()
        except httpx.HTTPError as e:
            raise ConnectionError(f"API request failed for {url}: {e}") from e

        try:
            data = response.json()
        except ValueError:
            data = response.text

        return APIResponse(
            url=str(response.url),
            status_code=response.status_code,
            data=data,
            headers=dict(response.headers),
        )

    def close(self):
        """Close the HTTP client."""
        self._client.close()
