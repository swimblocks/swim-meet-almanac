import datetime

from aep.api import field_info_pb2 as _field_info_pb2
from aep.api import resource_pb2 as _resource_pb2
from google.protobuf import timestamp_pb2 as _timestamp_pb2
from swimblocks.almanac.v1 import activity_pb2 as _activity_pb2
from google.protobuf.internal import containers as _containers
from google.protobuf.internal import enum_type_wrapper as _enum_type_wrapper
from google.protobuf import descriptor as _descriptor
from google.protobuf import message as _message
from collections.abc import Iterable as _Iterable, Mapping as _Mapping
from typing import ClassVar as _ClassVar, Optional as _Optional, Union as _Union

DESCRIPTOR: _descriptor.FileDescriptor

class Refresh(_message.Message):
    __slots__ = ("path", "id", "state", "start_time", "end_time", "counts", "failure", "apply_operation", "create_time", "update_time")
    class State(int, metaclass=_enum_type_wrapper.EnumTypeWrapper):
        __slots__ = ()
        STATE_UNSPECIFIED: _ClassVar[Refresh.State]
        RUNNING: _ClassVar[Refresh.State]
        APPLYING: _ClassVar[Refresh.State]
        SUCCEEDED: _ClassVar[Refresh.State]
        FAILED: _ClassVar[Refresh.State]
        SUPERSEDED: _ClassVar[Refresh.State]
    STATE_UNSPECIFIED: Refresh.State
    RUNNING: Refresh.State
    APPLYING: Refresh.State
    SUCCEEDED: Refresh.State
    FAILED: Refresh.State
    SUPERSEDED: Refresh.State
    class Counts(_message.Message):
        __slots__ = ("pages_fetched", "pages_unchanged", "pages_failed", "activities_found")
        PAGES_FETCHED_FIELD_NUMBER: _ClassVar[int]
        PAGES_UNCHANGED_FIELD_NUMBER: _ClassVar[int]
        PAGES_FAILED_FIELD_NUMBER: _ClassVar[int]
        ACTIVITIES_FOUND_FIELD_NUMBER: _ClassVar[int]
        pages_fetched: int
        pages_unchanged: int
        pages_failed: int
        activities_found: int
        def __init__(self, pages_fetched: _Optional[int] = ..., pages_unchanged: _Optional[int] = ..., pages_failed: _Optional[int] = ..., activities_found: _Optional[int] = ...) -> None: ...
    class Failure(_message.Message):
        __slots__ = ("reason", "detail")
        class Reason(int, metaclass=_enum_type_wrapper.EnumTypeWrapper):
            __slots__ = ()
            REASON_UNSPECIFIED: _ClassVar[Refresh.Failure.Reason]
            TIMEOUT: _ClassVar[Refresh.Failure.Reason]
            FETCH: _ClassVar[Refresh.Failure.Reason]
            PARSE: _ClassVar[Refresh.Failure.Reason]
            CRASH: _ClassVar[Refresh.Failure.Reason]
            APPLY: _ClassVar[Refresh.Failure.Reason]
        REASON_UNSPECIFIED: Refresh.Failure.Reason
        TIMEOUT: Refresh.Failure.Reason
        FETCH: Refresh.Failure.Reason
        PARSE: Refresh.Failure.Reason
        CRASH: Refresh.Failure.Reason
        APPLY: Refresh.Failure.Reason
        REASON_FIELD_NUMBER: _ClassVar[int]
        DETAIL_FIELD_NUMBER: _ClassVar[int]
        reason: Refresh.Failure.Reason
        detail: str
        def __init__(self, reason: _Optional[_Union[Refresh.Failure.Reason, str]] = ..., detail: _Optional[str] = ...) -> None: ...
    PATH_FIELD_NUMBER: _ClassVar[int]
    ID_FIELD_NUMBER: _ClassVar[int]
    STATE_FIELD_NUMBER: _ClassVar[int]
    START_TIME_FIELD_NUMBER: _ClassVar[int]
    END_TIME_FIELD_NUMBER: _ClassVar[int]
    COUNTS_FIELD_NUMBER: _ClassVar[int]
    FAILURE_FIELD_NUMBER: _ClassVar[int]
    APPLY_OPERATION_FIELD_NUMBER: _ClassVar[int]
    CREATE_TIME_FIELD_NUMBER: _ClassVar[int]
    UPDATE_TIME_FIELD_NUMBER: _ClassVar[int]
    path: str
    id: str
    state: Refresh.State
    start_time: _timestamp_pb2.Timestamp
    end_time: _timestamp_pb2.Timestamp
    counts: Refresh.Counts
    failure: Refresh.Failure
    apply_operation: str
    create_time: _timestamp_pb2.Timestamp
    update_time: _timestamp_pb2.Timestamp
    def __init__(self, path: _Optional[str] = ..., id: _Optional[str] = ..., state: _Optional[_Union[Refresh.State, str]] = ..., start_time: _Optional[_Union[datetime.datetime, _timestamp_pb2.Timestamp, _Mapping]] = ..., end_time: _Optional[_Union[datetime.datetime, _timestamp_pb2.Timestamp, _Mapping]] = ..., counts: _Optional[_Union[Refresh.Counts, _Mapping]] = ..., failure: _Optional[_Union[Refresh.Failure, _Mapping]] = ..., apply_operation: _Optional[str] = ..., create_time: _Optional[_Union[datetime.datetime, _timestamp_pb2.Timestamp, _Mapping]] = ..., update_time: _Optional[_Union[datetime.datetime, _timestamp_pb2.Timestamp, _Mapping]] = ...) -> None: ...

