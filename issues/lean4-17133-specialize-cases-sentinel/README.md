# `lean4#17133`: Bare `` `cases `` specialization sentinel collides with user `def cases`

- **Upstream Issue:** https://github.com/leanprover/lean4/issues/17133
- **Upstream Fix:** https://github.com/leanprover/lean4/pull/17134
- **Component:** `leanprover/lean4` (`src/Lean/Compiler/LCNF/ToExpr.lean`, `Specialize.lean`)
- **Affected Versions:** Reproduced on `v4.33.0-rc2`, `v4.33.1`, `v4.34.0-rc2`, `v4.34.1`, `v4.36.0`, `v4.37.1` and `nightly-2026-12-09`. `v4.27.0` is not affected.
- **Fixed In:** `nightly-2026-12-12`; first release `v4.38.0-rc1` (pre-release; `v4.38.0-rc2` tested); no stable release yet

## Summary

`ToExpr.Code.toExprM` encoded LCNF `.cases` nodes using the bare constant name `` `cases ``. An ordinary user-defined function named `def cases` could collide with a `match` expression on the exact same specialization key in `specCacheExt`, causing `runMatch Pair.a` to reuse `runCases` and evaluate to `900` in both `lean --run` and `leanc -O2` while the kernel proved `ans = 1 := rfl`.

## Reproduction (on pre-fix toolchains)

```bash
LEAN_BIN=/path/to/pre-fix-lean/bin ./repro.sh
```
