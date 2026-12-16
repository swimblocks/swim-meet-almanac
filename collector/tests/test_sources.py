"""Tests for almanac_collector.sources: Source settings files and `apply-sources`."""

from pathlib import Path

import pytest
from swimblocks.almanac.v1 import source_pb2

from almanac_collector import sources

REPO_SOURCES = Path(__file__).parents[1] / "sources"

SETTINGS = """\
displayName: A Club
kind: CLUB
connector: lists
connectorOptions:
  team: abc
mode: PULL
refreshInterval: 86400s
"""


def write(folder: Path, source_id: str, text: str = SETTINGS) -> None:
    (folder / source_id).mkdir(parents=True)
    (folder / source_id / "source.yaml").write_text(text, encoding="utf-8")


def test_every_source_in_the_repo_loads():
    loaded = sources.load_all(REPO_SOURCES)
    assert "swimming-ca-ontario" in loaded
    ontario = loaded["swimming-ca-ontario"]
    assert ontario.connector == "swimming-ca"
    assert ontario.mode == source_pb2.Source.PULL
    assert ontario.connector_options["province"] == "63456"


def test_loads_the_api_json_form(tmp_path):
    write(tmp_path, "club")
    source = sources.load_all(tmp_path)["club"]
    assert source.display_name == "A Club"
    assert source.kind == source_pb2.Source.CLUB
    assert source.refresh_interval.seconds == 86400
    assert source.connector_options["team"] == "abc"


def test_a_bad_file_names_itself(tmp_path):
    write(tmp_path, "club", "kind: NOT_A_KIND\n")
    with pytest.raises(sources.SettingsError, match="source.yaml"):
        sources.load_all(tmp_path)


def test_a_missing_settings_folder_is_an_error_not_no_sources(tmp_path):
    with pytest.raises(sources.SettingsError, match="no such folder"):
        sources.load_all(tmp_path / "mistyped")


def test_a_source_folder_without_its_settings_file_is_an_error(tmp_path):
    write(tmp_path, "club")
    (tmp_path / "club" / "source.yaml").rename(tmp_path / "club" / "source.yml")
    with pytest.raises(sources.SettingsError, match="club: no source.yaml"):
        sources.load_all(tmp_path)


def test_an_empty_settings_folder_is_no_sources(tmp_path):
    assert sources.load_all(tmp_path) == {}


def test_applies_new_and_changed_sources(fake_api, tmp_path):
    write(tmp_path, "club")
    applied = sources.apply(fake_api, sources.load_all(tmp_path))
    assert applied.changed == ["club"]
    assert fake_api.sources["sources/club"].display_name == "A Club"


def test_unchanged_settings_make_no_change(fake_api, tmp_path):
    write(tmp_path, "club")
    wanted = sources.load_all(tmp_path)
    sources.apply(fake_api, wanted)
    # What the service adds doesn't count as a change.
    fake_api.sources["sources/club"].consecutive_failures = 2
    fake_api.sources["sources/club"].last_refresh = "sources/club/refreshes/1"
    fake_api.calls.clear()

    applied = sources.apply(fake_api, wanted)
    assert applied.unchanged == ["club"]
    assert "ApplySource" not in fake_api.calls


def test_a_removed_source_folder_disables_its_source(fake_api, tmp_path):
    fake_api.add_source("gone", connector="lists", display_name="Gone")
    fake_api.add_source("off", connector="lists", mode=source_pb2.Source.DISABLED)
    applied = sources.apply(fake_api, {})
    assert applied.disabled == ["gone"]
    assert fake_api.sources["sources/gone"].mode == source_pb2.Source.DISABLED
    assert fake_api.sources["sources/gone"].display_name == "Gone"
