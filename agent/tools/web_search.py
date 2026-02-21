"""Web search and content extraction tool."""

from __future__ import annotations

from dataclasses import dataclass
from urllib.parse import quote_plus

import httpx
from bs4 import BeautifulSoup

from agent.config import SearchConfig


@dataclass
class SearchResult:
    """A single search result."""

    title: str
    url: str
    snippet: str


@dataclass
class PageContent:
    """Extracted content from a web page."""

    url: str
    title: str
    text: str
    links: list[str]


class WebSearcher:
    """Searches the web and extracts content from pages."""

    SEARCH_URL = "https://html.duckduckgo.com/html/"

    def __init__(self, config: SearchConfig | None = None):
        self.config = config or SearchConfig()
        self._client = httpx.Client(
            timeout=self.config.timeout,
            follow_redirects=True,
            headers={
                "User-Agent": (
                    "Mozilla/5.0 (compatible; ResearchAgent/0.1; "
                    "+https://github.com/taeyoungnim-hub/Claude)"
                )
            },
        )

    def search(self, query: str, max_results: int | None = None) -> list[SearchResult]:
        """Search the web using DuckDuckGo HTML interface.

        Args:
            query: Search query string.
            max_results: Maximum number of results to return.

        Returns:
            List of SearchResult objects.
        """
        max_results = max_results or self.config.max_results
        try:
            response = self._client.post(
                self.SEARCH_URL, data={"q": query, "b": ""}
            )
            response.raise_for_status()
        except httpx.HTTPError as e:
            raise ConnectionError(f"Search request failed: {e}") from e

        soup = BeautifulSoup(response.text, "html.parser")
        results = []

        for result_div in soup.select(".result")[:max_results]:
            title_tag = result_div.select_one(".result__title a")
            snippet_tag = result_div.select_one(".result__snippet")

            if not title_tag:
                continue

            results.append(
                SearchResult(
                    title=title_tag.get_text(strip=True),
                    url=title_tag.get("href", ""),
                    snippet=snippet_tag.get_text(strip=True) if snippet_tag else "",
                )
            )

        return results

    def fetch_page(self, url: str) -> PageContent:
        """Fetch and extract readable content from a web page.

        Args:
            url: URL to fetch.

        Returns:
            PageContent with extracted text and metadata.
        """
        try:
            response = self._client.get(url)
            response.raise_for_status()
        except httpx.HTTPError as e:
            raise ConnectionError(f"Failed to fetch {url}: {e}") from e

        soup = BeautifulSoup(response.text, "html.parser")

        # Remove script and style elements
        for tag in soup(["script", "style", "nav", "footer", "header"]):
            tag.decompose()

        title = soup.title.string if soup.title else ""
        text = soup.get_text(separator="\n", strip=True)

        # Clean up excessive whitespace
        lines = [line.strip() for line in text.splitlines() if line.strip()]
        clean_text = "\n".join(lines)

        # Extract links
        links = [
            a.get("href", "")
            for a in soup.find_all("a", href=True)
            if a.get("href", "").startswith("http")
        ]

        return PageContent(
            url=url,
            title=title or "",
            text=clean_text[:50000],  # Limit content length
            links=links[:100],
        )

    def close(self):
        """Close the HTTP client."""
        self._client.close()
