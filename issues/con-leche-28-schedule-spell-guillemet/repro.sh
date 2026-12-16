#!/usr/bin/env bash
set -euo pipefail
DIR="$(cd "$(dirname "$0")" && pwd)"

find_bin() {
  local name="$1"
  if [ -n "${LEAN_BIN:-}" ] && [ -x "${LEAN_BIN}/${name}" ]; then
    echo "${LEAN_BIN}/${name}"; return 0
  fi
  if command -v "$name" >/dev/null 2>&1; then
    command -v "$name"; return 0
  fi
  echo "ERROR: could not find $name (set LEAN_BIN=/path/to/lean/bin)" >&2
  exit 1
}

CON_RON="$(find_bin con-ron)"
CON_LECHE="$(find_bin con-leche)"

TMP="$(mktemp -d)"
trap 'rm -rf "$TMP"' EXIT
python3 "$DIR/build_olean_repros.py" "$TMP" >/dev/null

echo "=== 1A. Plain --olean --schedule --verified (0-axiom theorem boom : False) ==="
set +e
"$CON_RON" --olean --schedule --verified --search-path="$TMP/repro1_spell_injection" -- Root
echo "con-ron --schedule exit=$?"
"$CON_LECHE" --olean --schedule --verified --search-path="$TMP/repro1_spell_injection" -- Root
echo "con-leche --schedule exit=$?"

echo "=== 1B. --olean --schedule --compare --verified (trusted Challenge, untrusted Solution) ==="
"$CON_RON" --olean --schedule --compare --verified \
  --trusted-search-path="$TMP/repro1_spell_injection_compare/trusted" \
  --search-path="$TMP/repro1_spell_injection_compare/untrusted" \
  -- Challenge Solution
echo "con-ron --schedule --compare exit=$?"
"$CON_LECHE" --olean --schedule --compare --verified \
  --trusted-search-path="$TMP/repro1_spell_injection_compare/trusted" \
  --search-path="$TMP/repro1_spell_injection_compare/untrusted" \
  -- Challenge Solution
echo "con-leche --schedule --compare exit=$?"

echo "=== Control: --olean --modular --verified REJECTS (exit 1) ==="
"$CON_RON" --olean --modular --verified --search-path="$TMP/repro1_spell_injection" -- Root
echo "con-ron --modular exit=$?"
