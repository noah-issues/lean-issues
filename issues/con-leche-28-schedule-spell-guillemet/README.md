# `con-leche#28`: Unescaped `»` delimiter injection in `spell()` bypasses `--olean --schedule --verified`

- **Upstream Issue:** https://github.com/leanprover/con-leche/issues/28
- **Upstream Fix:**
  - `con-leche`: https://github.com/leanprover/con-leche/commit/c60cfda86050fa4136b0d1391986b6354208975b (Task `#642`)
  - `con-ron`: https://github.com/leanprover/con-ron/commit/502e2cbef0516c8473b5aae5e0401621fc74d34d (Task `#195`)
- **Component:** `leanprover/con-leche` (`ConLeche/Driver/Schedule/Worker.lean`) & `leanprover/con-ron` (`crates/con-ron/src/modular.rs`)
- **Affected Versions:** `con-leche` before `c60cfda` and `con-ron` before `502e2cb` (reproduced on `con-leche @ ac26ce1` / `con-ron @ 88739d4`). The copies shipped with Lean are affected in every stable release that ships them (`v4.35.0` – `v4.37.1`) and in nightlies up to `nightly-2026-12-07`.
- **Fixed In:** copies shipped with Lean from `nightly-2026-12-08`; first release `v4.38.0-rc1` (pre-release); no stable release yet

## Summary

The unverified scheduler formatted module names for child `--olean --module` workers by wrapping each component in guillemets `«...»` without rejecting or escaping embedded `»` characters. A single-component malicious module `A».«B` (containing an ill-typed, zero-axiom `theorem cheat : False := Prop`) was formatted as `«A».«B»`, which the worker parsed as the two-component decoy `A.B` (`A/B.olean`). The malicious module was never checked, and both `con-leche --olean --schedule --verified` and `con-ron --olean --schedule --verified` (plain and `--compare`) exited `0`.

## Reproduction (on pre-fix `con-leche` / `con-ron`)

```bash
LEAN_BIN=/path/to/pre-fix-lean/bin ./repro.sh
```
