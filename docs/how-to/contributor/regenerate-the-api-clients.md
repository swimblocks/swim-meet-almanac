# Change the API and regenerate its clients

Change a proto, then regenerate the OpenAPI document and the Python and TypeScript clients
and commit them with it. CI fails if the committed files differ from what the protos
generate. Where everything is: the [API reference](../../reference/api.md#where-things-are).

You need Go, Node and uv, and network access to buf.build, from which buf fetches the AEP
and googleapis protos. Every tool is pinned, so no other setup is needed.

1. Edit the protos under `api/swimblocks/almanac/v1/`. Add, never change or remove: renaming
   or renumbering is never compatible. Even an addition can break a caller: a new field on an
   existing request must be `OPTIONAL`, since older callers don't send it, and a new enum
   value reaches callers that don't know it yet, so check what the collector and the website
   do with one. Give each new field its `(aep.api.field_info).field_behavior`, and write its
   comment as the public reference.
2. Regenerate everything, from the repository's root:

   ```sh
   api/generate.sh
   ```

3. Run what CI runs, from `api/`:

   ```sh
   .bin/buf lint
   .bin/buf format --diff --exit-code
   .bin/buf breaking --against '../.git#branch=main,subdir=api'
   .bin/api-linter --config api-linter.yaml --descriptor-set-in .bin/api.binpb -I . \
     --set-exit-status swimblocks/almanac/v1/*.proto
   npm run --prefix typescript typecheck
   ```

   `.bin/buf format -w` fixes the formatting. A linter finding you mean to keep is excused inline,
   beside what it flags, with the reason, as the protos already do.
4. Run the Python client's tests and the rest of the workspace's, from the root:
   `uv run pytest -q`.
5. If the website uses what changed, run `npm ci` in `frontend/` to pick up the new client,
   then its checks ([reference](../../reference/frontend.md#commands)).
6. Commit the protos with everything `generate.sh` changed: `api/openapi/`,
   `api/python/generated/` and `api/typescript/src/schema.ts`.

If the [API reference](../../reference/api.md) states something your change alters, such as
a limit or an identifier system, change it in the same pull request.
