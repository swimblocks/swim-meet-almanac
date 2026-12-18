# Release workflow

What the release workflow does and the secrets it needs. To release, see [the
playbook](../playbooks/release.md).

[`release.yml`](../../.github/workflows/release.yml) runs when a release is published, and
by hand. It builds and pushes the collector's image and the website's, each tagged with the
release's tag (the commit, when run by hand) and its commit, then runs `apply-sources`. It needs these
repository secrets. Without all of them but `ALMANAC_API_AUDIENCE` and `FRONTEND_IMAGE`, its
`ready` job posts a notice and nothing else runs.

| Secret | What it is |
|---|---|
| `GCP_WORKLOAD_IDENTITY_PROVIDER` | The Workload Identity Federation provider GitHub Actions signs in through |
| `GCP_RELEASE_SERVICE_ACCOUNT` | The service account the release acts as |
| `COLLECTOR_IMAGE` | Where the collector's image goes, `<registry host>/<path>/almanac-collector`, without a tag |
| `FRONTEND_IMAGE` | Optional: where the website's image goes, likewise ([frontend/README.md](../../frontend/README.md)). When not set, that image is not published |
| `ALMANAC_API_URL` | The API |
| `ALMANAC_API_AUDIENCE` | Optional: the audience of the API's ID tokens; `ALMANAC_API_URL` when not set |
