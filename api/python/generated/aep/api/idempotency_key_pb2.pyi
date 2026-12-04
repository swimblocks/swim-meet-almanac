import datetime

from google.api import field_behavior_pb2 as _field_behavior_pb2
from google.protobuf import descriptor_pb2 as _descriptor_pb2
from google.protobuf import timestamp_pb2 as _timestamp_pb2
from google.protobuf import descriptor as _descriptor
from google.protobuf import message as _message
from collections.abc import Mapping as _Mapping
from typing import ClassVar as _ClassVar, Optional as _Optional, Union as _Union

DESCRIPTOR: _descriptor.FileDescriptor

class IdempotencyKey(_message.Message):
    __slots__ = ("key", "first_sent")
    KEY_FIELD_NUMBER: _ClassVar[int]
    FIRST_SENT_FIELD_NUMBER: _ClassVar[int]
    key: str
    first_sent: _timestamp_pb2.Timestamp
    def __init__(self, key: _Optional[str] = ..., first_sent: _Optional[_Union[datetime.datetime, _timestamp_pb2.Timestamp, _Mapping]] = ...) -> None: ...
