# Swim Meet Almanac documentation

How the almanac works as built, kept true in the same pull request as the change it
describes, and sorted by what each page is for ([Diátaxis](https://diataxis.fr/)). New
here? Read [How the almanac works](explanation/how-the-almanac-works.md) first.

## Tutorials

Learning by doing, start to finish.

- [Write your first connector](tutorials/write-a-connector.md): write a connector for an
  imaginary club, test it against a saved page and give it a Source. Start here.
- [Run the website and add a meet to it](tutorials/run-the-website.md): run the website
  against a stub API, watch its calls, add a meet and rename it.

## How-to guides

Step by step, for a goal.

- [Add a Source](how-to/add-a-source.md): start reading a site with a connector that exists.
- [Change or disable a Source](how-to/change-or-disable-a-source.md).
- [Run one Source now](how-to/run-one-source.md), outside the hourly schedule.
- [Find out why a Source failed](how-to/find-out-why-a-source-failed.md), from its log line.
- For contributors: [add a connector](how-to/contributor/add-a-connector.md),
  [change the API and regenerate its clients](how-to/contributor/regenerate-the-api-clients.md),
  and [run the website against a stub API](how-to/contributor/run-the-website-against-a-stub-api.md).

## Playbooks

The operator's procedures, for whoever runs the almanac.

- [Release settings and the collector](playbooks/release.md).
- [Set up releases and the hourly job](playbooks/set-up-releases-and-schedule.md), once.
- [Unstick a Refresh left running](playbooks/unstick-a-refresh.md).
- [Deploy the website](playbooks/deploy-the-website.md), once, behind Cloudflare.

## Reference

The facts, to look up.

- [Collector](reference/collector.md): commands, settings, limits, failure reasons, counts,
  logs and access.
- [Sources and connectors](reference/sources.md): Source settings, and the connectors there
  are.
- [Connector contract](reference/connector-contract.md): what a connector is and must do.
- [Release workflow](reference/release-workflow.md): what it does, and its secrets.
- [API](reference/api.md): where the protos and clients are, the resources, calling it,
  identifier systems, limits and lifetimes.
- [Website](reference/frontend.md): routes and their parameters, error pages, settings,
  API calls, logs and commands.
- [Code layout](reference/code-layout.md): where things are.

## Explanation

Why it is the way it is.

- [How the almanac works](explanation/how-the-almanac-works.md): how the collector, the
  service, the API and the website fit together, and what Sources, Refreshes, Snapshots,
  Activities and Meets are.
- [How the collector works, and why](explanation/collector.md): how a run goes, and the
  decisions made while building it.
- [Why the API is the way it is](explanation/api.md): AEP style, identifier systems as HTTPS
  URIs, `CANONICAL` rather than `OFFICIAL`, and whole Snapshots.
- [How the website works, and why](explanation/frontend.md): server rendering from the API,
  the weekend list, and the error pages and their reports.

## Design records

[`design/`](design/), indexed in its [README](design/README.md): the reasoning for each piece
of work, written before it is built. A record is a point in time; the pages above are kept
current.
