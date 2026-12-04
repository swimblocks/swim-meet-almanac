# The collector's image: `almanac-collector`, with every connector in this repo and the
# Source settings. Built from the repository's root, which holds the uv workspace:
#
#   docker build -f collector/Dockerfile -t almanac-collector .
#
# Published by .github/workflows/release.yml. It runs as a scheduled job, `run` by default.
# uv installs Python and the packages in the build stage; only the interpreter and the
# virtualenv go into a distroless runtime (no shell, no package manager).

FROM debian:13-slim AS build
COPY --from=ghcr.io/astral-sh/uv:0.13.7 /uv /bin/

ENV UV_COMPILE_BYTECODE=1 \
    UV_LINK_MODE=copy \
    UV_PYTHON_INSTALL_DIR=/python \
    UV_PYTHON_PREFERENCE=only-managed

WORKDIR /app
RUN uv python install 3.12

COPY pyproject.toml uv.lock LICENSE ./
COPY api/python ./api/python
COPY collector ./collector
RUN uv sync --locked --no-dev --all-packages --no-editable


FROM gcr.io/distroless/cc-debian12:nonroot

COPY --from=build /python /python
COPY --from=build /app/.venv /app/.venv
COPY --from=build /app/collector/sources /app/sources

ARG REVISION=unknown
ENV PATH="/app/.venv/bin:$PATH" \
    PYTHONUNBUFFERED=1 \
    ALMANAC_SOURCES_DIR=/app/sources \
    ALMANAC_COLLECTOR_REVISION=$REVISION

ENTRYPOINT ["almanac-collector"]
CMD ["run"]
