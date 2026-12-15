import datetime

from aep.api import field_info_pb2 as _field_info_pb2
from aep.api import resource_pb2 as _resource_pb2
from google.protobuf import timestamp_pb2 as _timestamp_pb2
from google.type import date_pb2 as _date_pb2
from google.protobuf.internal import containers as _containers
from google.protobuf.internal import enum_type_wrapper as _enum_type_wrapper
from google.protobuf import descriptor as _descriptor
from google.protobuf import message as _message
from collections.abc import Iterable as _Iterable, Mapping as _Mapping
from typing import ClassVar as _ClassVar, Optional as _Optional, Union as _Union

DESCRIPTOR: _descriptor.FileDescriptor

class Course(int, metaclass=_enum_type_wrapper.EnumTypeWrapper):
    __slots__ = ()
    COURSE_UNSPECIFIED: _ClassVar[Course]
    SCM: _ClassVar[Course]
    LCM: _ClassVar[Course]
    SCY: _ClassVar[Course]
COURSE_UNSPECIFIED: Course
SCM: Course
LCM: Course
SCY: Course

class Activity(_message.Message):
    __slots__ = ("path", "id", "data", "state", "gone_time", "meet", "refresh", "create_time", "update_time")
    class State(int, metaclass=_enum_type_wrapper.EnumTypeWrapper):
        __slots__ = ()
        STATE_UNSPECIFIED: _ClassVar[Activity.State]
        CURRENT: _ClassVar[Activity.State]
        GONE: _ClassVar[Activity.State]
    STATE_UNSPECIFIED: Activity.State
    CURRENT: Activity.State
    GONE: Activity.State
    PATH_FIELD_NUMBER: _ClassVar[int]
    ID_FIELD_NUMBER: _ClassVar[int]
    DATA_FIELD_NUMBER: _ClassVar[int]
    STATE_FIELD_NUMBER: _ClassVar[int]
    GONE_TIME_FIELD_NUMBER: _ClassVar[int]
    MEET_FIELD_NUMBER: _ClassVar[int]
    REFRESH_FIELD_NUMBER: _ClassVar[int]
    CREATE_TIME_FIELD_NUMBER: _ClassVar[int]
    UPDATE_TIME_FIELD_NUMBER: _ClassVar[int]
    path: str
    id: str
    data: ActivityData
    state: Activity.State
    gone_time: _timestamp_pb2.Timestamp
    meet: str
    refresh: str
    create_time: _timestamp_pb2.Timestamp
    update_time: _timestamp_pb2.Timestamp
    def __init__(self, path: _Optional[str] = ..., id: _Optional[str] = ..., data: _Optional[_Union[ActivityData, _Mapping]] = ..., state: _Optional[_Union[Activity.State, str]] = ..., gone_time: _Optional[_Union[datetime.datetime, _timestamp_pb2.Timestamp, _Mapping]] = ..., meet: _Optional[str] = ..., refresh: _Optional[str] = ..., create_time: _Optional[_Union[datetime.datetime, _timestamp_pb2.Timestamp, _Mapping]] = ..., update_time: _Optional[_Union[datetime.datetime, _timestamp_pb2.Timestamp, _Mapping]] = ...) -> None: ...

