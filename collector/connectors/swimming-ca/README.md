# almanac-connector-swimming-ca

The connector `swimming-ca`: reads swimming.ca's upcoming-meet listing for one province,
`https://www.swimming.ca/events-results-hub/upcoming-meets/?province=<id>&month=`
([0001, "1. swimming.ca listings"](../../../docs/design/0001-initial-design.md#1-swimmingca-listings)).

It reads the listing only. Meet pages (`/swim-meet/<id>/`) are disallowed by swimming.ca's
robots.txt and sit behind a challenge, so they are never fetched.

## Options

| Option | What it is |
|---|---|
| `province` | swimming.ca's ID for the province's listing: Ontario is `63456` |
| `provinceCode` | the province's ISO 3166-2 code, such as `CA-ON`, given to every Activity |

## What it reads

- **Pages:** the listing with no month chosen, which shows the coming months under a heading
  each, then any month the month selector offers that the first page shows no heading for.
- **Each row:** the meet page's number (the Activity's key and its
  `urn:almanac.swimblocks.org:swimming-ca-meet` identifier), dates, name, host club and
  course. A meet type with "Time Trial" in it is a time trial; every other row is a meet.
  "Short Course/Long Course Meters" leaves the course unset.
- **Not kept:** the governing body, meet type, status (Listed, Active, Awaiting Approval,
  Cancelled seen so far) and entry deadline. The API's Activity has no fields for them yet.
- **Fails the run** on a page with no listing table (such as a challenge page), a heading or
  date it can't read, or a row with no meet page link, rather than report fewer meets.

## Tests

`uv run pytest collector/connectors/swimming-ca` runs the tests against `tests/fixtures/`:

| Fixture | What it is |
|---|---|
| `listing-ontario.html` | Ontario's listing, captured 2026-12-04 and cut down to the month selector and 32 meets across 8 months |
| `listing-ontario-2027-08.html` | A month with no meets ("No Meets Found") |
| `listing-challenge.html` | Written by hand: a page that isn't a listing |

The listing names meets and the clubs hosting them, which are public organizations; it
names no people.
