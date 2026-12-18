# How the almanac works

The almanac lists Canadian swim meets, past and upcoming, from what the sites that announce
them say. This page explains how its parts fit together and what the words in the API mean.
The design it started from is [0001](../design/0001-initial-design.md#how-it-fits-together),
a record of what was decided at the time; this page is kept current with what is built.

## The parts

```mermaid
flowchart LR
  fetch["fetch service"]
  collector["collector<br/>(Python, this repo)"] -- fetches pages through --> fetch
  collector -- "Refreshes and their Snapshots" --> service["almanac service<br/>(private)"]
  release["release workflow<br/>(this repo)"] -- "Source settings" --> service
  frontend["website<br/>(Next.js, this repo)"] -- "reads, for its visitors" --> service
```

- **The collector** runs every hour. For each Source that is due, it runs the Source's
  connector, which reads the site through the fetch service, and sends what it found to the
  almanac service. It keeps no state of its own.
  [How the collector works](collector.md) explains it.
- **The fetch service** is SwimBlocks' shared fetcher. It fetches each page politely,
  obeying robots.txt and spacing its requests, and keeps each version of a page.
- **The almanac service** owns the data. It unpacks what the collector sends, matches
  sightings of the same meet into one Meet, decides which facts the Meet shows and serves the
  API. SwimBlocks runs it from a private repository; the API it implements is defined here,
  in [`api/`](../../api/), so anyone can write their own service, collector or website
  against it.
- **The release workflow** publishes the collector's and the website's images, then applies
  every Source's settings to the API ([reference](../reference/release-workflow.md)).
- **The website** renders each page on the server from the API's read methods, on behalf of
  its visitors ([How the website works](frontend.md)).

Every one of them talks to the service only through the API, with an OpenID Connect ID token
and a grant for each method ([the API reference](../reference/api.md#calling-the-api)).

## The words

These are the API's resources. A capitalised word in these docs means the resource.

- **A Source** is one site that publishes swimming activities: swimming.ca's listing for a
  province, a governing body's calendar or one club's website. Its settings come from its
  `collector/sources/<id>/source.yaml`; its health comes from its Refreshes.
- **A Refresh** is one run of one Source by the collector, whether it succeeded or failed.
  It starts `RUNNING`; the collector then applies it or fails it with a reason.
- **A Snapshot** belongs to one Refresh: every Activity the Source showed at that moment. It
  is always complete, so anything it leaves out is gone from the Source. A run that fails
  writes no Snapshot. A Refresh can also fail after its Snapshot was written, when the
  service refuses or can't apply it (reason `APPLY`). Either way, a failed Refresh changes
  no Activities.
- **An Activity** is one thing a Source announces, with dates: a meet, a time trial, a camp
  or a team social. It is not called an event, because in swimming an event is a numbered
  race in a meet's program. Applying a Refresh creates or updates the Activities its Snapshot
  lists and marks the rest `GONE`, as last seen.
- **A Meet** is the best the almanac knows about one real meet, reconciled from every
  Activity of kind `MEET` matched to it. Each fact on it, such as its dates or host, records
  which Activity it came from and how far that Source is trusted. A Meet is never deleted: a
  duplicate becomes `REPLACED`.
- **An Operation** follows work that outlasts a call, such as applying a Refresh.

## How a meet reaches the website

1. The collector creates a Refresh for a Source that is due, runs its connector, writes the
   Snapshot and applies the Refresh.
2. Applying returns an Operation at once. In the background, the service compares the
   Snapshot with what the Source showed before, so only new, changed and gone Activities go
   further. It matches each meet among them to a Meet, by a shared identifier such as the
   swimming.ca meet ID first, and decides that Meet's facts again from all its Activities.
   The Refresh becomes `SUCCEEDED`.
3. The website lists Meets with ListMeets and shows one with its slug. A visitor sees the
   change on their next page load: nothing on the website is cached by the site itself.

A Source's Refreshes are applied in the order they were created, so a slow retry never
undoes newer data, and applying one twice changes nothing.

## What is built so far

The walking skeleton: Sources, Refreshes, Snapshots, Activities, Meets and Operations in the
API; the collector with the `swimming-ca` connector; and the website's weekend list and meet
page. Clubs, meet packages, revisions, overrides, the recently changed and coverage pages,
and connectors for clubs' sites come next, in the order of the
[implementation plan](../design/0001-initial-design.md#implementation-plan). Each is a
compatible addition to the API.