class ActivityData(_message.Message):
    __slots__ = ("key", "name", "kind", "start_date", "end_date", "host_name", "pool", "location", "province", "course", "identifiers", "page_uri", "page_revision", "reported_state", "reported_state_text", "meet_type")
    class Kind(int, metaclass=_enum_type_wrapper.EnumTypeWrapper):
        __slots__ = ()
        KIND_UNSPECIFIED: _ClassVar[ActivityData.Kind]
        MEET: _ClassVar[ActivityData.Kind]
        TIME_TRIAL: _ClassVar[ActivityData.Kind]
        CAMP: _ClassVar[ActivityData.Kind]
        SOCIAL: _ClassVar[ActivityData.Kind]
        OTHER: _ClassVar[ActivityData.Kind]
    KIND_UNSPECIFIED: ActivityData.Kind
    MEET: ActivityData.Kind
    TIME_TRIAL: ActivityData.Kind
    CAMP: ActivityData.Kind
    SOCIAL: ActivityData.Kind
    OTHER: ActivityData.Kind
    class ReportedState(int, metaclass=_enum_type_wrapper.EnumTypeWrapper):
        __slots__ = ()
        REPORTED_STATE_UNSPECIFIED: _ClassVar[ActivityData.ReportedState]
        AWAITING_APPROVAL: _ClassVar[ActivityData.ReportedState]
        LISTED: _ClassVar[ActivityData.ReportedState]
        ACTIVE: _ClassVar[ActivityData.ReportedState]
        CANCELLED: _ClassVar[ActivityData.ReportedState]
    REPORTED_STATE_UNSPECIFIED: ActivityData.ReportedState
    AWAITING_APPROVAL: ActivityData.ReportedState
    LISTED: ActivityData.ReportedState
    ACTIVE: ActivityData.ReportedState
    CANCELLED: ActivityData.ReportedState
    KEY_FIELD_NUMBER: _ClassVar[int]
    NAME_FIELD_NUMBER: _ClassVar[int]
    KIND_FIELD_NUMBER: _ClassVar[int]
    START_DATE_FIELD_NUMBER: _ClassVar[int]
    END_DATE_FIELD_NUMBER: _ClassVar[int]
    HOST_NAME_FIELD_NUMBER: _ClassVar[int]
    POOL_FIELD_NUMBER: _ClassVar[int]
    LOCATION_FIELD_NUMBER: _ClassVar[int]
    PROVINCE_FIELD_NUMBER: _ClassVar[int]
    COURSE_FIELD_NUMBER: _ClassVar[int]
    IDENTIFIERS_FIELD_NUMBER: _ClassVar[int]
    PAGE_URI_FIELD_NUMBER: _ClassVar[int]
    PAGE_REVISION_FIELD_NUMBER: _ClassVar[int]
    REPORTED_STATE_FIELD_NUMBER: _ClassVar[int]
    REPORTED_STATE_TEXT_FIELD_NUMBER: _ClassVar[int]
    MEET_TYPE_FIELD_NUMBER: _ClassVar[int]
    key: str
    name: str
    kind: ActivityData.Kind
    start_date: _date_pb2.Date
    end_date: _date_pb2.Date
    host_name: str
    pool: str
    location: str
    province: str
    course: Course
    identifiers: _containers.RepeatedCompositeFieldContainer[Identifier]
    page_uri: str
    page_revision: str
    reported_state: ActivityData.ReportedState
    reported_state_text: str
    meet_type: str
    def __init__(self, key: _Optional[str] = ..., name: _Optional[str] = ..., kind: _Optional[_Union[ActivityData.Kind, str]] = ..., start_date: _Optional[_Union[_date_pb2.Date, _Mapping]] = ..., end_date: _Optional[_Union[_date_pb2.Date, _Mapping]] = ..., host_name: _Optional[str] = ..., pool: _Optional[str] = ..., location: _Optional[str] = ..., province: _Optional[str] = ..., course: _Optional[_Union[Course, str]] = ..., identifiers: _Optional[_Iterable[_Union[Identifier, _Mapping]]] = ..., page_uri: _Optional[str] = ..., page_revision: _Optional[str] = ..., reported_state: _Optional[_Union[ActivityData.ReportedState, str]] = ..., reported_state_text: _Optional[str] = ..., meet_type: _Optional[str] = ...) -> None: ...

class Identifier(_message.Message):
    __slots__ = ("system", "value", "use")
    class Use(int, metaclass=_enum_type_wrapper.EnumTypeWrapper):
        __slots__ = ()
        USE_UNSPECIFIED: _ClassVar[Identifier.Use]
        USUAL: _ClassVar[Identifier.Use]
        CANONICAL: _ClassVar[Identifier.Use]
        TEMPORARY: _ClassVar[Identifier.Use]
        SECONDARY: _ClassVar[Identifier.Use]
        OLD: _ClassVar[Identifier.Use]
    USE_UNSPECIFIED: Identifier.Use
    USUAL: Identifier.Use
    CANONICAL: Identifier.Use
    TEMPORARY: Identifier.Use
    SECONDARY: Identifier.Use
    OLD: Identifier.Use
    SYSTEM_FIELD_NUMBER: _ClassVar[int]
    VALUE_FIELD_NUMBER: _ClassVar[int]
    USE_FIELD_NUMBER: _ClassVar[int]
    system: str
    value: str
    use: Identifier.Use
    def __init__(self, system: _Optional[str] = ..., value: _Optional[str] = ..., use: _Optional[_Union[Identifier.Use, str]] = ...) -> None: ...
