#!/usr/bin/env bash
# Regenerates everything generated from the protos under swimblocks/: the OpenAPI document
# (openapi/), the Python client's messages and stubs (python/generated/) and the TypeScript
# client's types (typescript/src/schema.ts). Run it after changing a proto, and commit the
# result; CI fails if the committed files differ from what it generates.
#
# Needs Go, Node and uv. Every tool is pinned: buf, api-linter and
# protoc-gen-connect-openapi in tools/go.mod, built into .bin/ with openapi-required
# (tools/openapi-required/); protoc and its Python
# plugins by GRPCIO_TOOLS below; openapi-typescript in typescript/package-lock.json.
set -euo pipefail
cd "$(dirname "$0")"

# The protoc that generates the Python code. python/pyproject.toml requires at least the
# protobuf and grpcio releases it generates for.
GRPCIO_TOOLS=grpcio-tools==1.86.0

go -C tools build -o ../.bin/ \
  github.com/bufbuild/buf/cmd/buf \
  github.com/aep-dev/api-linter/cmd/api-linter \
  connectrpc.com/protoc-gen-connect-openapi \
  ./openapi-required
export PATH="$PWD/.bin:$PATH"

# OpenAPI (buf.gen.yaml).
buf generate

# protoc-gen-connect-openapi names a path parameter by dropping the collection's last "s",
# so refreshes/{refreshe}; name it from the resource's singular, refresh. A stopgap until
# the org's shared OpenAPI post-processor, which names every one from the resource
# patterns, replaces it.
sed -i.bak 's/{refreshe}/{refresh}/g; s/: refreshe$/: refresh/' openapi/almanac.openapi.yaml
rm openapi/almanac.openapi.yaml.bak

# The protos, with their dependencies at the commits buf.lock locks, as one descriptor set:
# for openapi-required, and for protoc below.
buf build -o .bin/api.binpb

# protoc-gen-connect-openapi reads only google.api.field_behavior, not AEP's field_info, so
# mark the required fields, query parameters and request bodies from the protos.
openapi-required .bin/api.binpb openapi/almanac.openapi.yaml

# Python: the API's messages and gRPC stub, and the messages of the annotation protos it
# imports that no PyPI package provides (AEP's, and the protovalidate proto AEP's
# problem_details.proto imports). googleapis's come from googleapis-common-protos. protoc
# reads them all from the descriptor set built above.
rm -rf python/generated
mkdir python/generated
protoc() {
  uv tool run --quiet --from "$GRPCIO_TOOLS" python -m grpc_tools.protoc \
    --descriptor_set_in=.bin/api.binpb "$@"
}
protoc --python_out=python/generated --pyi_out=python/generated \
  swimblocks/almanac/v1/*.proto \
  aep/api/field_behavior.proto aep/api/field_info.proto aep/api/idempotency_key.proto \
  aep/api/operation.proto aep/api/problem_details.proto aep/api/resource.proto \
  buf/validate/validate.proto
protoc --grpc_python_out=python/generated swimblocks/almanac/v1/almanac_service.proto

# TypeScript.
npm ci --prefix typescript --no-audit --no-fund
npm run --prefix typescript --silent generate
