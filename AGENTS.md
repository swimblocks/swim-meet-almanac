# Agent guide — swim-meet-almanac

A long-lived almanac of Canadian swim meets, past and upcoming. A collector reads each source
through its connector and sends what it finds to the almanac service, which merges sightings
of the same meet, tracks meet package changes and serves an API; a server-rendered frontend
reads that API. This repo holds the public parts: the API's definition, the collector and
its connectors, the frontend and the prototypes.

## Canonical rules

Read the Swimblocks organization standards before making changes:

- [Agent guide](https://github.com/swimblocks/.github/blob/main/AGENTS.md), including the
  work loop (**issue → branch → hand off; agents do not open the PR or self-merge**)
- [Contributing standards](https://github.com/swimblocks/.github/blob/main/CONTRIBUTING.md)
- [Development setup](https://github.com/swimblocks/.github/blob/main/docs/development.md)

## Design

- [`docs/design/`](docs/design/) holds the design records, indexed in its
  [README](docs/design/README.md). [0001](docs/design/0001-initial-design.md) is the
  design; its [implementation plan](docs/design/0001-initial-design.md#implementation-plan)
  lists the v1 work items.
- The rest of `docs/` holds how the almanac works as built, sorted by kind: `tutorials/`,
  `how-to/`, `playbooks/`, `reference/` and `explanation/`, indexed in
  [`docs/README.md`](docs/README.md). Keep it current with the code
  ([CONTRIBUTING.md](CONTRIBUTING.md#design-docs)).
- [`prototypes/README.md`](prototypes/README.md) says what each page of the site shows.

## Repository rules

Summaries; the full rules and their reasons are in
[CONTRIBUTING.md](CONTRIBUTING.md#repository-rules).

- This repo is public: no cloud project IDs, buckets, regions or service URLs in code, docs,
  issues or logs.
- Never commit crawl output: `state/`, `site/`, `out/`, `new_files/`, `*.tar.gz`.
- Fixtures hold no personal data; scrub contacts from saved meet packages.
- Parser tests use saved fixtures, never live sites.
- Build the frontend to the prototypes' UX, but never depend on prototype code.
- Areas (`api/`, `collector/`, `frontend/`) import each other only through the generated
  clients.
- Collector tests are flat, `collector/tests/test_<module>.py`, with fixtures in
  `collector/tests/fixtures/<area>/` ([CONTRIBUTING.md](CONTRIBUTING.md#tests)).
- Run `uv run ruff check .` and `uv run pytest -q` before handoff.
