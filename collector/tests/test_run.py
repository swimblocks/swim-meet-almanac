"""Tests for almanac_collector.run, with fake connectors, a fake fetch client and a fake API."""

import threading
from datetime import UTC, datetime, timedelta

import grpc
from conftest import FakeRpcError
from google.protobuf import duration_pb2
from swimblocks.almanac.v1 import activity_pb2, refresh_pb2, source_pb2

from almanac_collector import run
from almanac_collector.connector import FetchFailed, Page, ParseError, RecordingFetcher, Snapshot

NOW = datetime(2026, 12, 4, 12, 0, tzinfo=UTC)
State = refresh_pb2.Refresh.State
DAY = duration_pb2.Duration(seconds=86400)


class FakeClient:
    """A fetch service client answering every URL with the same page."""

    def __init__(self, fail: bool = False) -> None:
        self.fail = fail

    def get(self, uri, *, max_age=None):
        if self.fail:
            raise FetchFailed(f"fetching {uri}: ROBOTS_DISALLOWED")
        return Page(uri, 200, uri, "text/html", b"<p>", "resources/r/revisions/1", False, "HIT")


def meet(key: str) -> activity_pb2.ActivityData:
    return activity_pb2.ActivityData(key=key, name=f"Meet {key}", page_uri="https://example.org/")


class Lists:
    name = "lists"

    def collect(self, source, fetch, today):
        page = fetch.get("https://example.org/meets")
        return Snapshot(activities=[meet("1"), meet("2")], pages=[page])


class Raises:
    name = "raises"

    def collect(self, source, fetch, today):
        fetch.get("https://example.org/meets")
        raise ParseError("no meet table")


class Crashes:
    name = "crashes"

    def collect(self, source, fetch, today):
        raise KeyError("oops")


release = threading.Event()


class Hangs:
    name = "hangs"

    def collect(self, source, fetch, today):
        release.wait(5)
        return Snapshot(activities=[])


CONNECTORS = {c.name: c for c in (Lists, Raises, Crashes, Hangs)}


def collector(api, *, client=None, time_limit=timedelta(seconds=5), keys=None):
    client = client or FakeClient()
    return run.Collector(
        api,
        CONNECTORS,
        lambda: RecordingFetcher(client),
        clock=lambda: NOW,
        time_limit=time_limit,
        **({"new_key": keys} if keys else {}),
    )


def test_a_successful_run_writes_the_snapshot_then_applies_it(fake_api):
    source = fake_api.add_source("club", connector="lists")
    outcome = collector(fake_api).run_source(source)

    assert outcome.succeeded
    assert fake_api.calls == ["CreateRefresh", "UpdateSnapshot", "ApplyRefresh"]
    refresh = fake_api.refreshes[outcome.refresh]
    assert refresh.state == State.APPLYING
    assert [a.key for a in fake_api.snapshots[outcome.refresh].activities] == ["1", "2"]
    assert refresh.counts.pages_fetched == 1
    assert refresh.counts.pages_unchanged == 1
    assert refresh.counts.activities_found == 2
    assert outcome.operation == "operations/apply-1"


def test_a_connector_that_raises_fails_its_refresh_and_writes_no_snapshot(fake_api):
    source = fake_api.add_source("club", connector="raises")
    outcome = collector(fake_api).run_source(source)

    assert not outcome.succeeded
    assert "UpdateSnapshot" not in fake_api.calls
    refresh = fake_api.refreshes[outcome.refresh]
    assert refresh.state == State.FAILED
    assert refresh.failure.reason == refresh_pb2.Refresh.Failure.PARSE
    assert refresh.failure.detail == "no meet table"
    assert refresh.counts.pages_fetched == 1


def test_failed_fetches_and_crashes_have_their_own_reasons(fake_api):
    fetching = fake_api.add_source("a", connector="lists")
    crashing = fake_api.add_source("b", connector="crashes")
    failing = collector(fake_api, client=FakeClient(fail=True))

    fetch_outcome = failing.run_source(fetching)
    crash_outcome = collector(fake_api).run_source(crashing)

    assert fetch_outcome.reason == "FETCH"
    assert fake_api.refreshes[fetch_outcome.refresh].counts.pages_failed == 1
    assert crash_outcome.reason == "CRASH"
    assert "KeyError" in crash_outcome.detail


