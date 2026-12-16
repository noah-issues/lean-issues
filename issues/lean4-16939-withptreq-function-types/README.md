# `lean4#16939`: Safe `withPtrEq` miscompiles on function types

- **Upstream Issue:** https://github.com/leanprover/lean4/issues/16939
- **Upstream Fix:** https://github.com/leanprover/lean4/pull/16972
- **Component:** `leanprover/lean4` (`src/Lean/Compiler/LCNF/WithPtrEq.lean`)
- **Affected Versions:** Pre-fix releases (`v4.27.0` – `v4.37.0-rc2`, `nightly-2026-12-02`)

## Summary

`WithPtrEq.check` handled `.forallE` (function types) by inspecting only the codomain, allowing closures that capture erased `Prop` or `Type` values (such as `(Prop → Bool) → Bool` or polymorphic `α → Bool`). Because `evalAt True` and `evalAt False` are mathematically unequal yet share the same runtime closure pointer after `Prop` erasure, `withPtrEq` returned `true` at runtime while the kernel proved `boom = false := rfl` (yielding `0 = 1` when combined with `native_decide`).

## Reproduction (on pre-fix toolchains)

```bash
lean --trust=0 repro_contravariant_prop.lean
lean --trust=0 repro_polymorphic_arrow.lean
```
