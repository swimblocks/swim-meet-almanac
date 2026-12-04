"""Tests for almanac_collector.connector."""

from datetime import timedelta
from importlib.metadata import EntryPoint

import pytest

from almanac_collector import connector
from almanac_collector.connector import FetchFailed, Page, RecordingFetcher


class OutsideConnector:
    name = "outside"


def test_finds_connectors_by_entry_point():
    assert "swimming-ca" in connector.find_connectors()


def test_finds_a_connector_installed_from_outside_the_repo(monkeypatch):
    # A package installed beside the collector announces itself the same way.
    point = EntryPoint(
        name="outside", value=f"{__name__}:OutsideConnector", group=connector.ENTRY_POINT_GROUP
    )
    monkeypatch.setattr(connector, "entry_points", lambda group: [point])
    assert connector.find_connectors() == {"outside": OutsideConnector}


class Client:
    def __init__(self):
        self.max_ages = []

    def get(self, uri, *, max_age=None):
        self.max_ages.append(max_age)
        if "fail" in uri:
            raise FetchFailed("fetching: UNREACHABLE")
        return Page(uri, 200, uri, "text/html", b"", "r/1", True, "MISS")


def test_recording_fetcher_keeps_pages_and_counts_failures():
    client = Client()
    fetcher = RecordingFetcher(client)
    fetcher.get("https://example.org/a", max_age=timedelta(hours=1))
    with pytest.raises(FetchFailed):
        fetcher.get("https://example.org/fail")
    assert [p.uri for p in fetcher.pages] == ["https://example.org/a"]
    assert fetcher.failed == 1
    assert client.max_ages == [3600, None]
