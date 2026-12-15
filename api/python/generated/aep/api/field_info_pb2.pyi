import datetime

from google.protobuf import descriptor_pb2 as _descriptor_pb2
from google.protobuf import duration_pb2 as _duration_pb2
from aep.api import field_behavior_pb2 as _field_behavior_pb2
from google.protobuf.internal import containers as _containers
from google.protobuf import descriptor as _descriptor
from google.protobuf import message as _message
from collections.abc import Iterable as _Iterable, Mapping as _Mapping
from typing import ClassVar as _ClassVar, Optional as _Optional, Union as _Union

DESCRIPTOR: _descriptor.FileDescriptor
FIELD_INFO_FIELD_NUMBER: _ClassVar[int]
field_info: _descriptor.FieldDescriptor

class FieldInfo(_message.Message):
    __slots__ = ("minimum_lifetime", "resource_reference", "resource_reference_child_type", "field_behavior")
    MINIMUM_LIFETIME_FIELD_NUMBER: _ClassVar[int]
    RESOURCE_REFERENCE_FIELD_NUMBER: _ClassVar[int]
    RESOURCE_REFERENCE_CHILD_TYPE_FIELD_NUMBER: _ClassVar[int]
    FIELD_BEHAVIOR_FIELD_NUMBER: _ClassVar[int]
    minimum_lifetime: _duration_pb2.Duration
    resource_reference: _containers.RepeatedScalarFieldContainer[str]
    resource_reference_child_type: _containers.RepeatedScalarFieldContainer[str]
    field_behavior: _containers.RepeatedScalarFieldContainer[_field_behavior_pb2.FieldBehavior]
    def __init__(self, minimum_lifetime: _Optional[_Union[datetime.timedelta, _duration_pb2.Duration, _Mapping]] = ..., resource_reference: _Optional[_Iterable[str]] = ..., resource_reference_child_type: _Optional[_Iterable[str]] = ..., field_behavior: _Optional[_Iterable[_Union[_field_behavior_pb2.FieldBehavior, str]]] = ...) -> None: ...
