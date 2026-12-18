# swim-meet-almanac

A long-lived almanac of Canadian swim meets, past and upcoming. It gathers meets from club
season schedules, governing-body calendars and swimming.ca, merges sightings of the same meet,
and tracks meet package changes. Past seasons are kept, and a future meet appears as soon as
any source mentions it.

Status: being built. The design is [0001](docs/design/0001-initial-design.md); its
[implementation plan](docs/design/0001-initial-design.md#implementation-plan) lists the work.

## What's here

| Area | What it holds |
| --- | --- |
| [`api/`](api/) | The almanac API's definition, and the clients generated from it |
| [`collector/`](collector/) | Python: the collector, its connectors and the Sources they read |
| [`frontend/`](frontend/) | The website, rendered on request from the API |
| [`prototypes/`](prototypes/) | The agreed UX for the website's pages |
| [`docs/`](docs/) | How the almanac works as built, sorted by kind ([index](docs/README.md)), and the design records |

The almanac service, which merges what the collector finds into meets and serves the API, is
run by SwimBlocks separately.

## Development

```bash
uv sync
uv run ruff check .
uv run pytest -q
```

Tests need no network. A collector run fetches every page through the shared SwimBlocks
[fetch service](https://github.com/swimblocks/fetch-service), so it needs
`FETCH_SERVICE_URL` and to be one of the service's callers.

The website is Node (see [frontend/README.md](frontend/README.md)):

```bash
cd frontend && npm ci && npm run lint && npm run typecheck && npm test
```

See [CONTRIBUTING.md](CONTRIBUTING.md) for how to contribute. Coding agents start at
[AGENTS.md](AGENTS.md).
