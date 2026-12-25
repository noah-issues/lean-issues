# `nanoda_lib#97`: Nested inductive non-prefixed constructor shadowing accepts 0-axiom `False`

- **Upstream Issue:** https://github.com/ammkrn/nanoda_lib/issues/97
- **Upstream Fix:** https://github.com/ammkrn/nanoda_lib/pull/98
- **Component:** `ammkrn/nanoda_lib` (`src/inductive.rs`, `src/tc.rs`)
- **Affected Versions:** Every `nanoda_lib` commit before `7aa17cf`. The crate version reads `0.4.33` both before and after the fix, so compare commits, not version numbers. Reproduced on `68d5ca9` (`0.4.6-beta`), `4183202` (`0.4.13`, with and without the FLT E1–E3 patches), `0da9f98` (`0.4.32`) and `90b9055` (`0.4.33`). Also reproduced on the `nanoda_bin` shipped with Lean `v4.36.0`, `v4.37.1` and `nightly-2026-11-26`.
- **Fixed In:** `7aa17cf` on `nanoda_lib` master (no tagged release). No Lean toolchain ships a fixed `nanoda_bin`; `v4.38.0-rc1` and later ship none.

## Summary

During nested inductive elimination, `replace_pfx` left container constructors not prefixed with the inductive type name (e.g. `Mk` on `Cov`) unchanged, causing `mk_ctors_env_ext` to shadow the real constructor (`num_params = 2`, `Cov`) with the auxiliary one (`num_params = 0`, `_nested.Cov_1`) inside `recursor_extension`. Because `reduce_proj_core` also omitted verifying `ctor.inductive_name == ty_name`, the same projection reduced to argument `0` during recursor checking and argument `2` in the final environment, allowing a 10-declaration (136-line), zero-axiom export (`nanoda_nested_ctor_shadow_false.ndjson`) to prove `False` even with all optional extensions disabled.

## Reproduction (on pre-fix `nanoda_bin`)

```bash
LEAN_BIN=/path/to/pre-fix-bin ./repro.sh
```

A standalone Rust regression test suite is also included in `nested_ctor_shadow_false.rs`.
