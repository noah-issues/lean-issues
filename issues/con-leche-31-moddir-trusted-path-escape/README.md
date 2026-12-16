# `con-leche#31`: Absolute-path module components escape `--trusted-search-path`

- **Upstream Issue:** https://github.com/leanprover/con-leche/issues/31
- **Upstream Fix:**
  - `con-leche`: https://github.com/leanprover/con-leche/commit/b9371ad8a3bfaf6545d542551a9e6c904abe088c (Task `#649`)
  - `con-ron`: https://github.com/leanprover/con-ron/commit/164e4166506011719e88ae6a48fa13e015e8109c (Task `#205`)
- **Component:** `leanprover/con-leche` (`ConLeche/Frontend/Olean/Files.lean`) & `leanprover/con-ron` (`crates/con-ron-core/src/frontend/olean/files.rs`)
- **Affected Versions:** Pre-fix `con-leche @ e9368082` / `con-ron @ a2c19727` (bundled in `nightly-2026-12-05`)

## Summary

`modDir` / `path_join` constructed filesystem paths directly from raw `Name.str` module components without rejecting path separators (`/`). Under `--compare --trusted-search-path`, a module name such as `TrustedRoot.«/abs/path/outside/FakeChal»` satisfied the trusted root lookup for `TrustedRoot`, after which POSIX path joining discarded the trusted directory prefix and loaded an attacker-controlled `.olean` outside `--trusted-search-path` across flat, `--modular`, and `--schedule` `--compare --verified` modes.

## Reproduction (on pre-fix `con-leche` / `con-ron`)

```bash
LEAN_BIN=/path/to/pre-fix-lean/bin ./repro.sh
```
