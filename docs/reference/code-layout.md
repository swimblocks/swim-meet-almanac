# Code layout

Where things are in this repository. The almanac service, which serves the API, is run by
SwimBlocks from a private repository and is not here.

The three areas, `api/`, `collector/` and `frontend/`, use each other only through the
generated clients in `api/`.

## The repository

| Path | What it holds |
|---|---|
| [`api/`](../../api/) | The API's definition and its generated clients ([below](#api)) |
| [`collector/`](../../collector/) | The collector, its connectors and the Sources they read ([below](#collector)) |
| [`frontend/`](../../frontend/) | The website ([below](#frontend)) |
| [`prototypes/`](../../prototypes/) | The agreed UX for each page, as static HTML with fictional meets: open `index.html` in a browser. [Its README](../../prototypes/README.md) says what each page shows |
| [`docs/`](../README.md) | These docs, sorted by kind, and the design records in `design/` |
| `pyproject.toml`, `uv.lock` | The uv workspace (`api/python`, `collector`, each connector), and ruff's and pytest's settings |
| `.github/workflows/` | CI: `ci.yml` (ruff and pytest), `api.yml`, `frontend.yml`, the reviews, and `release.yml` ([reference](release-workflow.md)) |
| `AGENTS.md`, `CONTRIBUTING.md` | The rules for agents and contributors |

## api

| Path | What it holds |
|---|---|
| `swimblocks/almanac/v1/` | The protos: the service and its requests in `almanac_service.proto`, one file per resource, and `openapi_base.yaml` |
| `openapi/almanac.openapi.yaml` | The OpenAPI document, generated |
| `python/` | The Python client, `almanac-api`: `generated/` (generated), `src/almanac_api/` (`connect`) and `tests/` |
| `typescript/` | The TypeScript client, `@swimblocks/almanac-api`: `src/schema.ts` (generated) and `src/index.ts` (`createAlmanacClient`) |
| `tools/` | The pinned Go tools, and `openapi-required/` |
| `generate.sh` | Regenerates everything generated |

More in the [API reference](api.md#where-things-are).

## collector

| Path | What it holds |
|---|---|
| `src/almanac_collector/` | The collector. `cli.py` is the `almanac-collector` command; `run.py` runs Sources, one Refresh each; `dry_run.py` runs them to files; `sources.py` reads and applies Source settings; `api.py` and `fetch.py` connect to the API and the fetch service; `log.py` writes the logs; `probe.py` checks swimming.ca is reachable |
| `src/almanac_collector/connector.py` | The library connectors build on: `Connector`, `Fetcher`, `Page`, `Snapshot` ([contract](connector-contract.md)) |
| `src/almanac_collector/testing.py` | `FixtureFetcher`, for testing a connector against saved pages |
| `tests/` | The collector's tests, flat, `test_<module>.py`, with a fake API in `conftest.py` and fixtures in `fixtures/<area>/` |
| `connectors/<name>/` | One package per connector, its folder the connector's name in snake_case, with its own `tests/` and fixtures: [`swimming_ca`](../../collector/connectors/swimming_ca/README.md) |
| `sources/<id>/` | One folder per Source: `source.yaml`, its settings, and a README |
| `Dockerfile` | The collector's image |

More in the [collector reference](collector.md).

## frontend

| Path | What it holds |
|---|---|
| `app/` | The routes: `page.tsx` (the weekend list), `meets/[slug]/page.tsx` (a meet), `not-found.tsx`, `error.tsx`, `layout.tsx` and `globals.css` |
| `proxy.ts` | Runs before every page: refuses requests without Cloudflare's `x-almanac-origin` header (`lib/origin.ts`) |
| `components/` | What the pages render: `weekend_list.tsx`, `meet_view.tsx`, `badges.tsx`, `site_header.tsx`, `feedback_link.tsx` (the report link) and `drawings.tsx` (the error pages' line drawings) |
| `lib/` | Everything else, kept apart from rendering so it can be tested. `pages.ts` turns a request into what a page shows; `api.ts` makes the API client; `meets.ts` reads Meets; `filters.ts` writes ListMeets filters and the list's URLs; `weekends.ts`, `season.ts` and `dates.ts` group meets by weekend and season; `log.ts` writes the logs; `origin.ts` checks the origin header |
| `tests/` | vitest tests, `<module>.test.ts`, with a fake API in `fake_api.ts` |
| `scripts/stub_api.mjs` | A stub API for running the site locally ([how](../how-to/contributor/run-the-website-against-a-stub-api.md)) |
| `Dockerfile` | The website's image, built from the repository's root |

More in the [website reference](frontend.md).
