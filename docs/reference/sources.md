# Sources and connectors

Where each Source's settings live, and which connectors there are. To add one, see [Add a
Source](../how-to/add-a-source.md).

## Source settings

`collector/sources/<id>/source.yaml` is the Source `sources/<id>`, written in the API's JSON
form as YAML, beside a README saying what the Source is. The fields the service sets (`path`,
`id`, `last_refresh`, `last_successful_refresh`, `consecutive_failures`, `create_time`,
`update_time`) are never part of the settings. A missing settings folder is an error, and
so is a Source's folder without its `source.yaml`; an empty settings folder means no
Sources.

## Connectors

| Connector | Package | What it reads |
|---|---|---|
| `swimming-ca` | [`almanac-connector-swimming-ca`](../../collector/connectors/swimming_ca/README.md) | swimming.ca's upcoming-meet listing for one province |
