# Lean 4 Soundness & Verification Issues (Fixed)

A curated archive of **confirmed and fixed** soundness, verification-boundary, and compiler miscompilation issues discovered across the Lean 4 verification ecosystem (`leanprover/lean4`, `ammkrn/nanoda_lib`, `leanprover/con-leche`, and `leanprover/con-ron`).

> **Disclosure policy:** This repository tracks **only already-fixed, publicly disclosed issues**. Unpatched or privately disclosed vulnerabilities are intentionally excluded until upstream fixes ship.

## Index of Fixed Issues

| ID | Repository / Component | Category | Impact | Upstream Issue | Upstream Fix (PR / Commit) | Repro |
|---|---|---|---|---|---|---|
| **1** | `leanprover/lean4` (`Replay.lean`) | Verification / Replay | `P-high` — `leanchecker` / `replay` accepted safe inductives with forged `isUnsafe` ctors/recs or omitted recs | [`lean4#16889`](https://github.com/leanprover/lean4/issues/16889) | [PR `#16894`](https://github.com/leanprover/lean4/pull/16894) | [`issues/lean4-16889-...`](issues/lean4-16889-replay-unsafe-ctor-missing-rec/) |
| **2** | `leanprover/lean4` (`WithPtrEq`) | Compiler Miscompilation | Safe `withPtrEq` on function types produces kernel `false` vs. runtime `true` (`0 = 1` with `native_decide`) | [`lean4#16939`](https://github.com/leanprover/lean4/issues/16939) | [PR `#16972`](https://github.com/leanprover/lean4/pull/16972) | [`issues/lean4-16939-...`](issues/lean4-16939-withptreq-function-types/) |
| **3** | `leanprover/lean4` (`Specialize`) | Compiler Miscompilation | `.alt` vs. `.default` cache-key collision evaluates `42` to `2` in interpreter & native C | [`lean4#17127`](https://github.com/leanprover/lean4/issues/17127) | [PR `#17134`](https://github.com/leanprover/lean4/pull/17134) | [`issues/lean4-17127-...`](issues/lean4-17127-specialize-alt-default-collision/) |
| **4** | `leanprover/lean4` (`Specialize`) | Compiler Miscompilation | Bare `` `cases `` sentinel collides with user `def cases`, evaluating `1` to `900` in interpreter & native C | [`lean4#17133`](https://github.com/leanprover/lean4/issues/17133) | [PR `#17134`](https://github.com/leanprover/lean4/pull/17134) | [`issues/lean4-17133-...`](issues/lean4-17133-specialize-cases-sentinel/) |
| **5** | `ammkrn/nanoda_lib` (External Rust Kernel) | External Kernel Soundness | **0-axiom `False`** accepted via nested inductive non-prefixed constructor shadowing & projection reduction | [`nanoda_lib#97`](https://github.com/ammkrn/nanoda_lib/issues/97) | [PR `#98`](https://github.com/ammkrn/nanoda_lib/pull/98) | [`issues/nanoda-97-...`](issues/nanoda-97-nested-ctor-shadow/) |
| **6** | `leanprover/con-leche` & `con-ron` (Scheduler) | Verified Checker Boundary | **0-axiom `False`** accepted under `--olean --schedule --verified` via unescaped `»` delimiter injection in `spell()` | [`con-leche#28`](https://github.com/leanprover/con-leche/issues/28) | [`con-leche@c60cfda8`](https://github.com/leanprover/con-leche/commit/c60cfda86050fa4136b0d1391986b6354208975b) · [`con-ron@502e2cbe`](https://github.com/leanprover/con-ron/commit/502e2cbef0516c8473b5aae5e0401621fc74d34d) | [`issues/con-leche-28-...`](issues/con-leche-28-schedule-spell-guillemet/) |
| **7** | `leanprover/con-leche` & `con-ron` (`.olean` Frontend) | Verified Checker Boundary | **0-axiom `False`** accepted across all `.olean` `--verified` modes via missing `exported.imports == importsPre` check | [`con-leche#30`](https://github.com/leanprover/con-leche/issues/30) | [`con-leche@4e354074`](https://github.com/leanprover/con-leche/commit/4e3540747fe6f6855fdc8569099dfa64db238c8e) · [`con-ron@7e82435f`](https://github.com/leanprover/con-ron/commit/7e82435f08b9017b73b3b4cecdb38a4eff177771) | [`issues/con-leche-30-...`](issues/con-leche-30-checkviews-exported-imports/) |
| **8** | `leanprover/con-leche` & `con-ron` (Path Isolation) | Verified Checker Boundary | **0-axiom `False`** escapes `--trusted-search-path` under `--compare --verified` via absolute-path module components | [`con-leche#31`](https://github.com/leanprover/con-leche/issues/31) | [`con-leche@b9371ad8`](https://github.com/leanprover/con-leche/commit/b9371ad8a3bfaf6545d542551a9e6c904abe088c) · [`con-ron@164e4166`](https://github.com/leanprover/con-ron/commit/164e4166506011719e88ae6a48fa13e015e8109c) | [`issues/con-leche-31-...`](issues/con-leche-31-moddir-trusted-path-escape/) |
| **9** | `leanprover/con-ron` (Scheduler) | Verified Checker Boundary | **0-axiom `False`** skips `Solution` verification under `--schedule-commands --compare --verified` via 512-char `render::name_str` truncation | [`con-ron#3`](https://github.com/leanprover/con-ron/issues/3) | [`con-ron@6745c1b5`](https://github.com/leanprover/con-ron/commit/6745c1b51f9f01ad40f9d51c4934a70332021959) | [`issues/con-ron-3-...`](issues/con-ron-3-schedule-render-truncation/) |

## Where the Fixes Are (as of 2026-12-25)

| Repo | Issue | Fix commit | Soundness | Nightly | Stable |
|---|---|---|---|---|---|
| lean4 | [#16889](https://github.com/leanprover/lean4/issues/16889) | [PR #16894](https://github.com/leanprover/lean4/pull/16894) ([`ff05833`](https://github.com/leanprover/lean4/commit/ff058336d705a18a411027d673d7e71aa7c25217)) | Partial: replay accepts ill-formed inductive declarations; no `False` shown | `nightly-2026-12-01` | not yet |
| lean4 | [#16939](https://github.com/leanprover/lean4/issues/16939) | [PR #16972](https://github.com/leanprover/lean4/pull/16972) ([`13d3389`](https://github.com/leanprover/lean4/commit/13d3389ac83fee816053a2353700829e1bda9281)) | Yes: `0 = 1` via `native_decide` | `nightly-2026-12-05` | not yet |
| lean4 | [#17127](https://github.com/leanprover/lean4/issues/17127) | [PR #17134](https://github.com/leanprover/lean4/pull/17134) ([`fbfc1ab`](https://github.com/leanprover/lean4/commit/fbfc1ab2edce12e40e3b9c0957a3b3db717ef4cb)) | Yes: `0 = 1` via `native_decide` | `nightly-2026-12-12` | not yet |
| lean4 | [#17133](https://github.com/leanprover/lean4/issues/17133) | [PR #17134](https://github.com/leanprover/lean4/pull/17134) ([`fbfc1ab`](https://github.com/leanprover/lean4/commit/fbfc1ab2edce12e40e3b9c0957a3b3db717ef4cb)) | Yes: `0 = 1` via `native_decide` | `nightly-2026-12-12` | not yet |
| con-leche | [#28](https://github.com/leanprover/con-leche/issues/28) | [`c60cfda`](https://github.com/leanprover/con-leche/commit/c60cfda86050fa4136b0d1391986b6354208975b); con-ron [`502e2cb`](https://github.com/leanprover/con-ron/commit/502e2cbef0516c8473b5aae5e0401621fc74d34d) | Yes: zero-axiom `False` under `--verified` | `nightly-2026-12-08` | not yet |
| con-leche | [#30](https://github.com/leanprover/con-leche/issues/30) | [`4e35407`](https://github.com/leanprover/con-leche/commit/4e3540747fe6f6855fdc8569099dfa64db238c8e); con-ron [`7e82435`](https://github.com/leanprover/con-ron/commit/7e82435f08b9017b73b3b4cecdb38a4eff177771) | Yes: zero-axiom `False` under `--verified` | `nightly-2026-12-13` | not yet |
| con-leche | [#31](https://github.com/leanprover/con-leche/issues/31) | [`b9371ad`](https://github.com/leanprover/con-leche/commit/b9371ad8a3bfaf6545d542551a9e6c904abe088c); con-ron [`164e416`](https://github.com/leanprover/con-ron/commit/164e4166506011719e88ae6a48fa13e015e8109c) | Yes: zero-axiom `False` under `--verified` | `nightly-2026-12-13` | not yet |
| con-ron | [#3](https://github.com/leanprover/con-ron/issues/3) | [`6745c1b`](https://github.com/leanprover/con-ron/commit/6745c1b51f9f01ad40f9d51c4934a70332021959) | Yes: zero-axiom `False` under `--verified` | `nightly-2026-12-08` | not yet |
| nanoda_lib | [#97](https://github.com/ammkrn/nanoda_lib/issues/97) | [PR #98](https://github.com/ammkrn/nanoda_lib/pull/98) ([`7aa17cf`](https://github.com/ammkrn/nanoda_lib/commit/7aa17cf6d5aca6a298db935f5a317076db2d1e25)) | Yes: zero-axiom `False` accepted | not yet | not yet (nanoda_lib master only) |

How to read the version columns:

- **"Nightly"** is the first Lean nightly that contains the fix. For con-leche and con-ron, it is the first nightly whose bundled copy contains the fix.
- **"Stable":** the latest stable release, `v4.37.1`, contains none of these fixes. `v4.38.0-rc1`, a pre-release, contains all of the Lean, con-leche and con-ron fixes.
- **nanoda:** no Lean toolchain ships a fixed `nanoda_bin`. Build nanoda_lib yourself at `7aa17cf` or later.

## Running Reproductions

Each folder under `issues/` contains a self-contained reproduction script or `.lean`/`.ndjson` witness together with a brief `README.md` noting the affected versions and upstream fix.

- For Lean `.lean` compiler/replay repros, run with a **pre-fix** toolchain:
  ```bash
  LEAN_BIN=/path/to/pre-fix-lean/bin ./repro.sh
  ```
- For external checker repros (`nanoda`, `con-leche`, `con-ron`), point `LEAN_BIN` at a pre-fix toolchain's `bin/` directory (or put the pre-fix binary on `PATH`) and run `./repro.sh`. On fixed versions, all reproductions are rejected or evaluate consistently with the kernel.
