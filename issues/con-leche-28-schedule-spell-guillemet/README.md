# `con-leche#28`: Unescaped `»` delimiter injection in `spell()` bypasses `--olean --schedule --verified`

- **Upstream Issue:** https://github.com/leanprover/con-leche/issues/28
- **Upstream Fix:**
  - `con-leche`: https://github.com/leanprover/con-leche/commit/c60cfda86050fa4136b0d1391986b6354208975b (Task `#642`)
  - `con-ron`: https://github.com/leanprover/con-ron/commit/502e2cbef0516c8473b5aae5e0401621fc74d34d (Task `#195`)
- **Component:** `leanprover/con-leche` (`ConLeche/Driver/Schedule/Worker.lean`) & `leanprover/con-ron` (`crates/con-ron/src/modular.rs`)
- **Affected Versions:** Pre-fix `con-leche @ ac26ce1` / `con-ron @ 88739d4` (bundled in `nightly-2026-12-01` / `nightly-2026-12-02`)

## Summary

The unverified scheduler formatted module names for child `--olean --module` workers by wrapping each component in guillemets `«...»` without rejecting or escaping embedded `»` characters. A single-component malicious module `A».«B` (containing an ill-typed, zero-axiom `theorem cheat : False := Prop`) was formatted as `«A».«B»`, which the worker parsed as the two-component decoy `A.B` (`A/B.olean`). The malicious module was never checked, and both `con-leche --olean --schedule --verified` and `con-ron --olean --schedule --verified` (plain and `--compare`) exited `0`.

## Reproduction (on pre-fix `con-leche` / `con-ron`)

```bash
LEAN_BIN=/path/to/pre-fix-lean/bin ./repro.sh
```
