# Tutorial: write your first connector

In this tutorial you write a small connector for an imaginary club, test it against a saved
page, and give it a Source. You need a checkout of this repository and
[uv](https://docs.astral.sh/uv/). You don't need the API, the fetch service or any cloud
access. It takes about half an hour.

The club's site, `https://my-club.example.org/meets`, lists its upcoming meets like this:

```html
<ul class="meets">
  <li data-id="101"><a href="/meets/101">Winter Invitational</a></li>
  <li data-id="102"><a href="/meets/102">Spring Time Trial</a></li>
</ul>
```

Nothing you make here is meant to be committed: it is practice. When you write a real
connector, [Add a connector](../how-to/contributor/add-a-connector.md) lists what changes.

## 1. Check that everything works

From the repository's root:

```bash
uv sync
uv run pytest -q
```

Every test passes. If one doesn't, fix that first: see
[development setup](https://github.com/swimblocks/.github/blob/main/docs/development.md).

## 2. Make the connector's package

Each connector is its own Python package under `collector/connectors/`, in a folder named
after the connector in snake_case. Make the folders:

```bash
mkdir -p collector/connectors/my_club/src/almanac_connector_my_club
mkdir -p collector/connectors/my_club/tests/fixtures
```

Write `collector/connectors/my_club/pyproject.toml`:

```toml
[build-system]
requires = ["uv_build>=0.12.0,<0.14.0"]
build-backend = "uv_build"

[project]
name = "almanac-connector-my-club"
version = "0.1.0"
description = "Reads My Club's meet list for the swim meet almanac."
requires-python = ">=3.12"
dependencies = [
    "almanac-collector",
    "beautifulsoup4>=4.15.0",
    "lxml>=6.1.3",
]

[project.entry-points."almanac.connectors"]
my-club = "almanac_connector_my_club:MyClub"
```

The last two lines are how the collector finds your connector: it looks up the
`almanac.connectors` entry point named `my-club`, whatever folder the code is in.

## 3. Save the page your connector reads

Connectors are tested against saved pages, never live sites. Save the club's page as
`collector/connectors/my_club/tests/fixtures/meets.html`:

```html
<html><body>
<h1>Upcoming meets</h1>
<ul class="meets">
  <li data-id="101"><a href="/meets/101">Winter Invitational</a></li>
  <li data-id="102"><a href="/meets/102">Spring Time Trial</a></li>
</ul>
</body></html>
```

## 4. Write the test first

Write `collector/connectors/my_club/tests/test_my_club.py`:

```python
"""Tests for almanac_connector_my_club, against a saved page (tests/fixtures/)."""

from datetime import date
from pathlib import Path

from swimblocks.almanac.v1 import source_pb2

from almanac_collector.connector import find_connectors
from almanac_collector.testing import FixtureFetcher
from almanac_connector_my_club import MEETS_URL, MyClub

MEETS = Path(__file__).parent / "fixtures" / "meets.html"
SOURCE = source_pb2.Source(path="sources/my-club", connector="my-club")


def test_found_by_its_entry_point():
    assert find_connectors()["my-club"] is MyClub


def test_reads_every_meet_on_the_page():
    fetcher = FixtureFetcher({MEETS_URL: MEETS})
    snapshot = MyClub().collect(SOURCE, fetcher, date(2026, 12, 4))
    assert [(a.key, a.name) for a in snapshot.activities] == [
        ("101", "Winter Invitational"),
        ("102", "Spring Time Trial"),
    ]
```

`FixtureFetcher` stands in for the fetch service: when the connector asks for `MEETS_URL`,
it answers with your saved page.

Tell pytest and ruff about the new package. In the root `pyproject.toml`, add
`"collector/connectors/my_club/tests"` to `testpaths`, and `"almanac_connector_my_club"` to
`known-first-party`. Then install it and run the test:

```bash
uv sync
uv run pytest -q collector/connectors/my_club
```

It fails: there is no `almanac_connector_my_club` yet.

## 5. Write the connector

Write `collector/connectors/my_club/src/almanac_connector_my_club/__init__.py`:

```python
"""The My Club connector: reads the club's list of upcoming meets."""

from __future__ import annotations

from datetime import date
from typing import ClassVar

from bs4 import BeautifulSoup
from swimblocks.almanac.v1 import activity_pb2, source_pb2

from almanac_collector.connector import Fetcher, ParseError, Snapshot

MEETS_URL = "https://my-club.example.org/meets"


class MyClub:
    """Reads My Club's list of upcoming meets."""

    name: ClassVar[str] = "my-club"

    def collect(self, source: source_pb2.Source, fetch: Fetcher, today: date) -> Snapshot:
        """Reads the meet list; see `Connector.collect`."""
        page = fetch.get(MEETS_URL)
        meets = BeautifulSoup(page.content, "lxml").select("ul.meets > li")
        if not meets:
            raise ParseError(f"no meet list on {page.uri}")
        activities = [
            activity_pb2.ActivityData(
                key=meet["data-id"],
                name=meet.get_text(strip=True),
                kind=activity_pb2.ActivityData.MEET,
                page_uri=page.final_uri or page.uri,
                page_revision=page.revision,
            )
            for meet in meets
        ]
        return Snapshot(activities=activities, pages=[page])
```

Notice four things every connector does:

- It reads the web only through `fetch`, the `Fetcher` it is given.
- It keys each Activity by the site's own ID, `data-id`, so the same meet has the same key
  every time.
- It says where each Activity came from: the page and the page's revision.
- When the page isn't what it expects, it raises `ParseError` rather than returning fewer
  meets. A Snapshot with meets missing would mark them gone.

Run the tests again:

```bash
uv run pytest -q collector/connectors/my_club
```

Both pass.

## 6. Give it a Source

A Source is one site the connector reads, with its settings. Make
`collector/sources/my-club/source.yaml`:

```yaml
displayName: My Club
kind: CLUB
connector: my-club
mode: PULL
refreshInterval: 86400s
```

Run the whole suite, which checks that every Source in the repository loads:

```bash
uv run pytest -q
uv run ruff check .
```

Both pass. At the next release, `apply-sources` would apply this file as `sources/my-club`,
and the hourly job would run your connector once a day.

## 7. Try it against the real site (optional)

With access to the fetch service, a dry run reads the site through it and writes the
Snapshot to a file instead of the API:

```bash
FETCH_SERVICE_URL=... uv run almanac-collector run --dry-run --source my-club
```

`my-club.example.org` doesn't exist, so the run logs a `dry_run` warning that the page could
not be fetched. Against a real site, `out/my-club.json` would hold its Snapshot.

## What you've done

You wrote a connector, tested it against a saved page and gave it a Source. To clean up,
remove `collector/connectors/my_club/`, `collector/sources/my-club/` and your edits to
`pyproject.toml`, then run `uv sync`.

Next: [how the collector runs a Source](../explanation/collector.md), and the
[connector contract](../reference/connector-contract.md) in full.
