# 0001 — Initial design: Swim Meet Almanac

Status: approved 2026-11-11; revisions approved 2026-12-03

Revised: 2026-11-27 — what the almanac reads. v1 reads only what crawlers may read:
swimming.ca's listings, not its meet pages or the host of its meet packages. Meet packages
come from club pages instead.

Revised: 2026-12-02 — how it is built, rewritten. A **collector** runs each source on its own
schedule and sends what it finds to the **almanac service**, which merges it into meets,
keeps every change and serves an API whose definition is public; a server-rendered
**frontend** reads that API.
It replaces a single daily run publishing a static site. This record now covers what the
almanac decides and its public parts: the collector, its sources and the frontend. The
service, including the design of its API, has its own record in the private service repo;
the API's definition is public, in `api/`.

Both revisions amend this record in place: what had been built (the repo's scaffold and a
probe of the sites) doesn't depend on what changed.

## Why this exists

Swimming Canada's meet listing on swimming.ca is the official place to find a meet, but
listing there is not required until a meet is sanctioned, and for many common meet types
that happens only a few weeks out. Meanwhile, most clubs publish their **whole season's
meet schedule** on their own websites months in advance — both the meets they plan to
host and the meets they plan to attend. Swim Ontario and Swimming Canada also announce
their own hosted meets (championships etc.) a season or more ahead.

Today the only way to see the full season is to visit swimming.ca and then search the web
and individual club websites one by one. That's what a club planning its own meet
schedule has to do (who is already hosting on a given weekend?), and so does an official
or a family planning their season (what meets fall on the weekends we're free?).

**Swim Meet Almanac** gathers all of that into one searchable website, built on an API
whose definition is public, kept current as its sources change, and keeps a history of every change so that it can grow
into more (e.g. people subscribing to notifications about a meet).

## Goals (v1)

1. **One list of every known meet** — past and upcoming, across seasons — for **all Ontario
   meets plus Swimming Canada's own national meets wherever they are held** (e.g. Trials in
   BC), combining:
   - meets clubs say they are hosting or attending (from club calendars and schedules),
   - meets announced by governing bodies (Swim Ontario, Swimming Canada hosted meets),
   - meets listed on swimming.ca.
