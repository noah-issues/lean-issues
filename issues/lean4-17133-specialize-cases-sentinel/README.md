# `lean4#17133`: Bare `` `cases `` specialization sentinel collides with user `def cases`

- **Upstream Issue:** https://github.com/leanprover/lean4/issues/17133
- **Upstream Fix:** https://github.com/leanprover/lean4/pull/17134
- **Component:** `leanprover/lean4` (`src/Lean/Compiler/LCNF/ToExpr.lean`, `Specialize.lean`)
- **Affected Versions:** Pre-fix releases (`v4.33.1`, `v4.34.1`, through `nightly-2026-12-09`)

## Summary

`ToExpr.Code.toExprM` encoded LCNF `.cases` nodes using the bare constant name `` `cases ``. An ordinary user-defined function named `def cases` could collide with a `match` expression on the exact same specialization key in `specCacheExt`, causing `runMatch Pair.a` to reuse `runCases` and evaluate to `900` in both `lean --run` and `leanc -O2` while the kernel proved `ans = 1 := rfl`.

## Reproduction (on pre-fix toolchains)

```bash
LEAN_BIN=/path/to/pre-fix-lean/bin ./repro.sh
```
