"""Command-line entry point. Subcommands arrive with the work items that need them."""

import argparse
import os

from almanac_collector import __version__


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="almanac-collector",
        description="Collects Canadian swim meets for the almanac.",
    )
    parser.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    commands = parser.add_subparsers(dest="command", metavar="COMMAND")
    commands.add_parser("probe", help="check that swimming.ca is reachable from here")
    args = parser.parse_args(argv)

    # Set in the container image, so each Cloud Run log shows which commit ran.
    if revision := os.environ.get("ALMANAC_COLLECTOR_REVISION"):
        print(f"almanac-collector {__version__} (revision {revision})")

    if args.command == "probe":
        from almanac_collector import probe

        return probe.run()

    parser.print_help()
    return 0
