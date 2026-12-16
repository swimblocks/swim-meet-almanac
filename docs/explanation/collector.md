# How the collector works, and why

The collector reads each Source through its connector and sends what it finds to the almanac
service. This page explains how a run goes and why it is built the way it is. The design it
started from is [0001](../design/0001-initial-design.md#the-collector), a record of what was
decided at the time; this page is kept current with the collector as built. Exact values are
in the [reference](../reference/collector.md).

## The pieces

- **A Source** is one site the almanac reads, such as swimming.ca's listing for Ontario. Its
  settings live in `collector/sources/<id>/source.yaml`.
- **A connector** is the code that reads one kind of site. Many Sources can share one: every
  province's swimming.ca listing uses the `swimming-ca` connector, with its own options.
- **A Refresh** is one run of one Source. If it succeeds, it carries a **Snapshot**: every
  Activity the Source shows at that moment.
- **The fetch service**, which SwimBlocks runs, fetches every page. It handles robots.txt,
  politeness, caching and retries, so connectors never do.

The collector keeps no state. What is due, what ran and what failed are all read from each
Source's Refreshes in the API, so any copy of the collector can run, and a run that dies
loses nothing but its own Refresh.

## How a run goes

Every hour, the job starts `almanac-collector run`.

1. **It cleans up.** A Refresh still `RUNNING` long after it started belongs to a run that
   died. The collector fails it, so the Source's health shows the failure and the Source can
   run again. It waits for the time limit plus 15 minutes' grace, so it never fails a Refresh
   that a live run is still writing.
2. **It picks the Sources that are due.** A Source is due when its last success is older
   than its refresh interval, and its last attempt started more than an hour ago. The second
   rule stops a Source that keeps failing from being tried every hour.
3. **It runs them one at a time.** For each, it creates a Refresh, runs the connector, then
   writes the Snapshot and applies the Refresh. Applying is the service's work: it returns an
   Operation, and the collector doesn't wait for it. Any failure is recorded on the Refresh,
   and the run moves on.

A connector always reports everything the Source shows, not what changed. The service works
out the difference. That is why a connector raises instead of returning less: a Snapshot
missing half its meets would tell the service they were gone.

## Decisions made while building it

0001 set the direction. Building the collector settled some details, and changed two.

### A connector runs in a thread, not a process

0001 said to run each connector in its own process. The collector runs it in a thread with a
15-minute limit instead. When the limit passes, the Refresh fails with `TIMEOUT`, the run
moves on, and the connector's fetcher is stopped: every fetch it makes after that fails, so
it ends at its next fetch. A thread that never fetches again ends when the hourly job's
process exits.

A process would let the collector kill a stuck connector outright. But everything would have
to cross the process boundary: the Snapshot, the pages and the record of what was fetched.
The connector, its options and the fetcher would have to be picklable, and so would the
fakes in the tests. For connectors that fetch pages and parse HTML, stopping the fetcher
gets the part that matters, which is that the abandoned run does no more network work.

The cost: a connector stuck in pure computation, never fetching, keeps its CPU and memory
until the job exits, at most an hour later. That is worth revisiting when a connector does
heavy work between fetches, such as reading meet packages.

### Every call to the API has a deadline

Each call has one minute. A healthy service answers in well under a second, and even the
largest call, a Snapshot of up to 4 MiB, takes seconds. Without a deadline, a stalled
service could hold the whole hourly run. A call that times out fails its Refresh as `APPLY`,
and the Source runs again in an hour, so a false timeout costs little.

### Creating a Refresh is retried once, and its failure doesn't stop the run

CreateRefresh carries an idempotency key, so calling it twice creates one Refresh. When it
fails in a way that may mean the call never arrived (`UNAVAILABLE`, `DEADLINE_EXCEEDED`), the
collector tries once more with the same key. If it still fails, there is no Refresh to fail,
so the Source's outcome is logged with the reason `CREATE`, and the run goes on to the next
Source. The usual cause is a Source disabled while the run was under way.

### Settings are applied at release, and a missing folder or file is an error

A Source's settings change only through a pull request, and take effect at the next
release: the release publishes the image first, so a setting ships with any code it needs,
then applies the settings. A Source whose folder is gone is applied as disabled, which keeps
its Activities as last seen. Because of that, `apply-sources` refuses a settings folder that
doesn't exist, and a Source's folder without its `source.yaml`. Reading a mistyped path as
"no Sources" would disable every Source, and a renamed file would disable its Source.

### Connector folders are named in snake_case

0001's layout named connector folders like their connectors, such as `sportsengine-motion/`.
The org names directories in snake_case, so the folder is the name in snake_case:
`collector/connectors/swimming_ca/` holds the `swimming-ca` connector. Source folders keep
their Source's ID, such as `swimming-ca-ontario`, because the ID is the API's.

### What swimming.ca's statuses mean

0001 asked which statuses swimming.ca's listing shows. They are Awaiting Approval, Listed,
Active (entries open, with a deadline) and Cancelled. The connector reports each as the
Activity's reported state, and keeps the listing's own words too, so a status it doesn't
know yet isn't lost. A cancelled listing cancels its Meet. Whether "Listed" means the meet
is sanctioned isn't said anywhere on the listing, so the almanac doesn't assume it.

A month with no meets says "No Meets Found". A listing with no meets that doesn't say so
fails as `PARSE`: it is more likely a page cut short or a new layout, and its Snapshot would
mark every meet gone.

## Not built yet

These are in 0001 but not in the collector yet:

- `almanac-collector validate`, which checks a Snapshot file against the API's definition,
  and `almanac-collector capture`, which saves a page as a fixture
  ([#20](https://github.com/swimblocks/swim-meet-almanac/issues/20)).
- A trace ID carried into every API call, so a run can be followed through the service
  ([#21](https://github.com/swimblocks/swim-meet-almanac/issues/21)).
