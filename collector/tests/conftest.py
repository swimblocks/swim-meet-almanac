"""Shared pytest fixtures. Saved HTML/PDF fixtures live under tests/fixtures/<area>/.

`FakeApi` stands in for the almanac service: it keeps Sources and Refreshes in memory and
answers the calls the collector makes, as the generated stub would.
"""

from __future__ import annotations

from datetime import datetime

import grpc
import pytest
from aep.api import operation_pb2
from swimblocks.almanac.v1 import almanac_service_pb2 as service_pb2
from swimblocks.almanac.v1 import refresh_pb2, source_pb2


class FakeRpcError(grpc.RpcError):
    def __init__(self, code: grpc.StatusCode, details: str = "") -> None:
        self._code, self._details = code, details

    def code(self) -> grpc.StatusCode:
        return self._code

    def details(self) -> str:
        return self._details


class FakeApi:
    def __init__(self) -> None:
        self.sources: dict[str, source_pb2.Source] = {}
        self.refreshes: dict[str, refresh_pb2.Refresh] = {}
        self.snapshots: dict[str, refresh_pb2.Snapshot] = {}
        self.keys: dict[str, str] = {}  # idempotency key -> Refresh path
        self.calls: list[str] = []
        # method -> error to raise on every call, or a list of errors for the next calls
        self.fail: dict[str, grpc.RpcError | list[grpc.RpcError]] = {}
        self.timeouts: list[float | None] = []  # each call's deadline, in seconds

    def _call(self, method: str, timeout: float | None) -> None:
        self.calls.append(method)
        self.timeouts.append(timeout)
        error = self.fail.get(method)
        if isinstance(error, list):
            error = error.pop(0) if error else None
        if error is not None:
            raise error

    def add_source(self, source_id: str, **fields) -> source_pb2.Source:
        fields.setdefault("mode", source_pb2.Source.PULL)
        source = source_pb2.Source(path=f"sources/{source_id}", id=source_id, **fields)
        self.sources[source.path] = source
        return source

    def add_refresh(self, source_id: str, start: datetime, state, *, success=False):
        path = f"sources/{source_id}/refreshes/{len(self.refreshes) + 1}"
        refresh = refresh_pb2.Refresh(path=path, start_time=start, state=state)
        self.refreshes[path] = refresh
        source = self.sources[f"sources/{source_id}"]
        source.last_refresh = path
        if success:
            source.last_successful_refresh = path
        return refresh

    # The service's methods.

    def ListSources(self, request, timeout=None):
        self._call("ListSources", timeout)
        return service_pb2.ListSourcesResponse(results=list(self.sources.values()))

    def GetSource(self, request, timeout=None):
        self._call("GetSource", timeout)
        if request.path not in self.sources:
            raise FakeRpcError(grpc.StatusCode.NOT_FOUND)
        return self.sources[request.path]

    def ApplySource(self, request, timeout=None):
        self._call("ApplySource", timeout)
        source = source_pb2.Source()
        source.CopyFrom(request.source)
        source.path = request.path
        self.sources[request.path] = source
        return source

    def GetRefresh(self, request, timeout=None):
        self._call("GetRefresh", timeout)
        return self.refreshes[request.path]

    def ListRefreshes(self, request, timeout=None):
        self._call("ListRefreshes", timeout)
        running = [r for r in self.refreshes.values() if r.state == refresh_pb2.Refresh.RUNNING]
        return service_pb2.ListRefreshesResponse(results=running)

    def CreateRefresh(self, request, timeout=None):
        self._call("CreateRefresh", timeout)
        if request.request_id.key in self.keys:
            return self.refreshes[self.keys[request.request_id.key]]
        path = f"{request.parent}/refreshes/{len(self.refreshes) + 1}"
        refresh = refresh_pb2.Refresh(
            path=path, start_time=request.refresh.start_time, state=refresh_pb2.Refresh.RUNNING
        )
        self.refreshes[path] = refresh
        self.keys[request.request_id.key] = path
        self.sources[request.parent].last_refresh = path
        return refresh

    def UpdateSnapshot(self, request, timeout=None):
        self._call("UpdateSnapshot", timeout)
        self.snapshots[request.path.removesuffix("/snapshot")] = request.snapshot
        return request.snapshot

    def ApplyRefresh(self, request, timeout=None):
        self._call("ApplyRefresh", timeout)
        refresh = self.refreshes[request.path]
        if refresh.state == refresh_pb2.Refresh.RUNNING:
            refresh.state = refresh_pb2.Refresh.APPLYING
            refresh.counts.CopyFrom(request.counts)
        return operation_pb2.Operation(path=f"operations/apply-{refresh.path.rsplit('/', 1)[1]}")

    def FailRefresh(self, request, timeout=None):
        self._call("FailRefresh", timeout)
        refresh = self.refreshes[request.path]
        if refresh.state == refresh_pb2.Refresh.RUNNING:
            refresh.state = refresh_pb2.Refresh.FAILED
            refresh.failure.CopyFrom(request.failure)
            refresh.counts.CopyFrom(request.counts)
        return refresh


@pytest.fixture
def fake_api() -> FakeApi:
    return FakeApi()
