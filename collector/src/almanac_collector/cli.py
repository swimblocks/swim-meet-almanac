"""Command-line entry point: `almanac-collector`."""

from __future__ import annotations

import argparse
import os
import sys
from pathlib import Path

from almanac_collector import __version__, log

# collector/sources/ in a checkout; the image sets ALMANAC_SOURCES_DIR.
DEFAULT_SOURCES = Path(__file__).resolve().parents[2] / "sources"


def main(argv: list[str] | None = None) -> int:
    """Runs the `almanac-collector` command.

    Args:
        argv: The command's arguments, without the program name; `sys.argv`'s when None.

    Returns:
        The exit status: 0 on success; 1 when `run --source` or `run --dry-run` had a
        Source fail. A failed Source in a scheduled `run` is reported on its Refresh, and
        the run still exits 0.
    """
    parser = argparse.ArgumentParser(
        prog="almanac-collector",
        description="Collects Canadian swim meets for the almanac.",
    )
    parser.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    commands = parser.add_subparsers(dest="command", metavar="COMMAND")

    run = commands.add_parser("run", help="run every Source that is due, or one Source now")
    run.add_argument("--source", metavar="ID", help="run this Source now, due or not")
    run.add_argument(
        "--dry-run",
        action="store_true",
        help="run Sources from their settings files and write Snapshots to files, not the API",
    )
    run.add_argument(
        "--out", type=Path, default=Path("out"), help="where --dry-run writes (default: out/)"
    )
    run.add_argument("--sources", type=Path, help="the Source settings folder, for --dry-run")

    apply = commands.add_parser(
        "apply-sources", help="apply every Source's settings file to the API"
    )
    apply.add_argument("--sources", type=Path, help="the Source settings folder")

    commands.add_parser("probe", help="check that swimming.ca is reachable from here")
    args = parser.parse_args(argv)

    # Set in the container image, so each log shows which commit ran.
    if revision := os.environ.get("ALMANAC_COLLECTOR_REVISION"):
        log.event("collector_started", version=__version__, revision=revision)

    if args.command == "probe":
        from almanac_collector import probe

        return probe.run()
    if args.command == "run":
        return _run(args)
    if args.command == "apply-sources":
        return _apply_sources(args)
    parser.print_help()
    return 0


def _sources_dir(args: argparse.Namespace) -> Path:
    if args.sources:
        return args.sources
    return Path(os.environ.get("ALMANAC_SOURCES_DIR") or DEFAULT_SOURCES)


def _run(args: argparse.Namespace) -> int:
    from almanac_collector import api, fetch, run
    from almanac_collector.connector import RecordingFetcher, find_connectors

    client = fetch.from_environment()
    connectors = find_connectors()
    if args.dry_run:
        from almanac_collector import dry_run

        return dry_run.run(_sources_dir(args), connectors, client, args.out, only=args.source)

    channel, stub = api.connect_from_environment()
    with channel:
        collector = run.Collector(stub, connectors, lambda: RecordingFetcher(client))
        if args.source:
            return 0 if collector.run_one(args.source).succeeded else 1
        collector.run_due()
        # A failed Source is reported on its Refresh; the run itself succeeded.
        return 0


def _apply_sources(args: argparse.Namespace) -> int:
    from almanac_collector import api, sources

    wanted = sources.load_all(_sources_dir(args))
    channel, stub = api.connect_from_environment()
    with channel:
        applied = sources.apply(stub, wanted)
    print(
        f"applied {len(wanted)} Sources: {len(applied.changed)} changed, "
        f"{len(applied.unchanged)} unchanged, {len(applied.disabled)} disabled",
        file=sys.stderr,
    )
    return 0
