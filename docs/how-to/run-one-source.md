# Run one Source now

Run a Source outside the hourly schedule, to check a fix or catch a change. All the commands
are in the [reference](../reference/collector.md#commands).

```bash
almanac-collector run --source <id>
```

The ID is the name of the Source's folder under `collector/sources/`, such as
`swimming-ca-ontario`. It runs the Source whether or not it is due, against the API that `ALMANAC_API_URL` names,
and exits 1 if it failed. It needs the same settings and access as the hourly job.
