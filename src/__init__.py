import os
from typing import Mapping, Optional

from bw.rewriters import (
    DocStringToCommentRewriter,
    FStringJoinRewriter,
    ComprehensionRewriter, GeneratorRewriter,
    IgnoredAssignRewriter,
    InferredAnnAssignRewriter,
    LoopElseRewriter,
    PrintBoolRewriter,
    PythonMainRewriter,
    UnpackScopeRewriter,
    WithToBlockTransformer,
)
from bw.config import Config
from bw.language import LanguageSettings
from .transpiler import DIntegerDivRewriter, DTranspiler


def settings(
        config: Optional[Config] = None,
        env: Mapping[str, str] = os.environ
) -> LanguageSettings:
    # Build transpiler first to access its properties
    transpiler = DTranspiler()

    # -------------------------------------------------------------------------
    # MARK: REWRITERS (Declarative Pipeline)
    # -------------------------------------------------------------------------

    # 1. Standard structural rewriters (pre-inference)
    rewriters = (
        PythonMainRewriter(transpiler),
        ComprehensionRewriter(transpiler), GeneratorRewriter(transpiler),
        FStringJoinRewriter(transpiler),
        DocStringToCommentRewriter(transpiler),
        WithToBlockTransformer(transpiler),
        IgnoredAssignRewriter(transpiler, unpack=True),
    )

    # 2. Finalization rewriters (post-inference)
    post_rewriters = (
        PrintBoolRewriter(transpiler),
        # D-Lang doesn't need StrStrRewriter
        UnpackScopeRewriter(transpiler),
        LoopElseRewriter(transpiler),
        InferredAnnAssignRewriter(transpiler),
        DIntegerDivRewriter(transpiler),
    )

    dfmt_args = [
        "--inplace",
        "--brace_style=otbs",
        f"--indent_size={len(transpiler.indent)}",
    ]

    return LanguageSettings(
        transpiler=transpiler,
        ext=".d",
        display_name="D",
        indent="    ",
        formatter=(
            "dub",
            "run",
            "--yes",
            "dfmt",
            "--",
            *dfmt_args,
        ),
        rewriters=rewriters,
        transformers=(),  # D uses generic type inference from bw.inference
        post_rewriters=post_rewriters,
    )
