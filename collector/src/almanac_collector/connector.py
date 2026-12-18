"""The library connectors build on: `Connector`, `Fetcher`, `Page` and `Snapshot`.

A connector reads one kind of site and reports every Activity a Source on it announces
(docs/design/0001-initial-design.md, "Connectors"). It reads pages only through the `Fetcher`
it is given: the fetch service in a scheduled run, saved fixtures in tests. Connectors are
found by the Python entry point group `almanac.connectors`, so one installed from outside
this repo is found the same way.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date, timedelta
from importlib.metadata import entry_points
from typing import ClassVar, Protocol

from swimblocks.almanac.v1 import activity_pb2, source_pb2

from almanac_collector.fetch import FetchError, Page

__all__ = [
    "ENTRY_POINT_GROUP",
    "Connector",
    "FetchFailed",
    "Fetcher",
    "Page",
    "ParseError",
    "RecordingFetcher",
    "Snapshot",
    "find_connectors",
]

ENTRY_POINT_GROUP = "almanac.connectors"

# Raised by a Fetcher when nothing usable came back: robots.txt disallows the page, the site
# is unreachable, or the fetch service gave up. A page the site answered, 404 included, is a
# Page.
FetchFailed = FetchError


class ParseError(Exception):
    """A page that doesn't read as the connector expects. Raised rather than returning less,
    since a partial view would mark Activities gone."""


class Fetcher(Protocol):
    """How a connector reads the web: the fetch service, saved fixtures, or direct capture."""

    def get(self, url: str, *, max_age: timedelta | None = None) -> Page:
        """Fetches a page.

        Args:
            url: The page's URL.
            max_age: How old a cached copy may be; by default, the fetch service's own limit.

        Returns:
            The page, whatever the site answered, 404 included.

        Raises:
            FetchFailed: Nothing usable came back: robots.txt disallows the page, the site is
                unreachable, or the fetch service gave up.
        """
        ...


@dataclass(frozen=True)
class Snapshot:
    """What the collector writes as the Refresh's Snapshot.

    Attributes:
        activities: Every Activity the Source shows now.
        pages: Every page read, so the Snapshot records their revisions.
    """

    activities: list[activity_pb2.ActivityData]
    pages: list[Page] = field(default_factory=list)


class Connector(Protocol):
    """Reads one kind of site and reports every Activity a Source on it announces.

    Attributes:
        name: What a Source's `connector` setting names, such as `swimming-ca`.
    """

    name: ClassVar[str]

    def collect(self, source: source_pb2.Source, fetch: Fetcher, today: date) -> Snapshot:
        """Reads everything the Source shows now.

        Args:
            source: The API's Source, with its settings and `connector_options`.
            fetch: The only way the connector reads the web.
            today: The date at home, for reading dates written without a year.

        Returns:
            The Source's complete current view: every Activity, not what changed.

        Raises:
            FetchFailed: A page it needs could not be fetched.
            ParseError: A page doesn't read as the connector expects. A connector raises
                rather than returning less, since a partial view would mark Activities gone.
        """
        ...


class RecordingFetcher:
    """A `Fetcher` on a fetch service client that records what it fetched.

    Once stopped, every fetch fails.

    Attributes:
        pages: Every page it returned, in order.
        failed: How many fetches failed.
    """

    def __init__(self, client) -> None:
        self._client = client
        self._stopped = False
        self.pages: list[Page] = []
        self.failed = 0

    def stop(self) -> None:
        """Fail every later fetch: for a run past its time limit, so it fetches no more."""
        self._stopped = True

    def get(self, url: str, *, max_age: timedelta | None = None) -> Page:
        """Fetches a page through the client and records it; see `Fetcher.get`.

        Raises:
            FetchFailed: The fetch failed, or the fetcher is stopped.
        """
        if self._stopped:
            raise FetchError(f"fetching {url}: the run is past its time limit")
        seconds = None if max_age is None else int(max_age.total_seconds())
        try:
            page = self._client.get(url, max_age=seconds)
        except FetchError:
            self.failed += 1
            raise
        self.pages.append(page)
        return page


def find_connectors() -> dict[str, type]:
    """Finds every installed connector by its `almanac.connectors` entry point.

    Returns:
        The connector classes, by name.
    """
    return {point.name: point.load() for point in entry_points(group=ENTRY_POINT_GROUP)}
