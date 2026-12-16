# collector

The collector reads each Source through its connector and sends what it finds to the almanac
service as a Refresh's Snapshot. [The collector](../docs/design/0001-initial-design.md#the-collector)
in 0001 describes it, and [How the collector is laid out](../docs/design/0001-initial-design.md#how-the-collector-is-laid-out)
where its parts go.

| Folder | What it holds |
|---|---|
| `src/almanac_collector/` | The collector, and the library connectors build on (`connector.py`: `Connector`, `Fetcher`, `Page`, `Snapshot`) |
| `connectors/<name>/` | One package per connector, its folder named after the connector in snake_case, found through the `almanac.connectors` entry point: [`swimming-ca`](connectors/swimming_ca/README.md) |
| `sources/<id>/` | One folder per Source: `source.yaml`, its settings, and a README: [`swimming-ca-ontario`](sources/swimming-ca-ontario/README.md) |

Every page is read through the SwimBlocks
[fetch service](https://github.com/swimblocks/fetch-service) (`fetch.py`), which handles
robots.txt, politeness, caching and retries.

## Commands

| Command | What it does |
|---|---|
| `almanac-collector run` | Fail any Refresh a dead run left running, then run every Source that is due |
| `almanac-collector run --source <id>` | Run one Source now, due or not; exits 1 if it failed |
| `almanac-collector run --dry-run [--source <id>] [--out out/]` | Run Sources from their settings files and write each Snapshot to `out/<id>.json`, not the API |
| `almanac-collector apply-sources` | Apply every `sources/<id>/source.yaml` as `sources/<id>`; a Source whose folder is gone is disabled |
| `almanac-collector probe` | Check that swimming.ca's listing can be read through the fetch service |

Each run of a Source creates a Refresh, runs the connector in a thread with a 15-minute
limit, then writes the Snapshot and applies the Refresh, or fails it with the reason
(`FETCH`, `PARSE`, `TIMEOUT`, `CRASH`, or `APPLY` when the API refused the Snapshot). Logs
are JSON, one object per line on standard output: `run_started`, one `refresh` line per
Source, and `run_finished`.

## Configuration

| Variable | What it is |
|---|---|
| `ALMANAC_API_URL` | The API, such as `https://almanac.example.org`, called over gRPC (TLS on port 443 unless the URL says otherwise; `http://` for a local service) |
| `ALMANAC_API_AUDIENCE` | The audience of the ID token the API expects; `ALMANAC_API_URL` when not set |
| `ALMANAC_ID_TOKEN` | An OpenID Connect ID token to send as it is, from any issuer the API trusts. When not set, Google Application Default Credentials make one for the audience |
| `FETCH_SERVICE_URL` | The fetch service; its calls carry a Google ID token from Application Default Credentials |
| `ALMANAC_SOURCES_DIR` | The Source settings folder; `collector/sources/` in a checkout, set in the image |
| `ALMANAC_COLLECTOR_REVISION` | The commit the image was built from, set in the image from its `REVISION` build argument. When set, each command starts by logging `collector_started` with it, so the logs show which commit ran |

`run --dry-run` needs only `FETCH_SERVICE_URL`.

## Testing

```bash
uv run pytest -q collector
```

Connectors are tested against saved fixtures in their own package, with
`almanac_collector.testing.FixtureFetcher`; the collector against a fake API
(`tests/conftest.py`).

## Image

`collector/Dockerfile` builds the image from the repository's root:

```bash
docker build -f collector/Dockerfile -t almanac-collector .
```

It holds every connector and the Source settings, and runs `almanac-collector run` unless
given another command.

## Releasing

[`release.yml`](../.github/workflows/release.yml) runs when a release is published: it
builds and pushes the images, then runs `apply-sources` against the API. It needs these
repository secrets, all but `ALMANAC_API_AUDIENCE`; without them it does nothing.

| Secret | What it is |
|---|---|
| `GCP_WORKLOAD_IDENTITY_PROVIDER` | The Workload Identity Federation provider GitHub Actions signs in through |
| `GCP_RELEASE_SERVICE_ACCOUNT` | The service account the release acts as: it may push the images, and the API grants it `ListSources` and `ApplySource` |
| `COLLECTOR_IMAGE` | Where the collector's image goes, `<registry host>/<path>/almanac-collector`, without a tag |
| `ALMANAC_API_URL`, `ALMANAC_API_AUDIENCE` | As above |

Each image is tagged with the release's tag and its commit.

## Running it on a schedule

The deployment runs the image hourly as a job, with `run` as its command and the variables
above. Ours is a Cloud Run job started by Cloud Scheduler, defined with the service, outside
this repo. The job's identity must be a caller of the fetch service, and the API must grant
it `ListSources`, `GetSource`, `ListRefreshes`, `GetRefresh`, `CreateRefresh`,
`UpdateSnapshot`, `ApplyRefresh` and `FailRefresh`.
