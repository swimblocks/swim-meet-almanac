from google.protobuf.internal import enum_type_wrapper as _enum_type_wrapper
from google.protobuf import descriptor as _descriptor
from typing import ClassVar as _ClassVar

DESCRIPTOR: _descriptor.FileDescriptor

class FieldBehavior(int, metaclass=_enum_type_wrapper.EnumTypeWrapper):
    __slots__ = ()
    FIELD_BEHAVIOR_UNSPECIFIED: _ClassVar[FieldBehavior]
    FIELD_BEHAVIOR_OPTIONAL: _ClassVar[FieldBehavior]
    FIELD_BEHAVIOR_REQUIRED: _ClassVar[FieldBehavior]
    FIELD_BEHAVIOR_OUTPUT_ONLY: _ClassVar[FieldBehavior]
    FIELD_BEHAVIOR_INPUT_ONLY: _ClassVar[FieldBehavior]
    FIELD_BEHAVIOR_IMMUTABLE: _ClassVar[FieldBehavior]
    FIELD_BEHAVIOR_UNORDERED_LIST: _ClassVar[FieldBehavior]
    FIELD_BEHAVIOR_NON_EMPTY_DEFAULT: _ClassVar[FieldBehavior]
FIELD_BEHAVIOR_UNSPECIFIED: FieldBehavior
FIELD_BEHAVIOR_OPTIONAL: FieldBehavior
FIELD_BEHAVIOR_REQUIRED: FieldBehavior
FIELD_BEHAVIOR_OUTPUT_ONLY: FieldBehavior
FIELD_BEHAVIOR_INPUT_ONLY: FieldBehavior
FIELD_BEHAVIOR_IMMUTABLE: FieldBehavior
FIELD_BEHAVIOR_UNORDERED_LIST: FieldBehavior
FIELD_BEHAVIOR_NON_EMPTY_DEFAULT: FieldBehavior