class Snapshot(_message.Message):
    __slots__ = ("path", "activities", "create_time", "update_time")
    PATH_FIELD_NUMBER: _ClassVar[int]
    ACTIVITIES_FIELD_NUMBER: _ClassVar[int]
    CREATE_TIME_FIELD_NUMBER: _ClassVar[int]
    UPDATE_TIME_FIELD_NUMBER: _ClassVar[int]
    path: str
    activities: _containers.RepeatedCompositeFieldContainer[_activity_pb2.ActivityData]
    create_time: _timestamp_pb2.Timestamp
    update_time: _timestamp_pb2.Timestamp
    def __init__(self, path: _Optional[str] = ..., activities: _Optional[_Iterable[_Union[_activity_pb2.ActivityData, _Mapping]]] = ..., create_time: _Optional[_Union[datetime.datetime, _timestamp_pb2.Timestamp, _Mapping]] = ..., update_time: _Optional[_Union[datetime.datetime, _timestamp_pb2.Timestamp, _Mapping]] = ...) -> None: ...

class ApplyRefreshMetadata(_message.Message):
    __slots__ = ("refresh", "create_time", "end_time", "tasks_waiting", "tasks_running", "tasks_succeeded", "tasks_failed")
    REFRESH_FIELD_NUMBER: _ClassVar[int]
    CREATE_TIME_FIELD_NUMBER: _ClassVar[int]
    END_TIME_FIELD_NUMBER: _ClassVar[int]
    TASKS_WAITING_FIELD_NUMBER: _ClassVar[int]
    TASKS_RUNNING_FIELD_NUMBER: _ClassVar[int]
    TASKS_SUCCEEDED_FIELD_NUMBER: _ClassVar[int]
    TASKS_FAILED_FIELD_NUMBER: _ClassVar[int]
    refresh: str
    create_time: _timestamp_pb2.Timestamp
    end_time: _timestamp_pb2.Timestamp
    tasks_waiting: int
    tasks_running: int
    tasks_succeeded: int
    tasks_failed: int
    def __init__(self, refresh: _Optional[str] = ..., create_time: _Optional[_Union[datetime.datetime, _timestamp_pb2.Timestamp, _Mapping]] = ..., end_time: _Optional[_Union[datetime.datetime, _timestamp_pb2.Timestamp, _Mapping]] = ..., tasks_waiting: _Optional[int] = ..., tasks_running: _Optional[int] = ..., tasks_succeeded: _Optional[int] = ..., tasks_failed: _Optional[int] = ...) -> None: ...
