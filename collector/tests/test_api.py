"""Tests for almanac_collector.api."""

import pytest

from almanac_collector import api


@pytest.mark.parametrize(
    ("url", "target", "secure"),
    [
        ("https://almanac.example.org", "almanac.example.org:443", True),
        ("https://almanac.example.org:8443/", "almanac.example.org:8443", True),
        ("http://localhost:8080", "localhost:8080", False),
    ],
)
def test_grpc_target(url, target, secure):
    assert api.grpc_target(url) == (target, secure)


def test_rejects_a_url_without_a_scheme():
    with pytest.raises(api.ConfigError):
        api.grpc_target("almanac.example.org")


def test_a_token_in_the_environment_is_sent_as_it_is(monkeypatch):
    monkeypatch.setenv(api.ID_TOKEN_ENV, "a.b.c")
    assert api.id_token_from_environment("https://almanac.example.org")() == "a.b.c"


def test_connect_needs_the_api_url(monkeypatch):
    monkeypatch.delenv(api.API_URL_ENV, raising=False)
    with pytest.raises(api.ConfigError, match=api.API_URL_ENV):
        api.connect_from_environment()


def test_connects_with_the_environment(monkeypatch):
    monkeypatch.setenv(api.API_URL_ENV, "http://localhost:50051")
    monkeypatch.setenv(api.ID_TOKEN_ENV, "a.b.c")
    channel, stub = api.connect_from_environment()
    channel.close()
    assert hasattr(stub, "CreateRefresh")
