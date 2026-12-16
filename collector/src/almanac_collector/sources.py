"""Source settings: each `collector/sources/<id>/source.yaml` is the Source `sources/<id>`,
written in the API's JSON form as YAML (docs/design/0001-initial-design.md, "Source
settings").

`apply` makes the API match the folder with plain ApplySource calls: each file is applied as
its Source, unless the Source already has those settings, and a Source whose folder is gone
is applied as disabled.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path

import grpc
import yaml
from google.protobuf import json_format
from swimblocks.almanac.v1 import almanac_service_pb2 as service_pb2
from swimblocks.almanac.v1 import source_pb2

from almanac_collector import log
from almanac_collector.api import RPC_TIMEOUT

SETTINGS_FILE = "source.yaml"

# The fields the service sets; they are never part of a Source's settings.
OUTPUT_ONLY = (
    "path",
    "id",
    "last_refresh",
    "last_successful_refresh",
    "consecutive_failures",
    "create_time",
    "update_time",
)


class SettingsError(Exception):
    """A settings file that isn't a valid Source."""


def load(path: Path) -> source_pb2.Source:
    """Reads a settings file.

    Args:
        path: The `source.yaml` file.

    Returns:
        The Source it describes.

    Raises:
        SettingsError: The file isn't YAML, or isn't a Source in the API's JSON form.
    """
    try:
        data = yaml.safe_load(path.read_text(encoding="utf-8"))
        return json_format.ParseDict(data or {}, source_pb2.Source())
    except (yaml.YAMLError, json_format.ParseError) as error:
        raise SettingsError(f"{path}: {error}") from None


def load_all(folder: Path) -> dict[str, source_pb2.Source]:
    """Reads every Source's settings in a folder.

    Args:
        folder: The settings folder, holding `<id>/source.yaml` for each Source.

    Returns:
        Every Source, by ID: the name of the folder holding its settings. An empty folder
        gives none.

    Raises:
        SettingsError: The folder doesn't exist, which is an error rather than no Sources,
            since applying no Sources disables them all; a Source's folder has no settings
            file, which would otherwise disable that Source; or a settings file is not valid.
    """
    if not folder.is_dir():
        raise SettingsError(f"{folder}: no such folder")
    found = {}
    for source_folder in sorted(path for path in folder.iterdir() if path.is_dir()):
        path = source_folder / SETTINGS_FILE
        if not path.is_file():
            raise SettingsError(f"{source_folder}: no {SETTINGS_FILE}")
        found[source_folder.name] = load(path)
    return found


def settings(source: source_pb2.Source) -> source_pb2.Source:
    """Takes a Source's settings, for comparing or applying.

    Args:
        source: A Source, from a settings file or the API.

    Returns:
        A copy without the fields the service sets.
    """
    copy = source_pb2.Source()
    copy.CopyFrom(source)
    for name in OUTPUT_ONLY:
        copy.ClearField(name)
    return copy


@dataclass
class Applied:
    """What `apply` did, by Source ID.

    Attributes:
        changed: Sources applied because they were new or their settings changed.
        unchanged: Sources whose settings already matched.
        disabled: Sources whose folder is gone, applied as disabled.
    """

    changed: list[str] = field(default_factory=list)
    unchanged: list[str] = field(default_factory=list)
    disabled: list[str] = field(default_factory=list)


def _existing(stub) -> dict[str, source_pb2.Source]:
    found, token = {}, ""
    while True:
        page = stub.ListSources(
            service_pb2.ListSourcesRequest(page_token=token),
            timeout=RPC_TIMEOUT.total_seconds(),
        )
        for source in page.results:
            found[source.path.removeprefix("sources/")] = source
        token = page.next_page_token
        if not token:
            return found


def apply(stub, wanted: dict[str, source_pb2.Source]) -> Applied:
    """Makes the API's Sources match their settings files.

    Each wanted Source is applied unless the API already has its settings, and each Source
    the API has that isn't wanted is applied as disabled.

    Args:
        stub: The API's `AlmanacServiceStub`.
        wanted: Every Source's settings, by ID, as `load_all` reads them.

    Returns:
        What it did.

    Raises:
        grpc.RpcError: A call to the API failed; it is logged first.
    """
    existing = _existing(stub)
    applied = Applied()
    for source_id, source in wanted.items():
        current = existing.get(source_id)
        if current is not None and settings(current) == settings(source):
            applied.unchanged.append(source_id)
            log.event("source_applied", source=source_id, changed=False)
            continue
        _put(stub, source_id, settings(source))
        applied.changed.append(source_id)
        log.event("source_applied", source=source_id, changed=True)
    for source_id, current in existing.items():
        if source_id in wanted or current.mode == source_pb2.Source.DISABLED:
            continue
        disabled = settings(current)
        disabled.mode = source_pb2.Source.DISABLED
        _put(stub, source_id, disabled)
        applied.disabled.append(source_id)
        log.event("source_applied", source=source_id, changed=True, disabled=True)
    return applied


def _put(stub, source_id: str, source: source_pb2.Source) -> None:
    try:
        stub.ApplySource(
            service_pb2.ApplySourceRequest(path=f"sources/{source_id}", source=source),
            timeout=RPC_TIMEOUT.total_seconds(),
        )
    except grpc.RpcError as error:
        log.event(
            "source_apply_failed",
            severity="ERROR",
            source=source_id,
            code=error.code().name,
            detail=error.details(),
        )
        raise
