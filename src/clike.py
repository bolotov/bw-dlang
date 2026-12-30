import ast


from bw.clike import CommonTranspiler
from .keywords import KEYWORDS
from .symbols import SYMBOLS
from .type_maps import TYPE_MAP, CONTAINER_TYPE_MAP


class DlangTranspilerBase(CommonTranspiler):
    # Override class-level type maps for D-Lang
    _type_map = TYPE_MAP
    _container_type_map = CONTAINER_TYPE_MAP
    _symbols = SYMBOLS

    def __init__(self):
        super().__init__()
        self._keywords = KEYWORDS

    def is_complex(self, node):
        return isinstance(node, ast.Constant) and isinstance(
            node.value, complex
        )

    def visit_BinOp(self, node) -> str:
        if isinstance(node.op, ast.Pow):
            return f"pow({self.visit(node.left)}, {self.visit(node.right)})"

        left = self.visit(node.left)
        op = self.visit(node.op)
        right = self.visit(node.right)

        # Multiplication and division binds tighter (has higher precedence)
        # than addition and subtraction.
        # To visually communicate this we omit spaces when
        # multiplying and dividing.
        if isinstance(node.op, (ast.Mult, ast.Div)):
            if getattr(node, "use_integer_div", False):
                # NOTE: no such operator in Dlang: Use integer division operator
                op = "/"
            return f"({left}{op}{right})"
        else:
            return f"({left} {op} {right})"

    def visit_In_comparison(self, node: ast.Compare) -> str:
        left = self.visit(node.left)
        right = self.visit(node.comparators[0])
        return f"{right}.any({left})"
