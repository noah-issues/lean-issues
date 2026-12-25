# `lean4#16939`: Safe `withPtrEq` miscompiles on function types

- **Upstream Issue:** https://github.com/leanprover/lean4/issues/16939
- **Upstream Fix:** https://github.com/leanprover/lean4/pull/16972
- **Component:** `leanprover/lean4` (`src/Lean/Compiler/LCNF/WithPtrEq.lean`)
- **Affected Versions:** Reproduced on `v4.27.0`, `v4.33.0-rc2`, `v4.33.1`, `v4.34.0-rc2`, `v4.34.1`, `v4.36.0`, `v4.37.1` and `nightly-2026-12-02`.
- **Fixed In:** `nightly-2026-12-05`; first release `v4.38.0-rc1` (pre-release; `v4.38.0-rc2` tested); no stable release yet

## Summary

`WithPtrEq.check` handled `.forallE` (function types) by inspecting only the codomain, allowing closures that capture erased `Prop` or `Type` values (such as `(Prop → Bool) → Bool` or polymorphic `α → Bool`). Because `evalAt True` and `evalAt False` are mathematically unequal yet share the same runtime closure pointer after `Prop` erasure, `withPtrEq` returned `true` at runtime while the kernel proved `boom = false := rfl` (yielding `0 = 1` when combined with `native_decide`).

## Reproduction (on pre-fix toolchains)

```bash
lean --trust=0 repro_contravariant_prop.lean
lean --trust=0 repro_polymorphic_arrow.lean
```
