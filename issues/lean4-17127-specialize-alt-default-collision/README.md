# `lean4#17127`: Specialization cache-key collision between `.alt` and `.default` arms

- **Upstream Issue:** https://github.com/leanprover/lean4/issues/17127
- **Upstream Fix:** https://github.com/leanprover/lean4/pull/17134
- **Component:** `leanprover/lean4` (`src/Lean/Compiler/LCNF/ToExpr.lean`, `Specialize.lean`)
- **Affected Versions:** Pre-fix releases through `nightly-2026-12-09`

## Summary

`ToExpr.Code.toExprM` serialized `.default k` arms without a distinguishing wrapper, letting a `.default` arm collide with an explicit `.alt ctorName` arm in `specCacheExt`. Consequently, `run1` reused the specialization compiled for `run2`, evaluating `ans` to `2` in both `lean --run` and native `leanc -O2` while the kernel proved `ans = 42 := rfl`.

## Reproduction (on pre-fix toolchains)

```bash
LEAN_BIN=/path/to/pre-fix-lean/bin ./repro.sh
```
