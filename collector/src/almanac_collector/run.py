"""Running Sources: one Refresh each (docs/design/0001-initial-design.md, "A Refresh, step by
step").

For each Source that is due: create a Refresh, run its connector with a time limit, then
write the Refresh's Snapshot and apply it, or fail the Refresh with the reason. The collector
keeps no state: what is due comes from each Source's last Refreshes in the API.
"""

from __future__ import annotations

import threading
import uuid
from collections.abc import Callable, Iterator
from dataclasses import dataclass, field
from datetime import UTC, date, datetime, timedelta
from zoneinfo import ZoneInfo

import grpc
from aep.api import idempotency_key_pb2
from swimblocks.almanac.v1 import almanac_service_pb2 as service_pb2
from swimblocks.almanac.v1 import refresh_pb2, source_pb2

from almanac_collector import log
from almanac_collector.api import RPC_TIMEOUT
from almanac_collector.connector import FetchFailed, ParseError, RecordingFetcher, Snapshot

TIME_LIMIT = timedelta(minutes=15)  # for one connector's run
MIN_GAP = timedelta(hours=1)  # between the starts of one Source's Refreshes
# How long past the time limit a RUNNING Refresh may go before it counts as abandoned: room
# for the run that owns it to finish writing it, so a live run's Refresh is never failed.
ABANDON_GRACE = timedelta(minutes=15)
DEFAULT_INTERVAL = timedelta(days=1)  # for a Source that sets no refresh interval
HOME = ZoneInfo("America/Toronto")  # whose date is `today`
# The codes on which CreateRefresh is tried once more, with the same idempotency key.
RETRYABLE = (grpc.StatusCode.UNAVAILABLE, grpc.StatusCode.DEADLINE_EXCEEDED)

Reason = refresh_pb2.Refresh.Failure.Reason


class _Failed(Exception):
    def __init__(self, reason: int, detail: str) -> None:
        super().__init__(detail)
        self.reason = reason
        self.detail = detail


@dataclass
class Outcome:
    """How one Source's run went.

    Attributes:
        source: The Source's path, `sources/{source}`.
        refresh: The Refresh's path; empty when it could not be created.
        succeeded: Whether the Refresh was written and applied.
        reason: Why it failed: a `Refresh.Failure.Reason`'s name, or `CREATE` when the
            Refresh could not be created. Empty on success.
        detail: What went wrong, for people.
        counts: What the run did.
        operation: The apply Operation's path, on success.
    """

    source: str
    refresh: str = ""
    succeeded: bool = False
    reason: str = ""
    detail: str = ""
    counts: refresh_pb2.Refresh.Counts = field(default_factory=refresh_pb2.Refresh.Counts)
    operation: str = ""


