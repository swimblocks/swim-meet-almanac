"""Helpers for testing connectors against saved fixtures, never live sites."""

from __future__ import annotations

from collections.abc import Callable
from datetime import timedelta
from pathlib import Path

from almanac_collector.connector import FetchFailed, Page


class FixtureFetcher:
    """A `Fetcher` that answers from saved files.

    Args:
        routes: The file that answers each URL.
        fallback: Picks a file for any other URL, or returns None.
        content_type: The Content-Type every page has.

    Attributes:
        asked: Every URL asked for, in order.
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
        """Answers with the URL's file, as a changed page with status 200; see `Fetcher.get`.

        Raises:
            FetchFailed: No file answers the URL, as when a fetch got nothing.
        """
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
