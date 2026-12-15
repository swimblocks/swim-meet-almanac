import datetime

from aep.api import field_info_pb2 as _field_info_pb2
from aep.api import resource_pb2 as _resource_pb2
from google.protobuf import duration_pb2 as _duration_pb2
from google.protobuf import struct_pb2 as _struct_pb2
from google.protobuf import timestamp_pb2 as _timestamp_pb2
from google.protobuf.internal import containers as _containers
from google.protobuf.internal import enum_type_wrapper as _enum_type_wrapper
from google.protobuf import descriptor as _descriptor
from google.protobuf import message as _message
from collections.abc import Iterable as _Iterable, Mapping as _Mapping
from typing import ClassVar as _ClassVar, Optional as _Optional, Union as _Union

DESCRIPTOR: _descriptor.FileDescriptor

class Source(_message.Message):
    __slots__ = ("path", "id", "display_name", "kind", "connector", "connector_options", "mode", "refresh_interval", "club", "watched_url_patterns", "untrusted_fields", "last_refresh", "last_successful_refresh", "consecutive_failures", "create_time", "update_time")
    class Kind(int, metaclass=_enum_type_wrapper.EnumTypeWrapper):
        __slots__ = ()
        KIND_UNSPECIFIED: _ClassVar[Source.Kind]
        GOVERNING_BODY: _ClassVar[Source.Kind]
        CLUB: _ClassVar[Source.Kind]
        OTHER: _ClassVar[Source.Kind]
    KIND_UNSPECIFIED: Source.Kind
    GOVERNING_BODY: Source.Kind
    CLUB: Source.Kind
    OTHER: Source.Kind
    class Mode(int, metaclass=_enum_type_wrapper.EnumTypeWrapper):
        __slots__ = ()
        MODE_UNSPECIFIED: _ClassVar[Source.Mode]
        PULL: _ClassVar[Source.Mode]
        PUSH: _ClassVar[Source.Mode]
        DISABLED: _ClassVar[Source.Mode]
    MODE_UNSPECIFIED: Source.Mode
    PULL: Source.Mode
    PUSH: Source.Mode
    DISABLED: Source.Mode
    PATH_FIELD_NUMBER: _ClassVar[int]
    ID_FIELD_NUMBER: _ClassVar[int]
    DISPLAY_NAME_FIELD_NUMBER: _ClassVar[int]
    KIND_FIELD_NUMBER: _ClassVar[int]
    CONNECTOR_FIELD_NUMBER: _ClassVar[int]
    CONNECTOR_OPTIONS_FIELD_NUMBER: _ClassVar[int]
    MODE_FIELD_NUMBER: _ClassVar[int]
    REFRESH_INTERVAL_FIELD_NUMBER: _ClassVar[int]
    CLUB_FIELD_NUMBER: _ClassVar[int]
    WATCHED_URL_PATTERNS_FIELD_NUMBER: _ClassVar[int]
    UNTRUSTED_FIELDS_FIELD_NUMBER: _ClassVar[int]
    LAST_REFRESH_FIELD_NUMBER: _ClassVar[int]
    LAST_SUCCESSFUL_REFRESH_FIELD_NUMBER: _ClassVar[int]
    CONSECUTIVE_FAILURES_FIELD_NUMBER: _ClassVar[int]
    CREATE_TIME_FIELD_NUMBER: _ClassVar[int]
    UPDATE_TIME_FIELD_NUMBER: _ClassVar[int]
    path: str
    id: str
    display_name: str
    kind: Source.Kind
    connector: str
    connector_options: _struct_pb2.Struct
    mode: Source.Mode
    refresh_interval: _duration_pb2.Duration
    club: str
    watched_url_patterns: _containers.RepeatedScalarFieldContainer[str]
    untrusted_fields: _containers.RepeatedScalarFieldContainer[str]
    last_refresh: str
    last_successful_refresh: str
    consecutive_failures: int
    create_time: _timestamp_pb2.Timestamp
    update_time: _timestamp_pb2.Timestamp
    def __init__(self, path: _Optional[str] = ..., id: _Optional[str] = ..., display_name: _Optional[str] = ..., kind: _Optional[_Union[Source.Kind, str]] = ..., connector: _Optional[str] = ..., connector_options: _Optional[_Union[_struct_pb2.Struct, _Mapping]] = ..., mode: _Optional[_Union[Source.Mode, str]] = ..., refresh_interval: _Optional[_Union[datetime.timedelta, _duration_pb2.Duration, _Mapping]] = ..., club: _Optional[str] = ..., watched_url_patterns: _Optional[_Iterable[str]] = ..., untrusted_fields: _Optional[_Iterable[str]] = ..., last_refresh: _Optional[str] = ..., last_successful_refresh: _Optional[str] = ..., consecutive_failures: _Optional[int] = ..., create_time: _Optional[_Union[datetime.datetime, _timestamp_pb2.Timestamp, _Mapping]] = ..., update_time: _Optional[_Union[datetime.datetime, _timestamp_pb2.Timestamp, _Mapping]] = ...) -> None: ...
