# Set up releases and the hourly job

Once, for whoever runs the almanac: connect the release workflow and schedule the collector.

## Set up the release workflow

Set the repository secrets in the [reference](../reference/release-workflow.md), and grant
the release's service account `ListSources` and `ApplySource` in the API. Then run the
workflow by hand to check it.

## Set up the hourly job

Run the image on a schedule, hourly, with `run` as its command and `ALMANAC_API_URL`,
`FETCH_SERVICE_URL` and, if the API's audience isn't its URL, `ALMANAC_API_AUDIENCE`. Give
the job's identity the [access in the reference](../reference/collector.md#access). Ours is a Cloud Run
job started by Cloud Scheduler, defined with the service, outside this repo.