2. **One record per meet.** What each source says is merged into one meet, so a meet goes
   from "planned" to "sanctioned" without becoming a duplicate, and the facts shown follow
   who is authoritative (see [Authority](#authority-which-facts-a-meet-shows)).
3. **Clubs that say they're going.** A meet on a club's calendar is there for its families
   to plan around, so it counts as the club planning to attend. This is a *minimum* set of
   clubs to expect, not an entry list, and the website says so.
4. **Disagreements are visible.** Where a source's dates, pool, location or course differ
   from the authoritative ones (session times too, once meets have programs), the meet
   keeps both and flags the source, so a host can find clubs that missed or didn't fully
   process a change.
5. **Meet package and event file tracking.** Every meet package PDF and event file (`.ev3`,
   usually zipped, from Hy-Tek Meet Manager, the meet software most Canadian meets run on)
   a source links is tracked by content: every
   distinct version is kept, the current one is chosen (see [Meet packages](#meet-packages)),
   and the meet shows when it last changed. Knowing *that* and *when* a meet package changed
   is already better than swimming.ca offers.
6. **Change history.** Everything that changes about a meet, from any source or any person,
   is recorded in an append-only history: the meet's own timeline, the "recently changed"
   page, and later the feed for notifications.
7. **Kept current, per source.** Each source refreshes on its own polite schedule, and what
   it changes reprocesses only the meets it touches.
8. **An API with a public definition, and a website** built on it. The definition is a
   published contract others can build on: another frontend, a club management app pushing
   its meets to us, or another implementation of the same API. In v1 only our own
   components call ours; outside callers come with sign-in.
9. **Easy to contribute to.** The collector, its sources, the frontend and the API's
   definition are public; a contributor can run and test them without any cloud access.

## Non-goals (v1)

- **Notifications / subscriptions.** The change history must make them possible later; v1
  doesn't send anything.
- **Explaining *what* changed inside a meet package** (warm-up times, session start times,
  event order, which events are in which session). That's the most valuable future feature,
  because these are the changes people can easily miss, but v1 only detects *that* a file
  changed. Meet managers don't necessarily update the `.ev3` when sessions are restructured
  (only when event numbering changes), so that feature must read the PDF timeline, not rely
  on the `.ev3`.
- **A meet's program** (sessions, events, rounds; see
  [Later: a meet's program](#later-a-meets-program)). The model is sketched so v1 heads the
  right way; v1 doesn't build it.
- **Results.** v1 doesn't gather results; for a meet that has happened it links to where
  they're posted.
- **Data downloads** (`meets.json`, CSV, dated snapshots). The data will be downloadable;
  what exactly is decided well after v1. The website is the way to the data until then.
- **Outside callers.** The API is shaped for hosts, clubs and push sources to write, and
  for others to read, with per-resource permissions; in v1 only our own components and the
  operator (whoever runs an almanac: for ours, the author) call it.
- **Provinces other than Ontario** (beyond Swimming Canada national meets). Design for them;
  don't build them.
- **AI/LLM extraction.** v1 uses hand-written parsers only. An AI model is expected
  eventually for sources parsers can't handle; the source contract must leave room for it.
- **Month-calendar view.** Wanted later as a second view of the same data.
- **Conflict analysis** ("should ROW host that weekend?").

## Anti-goals (would make this a failure even if it "works")

- **Passing off club plans as official.** Every meet must clearly show its status and where
  its facts came from. A meet only seen on club calendars must never look sanctioned.
- **Passing off a copy as the official meet package.** The official meet package is the most
  recent one posted to swimming.ca. Every other copy is shown as a copy, with where we found
  it.
- **Silent staleness.** If a source stops working, that must be visible (coverage page,
  source health), not quietly drop meets.
- **Being a nuisance to club websites.** Every fetch the collector makes goes through
  SwimBlocks' shared [fetch service](#how-it-fits-together): polite, identifiable, within
  robots.txt, conditional requests. (A
  contributor saving fixtures fetches a few pages directly, as themselves; see
  [Testing a connector](#testing-a-connector).)
- **Showing contact details we don't need.** Meet packages list organizing-committee names,
  emails and phone numbers, and clubs' own info sheets add more. That's public information,
  but no v1 feature needs it, so v1 doesn't extract it or show it, and the website links
  only to current meet package copies, never to info sheets or old versions. A future
  feature (say, a "volunteer to officiate" button) may bring some of it in deliberately.

## How it fits together

```mermaid
flowchart LR
  fetch["fetch service<br/>(SwimBlocksBot)"]
  collector["collector<br/>(Python, public)"] -- fetches through --> fetch
  collector -- "Refreshes and their Snapshots" --> service["almanac service<br/>(Go, private)"]
  release["release workflow<br/>(public repo)"] -- "Source settings, club list" --> service
  frontend["frontend<br/>(Next.js, public)"] -- "reads, for its visitors" --> service
```

Names in capitals are resources in the almanac's API ([The API at a glance](#the-api-at-a-glance)).

- A **Source** is a site that publishes swimming activities: swimming.ca's listings, a
  governing body's calendar, one club's website. Each one it announces is an **Activity**:
  a meet, a time trial, a camp or a team social, with dates, something a club or family
  plans around. (*Activity*, not *event*: in the almanac "event" means only a numbered race
  in a meet's program, as in Swimming Canada's rulebook.) The files and pages an Activity
  links (meet package, event file, results) are its **Documents**.
- **The collector** runs the Sources. It is started on a schedule (hourly in our
  deployment). For each Source that is due, it runs that Source's **connector**: the code
  that reads one kind of site, crawling it through the fetch service and parsing what it
  fetched. One connector can serve many Sources, such as every club on SportsEngine Motion.
  Each run is a **Refresh**. A successful one writes a **Snapshot**, the collection of every
  Activity it found, and then applies it. The collector keeps no state of its own and needs
  only the API's definition and a token, so anyone can point it at their own service.
  [The collector](#the-collector) covers it.
- **The fetch service** is SwimBlocks' shared fetcher, used by all its crawlers. It fetches
  a page politely (spacing requests to each site, obeying robots.txt, making conditional
  requests), signs each request as **SwimBlocksBot** so sites can tell who is asking,
  caches what it gets, and keeps each version of a page as a **revision**. It is private to
  SwimBlocks.
- **The almanac service** owns everything after that: unpacking each Snapshot into the
  Source's Activities, matching Activities of kind meet into **Meets** (a Meet is the best
  information we have about one real meet, reconciled from every Activity matched to it),
  deciding each Meet's facts by the rules in
  [What the Almanac decides](#what-the-almanac-decides), overrides, and recording every
  change as a **revision** of what it changed. Ours is in a private repo; the definition of the API it
  implements is public.
- **The release workflow**, the public repo's CI on each release, publishes the collector
  and frontend images, then applies every Source's settings and the club list to the API
  with plain API calls.
- **Push Sources** skip the collector and write through the API themselves, with their own
  permissions (later).
- **The frontend**, the website, uses only the API's read methods, so anyone can replace
  it with their own.
- **Languages:** Python for the collector and its sources (uv, ruff, pytest), TypeScript for
  the frontend (Next.js, pnpm), Go for the service.

| Repo | Area | What it holds |
|---|---|---|
| public `swim-meet-almanac` | `api/` | The API's definition (protocol buffers; see [The API at a glance](#the-api-at-a-glance)), its OpenAPI document, and the generated Python and TypeScript clients |
| | `collector/` | Python: the collector and the library connectors build on, a package per connector, a folder per Source |
| | `frontend/` | Next.js, server-rendered, generated TypeScript client |
| | `prototypes/`, `docs/` | |
| private `swim-meet-almanac-service` | | Our almanac service and its deployment |

## What the Almanac decides

The service applies these rules. They are here because they are what the website shows and
what any implementation of the API must do.

### What happens to a Refresh

- **A Snapshot is complete.** Anything it doesn't include is gone from that Source. v1
  accepts whole Snapshots only; partial ones may come later.
- **A failed Refresh writes no Snapshot**, so it changes no Activities: a failing Source
  never marks its Meets as no longer shown. The Refresh is still recorded, so the failure
  shows on the coverage page.
- **Applying** compares the Snapshot with what the Source showed before, so only new,
  changed and gone Activities go further, and only the Meets they touch are reconciled
  again. A Source's Refreshes are applied in the order they were made, and applying the same
  one twice changes nothing. The Refresh shows when all of that is done.
- **Push Sources choose their path.** A push Source may write Refreshes, edit Activities
  directly, or both; a later Snapshot is still its complete view. Direct edits use the
  Source's own keys, so retries are safe. v1 builds the Refresh path, which our own Sources
  use; direct Activity writes are in the API's definition and built when the first outside
  writer arrives. Until then a Source set to push simply isn't pulled.

### Matching activities into meets

- **Identifiers first.** Activities sharing a swimming.ca meet ID or sanction number are
  the same meet.
- Otherwise the host and dates: the same host and overlapping or nearby dates, with the
  names as supporting evidence. Names vary ("Winter Invite", "MAC Winter Invitational
  2027", "MAC Winter Invite Meet"), so they are compared after normalising (dropping the
  year, the host's name or initials, "meet", "invite" and "invitational") by edit distance
  or shared words. That is enough to keep apart two meets one host runs close together (a
  time trial and an invitational the same weekend) and to back up a match on host and
  dates. Asking a cheap language model whether two names are the same meet is a later
  option for pairs that stay ambiguous; v1 uses no AI (see [Non-goals](#non-goals-v1)).
- The host is a club where the collector could resolve the source's name for it against
  the [club list](#club-list); otherwise the name itself is compared.
- Several activities from one source can be one meet.
- Prefer a missed merge (two records) over a wrong merge (two meets glued together); keep
  why activities were matched inspectable.
- Mistakes are fixed by overriding an activity's meet.

### Authority: which facts a meet shows

A meet's facts (name, dates, host, pool, location, course) are the almanac's current
understanding of it. Whenever one of its activities changes, each fact is decided again from
all its current activities, and stored on the meet with the activity it came from:

1. **Sanctioned:** swimming.ca's listing and the official meet package (the most recent
   meet package posted to swimming.ca) are official. A date or time change on the host's
   website that is not in the official meet package is *not* official, and shows as the
   host disagreeing.
2. **Listed or planned:** the **host's** own activity is authoritative. The host is usually
   a club, sometimes Swimming Canada or a provincial section. A meet listed on swimming.ca
   before sanctioning is advertising with thin data, so the host still wins.
3. **Everyone else** (attending clubs, other calendars) fills only facts the host hasn't
   given, or every fact when we haven't found the host's activity, and the meet says so.

Overrides beat all three. A source whose activity holds a different value from the decided
one is a **disagreement**, kept per fact and flagged on the meet page; name variants are
never disagreements.

### Status

- **Planned**: not on swimming.ca. Shown in plain words as announced, not sanctioned.
- **Listed**: on swimming.ca, not yet sanctioned.
- **Sanctioned**: sanctioned, as far as swimming.ca's listing shows. The builder verifies
  what the listing exposes; if it doesn't distinguish listed from sanctioned, the two
  collapse and the website says so.
- **Completed**: once the meet's dates are over, checked daily. Edge cases (only some
  sessions ran) are left for later; an override can set any status.
- **Cancelled**: only when swimming.ca, the host or an override says so.
- **Replaced**: this record was replaced by another meet, for instance as a duplicate (after
  the *replaced-by* link in [HL7 FHIR](https://hl7.org/fhir/), the healthcare data
  standard). Its activities belong to the meet that replaced it from then on,
  its old address redirects there, and it can still be read.

A postponement is a date change, not a status. A meet that drops off a source keeps its
status and shows **"no longer shown by <source> since <date>"**; the almanac never calls a
meet cancelled because it vanished.

Splitting a meet is an edit: make a new meet and point activities at it. When a recompute
splits a meet by itself, the side keeping the meet's identity is the one with the
swimming.ca activity, else the host's, else the oldest activity.

### Meet packages

- **Copies.** Meet packages are found wherever a source's pages link one; in v1 that is club
  pages, since swimming.ca's own copy can't be crawled (see
  [swimming.ca](#1-swimmingca-listings)). For the 2026 BTSC Trojan Cup, two attending
  clubs' PoolQ event pages linked a copy byte-for-byte identical to the official one, the
  host city's tourism site had an older version, and the host club's site had none.
- **Reading them.** The source fetches each linked file through the fetch service as part
  of its run. A shared helper in the collector decides its kind from its content and, for a
  meet package, reads its "Brief Meet Information" block: name, dates, host, pool, course,
  its version and its "LAST UPDATE" date, but never the contacts. The snapshot carries what
  it found.
- **Versions.** Copies with the same content hash are one version, wherever they were
  found. The current version is the official one when we have it; otherwise the newest by
  the meet package's own "LAST UPDATE" date or version, then the host's copy, then when we
  first saw it. An older copy found later never replaces a newer one.
- **The official meet package.** A person with permission to edit the meet or the source
  adds the link to the most recent meet package on SportLoMo (the membership and sanctioning
  system Swimming Canada serves meet packages from) to the swimming.ca source's activity.
  When the collector next runs that source, it fetches each link a person added, as
  **SwimBlocks-Fetcher** once that exists (the fetch service's planned second identity, for
  addresses a person asked for, which obeys only robots.txt rules that name SwimBlocks), and
  includes what it finds; that content is
  official, and copies then show as the same as, older than or different from it. Until
  then the link is recorded but can't be read (SportLoMo's robots.txt turns crawlers away),
  so every copy is labelled as not confirmed to be the latest official version. Links are
  added for the meets someone cares about, not for every sanctioned meet, so most meets
  keep that label. (Unknown: whether a re-upload on swimming.ca keeps the attachment ID. If
  not, the link must be set again for each revision; a club copy newer than the official
  one prompts it.)
- **Old versions** are kept by reference to the fetch service, which holds the files: the
  almanac never stores a file's bytes. The fetch service keeps a replaced version for as
  long as its caller asks, a year by default, which a connector can lengthen for meet
  packages if a future "what changed" feature needs it. The website shows earlier versions by version and
  date only, with no links.

### Overrides

- **An override is a field on the resource it fixes**, not a separate kind of record:
  - on a **meet**: any fact, the status, the meet it was replaced by, or "don't trust
    source X for this meet" (its activities still show, but supply no facts and raise no
    disagreements);
  - on an **activity**: which meet it belongs to (splits and joins), and its kind ("this is
    not a meet").
- A source that shouldn't supply some facts anywhere (say, a club whose calendar dates are
  unreliable) says so in its [settings](#source-settings), like any other setting.
- Recomputes fill in only what isn't overridden. Every override is a change in the history,
  with who and when; that is the audit trail.
- In v1 only the operator sets overrides, with plain API calls. The API is shaped so hosts
  and clubs can be given permission on their own meets later.

## The API at a glance

The API follows the AEPs (API Enhancement Proposals, [aep.dev](https://aep.dev): community
rules for resource-oriented APIs, which SwimBlocks APIs follow per
[.github design 0006](https://github.com/swimblocks/.github/blob/main/docs/design/0006-aep-apis.md)),
and its definition, in `api/`, is the reference. Every request carries an OpenID Connect
ID token, reads included, and needs a **grant**: permission for that caller to call that
method on that resource. The service trusts a configured list of token issuers; nothing
assumes a particular one. In v1 every caller is ours. The frontend reads on behalf of its
visitors, as the anonymous user, who may read everything; outside readers come later, with
sign-in.

| Resource | What it is | Written by | Read by |
|---|---|---|---|
| `sources/{source}` | A Source: its settings, health and policy answers | the release workflow, from the settings files | the coverage page; the collector, for each Source's settings and to decide what is due |
| `sources/{source}/refreshes/{refresh}` | One run of a Source, succeeded or failed; its state shows applying, done or failed | the collector creates, applies or fails it | the coverage page |
| `.../refreshes/{refresh}/snapshot` | The collection of every Activity the Refresh found | the collector | anyone checking a Source's output |
| `sources/{source}/activities/{activity}` | One activity a Source announces | the service, from Snapshots; overrides by the operator | the frontend (a Meet's Sources) |
| `.../activities/{activity}/documents/{document}` | A file or page an Activity links | the service, from Snapshots; official links by the operator | the frontend |
| `meets/{meet}` | One meet: facts, where each came from, disagreements, status, Clubs going, meet packages, results | the service; overrides by the operator | the frontend |
| `.../revisions/{revision}` | Under a Meet, Activity or Document: the resource as it was after one change, and what changed, in one increasing sequence across all of them | the service | the frontend (a Meet's history, recently changed) |
| `clubs/{club}` | A club from the club list | the release workflow | the frontend |
| `operations/{operation}` | Work running in the background, such as applying a Refresh | the service | the collector; the operator |

A Meet's ID is opaque and permanent. Its `slug`, used in the website's URL
(`<start date>-<name>`), can change; old slugs keep redirecting and are never given to
another Meet. Its `identifiers` follow FHIR's Identifier type, `{system, value, use}`, for the
swimming.ca meet ID, the Swimming Canada sanction number and the SwimRankings meet ID.

### Later: a meet's program

Not built in v1; recorded so the model heads the right way. A meet's program comes from
parsing meet packages, or better from an event file when the host posts one: Hy-Tek's, or
LENEX (`.lxf`), the open XML format for swimming meet data used by Splash Meet Manager and
others.

```
meets/{m}
  sessions/{s}    date, warm-up, start time, pool, course
                  program: [{event, round, break_before, break_after, expected_start, notes}]
                  ordered, embedded; the session owns the order
  events/{e}      stable ID; number as a field; gender (incl. mixed);
                  swim style: a standard one (swim-styles/{s}) or, for an
                  off-the-wall race, a custom one embedded in the event;
                  para classes; age_groups embedded ("Boys 12&U 50 Free" timed final and
                  "Men 13&O 50 Free" prelim/final are two events)
                  rounds embedded, each with a stable key (prelim, final, swim-off-1…)
swim-styles/{s}   distance, stroke, relay count (no course), e.g. swim-styles/1500-free
```

A round's session is whichever session's program lists it, so moving the distance events
to Friday is two program edits and one recorded change, and the round keeps its identity.
A meet's dates are computed from its sessions once it has them.

## The collector

`collector/` holds the collector, the library connectors are written against, one package
per connector, and one folder per Source. The collector has one command,
`almanac-collector`:

| Command | What it does |
|---|---|
| `almanac-collector run` | Read every Source's settings from the API and run each one that is due ([below](#a-refresh-step-by-step)). `--source <id>` runs one Source now, due or not. |
| `almanac-collector run --dry-run` | Run Sources from their settings files and write their Snapshots to files instead of the API: no token needed. |
| `almanac-collector validate <file>` | Check a Snapshot file against the API's definition without an API. |
| `almanac-collector capture <url>` | Save a page as a fixture, fetched directly ([Testing a connector](#testing-a-connector)). |

### A Refresh, step by step

- **Deciding what is due:** a pull Source is due when its last successful Refresh is older
  than its refresh interval and its last Refresh started more than an hour ago, both read
  from its Source in the API. Disabled and push Sources are never run. The collector keeps
  no state, and takes each Source's settings from the API, not from its own files.
- **Cleaning up first:** a Refresh still `RUNNING` past the time limit belongs to a run that
  died; the collector fails it, saying so.
- **Running a Source:**
  1. create a Refresh;
  2. run the connector, in its own process with a time limit, so one slow or broken Source
     can't hold up the rest;
  3. on success, write the Refresh's Snapshot, then apply the Refresh, which returns an
     Operation the collector doesn't wait for: applying is the service's work;
  4. on an error or a timeout, fail the Refresh with the reason. A Source naming a connector
     this collector doesn't have fails the same way, as happens briefly when a release's
     settings arrive before its image is deployed.
- **Calls** go to the API with the generated Python client; Create takes an idempotency
  key, and Apply and Fail can be repeated, so a retried call never takes effect twice.
- **Resolving hosts and clubs:** a shared helper matches the host names connectors report
  against the club list's names and aliases, so the service can compare hosts as Clubs.

### Connectors

A **connector** is the code that reads one kind of site: the PoolQ connector reads every
PoolQ club's site, and each PoolQ club is a Source whose settings name it. This is the
contract every connector meets; its exact types are settled when the collector is built.
`Protocol` is Python's way to declare an interface: any class with these members fits, with
no base class to inherit, which also lets tests pass a fake `Fetcher`.

```python
class Connector(Protocol):
    """Reads one kind of site and reports every Activity a Source on it announces."""

    name: ClassVar[str]  # "poolq"; what a Source's settings name

    def collect(self, source: Source, fetch: Fetcher, today: date) -> Snapshot:
        """Return everything the Source shows now, or raise to fail the Refresh.
        source is the API's Source, such as one PoolQ club's, with its settings."""


class Fetcher(Protocol):
    """How a connector reads the web: the fetch service, saved fixtures, or direct capture."""

    def get(self, url: str, *, max_age: timedelta | None = None) -> Page:
        """The page at url. A cached copy up to max_age old will do; by default, the
        fetch service's own. Whatever the site answers, 404 included, comes back as a
        Page; FetchFailed is raised when nothing usable came back: robots.txt disallows
        it, the site is unreachable, or the fetch service gave up."""


@dataclass(frozen=True)
class Page:
    url: str            # as asked for
    final_url: str      # after redirects
    status: int         # the site's HTTP status
    content_type: str
    content: bytes
    revision: str       # the fetch service's revision of this content


@dataclass(frozen=True)
class Snapshot:
    """What the collector writes as the Refresh's Snapshot."""
    activities: list[ActivityData]   # the API's message, from the generated client
    pages: list[Page]                # every page read, so the Snapshot records revisions
```

What the collector expects of every connector:

- **Fetch only through the `Fetcher` it is given**, never the network directly. That is what
  makes every scheduled fetch polite (it is the fetch service), and what lets the same code
  run against fixtures in tests.
- **Report the complete current view.** Every Activity the Source shows now, not what
  changed; the service works out the difference. If the connector can't read something it
  needs, it raises rather than returning less: a partial view would mark Activities gone.
- **Key Activities by the Source's own identity** (a swimming.ca meet ID, a PoolQ event
  slug, a Motion event ID), so the same Activity has the same key in every Snapshot.
- **Depend only on what it fetched**, plus `today`: the same pages give the same
  Activities, so a fixed parser can rebuild a Source from pages the fetch service still
  holds.
- **Say where each Activity came from:** the page it was read from and that page's revision.
- **Fetch the documents its Activities link**, and use the shared helpers to decide their
  kind by content (Content-Type, `%PDF` or zip magic, not link text: an earlier script
  saved zips as `.pdf`) and to read meet packages.
- **Extract no personal data:** no contacts, names or phone numbers from pages or meet
  packages.
- **Don't retry, sleep or cache.** Retrying, politeness and caching are the fetch service's.
- **No AI in v1**, but nothing in the contract assumes a hand-written parser, so a
  connector can later use a model.

Every connector has the same two parts inside: a **crawl**, which chooses the pages to read
and fetches them, and a **parser**, which reads what was fetched and produces Activities.
Every connector is a crawler under SwimBlocks' policy for its bots: it reads only what
robots.txt allows for every crawler, identifies itself as SwimBlocksBot, and stops at a
challenge rather than trying to get past it.

### How the collector is laid out

```
collector/
  pyproject.toml          almanac-collector: the collector, and the library connectors
  src/almanac_collector/    build on (Connector, Fetcher, Page, Snapshot, meet package and
  tests/                    club helpers)
  connectors/
    poolq/                one package per connector, installable on its own
      pyproject.toml      almanac-connector-poolq; registers the connector "poolq"
      src/almanac_connector_poolq/
      tests/  fixtures/  README.md
    sportsengine-motion/  …
  sources/
    row/
      source.yaml         the Source's settings
      README.md           what the Source is, anything odd about its site
```

- **Each connector is its own Python package** in one uv workspace, and announces itself
  through a Python entry point (group `almanac.connectors`, e.g.
  `poolq = "almanac_connector_poolq:PoolQ"`). The collector finds connectors by that entry
  point, not by where they sit.
- **So a connector can live anywhere.** A club or platform can keep its own in its own
  repo, depending on `almanac-collector` (from git, or a package index if we ever publish
  one), and install it beside the collector. Its tests and fixtures go with it.
- **A club whose pages differ from its platform's usual layout** sets options in its
  settings, or gets a small connector of its own that subclasses its platform's.

### Source settings

Each Source's `source.yaml` is its Source resource, written in the API's JSON form as YAML:

```yaml
# collector/sources/row/source.yaml: applied as sources/row
displayName: Region of Waterloo Swim Club
kind: CLUB                     # GOVERNING_BODY, CLUB or OTHER
connector: sportsengine-motion
connectorOptions:              # the connector's own settings
  team: canrow
mode: PULL                     # PULL, PUSH or DISABLED
refreshInterval: 86400s
club: clubs/row
watchedUrlPatterns:
  - https://www.gomotionapp.com/team/canrow/page/calendar
untrustedFields: []            # Meet facts this Source never supplies
```

That file is the only place a Source's settings change. A pull request that adds a Source,
disables one or changes its schedule takes effect at the next release. The release workflow
publishes the images first, so a setting ships with any code it needs, then makes plain
API calls: it applies each `source.yaml` as its Source (`PUT /v1/sources/{id}`), applies
each Club the same way, and applies any Source whose folder is gone as disabled. Unchanged
settings write nothing. Anyone can read the settings in the API; nobody else can change them
there. Disabling a Source keeps its Activities as last seen. A site owner who wants their
site read differently, or not at all, can open an issue or a pull request.

### Policy watch

Each Source's settings list the URL patterns its access depends on, including ones it hopes
to read but can't yet. A pattern uses robots.txt's own syntax, a path with `*` and `$`, so
it can stand for pages that differ for every meet: swimming.ca's meet pages are
`https://www.swimming.ca/swim-meet/*`. When the collector runs a Source and its last check
is more than a day old, it asks the fetch service, for each pattern, whether URLs matching
it are allowed: all of them, none, or only some, with the rules that decide. It records the
answers on the Refresh, even if the rest of the run fails. When an answer changes, it logs
an event and the operator is alerted. A change in a site's policy that changes none of our
answers (a changed Content-Signal, say) is logged as a note. The collector never parses
robots.txt for its runs: the fetch service's reading of it is the one that decides what gets
fetched. Checking patterns is a planned fetch service addition.

### Testing a connector

- **Parsers are tested against saved fixtures, never live sites,** with a `Fetcher` that
  answers from the connector's `fixtures/` folder. Fixtures hold no personal data: scrub
  contacts from saved meet packages.
- **Capturing fixtures without cloud access:** `almanac-collector capture` fetches a page
  directly from the contributor's machine, identifying as the contributor (not
  SwimBlocksBot), checking robots.txt itself with Python's `urllib.robotparser`, and
  fetching one page at a time. It is the one place the collector reads robots.txt, and it is
  for saving fixtures only; scheduled runs always go through the fetch service.
- **A Source's output is checked** with `almanac-collector run --dry-run` and `validate`,
  without an API or a token.
- Crawl output is never committed.

## Sources

### 1. swimming.ca listings

- Listing: `https://www.swimming.ca/events-results-hub/upcoming-meets/?province=<id>&month=`
  (Ontario province id `63456`). The author's earlier script (`meet-package-finder`, not
  published) only read the first page with an empty `month=`; the source must handle paging
  or iterate months so nothing is missed, and also capture national (Swimming Canada) meets.
- **The listings only.** Each row gives the meet's dates, name, governing body, host club,
  course, meet type, status and entry deadline, and links its meet page, for example:
  *Nov 27-29 · 2026 BTSC Trojan Cup · Swim Ontario · Barrie Trojan Swim Club · Short Course
  Meters · Invitational (open) · Active · Nov 11th*. The builder verifies which statuses
  appear and maps them to the meet statuses.
- **Meet pages** (`https://www.swimming.ca/swim-meet/<id>/`; `<id>` is the stable meet ID)
  are **not fetched**: robots.txt has a second `User-agent: *` group that disallows
  `/swim-meet/` (and `/swimmer/`) under "Protect high-value scraping targets", and the pages
  sit behind a Cloudflare managed challenge for every automated client tried (checked
  2026-11-26 and 27). The website links each meet to its swimming.ca page as the official
  page.
- **Meet packages and event files**, linked only from meet pages, are served from SportLoMo
  (`swimming.canada.sportsmanager.ie/…/download-attachment/<meet id>/<attachment id>`),
  whose robots.txt is `Disallow: /`. Not crawled; see [Meet packages](#meet-packages) for
  how we will find un-official Meet Packages.

From the earlier script, these carry over: the listing URL and province id, the
`/swim-meet/<id>/` pattern and the PDF magic-byte check. Its retrying `get()` doesn't:
retrying and politeness are the fetch service's.

### 2. Governing-body calendars

Swim Ontario's and Swimming Canada's own hosted-meet and championship calendars, one source
each. For meets they host, the governing body is the host.

### 3. Clubs and platforms

A club's activities are the meets it hosts and the meets on its calendar. Clubs on the same
website platform tend to publish schedules in similar ways, as clubs on SportsEngine Motion
(formerly TeamUnify, also seen as GoMotion) and PoolQ do; they are the two largest
platforms in the results of [`swim-club-tech-survey`](https://github.com/swimblocks/swim-club-tech-survey).

- **Every club is its own Source** (`sources/row`, `sources/mac`), with its own folder. A
  platform's code is a reusable connector: a new Motion club's settings just say to use the
  Motion connector as-is. If that club's pages turn out to differ, its customization goes
  in its own settings, or a small connector of its own that subclasses the platform's,
  without touching any other club.
- A club on any other platform gets a connector of its own; when several turn out to share
  a format, it becomes reusable.
- **v1 covers a handful of clubs on each of the two platforms**, then grows. The author's
  three examples, **ROW, Markham Aquatic Club and Oakville**, are all on SportsEngine
  Motion, so they are its first clubs; PoolQ's handful are picked from the club list by the
  builder. Motion's events component fills itself in with script, so the crawl reads the
  data it loads (not yet investigated).
- PoolQ: the club's events list (`/events`) links each event page (`/event/<slug>`), which
  carries schema.org `Event` JSON-LD (name, dates, location) and links its sub-pages
  (`meet-info`, `meet-package`) and, for the Trojan Cup, the swimming.ca meet page.
- **Documents on club pages.** Where a club's pages link a meet package, event file or
  results, for a meet it hosts or attends, the Activity records it as a Document.
- Clubs with no Source contribute nothing; the coverage page shows that.
- **Out-of-scope meets.** If an in-scope club's calendar lists a meet outside Ontario or
  outside Canada, the meet still appears, with a **shell page** showing only what the clubs
  say: name, dates, location if given, and the clubs going. We don't crawl other provinces'
  or countries' sources to fill it in.

## Club list

Clubs come from a pluggable club-list input, which the release workflow applies to the
API's `clubs/{club}`, as it does the Source settings. Canonical future input:
`canswim-club-index` (planned in swimblocks/swim-club-tech-survey#15), which will publish `clubs.json` as a release asset.
Until it exists, read `data/clubs.json` from `swim-club-tech-survey` (fields: `name,
province, province_name, website, source_url`; 594 clubs), with each club's platform from
the survey's results. There is no club code in that data, so a small mapping in
`collector/` gives short codes ("row", "mac") and the other names sources use for the clubs
we have sources for; every other club's ID is a kebab-case slug of its name. Filter to
Ontario for v1.

## Frontend

Next.js, rendered on the server from the API's read methods through a generated
TypeScript client, calling as itself on behalf of the anonymous user; route handlers stay
thin. Meet pages are plain, fast pages that preview well when
shared in club emails; search runs live through the API's list filters.

The screens are prototyped in [`prototypes/`](../../prototypes/README.md): **prescriptive
about UX, disposable as code**, as SwimBlocks' other apps do it. The real website should
match their layout and content (not their pixels), and nothing may depend on their code.
They use fictional clubs and meets. Open `prototypes/index.html` directly in a browser.

| Prototype | Covers |
|---|---|
| [`prototypes/weekends.html`](../../prototypes/weekends.html) | Main page (weekend list) |
| [`prototypes/meet.html`](../../prototypes/meet.html) | Meet page for a meet on swimming.ca |
| [`prototypes/meet-shell.html`](../../prototypes/meet-shell.html) | Bare-bones page for an out-of-province / out-of-country meet |
| [`prototypes/changes.html`](../../prototypes/changes.html) | Recently changed page |
| [`prototypes/README.md`](../../prototypes/README.md) | Badge meanings and what isn't prototyped yet |

**Season**: a season runs Sep 1 – Aug 31. Past seasons are kept, and a meet in a future
season appears as soon as any source mentions it. The website shows the current season by
default, with earlier and later seasons reachable. There is no backfill: history starts at
the first run.

### Main page — weekend list ([prototype](../../prototypes/weekends.html))

- Meets grouped by weekend, scrolling forward through the season (past weekends reachable).
- Each row: dates, meet name, city/pool, course, host, count of clubs going, status badge,
  "Updated <date>" badge if the meet package changed recently.
- Weekends with no known meets still appear ("No meets known"): seeing empty weekends is
  part of the use case.
- Search (meets, clubs, pools) and filters: province, course, status, club going.

### Meet page ([prototype](../../prototypes/meet.html); out-of-scope meets: [bare-bones prototype](../../prototypes/meet-shell.html))

- Name, status badges, dates, host (linked to its page), pool and course, last change date,
  and for a meet on swimming.ca a prominent **Official page** link to it.
- **Meet package and event files**: file, version per the meet package, its own "last
  update" date (or "date we noticed; file has none"), a link to the current copy where we
  found it, and earlier versions by version and date only, with no links. It says whether
  the copy is confirmed as the official meet package, and points to the swimming.ca page
  for it. A meet with no copy found says so.
- **Results**, once the meet has happened: a link to where they're posted, labelled with
  where we found it.
- **Clubs that say they're going**: each linked to the page that lists the meet; labelled
  a minimum, not an entry list. A club or host whose facts disagree with the authoritative
  ones gets a small flag beside its name with the differing value (e.g. "⚑ Dec 5–6").
- **History**: plain timeline of changes for this meet, overrides included.

### Also

- **Recently changed** ([prototype](../../prototypes/changes.html)): every meet with changes
  in the last 14 days, newest first.
- **Coverage**: every source and club, its health, when it last succeeded, and whether it
  is failing.

## Logging, monitoring and alerting

- **Logs.** The collector and the frontend write structured JSON to standard output, one
  object per line, so any container platform can collect them. Each carries a trace ID
  (OpenTelemetry, W3C `traceparent`) into every API call, so a run or a page view can be
  followed through the service.
  - **The collector** logs when a run starts and ends (Sources due, run and failed;
    duration), and one line per Refresh: the Source, outcome, why it failed, duration,
    pages fetched, unchanged and failed, Activities found, and the apply Operation. A
    policy-watch answer that changes is a `policy_changed` event.
  - **The release workflow** logs each Source and Club it applied, and which changed.
  - **The frontend** logs one line per request: route, status, duration, and the API calls
    it made with their status and duration. It logs nothing about visitors beyond what the
    platform's own request logs hold.
- **Monitoring.** Each Source's health is in the API, from its Refreshes, and on the
  coverage page, so anyone can see what is failing. Metrics come from the logs, as
  log-based metrics in our deployment.
- **Alerts**, by email to the operator, in our deployment (defined with the service):
  - a Source failing its last three Refreshes, or finding no Activities when it usually
    finds some;
  - no collector run finished in the last three hours;
  - a `policy_changed` event;
  - a release whose settings failed to apply;
  - the frontend's error rate or latency above a threshold for some minutes, or its API
    calls failing.

## Repo and conventions

- **Public `swim-meet-almanac`**: `api/`, `collector/`, `frontend/`, `prototypes/`, `docs/`.
  Each area has its own toolchain and path-filtered CI, and CODEOWNERS; no imports between
  areas except through the generated clients, so a later split into repos is mechanical.
  Its CI publishes the collector and frontend container images on each release, then
  applies the source settings and club list to our API.
- **API:** AEP protos; `api-linter`, the AEP OpenAPI ruleset and buf's breaking-change check
  in CI; the OpenAPI document and the clients are generated from the protos, and no client
  package is published.
- **Collector:** Python 3.12+, uv, ruff, pytest; `beautifulsoup4`/`lxml`, `pdfplumber`; the
  fetch client; no headless browser unless a connector genuinely needs one. A connector's
  tests and fixtures live in its package; the collector's own are in `collector/tests/`.
- **Crawl output is never committed.**
- **Canada by default**, per the org rule; the pluggable sources and club list keep it
  extensible; don't generalise further without an issue.

## Approaches considered

- **A server-rendered frontend, not static pages.** Static pages generated from the API
  can't answer searches nobody generated ahead of time; a browser-only app is heavier and
  weaker for shared links. The frontend renders on request from the API.
- **One public repo and one private repo.** Early on the API changes often, and one change
  usually touches the definition, a parser and a page; one repo keeps them in one pull
  request. The public repo is laid out so a later split into separate API, frontend and
  collector repos would be mechanical. This is the pattern of open-core products such as
  Sentry (public `sentry`, private `getsentry`).
- **The collector owns both when and how sources run**, rather than the service scheduling
  sources and starting a job per source: one responsibility stays in one public place,
  and anyone can run the collector against any implementation of the API.
- **Settings applied at release, not by the collector on every run:** a setting ships with
  any code it needs, the collector only runs sources, and settings can later come from
  elsewhere (a form, a push source registering itself) without changing the collector.
- **A single daily run publishing a static site and raw data files** (this record's first
  version): every source refreshed together, and the merge redone from scratch each day.
  Replaced so each source refreshes on its own schedule, only what changed is reprocessed,
  and an API exists from the start.
- **Fixes as fields on the resources**, not a separate fix or curation resource: overrides
  are fields of the meet or activity they fix, and the change history already records who
  set them.
- **Names.** "Sighting", "mention", "claim" and "listing" were considered for what a
  Source announces; *Activity* covers meets, time trials, camps and socials, and frees
  "event" for the numbered race. "Crawler" and "fetcher" were considered for the collector;
  both already name things in the fetch service. A Source's code is a *connector*, as in
  Airbyte, where a connector is the code and a source is one configured use of it;
  "implementation", "reader" and "adapter" were considered.
- **History as a Change resource of our own**, one field-level change each, instead of
  revisions: the API shows revisions, the standard shape, and the service stores field-level
  changes underneath.

## Left to the builder

- Matching heuristics, within the rules above.
- Module layouts and the exact types of the source contract.
- Parser internals per source; the frontend's component and styling choices.

## Verification

- Every connector has parser tests against saved fixtures, covering at least: a normal page,
  an empty schedule, a meet with a meet package link, and a page that fails to parse (the
  run fails rather than returning less).
- The collector's tests, with fake fetchers and a fake API: a connector that raises fails
  its Refresh and writes no Snapshot; one past its time limit is stopped; a Refresh left
  `RUNNING` by a dead run is failed; due Sources are chosen from their last Refresh; a
  retried call doesn't take effect twice; connectors are found by entry point, including
  one installed from outside the repo.
- The release workflow's apply step, against a fake API: a removed Source folder disables
  its Source, and unchanged settings make no change.
- `almanac-collector validate` accepts every fixture Source's dry-run output.
- The API's definition passes `api-linter`, the AEP OpenAPI ruleset and buf's
  breaking-change check.
- The frontend's pages render against the fake API for each prototype's scenarios.
- Live: each v1 source's first refresh in production succeeds, and its meets appear on the
  website.

## Open items

- How SportsEngine Motion's events component loads its data, which the Motion crawl reads.
- The fetch service additions the collector relies on: the per-site policy check, taking
  URL patterns, for the policy watch, and SwimBlocks-Fetcher for the official meet package.
- Which statuses swimming.ca's listing shows, and whether they tell listed from sanctioned.
- Whether a re-upload on swimming.ca keeps the meet package's attachment ID.

## Implementation plan

Work items, in order. Each becomes an issue once the repos are split (the service design's first steps),
and is planned in detail when it is picked up. Items 2 to 5 are the **walking skeleton**:
the thinnest path from swimming.ca's listings to a page on the live website, through every
component, before any part is built out.

1. **Repo split** (the service design's first steps): this repo becomes the private service repo, and a
   new public `swim-meet-almanac` holds 0001, the prototypes, the fetch client and probe,
   and the `api/`, `collector/` and `frontend/` areas.
2. **Shared API workflow** in `.github`
   ([.github#64](https://github.com/swimblocks/.github/issues/64)'s second item): the lint
   and breaking-change jobs and fetch-service's OpenAPI post-processor, reusable by both
   APIs.
3. **API definition, first cut** (public): Sources, Refreshes and their Snapshots,
   Activities, Meets and Operations, with Get, List, Apply, Create, Apply and Fail as the
   skeleton needs them; generated Python and TypeScript clients; lint and breaking-change
   check in CI.
4. **Service skeleton** (private): `serve` with OIDC token checks, grants from
   configuration and the end-user header; PostgreSQL on Neon; the apply job, matching on
   identifiers only, and reconcile with the authority rules' sanctioned case; deployed on
   Cloud Run with its worker job.
5. **Collector and frontend skeleton** (public): `almanac-collector run` with the
   swimming.ca connector and its fixtures; the release workflow applying `sources/`; the
   hourly job; the frontend's weekend list and meet page behind Cloudflare. **Done when**
   swimming.ca's Ontario meets show on the live website.
6. **The full rules** (private): matching on host, dates and names; every authority rule,
   disagreements, states and scope; overrides; Reconcile and its daily call; re-applying
   stuck Refreshes.
7. **Revisions** (both): revisions in the API, stored as changes; the meet page's history
   and the recently changed page.
8. **Club list** (public): `clubs/` applied at release; host resolution.
9. **SportsEngine Motion connector** (public), with ROW, Markham Aquatic Club and Oakville.
10. **PoolQ connector, Documents and meet packages** (both): Documents, the shared helpers
    that tell a file's kind and read a meet package, versions and the current one.
11. **Governing-body calendars** (public): Swim Ontario's and Swimming Canada's.
12. **Coverage page, monitoring and protection** (both): Source health on the website;
    logs, alerts, the dashboard and playbooks; the budget stop.
13. **Policy watch** (public), once
    [fetch-service#42](https://github.com/swimblocks/fetch-service/issues/42) is done.
14. **The official meet package** (both), once SwimBlocks-Fetcher
    ([fetch-service#39](https://github.com/swimblocks/fetch-service/issues/39)) is done.

The previous work items (#3–#12) assumed a single daily run publishing a static site; they
are closed in favour of these.

## Future (not v1)

- The official meet package checked automatically, once SwimBlocks-Fetcher exists, and
  Swimming Canada letting SwimBlocksBot read meet pages and meet packages, or offering a
  feed.
- **A meet's program** (sessions, events, rounds, swim styles), from LENEX or Hy-Tek event
  files first and PDFs last, then what coaches search by: age groups, time standards,
  entry deadlines and limits, warm-up times per session, and field-level meet package diffs
  ("warm-up moved 7:00 → 6:30, Session 3").
- Notifications/subscriptions driven by the change history.
- Data downloads.
- Outside writers: hosts and clubs fixing their own meets, push sources with their own
  permissions; partial snapshots.
- **Results on SwimRankings**: link each past meet to its SwimRankings meet page. Its detail
  pages need a login, and robots.txt and a Cloudflare challenge keep crawlers off even the
  meet lists (checked 2026-11-27), so finding the meet ID needs another way in.
- More meet package sources for meets no club page covers: venue and tourism sites, web
  search.
- Other kinds of source, such as community event sites.
- AI-model extraction for sources parsers can't handle.
- Month-calendar view.
- Other provinces; connectors for more platforms, and more clubs on each.
- Switch the club list to `canswim-club-index` once it exists.
