# Add a Source

Start reading a new site with a connector that already exists. A Source's settings are in the
[Source settings reference](../reference/sources.md#source-settings).

1. Make `collector/sources/<id>/source.yaml`, with the Source's settings in the API's JSON
   form, as YAML. The ID is lowercase letters, digits and hyphens, such as `row`.
2. Beside it, write a `README.md` saying what the Source is, what it gives and doesn't, and
   anything odd about its site. [`swimming-ca-ontario`](../../collector/sources/swimming-ca-ontario/README.md)
   is an example.
3. If you can reach the fetch service, try it: `almanac-collector run --dry-run --source <id>`
   writes its Snapshot to `out/<id>.json`. Don't commit `out/`.
4. Run `uv run pytest -q`, which checks that every Source loads, and open a pull request.

The Source starts running at the next release.