def test_a_connector_past_its_time_limit_is_stopped(fake_api):
    source = fake_api.add_source("slow", connector="hangs")
    try:
        outcome = collector(fake_api, time_limit=timedelta(seconds=0.05)).run_source(source)
    finally:
        release.set()
    assert outcome.reason == "TIMEOUT"
    assert fake_api.refreshes[outcome.refresh].state == State.FAILED


def test_a_source_naming_a_missing_connector_fails(fake_api):
    source = fake_api.add_source("new", connector="not-deployed-yet")
    outcome = collector(fake_api).run_source(source)
    assert outcome.reason == "CRASH"
    assert "not-deployed-yet" in outcome.detail


def test_a_failed_snapshot_write_fails_the_refresh(fake_api):
    fake_api.fail["UpdateSnapshot"] = FakeRpcError(grpc.StatusCode.INVALID_ARGUMENT, "bad")
    source = fake_api.add_source("club", connector="lists")
    outcome = collector(fake_api).run_source(source)
    assert outcome.reason == "APPLY"
    assert fake_api.refreshes[outcome.refresh].state == State.FAILED


def test_a_retried_create_takes_effect_once(fake_api):
    source = fake_api.add_source("club", connector="lists")
    same_key = collector(fake_api, keys=lambda: "key-1")
    first = same_key.run_source(source)
    second = same_key.run_source(source)
    assert first.refresh == second.refresh
    assert len(fake_api.refreshes) == 1


def test_due_sources_are_chosen_from_their_last_refreshes(fake_api):
    fake_api.add_source("never-run", connector="lists")
    fake_api.add_source("stale", connector="lists", refresh_interval=DAY)
    fake_api.add_refresh("stale", NOW - timedelta(days=2), State.SUCCEEDED, success=True)
    fake_api.add_source("fresh", connector="lists", refresh_interval=DAY)
    fake_api.add_refresh("fresh", NOW - timedelta(hours=3), State.SUCCEEDED, success=True)
    fake_api.add_source("just-tried", connector="lists", refresh_interval=DAY)
    fake_api.add_refresh("just-tried", NOW - timedelta(days=3), State.SUCCEEDED, success=True)
    fake_api.add_refresh("just-tried", NOW - timedelta(minutes=20), State.FAILED)
    fake_api.add_source("disabled", connector="lists", mode=source_pb2.Source.DISABLED)
    fake_api.add_source("push", connector="lists", mode=source_pb2.Source.PUSH)

    due = [s.id for s in fake_api.sources.values() if collector(fake_api).is_due(s)]
    assert due == ["never-run", "stale"]


def test_run_due_runs_only_due_sources(fake_api):
    fake_api.add_source("never-run", connector="lists")
    fake_api.add_source("fresh", connector="lists", refresh_interval=DAY)
    fake_api.add_refresh("fresh", NOW - timedelta(hours=3), State.SUCCEEDED, success=True)
    outcomes = collector(fake_api).run_due()
    assert [o.source for o in outcomes] == ["sources/never-run"]


def test_a_refresh_left_running_by_a_dead_run_is_failed(fake_api):
    fake_api.add_source("club", connector="lists")
    dead = fake_api.add_refresh("club", NOW - timedelta(hours=2), State.RUNNING)
    live = fake_api.add_refresh("club", NOW - timedelta(seconds=1), State.RUNNING)

    assert collector(fake_api).fail_abandoned() == 1
    assert fake_api.refreshes[dead.path].state == State.FAILED
    assert fake_api.refreshes[dead.path].failure.reason == refresh_pb2.Refresh.Failure.TIMEOUT
    assert fake_api.refreshes[live.path].state == State.RUNNING


def test_logs_one_line_per_refresh(fake_api, capsys):
    import json

    source = fake_api.add_source("club", connector="lists")
    collector(fake_api).run_source(source)
    lines = [json.loads(line) for line in capsys.readouterr().out.splitlines()]
    refresh = next(line for line in lines if line["event"] == "refresh")
    assert refresh["source"] == "sources/club"
    assert refresh["outcome"] == "succeeded"
    assert refresh["activities_found"] == 2
