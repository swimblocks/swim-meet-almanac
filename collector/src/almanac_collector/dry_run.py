"""`almanac-collector run --dry-run`: run Sources from their settings files and write each
Snapshot to `<out>/<source>.json`, in the API's JSON form, instead of to the API. Pages still
come through the fetch service; no API or API token is needed."""

from __future__ import annotations

import json
from pathlib import Path

from google.protobuf import json_format
from swimblocks.almanac.v1 import refresh_pb2

from almanac_collector import log, sources
from almanac_collector import run as runner
from almanac_collector.connector import RecordingFetcher


def run(
    sources_dir: Path,
    connectors: dict[str, type],
    client,
    out: Path,
    *,
    only: str | None = None,
) -> int:
    """Runs Sources from their settings files and writes their Snapshots to files.

    Args:
        sources_dir: The Source settings folder.
        connectors: The installed connector classes, by name.
        client: The fetch service client the connectors fetch through.
        out: The folder to write `<source>.json` files to; made if missing.
        only: The ID of the one Source to run; every Source when None.

    Returns:
        The exit status: 0 if every Source succeeded, 1 if any failed or `only` names no
        Source.

    Raises:
        SettingsError: The settings folder is missing, or a settings file is not a valid
            Source.
    """
    wanted = sources.load_all(sources_dir)
    if only is not None:
        if only not in wanted:
            log.event("source_not_found", severity="ERROR", source=only)
            return 1
        wanted = {only: wanted[only]}
    out.mkdir(parents=True, exist_ok=True)
    failed = 0
    for source_id, source in wanted.items():
        source.path = f"sources/{source_id}"
        connector = connectors.get(source.connector)
        try:
            if connector is None:
                raise LookupError(f"no connector {source.connector!r}")
            fetcher = RecordingFetcher(client)
            snapshot = runner.run_with_limit(
                lambda: connector().collect(source, fetcher, runner.today()),
                runner.TIME_LIMIT,
                on_timeout=fetcher.stop,
            )
        except Exception as error:  # reported, then the next Source runs
            failed += 1
            log.event("dry_run", severity="WARNING", source=source_id, error=str(error))
            continue
        message = refresh_pb2.Snapshot(activities=snapshot.activities)
        path = out / f"{source_id}.json"
        path.write_text(
            json.dumps(json_format.MessageToDict(message), indent=2) + "\n", encoding="utf-8"
        )
        log.event(
            "dry_run", source=source_id, activities_found=len(snapshot.activities), file=str(path)
        )
    return 1 if failed else 0
