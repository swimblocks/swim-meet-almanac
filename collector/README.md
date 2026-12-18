# collector

The collector reads each Source through its connector and sends what it finds to the almanac
service as a Refresh's Snapshot. [The collector](../docs/design/0001-initial-design.md#the-collector)
in 0001 is the design it started from, and [How the collector is laid out](../docs/design/0001-initial-design.md#how-the-collector-is-laid-out)
where its parts go. How it works as built, and how to run and extend it, is in
[`docs/`](../docs/README.md): start with the
[explanation](../docs/explanation/collector.md) or the
[tutorial](../docs/tutorials/write-a-connector.md).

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
([the reference](../docs/reference/collector.md#refresh-failure-reasons) lists them). Logs are JSON, one
object per line on standard output.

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

## Running and releasing it

How the hourly job and the release workflow run, what they need, and what to do when a
Source fails: the [playbooks](../docs/README.md#playbooks) and
[how-to guides](../docs/README.md#how-to-guides).