class Collector:
    """Runs Sources against the API.

    Args:
        stub: The API's `AlmanacServiceStub`.
        connectors: The installed connector classes, by name.
        new_fetcher: Makes a new `RecordingFetcher` for each run.
        clock: The current time; for tests.
        time_limit: How long one connector's run may take.
        new_key: Makes each CreateRefresh's idempotency key; for tests.
        rpc_timeout: The deadline of each call to the API.
    """

    def __init__(
        self,
        stub,
        connectors: dict[str, type],
        new_fetcher: Callable[[], RecordingFetcher],
        *,
        clock: Callable[[], datetime] = lambda: datetime.now(UTC),
        time_limit: timedelta = TIME_LIMIT,
        new_key: Callable[[], str] = lambda: uuid.uuid4().hex,
        rpc_timeout: timedelta = RPC_TIMEOUT,
    ) -> None:
        self._stub = stub
        self._connectors = connectors
        self._new_fetcher = new_fetcher
        self._clock = clock
        self._time_limit = time_limit
        self._new_key = new_key
        self._rpc_timeout = rpc_timeout

    def _call(self, method: str, request):
        """Calls the API's `method` with the RPC deadline."""
        return getattr(self._stub, method)(request, timeout=self._rpc_timeout.total_seconds())

    # Deciding what is due.

    def sources(self) -> Iterator[source_pb2.Source]:
        """Lists every Source in the API, page by page.

        Yields:
            Each Source.
        """
        token = ""
        while True:
            page = self._call("ListSources", service_pb2.ListSourcesRequest(page_token=token))
            yield from page.results
            token = page.next_page_token
            if not token:
                return

    def _started(self, refresh_path: str) -> datetime | None:
        if not refresh_path:
            return None
        refresh = self._call("GetRefresh", service_pb2.GetRefreshRequest(path=refresh_path))
        return refresh.start_time.ToDatetime(tzinfo=UTC)

    def is_due(self, source: source_pb2.Source) -> bool:
        """Decides whether a Source is due to run.

        Args:
            source: The Source, as the API has it.

        Returns:
            True for a pull Source whose last success is older than its refresh interval
            (a day by default), or that has never succeeded, and whose last Refresh started
            more than an hour ago.
        """
        if source.mode != source_pb2.Source.PULL:
            return False
        now = self._clock()
        last = self._started(source.last_refresh)
        if last is not None and now - last < MIN_GAP:
            return False
        succeeded = self._started(source.last_successful_refresh)
        if succeeded is None:
            return True
        interval = (
            source.refresh_interval.ToTimedelta()
            if source.HasField("refresh_interval")
            else DEFAULT_INTERVAL
        )
        return now - succeeded >= interval

    # Cleaning up.

    def fail_abandoned(self) -> int:
        """Fails every Refresh left RUNNING by a run that died.

        A Refresh counts as abandoned once it has been RUNNING for longer than the time
        limit and `ABANDON_GRACE`, so a live run's Refresh is never failed.

        Returns:
            How many Refreshes it failed.
        """
        cutoff = self._clock() - self._time_limit - ABANDON_GRACE
        failed, token = 0, ""
        while True:
            page = self._call(
                "ListRefreshes",
                service_pb2.ListRefreshesRequest(
                    parent="sources/-", filter='state == "RUNNING"', page_token=token
                ),
            )
            for refresh in page.results:
                if refresh.start_time.ToDatetime(tzinfo=UTC) < cutoff:
                    self._fail(refresh.path, Reason.TIMEOUT, "left running by a run that died")
                    failed += 1
            token = page.next_page_token
            if not token:
                return failed

    # Running.

    def run_due(self) -> list[Outcome]:
        """Fails abandoned Refreshes, then runs every Source that is due, one at a time.

        Returns:
            Each due Source's outcome, in the order they ran.
        """
        started = self._clock()
        abandoned = self.fail_abandoned()
        due = [source for source in self.sources() if self.is_due(source)]
        log.event("run_started", sources_due=len(due), abandoned_failed=abandoned)
        outcomes = [self.run_source(source) for source in due]
        log.event(
            "run_finished",
            sources_due=len(due),
            sources_run=len(outcomes),
            sources_failed=sum(not outcome.succeeded for outcome in outcomes),
            duration_seconds=(self._clock() - started).total_seconds(),
        )
        return outcomes

    def run_one(self, source_id: str) -> Outcome:
        """Runs one Source now, due or not.

        Args:
            source_id: The Source's ID, such as `swimming-ca-ontario`.

        Returns:
            How the run went.

        Raises:
            grpc.RpcError: The Source could not be read from the API.
        """
        source = self._call("GetSource", service_pb2.GetSourceRequest(path=f"sources/{source_id}"))
        return self.run_source(source)

    def run_source(self, source: source_pb2.Source) -> Outcome:
        """Runs one Refresh of a Source: creates it, collects, then applies it or fails it.

        Every failure is reported on the Refresh, or in the outcome when the Refresh could
        not be created, so one Source's failure never stops the run.

        Args:
            source: The Source, as the API has it.

        Returns:
            How the run went.
        """
        started = self._clock()
        outcome = Outcome(source=source.path)
        try:
            refresh = self._create(source, started)
        except grpc.RpcError as error:
            # No Refresh to fail: report it and go on to the next Source.
            outcome.reason = "CREATE"
            outcome.detail = f"{error.code().name}: {error.details()}"
            self._log(outcome, started)
            return outcome
        outcome.refresh = refresh.path
        fetcher = self._new_fetcher()
        try:
            snapshot = self._collect(source, fetcher)
            outcome.counts = _counts(fetcher, snapshot)
            self._call(
                "UpdateSnapshot",
                service_pb2.UpdateSnapshotRequest(
                    path=f"{refresh.path}/snapshot",
                    snapshot=refresh_pb2.Snapshot(activities=snapshot.activities),
                ),
            )
            operation = self._call(
                "ApplyRefresh",
                service_pb2.ApplyRefreshRequest(
                    path=refresh.path, end_time=self._clock(), counts=outcome.counts
                ),
            )
            outcome.operation = operation.path
            outcome.succeeded = True
        except _Failed as failure:
            outcome.counts = _counts(fetcher, None)
            outcome.reason, outcome.detail = Reason.Name(failure.reason), failure.detail
            self._fail(refresh.path, failure.reason, failure.detail, outcome.counts)
        except grpc.RpcError as error:
            outcome.reason = Reason.Name(Reason.APPLY)
            outcome.detail = f"{error.code().name}: {error.details()}"
            self._fail(refresh.path, Reason.APPLY, outcome.detail, outcome.counts)
        self._log(outcome, started)
        return outcome

    def _create(self, source: source_pb2.Source, started: datetime) -> refresh_pb2.Refresh:
        """Creates `source`'s Refresh, trying once more with the same key if the call may
        not have reached the service."""
        request = service_pb2.CreateRefreshRequest(
            parent=source.path,
            refresh=refresh_pb2.Refresh(start_time=started),
            request_id=idempotency_key_pb2.IdempotencyKey(key=self._new_key(), first_sent=started),
        )
        try:
            return self._call("CreateRefresh", request)
        except grpc.RpcError as error:
            if error.code() not in RETRYABLE:
                raise
            return self._call("CreateRefresh", request)

    def _log(self, outcome: Outcome, started: datetime) -> None:
        log.event(
            "refresh",
            severity="INFO" if outcome.succeeded else "WARNING",
            source=outcome.source,
            refresh=outcome.refresh,
            outcome="succeeded" if outcome.succeeded else "failed",
            reason=outcome.reason,
            detail=outcome.detail,
            duration_seconds=(self._clock() - started).total_seconds(),
            pages_fetched=outcome.counts.pages_fetched,
            pages_unchanged=outcome.counts.pages_unchanged,
            pages_failed=outcome.counts.pages_failed,
            activities_found=outcome.counts.activities_found,
            operation=outcome.operation,
        )

    def _collect(self, source: source_pb2.Source, fetcher: RecordingFetcher) -> Snapshot:
        connector = self._connectors.get(source.connector)
        if connector is None:
            raise _Failed(Reason.CRASH, f"this collector has no connector {source.connector!r}")
        return run_with_limit(
            lambda: connector().collect(source, fetcher, today()),
            self._time_limit,
            on_timeout=fetcher.stop,
        )

    def _fail(
        self,
        refresh: str,
        reason: int,
        detail: str,
        counts: refresh_pb2.Refresh.Counts | None = None,
    ) -> None:
        try:
            self._call(
                "FailRefresh",
                service_pb2.FailRefreshRequest(
                    path=refresh,
                    failure=refresh_pb2.Refresh.Failure(reason=reason, detail=detail[:1000]),
                    end_time=self._clock(),
                    counts=counts,
                ),
            )
        except grpc.RpcError as error:
            # The Refresh stays RUNNING; the next run fails it as abandoned.
            log.event(
                "fail_refresh_failed",
                severity="ERROR",
                refresh=refresh,
                code=error.code().name,
            )


