"""Tests for almanac_collector.dry_run."""

import json

from test_run import CONNECTORS, FakeClient
from test_sources import write

from almanac_collector import dry_run


def test_writes_each_snapshot_to_a_file(tmp_path):
    sources = tmp_path / "sources"
    write(sources, "club", "displayName: A Club\nkind: CLUB\nconnector: lists\nmode: PULL\n")
    out = tmp_path / "out"

    assert dry_run.run(sources, CONNECTORS, FakeClient(), out) == 0
    snapshot = json.loads((out / "club.json").read_text(encoding="utf-8"))
    assert [a["key"] for a in snapshot["activities"]] == ["1", "2"]


def test_a_failing_source_fails_the_dry_run(tmp_path):
    sources = tmp_path / "sources"
    write(sources, "club", "displayName: A Club\nkind: CLUB\nconnector: raises\nmode: PULL\n")
    assert dry_run.run(sources, CONNECTORS, FakeClient(), tmp_path / "out") == 1
