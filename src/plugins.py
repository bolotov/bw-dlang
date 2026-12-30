import ast
import functools
from typing import Any, Callable

from bw.base_types import DispatchTable, DispatcherFn


class DTranspilerPlugins:
    _usings: set[str]

    def __init__(self):
        self._usings = set()

    def visit_range(self, node: ast.AST, vargs: list[str]) -> str:
        self._usings.add("std.range : iota")

        start = "0"
        step = "1"

        node_args = getattr(node, "args", [])

        if len(vargs) == 1:
            end = vargs[0]
        elif len(node_args) == 2:
            start = vargs[0]
            end = vargs[1]
        elif len(node_args) == 3:
            start = vargs[0]
            end = vargs[1]
            step = vargs[2]
        else:
            raise Exception(
                f"encountered range() call with unknown parameters: range({vargs})"
            )

        return f"iota({start}, {end}, {step})"

    def visit_print(self, node: ast.AST, vargs: list[str]) -> str:
        node_args = getattr(node, "args", [])
        placeholders: list[str] = ["%s" for _ in node_args]

        self._usings.add("std")

        placeholders_str = " ".join(placeholders)
        vargs_str = ", ".join(vargs)
        return rf'writeln(format("{placeholders_str}", {vargs_str}))'

    @staticmethod
    def visit_min_max(node: ast.AST, vargs: list[str], is_max: bool) -> str:
        """
        Keeps 'node' for API compatibility.
        'del node' confirms it's intentionally unused in this version.
        """
        del node
        min_max = "max" if is_max else "min"
        vargs_str = ", ".join(vargs)
        return f"{min_max}({vargs_str})"

    def visit_exit(self, node: ast.AST, vargs: list[str]) -> str:
        self._usings.add("core.stdc.stdlib:exit")
        return f"exit({vargs[0]})"


SMALL_DISPATCH_MAP: DispatchTable = {
    "str": lambda n, vargs: f"{vargs[0]}.toString()" if vargs else '""',
    "len": lambda n, vargs: f"{vargs[0]}.length",
    "int": lambda n, vargs: f"{vargs[0]}.to!int" if vargs else "0",
    "bool": lambda n, vargs: f"({vargs[0]} != 0)" if vargs else "false",
    "floor": lambda n, vargs: f"{vargs[0]}.floor().to!long",
    "float": lambda n, vargs: f"{vargs[0]}.to!double" if vargs else "0",
}

SMALL_USINGS_MAP: dict[str, str] = {}

DISPATCH_MAP: DispatchTable = {
    "max": functools.partial(DTranspilerPlugins.visit_min_max, is_max=True),
    "min": functools.partial(DTranspilerPlugins.visit_min_max, is_max=False),
    "range": DTranspilerPlugins.visit_range,
    "xrange": DTranspilerPlugins.visit_range,
    "print": DTranspilerPlugins.visit_print,
}

MODULE_DISPATCH_TABLE: dict[str, str] = {}
DECORATOR_DISPATCH_TABLE: dict[str, str] = {}
CLASS_DISPATCH_TABLE: dict[Any, Callable[..., Any]] = {}

ATTR_DISPATCH_TABLE: dict[str, Callable[..., str]] = {
    "temp_file.name": lambda self, node, value, attr: f"{value}.path()",
    "sys.argv": lambda self, node, value, attr: "argv",
    "sys.stderr": lambda self, node, value, attr: (
        self._usings.add("std.stdio"),
        "stderr",
    )[1],
    "sys.stdin": lambda self, node, value, attr: (
        self._usings.add("std.stdio"),
        "stdin",
    )[1],
    "sys.stdout": lambda self, node, value, attr: (
        self._usings.add("std.stdio"),
        "stdout",
    )[1],
}

CONSTANTS_MAP = {
    None: "null",
}


FUNC_DISPATCH_TABLE: dict[Any, tuple[DispatcherFn, bool]] = {
    "sys.exit": (DTranspilerPlugins.visit_exit, True),
}
