# `con-leche#30`: `checkViews` omits `exported.imports == importsPre` on 3-part `.olean` bundles

- **Upstream Issue:** https://github.com/leanprover/con-leche/issues/30
- **Upstream Fix:**
  - `con-leche`: https://github.com/leanprover/con-leche/commit/4e3540747fe6f6855fdc8569099dfa64db238c8e (Task `#648`)
  - `con-ron`: https://github.com/leanprover/con-ron/commit/7e82435f08b9017b73b3b4cecdb38a4eff177771 (Task `#206`)
- **Component:** `leanprover/con-leche` (`ConLeche/Frontend/Olean/Module.lean`) & `leanprover/con-ron` (`crates/con-ron-core/src/frontend/olean/module.rs`)
- **Affected Versions:** Pre-fix `con-leche` / `con-ron` (bundled in `nightly-2026-12-04`)

## Summary

3-part module validation checked that prefix imports (`importsPre`, read from the first `TAG_ARRAY`) matched `server.imports` and `private.imports`, but failed to verify that `importsPre` matched the exported root `ModuleData.imports`. Placing an empty decoy `TAG_ARRAY` at the start of `M.olean` while having `ModuleData.imports` import an unchecked `Evil.olean` (proving `False` with zero axioms) caused both `con-leche --verified` and `con-ron --verified` to exit `0` across all `.olean` modes.

## Reproduction (on pre-fix `con-leche` / `con-ron`)

```bash
LEAN_BIN=/path/to/pre-fix-lean/bin ./repro.sh
```
