# Contributing to swim-meet-almanac

The [SwimBlocks contributing standards](https://github.com/swimblocks/.github/blob/main/CONTRIBUTING.md)
apply to this repo; this file adds what is particular to it.

First time setting up a SwimBlocks repo? See
[development setup](https://github.com/swimblocks/.github/blob/main/docs/development.md).

Coding agents start from [`AGENTS.md`](AGENTS.md), which summarises these rules and links
back here.

## Repository rules

- **Crawl output is never committed.** What the collector finds goes to the almanac
  service, and pages and meet packages stay in the fetch service; local run output
  (`state/`, `site/`, `out/`, `new_files/`, `*.tar.gz`) is gitignored. Committing it would
  bloat the history with data that changes every day, and meet packages carry contact
  details.
- **Fixtures hold no personal data.** Saved HTML and PDF fixtures are
  the one exception to the rule above. Scrub contact names, emails and phone numbers from
  saved meet packages before committing them. Where a fixture needs people, generate them
  with Faker as the org standard describes.
- **Parser tests run against saved fixtures, never live sites.** Live pages change and go
  away, so a test that fetches one fails for reasons that have nothing to do with the code,
  and it puts load on volunteer-run sites.
- **`prototypes/` is prescriptive about UX and disposable as code.** The pages and what each
  shows are the agreed design: build the frontend to match them. The code is throwaway,
  deleted once the frontend exists, so nothing may depend on it. Deliberately promoting a
  piece into the frontend is fine; inheriting it by accident isn't. See
  [`prototypes/README.md`](prototypes/README.md).

## Design docs

Design records live in [`docs/design/`](docs/design/), indexed in its
[README](docs/design/README.md). [0001](docs/design/0001-initial-design.md) is the original
design and holds the v1 implementation plan. A new design decision gets a new record rather
than an edit to an old one.

A design record is a point in time. How the almanac works as built lives in the rest of
`docs/`, kept current in the same pull request as the code and sorted by the kinds of
[Diátaxis](https://diataxis.fr/): `tutorials/`, `how-to/` (with `how-to/contributor/` for
changing the almanac itself), `playbooks/` for the operator's procedures, `reference/` and
`explanation/`, where each part's page also records the decisions made while building it.
Add a part's pages under each kind, named for the part, and list them in
[`docs/README.md`](docs/README.md).

## Set up

```bash
uv sync                  # creates/refreshes .venv from uv.lock; nothing to activate
```

## Before you push

```bash
uv run ruff check .
uv run pytest -q
```

## Tests

Tests are flat, one file per module: `collector/tests/test_<module>.py` tests
`collector/src/almanac_collector/<module>.py`. Shared fixtures go in
[`collector/tests/conftest.py`](collector/tests/conftest.py). Saved pages and files go in
`collector/tests/fixtures/<area>/`, with any script that generates or captures a fixture
beside it, so refreshing it is one documented command. A connector's tests and fixtures live
in its own package.
