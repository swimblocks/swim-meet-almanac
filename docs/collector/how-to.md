# Collector how-to guides

Recipes for jobs that come up when running and extending the collector. They assume you
know what Sources, connectors and Refreshes are; if not, start with the
[tutorial](tutorial-write-a-connector.md) or the [explanation](explanation.md). Commands,
settings and limits are in the [reference](reference.md).

## Add a Source

1. Make `collector/sources/<id>/source.yaml`, with the Source's settings in the API's JSON
   form, as YAML. The ID is lowercase letters, digits and hyphens, such as `row`.
2. Beside it, write a `README.md` saying what the Source is, what it gives and doesn't, and
   anything odd about its site. [`swimming-ca-ontario`](../../collector/sources/swimming-ca-ontario/README.md)
   is an example.
3. If you can reach the fetch service, try it: `almanac-collector run --dry-run --source <id>`
   writes its Snapshot to `out/<id>.json`. Don't commit `out/`.
4. Run `uv run pytest -q`, which checks that every Source loads, and open a pull request.

The Source starts running at the next release.

## Change or disable a Source

Change its `source.yaml` in a pull request. To stop reading a site, set `mode: DISABLED`, or
remove the Source's folder: either way, at the next release it is applied as disabled, and
its Activities stay as last seen.

## Add a connector

The [tutorial](tutorial-write-a-connector.md) walks through one. For a real connector, also:

- Save the pages it reads in its `tests/fixtures/`, with nothing personal in them: no names,
  emails or phone numbers. Until `almanac-collector capture`
  ([#20](https://github.com/swimblocks/swim-meet-almanac/issues/20)) exists, save each page
  from your browser and cut it down to what the tests need. Say in its README where each fixture came
  from and when.
- Test, at least: a normal page, an empty one, and a page it can't read, which must fail the
  run rather than return less.
- Write its `README.md`: its options, what it reads and what it doesn't, and a table of its
  fixtures.
- Add its tests to `testpaths` and its module to `known-first-party` in the root
  `pyproject.toml`, and add it to the [reference's list of connectors](reference.md#connectors).

## Run one Source now

```bash
almanac-collector run --source <id>
```

It runs the Source whether or not it is due, against the API that `ALMANAC_API_URL` names,
and exits 1 if it failed. It needs the same settings and access as the hourly job.

## Find out why a Source failed

1. Look for its `refresh` log line: `reason` and `detail` say what went wrong. The same
   failure is on the Refresh in the API, except for `CREATE`, which is only in the log.
2. Match the reason in the [reference](reference.md#refresh-failure-reasons):
   - `FETCH`: check the fetch service's logs for the URL. A site that is down recovers by
     itself; a robots.txt that now disallows the page needs a look at the Source.
   - `PARSE`: the site changed. Save the new page as a fixture, write a test that fails on
     it, fix the connector and release.
   - `TIMEOUT`: look in the fetch service's logs for a slow site. A run that died shows as a
     `run_started` with no `run_finished`.
   - `CRASH`: a connector this image doesn't have clears once the release's image is
     deployed. Anything else is a bug in the connector.
   - `APPLY`: the detail has the gRPC code and the API's message.
   - `CREATE` with `FAILED_PRECONDITION`: the Source was probably disabled during the run.

## Unstick a Refresh left running

Do nothing: the next hourly run fails any Refresh that has been `RUNNING` for more than 30
minutes, with `TIMEOUT`.

## Release settings and the collector

Publish a GitHub release. The release workflow builds and pushes the image, then applies
every Source's settings. Check its `ready` job first: if it shows a notice that the secrets
are not set, nothing was released (see the [reference](reference.md#the-release-workflow)).

To re-apply the settings without a release, run the workflow by hand from the Actions tab.
It also builds and pushes an image of the commit it runs on.

## Set up the release workflow

Set the repository secrets in the [reference](reference.md#the-release-workflow), and grant
the release's service account `ListSources` and `ApplySource` in the API. Then run the
workflow by hand to check it.

## Set up the hourly job

Run the image on a schedule, hourly, with `run` as its command and `ALMANAC_API_URL`,
`FETCH_SERVICE_URL` and, if the API's audience isn't its URL, `ALMANAC_API_AUDIENCE`. Give
the job's identity the [access in the reference](reference.md#access). Ours is a Cloud Run
job started by Cloud Scheduler, defined with the service, outside this repo.