def today() -> date:
    """Returns the date at home, which connectors use to read dates with no year."""
    return datetime.now(HOME).date()


def run_with_limit(
    collect: Callable[[], Snapshot],
    limit: timedelta,
    *,
    on_timeout: Callable[[], None] = lambda: None,
) -> Snapshot:
    """Runs a connector in a thread with a time limit, so one slow Source can't hold up the
    rest.

    A run past its limit is abandoned: `on_timeout` is called, and the thread ends at its
    next fetch, once its fetcher is stopped, or with the process.

    Args:
        collect: Runs the connector.
        limit: How long it may take.
        on_timeout: Called when the run is abandoned, to stop its fetcher.

    Returns:
        The Snapshot the connector returned.

    Raises:
        _Failed: The run failed, with the Refresh's failure reason: TIMEOUT past the limit,
            FETCH or PARSE for the connector's own errors, CRASH for any other exception.
    """
    result: list[Snapshot] = []
    error: list[BaseException] = []

    def target() -> None:
        try:
            result.append(collect())
        except BaseException as caught:  # reported to the caller below
            error.append(caught)

    thread = threading.Thread(target=target, daemon=True)
    thread.start()
    thread.join(limit.total_seconds())
    if thread.is_alive():
        on_timeout()
        raise _Failed(Reason.TIMEOUT, f"still running after {limit}")
    if error:
        caught = error[0]
        if isinstance(caught, FetchFailed):
            raise _Failed(Reason.FETCH, str(caught))
        if isinstance(caught, ParseError):
            raise _Failed(Reason.PARSE, str(caught))
        raise _Failed(Reason.CRASH, f"{type(caught).__name__}: {caught}")
    return result[0]


def _counts(fetcher: RecordingFetcher, snapshot: Snapshot | None) -> refresh_pb2.Refresh.Counts:
    return refresh_pb2.Refresh.Counts(
        pages_fetched=sum(page.changed for page in fetcher.pages),
        pages_unchanged=sum(not page.changed for page in fetcher.pages),
        pages_failed=fetcher.failed,
        activities_found=len(snapshot.activities) if snapshot else 0,
    )
