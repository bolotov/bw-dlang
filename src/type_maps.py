from ctypes import (
    c_int8,
    c_int16,
    c_int32,
    c_int64,
    c_uint8,
    c_uint16,
    c_uint32,
    c_uint64,
)

TYPE_MAP = {
    bool: "bool",
    int: "int",
    float: "double",
    bytes: "Uint8List",
    str: "string",
    c_int8: "byte",
    c_int16: "short",
    c_int32: "int",
    c_int64: "long",
    c_uint8: "ubyte",
    c_uint16: "ushort",
    c_uint32: "uint",
    c_uint64: "ulong",
}

CONTAINER_TYPE_MAP: dict[str, str] = {
    "List": "[]",
    "Dict": "Map",
    "Set": "auto",  # RedBlackTree
    "Optional": "Nothing",
}
