# `con-ron#3`: 512-character `render::name_str` truncation skips `Solution` verification under `--verified`

- **Upstream Issue:** https://github.com/leanprover/con-ron/issues/3
- **Upstream Fix:** https://github.com/leanprover/con-ron/commit/6745c1b51f9f01ad40f9d51c4934a70332021959 (Task `#194`)
- **Component:** `leanprover/con-ron` (`crates/con-ron/src/modular.rs`)
- **Affected Versions:** `con-ron` before `6745c1b` (reproduced on `con-ron @ 88739d4`). The copies shipped with Lean are affected in every stable release that ships them (`v4.35.0` – `v4.37.1`) and in nightlies up to `nightly-2026-12-07`.
- **Fixed In:** copies shipped with Lean from `nightly-2026-12-08`; first release `v4.38.0-rc1` (pre-release); no stable release yet

## Summary

`schedule()` identified the compare worker using display-only `render::name_str(m) == root_c` instead of structural `name::beq`. Because `render::name_str` truncates names exceeding 512 characters (`…[N more characters]`), two valid ASCII module names longer than 512 characters sharing the same 512-char prefix and length collided. Under `con-ron --olean --schedule-commands --compare --verified`, `con-ron` omitted the `--module <Solution>` worker completely and emitted duplicate compare commands, letting an ill-typed, zero-axiom `theorem boom : False := Prop` exit `0`.

## Reproduction (on pre-fix `con-ron`)

```bash
LEAN_BIN=/path/to/pre-fix-lean/bin ./repro.sh
```
