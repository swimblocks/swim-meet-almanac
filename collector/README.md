# collector

The collector reads each Source through its connector and sends what it finds to the almanac
service as a Refresh's Snapshot. [The collector](../docs/design/0001-initial-design.md#the-collector)
in 0001 describes it, and [How the collector is laid out](../docs/design/0001-initial-design.md#how-the-collector-is-laid-out)
where its parts go.

So far it holds the fetch client, which fetches every page through the SwimBlocks
[fetch service](https://github.com/swimblocks/fetch-service), and `almanac-collector probe`,
which checks that swimming.ca's meet listing can be read that way.
