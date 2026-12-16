# Find out why a Source failed

Work out from its log line what went wrong with a Source's last Refresh, and what to do about
it.

1. Look for its `refresh` log line: `reason` and `detail` say what went wrong. The same
   failure is on the Refresh in the API, except for `CREATE`, which is only in the log.
2. Match the reason in the [reference](../reference/collector.md#refresh-failure-reasons):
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
