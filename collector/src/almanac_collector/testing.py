"""Helpers for testing connectors against saved fixtures, never live sites."""

from __future__ import annotations

from collections.abc import Callable
from datetime import timedelta
from pathlib import Path

from almanac_collector.connector import FetchFailed, Page


class FixtureFetcher:
    """A `Fetcher` that answers from saved files.

    `routes` maps a URL to the file that answers it; `fallback`, when given, picks a file for
    any other URL, or returns None. A URL with no file raises FetchFailed, as a fetch that got
    nothing would. Every URL asked for is kept in `asked`.
    """

    def __init__(
        self,
        routes: dict[str, Path],
        *,
        fallback: Callable[[str], Path | None] | None = None,
        content_type: str = "text/html; charset=utf-8",
    ) -> None:
        self._routes = routes
        self._fallback = fallback
        self._content_type = content_type
        self.asked: list[str] = []

    def get(self, url: str, *, max_age: timedelta | None = None) -> Page:
        self.asked.append(url)
        path = self._routes.get(url) or (self._fallback(url) if self._fallback else None)
        if path is None:
            raise FetchFailed(f"no fixture for {url}")
        return Page(
            uri=url,
            status_code=200,
            final_uri=url,
            content_type=self._content_type,
            content=path.read_bytes(),
            revision=f"fixtures/{path.name}",
            changed=True,
            cache_status="MISS",
        )
