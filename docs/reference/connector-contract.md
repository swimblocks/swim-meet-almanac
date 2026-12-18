# Connector contract

What a connector is and must do. To write one, start with the
[tutorial](../tutorials/write-a-connector.md).

A connector is a class in its own package, found by its `almanac.connectors` entry point
(`my-club = "almanac_connector_my_club:MyClub"`). Its folder under `collector/connectors/`
is its name in snake_case. The types are in
[`almanac_collector.connector`](../../collector/src/almanac_collector/connector.py):

| Member | What it is |
|---|---|
| `name: ClassVar[str]` | What a Source's `connector` setting names |
| `collect(source, fetch, today) -> Snapshot` | Reads everything the Source shows now. `source` is the API's Source, with its `connector_options`; `fetch` is the only way it reads the web; `today` is the date in Toronto, for dates written without a year |
| `Snapshot(activities, pages)` | Every Activity the Source shows now, and every page read |
| `ParseError` | Raised when a page doesn't read as expected, rather than returning less |
| `FetchFailed` | Raised by `fetch.get` when nothing usable came back. A page the site answered, 404 included, is a `Page` |

A connector fetches only through `fetch`, reports the Source's complete current view, keys
each Activity by the Source's own ID, sets each Activity's `page_uri` and `page_revision`,
extracts no personal data, and doesn't retry, sleep or cache. Its tests use
[`almanac_collector.testing.FixtureFetcher`](../../collector/src/almanac_collector/testing.py)
with pages saved in its `tests/fixtures/`.
