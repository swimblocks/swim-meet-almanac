import datetime

from aep.api import field_info_pb2 as _field_info_pb2
from aep.api import resource_pb2 as _resource_pb2
from google.protobuf import timestamp_pb2 as _timestamp_pb2
from google.type import date_pb2 as _date_pb2
from swimblocks.almanac.v1 import activity_pb2 as _activity_pb2
from google.protobuf.internal import containers as _containers
from google.protobuf.internal import enum_type_wrapper as _enum_type_wrapper
from google.protobuf import descriptor as _descriptor
from google.protobuf import message as _message
from collections.abc import Iterable as _Iterable, Mapping as _Mapping
from typing import ClassVar as _ClassVar, Optional as _Optional, Union as _Union

DESCRIPTOR: _descriptor.FileDescriptor

class Meet(_message.Message):
    __slots__ = ("path", "id", "slug", "previous_slugs", "identifiers", "name", "start_date", "end_date", "host_name", "pool", "location", "province", "course", "fact_sources", "state", "scope", "activities", "create_time", "update_time")
    class State(int, metaclass=_enum_type_wrapper.EnumTypeWrapper):
        __slots__ = ()
        STATE_UNSPECIFIED: _ClassVar[Meet.State]
        PLANNED: _ClassVar[Meet.State]
        LISTED: _ClassVar[Meet.State]
        SANCTIONED: _ClassVar[Meet.State]
        COMPLETED: _ClassVar[Meet.State]
        CANCELLED: _ClassVar[Meet.State]
        REPLACED: _ClassVar[Meet.State]
    STATE_UNSPECIFIED: Meet.State
    PLANNED: Meet.State
    LISTED: Meet.State
    SANCTIONED: Meet.State
    COMPLETED: Meet.State
    CANCELLED: Meet.State
    REPLACED: Meet.State
    class Scope(int, metaclass=_enum_type_wrapper.EnumTypeWrapper):
        __slots__ = ()
        SCOPE_UNSPECIFIED: _ClassVar[Meet.Scope]
        IN_PROVINCE: _ClassVar[Meet.Scope]
        OUT_OF_PROVINCE: _ClassVar[Meet.Scope]
        OUT_OF_COUNTRY: _ClassVar[Meet.Scope]
    SCOPE_UNSPECIFIED: Meet.Scope
    IN_PROVINCE: Meet.Scope
    OUT_OF_PROVINCE: Meet.Scope
    OUT_OF_COUNTRY: Meet.Scope
    class Authority(int, metaclass=_enum_type_wrapper.EnumTypeWrapper):
        __slots__ = ()
        AUTHORITY_UNSPECIFIED: _ClassVar[Meet.Authority]
        SANCTIONING_BODY: _ClassVar[Meet.Authority]
        HOST: _ClassVar[Meet.Authority]
        OTHER: _ClassVar[Meet.Authority]
        OVERRIDE: _ClassVar[Meet.Authority]
    AUTHORITY_UNSPECIFIED: Meet.Authority
    SANCTIONING_BODY: Meet.Authority
    HOST: Meet.Authority
    OTHER: Meet.Authority
    OVERRIDE: Meet.Authority
    class FactSource(_message.Message):
        __slots__ = ("field", "activity", "authority")
        FIELD_FIELD_NUMBER: _ClassVar[int]
        ACTIVITY_FIELD_NUMBER: _ClassVar[int]
        AUTHORITY_FIELD_NUMBER: _ClassVar[int]
        field: str
        activity: str
        authority: Meet.Authority
        def __init__(self, field: _Optional[str] = ..., activity: _Optional[str] = ..., authority: _Optional[_Union[Meet.Authority, str]] = ...) -> None: ...
    PATH_FIELD_NUMBER: _ClassVar[int]
    ID_FIELD_NUMBER: _ClassVar[int]
    SLUG_FIELD_NUMBER: _ClassVar[int]
    PREVIOUS_SLUGS_FIELD_NUMBER: _ClassVar[int]
    IDENTIFIERS_FIELD_NUMBER: _ClassVar[int]
    NAME_FIELD_NUMBER: _ClassVar[int]
    START_DATE_FIELD_NUMBER: _ClassVar[int]
    END_DATE_FIELD_NUMBER: _ClassVar[int]
    HOST_NAME_FIELD_NUMBER: _ClassVar[int]
    POOL_FIELD_NUMBER: _ClassVar[int]
    LOCATION_FIELD_NUMBER: _ClassVar[int]
    PROVINCE_FIELD_NUMBER: _ClassVar[int]
    COURSE_FIELD_NUMBER: _ClassVar[int]
    FACT_SOURCES_FIELD_NUMBER: _ClassVar[int]
    STATE_FIELD_NUMBER: _ClassVar[int]
    SCOPE_FIELD_NUMBER: _ClassVar[int]
    ACTIVITIES_FIELD_NUMBER: _ClassVar[int]
    CREATE_TIME_FIELD_NUMBER: _ClassVar[int]
    UPDATE_TIME_FIELD_NUMBER: _ClassVar[int]
    path: str
    id: str
    slug: str
    previous_slugs: _containers.RepeatedScalarFieldContainer[str]
    identifiers: _containers.RepeatedCompositeFieldContainer[_activity_pb2.Identifier]
    name: str
    start_date: _date_pb2.Date
    end_date: _date_pb2.Date
    host_name: str
    pool: str
    location: str
    province: str
    course: _activity_pb2.Course
    fact_sources: _containers.RepeatedCompositeFieldContainer[Meet.FactSource]
    state: Meet.State
    scope: Meet.Scope
    activities: _containers.RepeatedScalarFieldContainer[str]
    create_time: _timestamp_pb2.Timestamp
    update_time: _timestamp_pb2.Timestamp
    def __init__(self, path: _Optional[str] = ..., id: _Optional[str] = ..., slug: _Optional[str] = ..., previous_slugs: _Optional[_Iterable[str]] = ..., identifiers: _Optional[_Iterable[_Union[_activity_pb2.Identifier, _Mapping]]] = ..., name: _Optional[str] = ..., start_date: _Optional[_Union[_date_pb2.Date, _Mapping]] = ..., end_date: _Optional[_Union[_date_pb2.Date, _Mapping]] = ..., host_name: _Optional[str] = ..., pool: _Optional[str] = ..., location: _Optional[str] = ..., province: _Optional[str] = ..., course: _Optional[_Union[_activity_pb2.Course, str]] = ..., fact_sources: _Optional[_Iterable[_Union[Meet.FactSource, _Mapping]]] = ..., state: _Optional[_Union[Meet.State, str]] = ..., scope: _Optional[_Union[Meet.Scope, str]] = ..., activities: _Optional[_Iterable[str]] = ..., create_time: _Optional[_Union[datetime.datetime, _timestamp_pb2.Timestamp, _Mapping]] = ..., update_time: _Optional[_Union[datetime.datetime, _timestamp_pb2.Timestamp, _Mapping]] = ...) -> None: ...
