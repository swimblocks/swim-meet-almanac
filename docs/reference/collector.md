# Collector reference

The collector's commands, settings, limits, failure reasons, counts, logs and access, as built.
Why they are this way is in the [explanation](../explanation/collector.md).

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
