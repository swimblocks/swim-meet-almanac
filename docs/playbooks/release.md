# Release settings and the collector

Ship Source settings and a new collector image. What the workflow needs is in the [release
workflow reference](../reference/release-workflow.md).

Publish a GitHub release. The release workflow builds and pushes the image, then applies
every Source's settings. Check its `ready` job first: if it shows a notice that the secrets
are not set, nothing was released (see the [reference](../reference/release-workflow.md)).

To re-apply the settings without a release, run the workflow by hand from the Actions tab.
It also builds and pushes an image of the commit it runs on.
