# Collector reference

The collector as it is built: its commands, settings, limits, logs, failure reasons, the
release workflow and the connector contract. Keep this page current as they change. Why
they are this way is in the [explanation](explanation.md).

## Commands

| Command | What it does |
|---|---|
| `almanac-collector run` | Fails each Refresh left `RUNNING` by a run that died, then runs every Source that is due. Exits 0 even when Sources failed: each failure is on its Refresh |
| `almanac-collector run --source <id>` | Runs one Source now, due or not. Exits 1 if it failed |
| `almanac-collector run --dry-run [--source <id>] [--out out/] [--sources <folder>]` | Runs Sources from their settings files and writes each Snapshot to `<out>/<id>.json`, in the API's JSON form, instead of to the API. Exits 1 if any failed |
| `almanac-collector apply-sources [--sources <folder>]` | Applies each `<folder>/<id>/source.yaml` as `sources/<id>` unless the API already has those settings, and applies any Source whose folder is gone as disabled |
| `almanac-collector probe` | Checks that swimming.ca's listing can be read through the fetch service |
| `almanac-collector --version` | Prints the collector's version |

## Settings

| Variable | Used by | What it is |
|---|---|---|
| `ALMANAC_API_URL` | `run`, `apply-sources` | The API, called over gRPC: `https://host[:port]` with TLS, port 443 by default; `http://host:port` without, for a service on your own machine |
| `ALMANAC_API_AUDIENCE` | `run`, `apply-sources` | The audience of the ID token the API expects; `ALMANAC_API_URL` when not set |
| `ALMANAC_ID_TOKEN` | `run`, `apply-sources` | An OpenID Connect ID token to send as it is, from any issuer the API trusts. When not set, Google Application Default Credentials make one for the audience |
| `FETCH_SERVICE_URL` | `run`, `probe` | The fetch service; its calls carry a Google ID token from Application Default Credentials |
| `ALMANAC_SOURCES_DIR` | `run --dry-run`, `apply-sources` | The Source settings folder: `collector/sources/` in a checkout; set in the image. `--sources` overrides it |
| `ALMANAC_COLLECTOR_REVISION` | every command | The commit the image was built from, set in the image from its `REVISION` build argument. When set, each command first logs `collector_started` with it |

## Limits and timings

| What | Value |
|---|---|
| One connector's run | 15 minutes, in a thread. Past it, the Refresh fails with `TIMEOUT` and the run's fetcher is stopped |
| Each call to the API | A one-minute deadline |
| CreateRefresh on `UNAVAILABLE` or `DEADLINE_EXCEEDED` | Tried once more, with the same idempotency key |
| A Source is due | A pull Source whose last success is older than its refresh interval (a day unless it sets one), or that has never succeeded, and whose last Refresh started more than an hour ago. Disabled and push Sources never run |
| A Refresh is abandoned | `RUNNING` for more than 30 minutes: the time limit and 15 minutes' grace |
| A failure's detail | Its first 1,000 characters |

## Refresh failure reasons

| Reason | What happened |
|---|---|
| `FETCH` | A page could not be fetched: robots.txt disallows it, the site is unreachable, or the fetch service gave up |
| `PARSE` | A page didn't read as the connector expects |
| `TIMEOUT` | The connector ran past its limit, or a run died and left the Refresh `RUNNING` |
| `CRASH` | The connector raised anything else, or the Source names a connector this collector doesn't have |
| `APPLY` | The API refused the Snapshot or the apply, or didn't answer in time |
| `CREATE` | The Refresh could not be created. There is no Refresh to fail, so this reason is only in the `refresh` log line |

## Refresh counts

| Count | What it counts |
|---|---|
| `pages_fetched` | Pages fetched whose content had changed |
| `pages_unchanged` | Pages fetched whose content had not changed |
| `pages_failed` | Fetches that failed |
| `activities_found` | Activities in the Snapshot |

## Logs

JSON, one object per line on standard output, each with `severity`, `event` and `time`:

| Event | When, and its fields |
|---|---|
| `collector_started` | A command starts in the image: `version`, `revision` |
| `run_started` | A scheduled run has chosen its Sources: `sources_due`, `abandoned_failed` |
| `refresh` | One per Source run: `source`, `refresh`, `outcome`, `reason`, `detail`, `duration_seconds`, the four counts, `operation`. `WARNING` when it failed |
| `run_finished` | A scheduled run ends: `sources_due`, `sources_run`, `sources_failed`, `duration_seconds` |
| `fail_refresh_failed` | FailRefresh itself failed (`ERROR`): `refresh`, `code`. The next run fails it as abandoned |
| `source_applied` | `apply-sources` applied a Source, or found it unchanged: `source`, `changed`, `disabled` |
| `source_apply_failed` | The API refused a Source (`ERROR`): `source`, `code`, `detail` |
| `dry_run` | A dry run's Source failed (`WARNING`): `source`, `error` |

## Access

The hourly job's identity must be a caller of the fetch service, and the API must grant it
`ListSources`, `GetSource`, `ListRefreshes`, `GetRefresh`, `CreateRefresh`, `UpdateSnapshot`,
`ApplyRefresh` and `FailRefresh`. The release's service account needs `ListSources` and
`ApplySource`, and may push the image.

## The release workflow

[`release.yml`](../../.github/workflows/release.yml) runs when a release is published, and
by hand. It builds and pushes the collector's image and the website's, each tagged with the
release's tag (the commit, when run by hand) and its commit, then runs `apply-sources`. It needs these
repository secrets. Without all of them but `ALMANAC_API_AUDIENCE` and `FRONTEND_IMAGE`, its
`ready` job posts a notice and nothing else runs.

| Secret | What it is |
|---|---|
| `GCP_WORKLOAD_IDENTITY_PROVIDER` | The Workload Identity Federation provider GitHub Actions signs in through |
| `GCP_RELEASE_SERVICE_ACCOUNT` | The service account the release acts as |
| `COLLECTOR_IMAGE` | Where the collector's image goes, `<registry host>/<path>/almanac-collector`, without a tag |
| `FRONTEND_IMAGE` | Optional: where the website's image goes, likewise ([frontend/README.md](../../frontend/README.md)). When not set, that image is not published |
| `ALMANAC_API_URL` | The API |
| `ALMANAC_API_AUDIENCE` | Optional: the audience of the API's ID tokens; `ALMANAC_API_URL` when not set |

## Source settings

`collector/sources/<id>/source.yaml` is the Source `sources/<id>`, written in the API's JSON
form as YAML, beside a README saying what the Source is. The fields the service sets (`path`,
`id`, `last_refresh`, `last_successful_refresh`, `consecutive_failures`, `create_time`,
`update_time`) are never part of the settings. A missing settings folder is an error; an
empty one means no Sources.

## Connector contract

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

## Connectors

| Connector | Package | What it reads |
|---|---|---|
| `swimming-ca` | [`almanac-connector-swimming-ca`](../../collector/connectors/swimming_ca/README.md) | swimming.ca's upcoming-meet listing for one province |
