import datetime

from aep.api import field_info_pb2 as _field_info_pb2
from aep.api import idempotency_key_pb2 as _idempotency_key_pb2
from aep.api import operation_pb2 as _operation_pb2
from google.api import annotations_pb2 as _annotations_pb2
from google.api import client_pb2 as _client_pb2
from google.protobuf import field_mask_pb2 as _field_mask_pb2
from google.protobuf import timestamp_pb2 as _timestamp_pb2
from swimblocks.almanac.v1 import activity_pb2 as _activity_pb2
from swimblocks.almanac.v1 import meet_pb2 as _meet_pb2
from swimblocks.almanac.v1 import refresh_pb2 as _refresh_pb2
from swimblocks.almanac.v1 import source_pb2 as _source_pb2
from google.protobuf.internal import containers as _containers
from google.protobuf import descriptor as _descriptor
from google.protobuf import message as _message
from collections.abc import Iterable as _Iterable, Mapping as _Mapping
from typing import ClassVar as _ClassVar, Optional as _Optional, Union as _Union

DESCRIPTOR: _descriptor.FileDescriptor

class GetSourceRequest(_message.Message):
    __slots__ = ("path",)
    PATH_FIELD_NUMBER: _ClassVar[int]
    path: str
    def __init__(self, path: _Optional[str] = ...) -> None: ...

class ListSourcesRequest(_message.Message):
    __slots__ = ("max_page_size", "page_token", "filter")
    MAX_PAGE_SIZE_FIELD_NUMBER: _ClassVar[int]
    PAGE_TOKEN_FIELD_NUMBER: _ClassVar[int]
    FILTER_FIELD_NUMBER: _ClassVar[int]
    max_page_size: int
    page_token: str
    filter: str
    def __init__(self, max_page_size: _Optional[int] = ..., page_token: _Optional[str] = ..., filter: _Optional[str] = ...) -> None: ...

class ListSourcesResponse(_message.Message):
    __slots__ = ("results", "next_page_token")
    RESULTS_FIELD_NUMBER: _ClassVar[int]
    NEXT_PAGE_TOKEN_FIELD_NUMBER: _ClassVar[int]
    results: _containers.RepeatedCompositeFieldContainer[_source_pb2.Source]
    next_page_token: str
    def __init__(self, results: _Optional[_Iterable[_Union[_source_pb2.Source, _Mapping]]] = ..., next_page_token: _Optional[str] = ...) -> None: ...

class ApplySourceRequest(_message.Message):
    __slots__ = ("path", "source")
    PATH_FIELD_NUMBER: _ClassVar[int]
    SOURCE_FIELD_NUMBER: _ClassVar[int]
    path: str
    source: _source_pb2.Source
    def __init__(self, path: _Optional[str] = ..., source: _Optional[_Union[_source_pb2.Source, _Mapping]] = ...) -> None: ...

class CreateRefreshRequest(_message.Message):
    __slots__ = ("parent", "refresh", "request_id")
    PARENT_FIELD_NUMBER: _ClassVar[int]
    REFRESH_FIELD_NUMBER: _ClassVar[int]
    REQUEST_ID_FIELD_NUMBER: _ClassVar[int]
    parent: str
    refresh: _refresh_pb2.Refresh
    request_id: _idempotency_key_pb2.IdempotencyKey
    def __init__(self, parent: _Optional[str] = ..., refresh: _Optional[_Union[_refresh_pb2.Refresh, _Mapping]] = ..., request_id: _Optional[_Union[_idempotency_key_pb2.IdempotencyKey, _Mapping]] = ...) -> None: ...

class GetRefreshRequest(_message.Message):
    __slots__ = ("path",)
    PATH_FIELD_NUMBER: _ClassVar[int]
    path: str
    def __init__(self, path: _Optional[str] = ...) -> None: ...

class ListRefreshesRequest(_message.Message):
    __slots__ = ("parent", "max_page_size", "page_token", "filter")
    PARENT_FIELD_NUMBER: _ClassVar[int]
    MAX_PAGE_SIZE_FIELD_NUMBER: _ClassVar[int]
    PAGE_TOKEN_FIELD_NUMBER: _ClassVar[int]
    FILTER_FIELD_NUMBER: _ClassVar[int]
    parent: str
    max_page_size: int
    page_token: str
    filter: str
    def __init__(self, parent: _Optional[str] = ..., max_page_size: _Optional[int] = ..., page_token: _Optional[str] = ..., filter: _Optional[str] = ...) -> None: ...

class ListRefreshesResponse(_message.Message):
    __slots__ = ("results", "next_page_token")
    RESULTS_FIELD_NUMBER: _ClassVar[int]
    NEXT_PAGE_TOKEN_FIELD_NUMBER: _ClassVar[int]
    results: _containers.RepeatedCompositeFieldContainer[_refresh_pb2.Refresh]
    next_page_token: str
    def __init__(self, results: _Optional[_Iterable[_Union[_refresh_pb2.Refresh, _Mapping]]] = ..., next_page_token: _Optional[str] = ...) -> None: ...

class ApplyRefreshRequest(_message.Message):
    __slots__ = ("path", "end_time", "counts")
    PATH_FIELD_NUMBER: _ClassVar[int]
    END_TIME_FIELD_NUMBER: _ClassVar[int]
    COUNTS_FIELD_NUMBER: _ClassVar[int]
    path: str
    end_time: _timestamp_pb2.Timestamp
    counts: _refresh_pb2.Refresh.Counts
    def __init__(self, path: _Optional[str] = ..., end_time: _Optional[_Union[datetime.datetime, _timestamp_pb2.Timestamp, _Mapping]] = ..., counts: _Optional[_Union[_refresh_pb2.Refresh.Counts, _Mapping]] = ...) -> None: ...

