# [Dlang]([Dlang](https://dlang.org/download.html)) Transpiler for band-wagon

Transpiles Python AST to idiomatic Dlang (`.d`) code.

## Entry-Point & Script Strategy
- **Pattern A (The Unwrapper)**: Top-level code executed sequentially or inside `main()`.

## LanguageTraits Configuration
- `static_separator`: `"."`
- `import_separator`: `"."`
- `list_methods`: `{"append": "add"}`

## Build & Tooling
- Compiler: `dmd` / `ldc2`
- Formatter: `dfmt`
