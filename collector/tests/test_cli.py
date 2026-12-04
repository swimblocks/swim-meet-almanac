"""Tests for almanac_collector.cli."""

from almanac_collector import cli, probe


def test_probe_command_returns_probe_exit_code(monkeypatch):
    monkeypatch.setattr(probe, "run", lambda: 1)
    assert cli.main(["probe"]) == 1


def test_no_command_prints_help(capsys):
    assert cli.main([]) == 0
    assert "probe" in capsys.readouterr().out


def test_prints_revision_when_set(monkeypatch, capsys):
    monkeypatch.setenv("ALMANAC_COLLECTOR_REVISION", "abc123")
    monkeypatch.setattr(probe, "run", lambda: 0)
    cli.main(["probe"])
    assert "revision abc123" in capsys.readouterr().out