class FailRefreshRequest(_message.Message):
    __slots__ = ("path", "failure", "end_time", "counts")
    PATH_FIELD_NUMBER: _ClassVar[int]
    FAILURE_FIELD_NUMBER: _ClassVar[int]
    END_TIME_FIELD_NUMBER: _ClassVar[int]
    COUNTS_FIELD_NUMBER: _ClassVar[int]
    path: str
    failure: _refresh_pb2.Refresh.Failure
    end_time: _timestamp_pb2.Timestamp
    counts: _refresh_pb2.Refresh.Counts
    def __init__(self, path: _Optional[str] = ..., failure: _Optional[_Union[_refresh_pb2.Refresh.Failure, _Mapping]] = ..., end_time: _Optional[_Union[datetime.datetime, _timestamp_pb2.Timestamp, _Mapping]] = ..., counts: _Optional[_Union[_refresh_pb2.Refresh.Counts, _Mapping]] = ...) -> None: ...

class GetSnapshotRequest(_message.Message):
    __slots__ = ("path",)
    PATH_FIELD_NUMBER: _ClassVar[int]
    path: str
    def __init__(self, path: _Optional[str] = ...) -> None: ...

class UpdateSnapshotRequest(_message.Message):
    __slots__ = ("path", "snapshot", "update_mask")
    PATH_FIELD_NUMBER: _ClassVar[int]
    SNAPSHOT_FIELD_NUMBER: _ClassVar[int]
    UPDATE_MASK_FIELD_NUMBER: _ClassVar[int]
    path: str
    snapshot: _refresh_pb2.Snapshot
    update_mask: _field_mask_pb2.FieldMask
    def __init__(self, path: _Optional[str] = ..., snapshot: _Optional[_Union[_refresh_pb2.Snapshot, _Mapping]] = ..., update_mask: _Optional[_Union[_field_mask_pb2.FieldMask, _Mapping]] = ...) -> None: ...

class GetActivityRequest(_message.Message):
    __slots__ = ("path",)
    PATH_FIELD_NUMBER: _ClassVar[int]
    path: str
    def __init__(self, path: _Optional[str] = ...) -> None: ...

class ListActivitiesRequest(_message.Message):
    __slots__ = ("parent", "max_page_size", "page_token", "filter")
    PARENT_FIELD_NUMBER: _ClassVar[int]
    MAX_PAGE_SIZE_FIELD_NUMBER: _ClassVar[int]
    PAGE_TOKEN_FIELD_NUMBER: _ClassVar[int]
    FILTER_FIELD_NUMBER: _ClassVar[int]
    parent: str
    max_page_size: int
    page_token: str
    filter: str
    def __init__(self, parent: _Optional[str] = ..., max_page_size: _Optional[int] = ..., page_token: _Optional[str] = ..., filter: _Optional[str] = ...) -> None: ...

class ListActivitiesResponse(_message.Message):
    __slots__ = ("results", "next_page_token")
    RESULTS_FIELD_NUMBER: _ClassVar[int]
    NEXT_PAGE_TOKEN_FIELD_NUMBER: _ClassVar[int]
    results: _containers.RepeatedCompositeFieldContainer[_activity_pb2.Activity]
    next_page_token: str
    def __init__(self, results: _Optional[_Iterable[_Union[_activity_pb2.Activity, _Mapping]]] = ..., next_page_token: _Optional[str] = ...) -> None: ...

class GetMeetRequest(_message.Message):
    __slots__ = ("path",)
    PATH_FIELD_NUMBER: _ClassVar[int]
    path: str
    def __init__(self, path: _Optional[str] = ...) -> None: ...

class ListMeetsRequest(_message.Message):
    __slots__ = ("max_page_size", "page_token", "filter", "order_by")
    MAX_PAGE_SIZE_FIELD_NUMBER: _ClassVar[int]
    PAGE_TOKEN_FIELD_NUMBER: _ClassVar[int]
    FILTER_FIELD_NUMBER: _ClassVar[int]
    ORDER_BY_FIELD_NUMBER: _ClassVar[int]
    max_page_size: int
    page_token: str
    filter: str
    order_by: str
    def __init__(self, max_page_size: _Optional[int] = ..., page_token: _Optional[str] = ..., filter: _Optional[str] = ..., order_by: _Optional[str] = ...) -> None: ...

class ListMeetsResponse(_message.Message):
    __slots__ = ("results", "next_page_token")
    RESULTS_FIELD_NUMBER: _ClassVar[int]
    NEXT_PAGE_TOKEN_FIELD_NUMBER: _ClassVar[int]
    results: _containers.RepeatedCompositeFieldContainer[_meet_pb2.Meet]
    next_page_token: str
    def __init__(self, results: _Optional[_Iterable[_Union[_meet_pb2.Meet, _Mapping]]] = ..., next_page_token: _Optional[str] = ...) -> None: ...

class GetOperationRequest(_message.Message):
    __slots__ = ("path",)
    PATH_FIELD_NUMBER: _ClassVar[int]
    path: str
    def __init__(self, path: _Optional[str] = ...) -> None: ...
