from google.protobuf import empty_pb2 as _empty_pb2
from google.protobuf import descriptor as _descriptor
from google.protobuf import message as _message
from typing import ClassVar as _ClassVar, Optional as _Optional

DESCRIPTOR: _descriptor.FileDescriptor

class inFrame(_message.Message):
    __slots__ = ("inFrame",)
    INFRAME_FIELD_NUMBER: _ClassVar[int]
    inFrame: bool
    def __init__(self, inFrame: bool = ...) -> None: ...

class pieceData(_message.Message):
    __slots__ = ("colour",)
    COLOUR_FIELD_NUMBER: _ClassVar[int]
    colour: str
    def __init__(self, colour: _Optional[str] = ...) -> None: ...

class error(_message.Message):
    __slots__ = ("errorMessage",)
    ERRORMESSAGE_FIELD_NUMBER: _ClassVar[int]
    errorMessage: str
    def __init__(self, errorMessage: _Optional[str] = ...) -> None: ...
