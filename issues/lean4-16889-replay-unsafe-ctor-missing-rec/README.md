# `lean4#16889`: `Replay.lean` accepts safe inductives with forged `isUnsafe` constructors/recursors or omitted recursors

- **Upstream Issue:** https://github.com/leanprover/lean4/issues/16889 (`P-high`)
- **Upstream Fix:** https://github.com/leanprover/lean4/pull/16894
- **Component:** `leanprover/lean4` (`src/Lean/Replay.lean`, `leanchecker --from-export`, `leanchecker-paranoid --from-export`)
- **Affected Versions:** Reproduced on `v4.36.0` and `nightly-2026-11-26`. The fix is not in `v4.37.0` or `v4.37.1`.
- **Fixed In:** `nightly-2026-12-01`; first release `v4.38.0-rc1` (pre-release); no stable release yet

## Summary

`Lean.Kernel.Environment.replay` filtered out `isUnsafe` entries before queueing `postponedConstructors` / `postponedRecursors`, while the `.inductInfo` branch looked up constructors directly in `newConstants` without rejecting `isUnsafe := true` or checking that generated recursors exist. As a result, `replay` and `leanchecker --from-export` accepted safe inductives carrying forged `isUnsafe` constructor/recursor metadata or missing recursors (both rejected by `con-leche`, `con-ron`, and `nanoda`).

## Reproduction (on pre-fix toolchains)

```bash
lean ReproInductReplay.lean
# Or via lean4export NDJSON streams:
leanchecker --from-export safe_ind_unsafe_ctor_rec.ndjson
leanchecker --from-export safe_ind_missing_rec.ndjson
```
