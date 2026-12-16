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

P=$(python3 -c 'print("A"*180)')
Q=$(python3 -c 'print("B"*180)')
R=$(python3 -c 'print("C"*160)')
C="$P.$Q.${R}1"
S="$P.$Q.${R}2"

set +e
echo "=== con-ron --olean --schedule-commands --compare --verified ==="
"$CON_RON" --olean --schedule-commands --compare --verified \
  --search-path="$TMP/repro2_render_truncation/trusted" -- "$C" "$S" > "$TMP/con_ron_cmds.sh"
ALL_OK=0
while IFS= read -r cmd; do
  sh -c "$cmd"
  rc=$?
  echo "  con-ron emitted cmd exit=$rc"
  if [ "$rc" -ne 0 ]; then ALL_OK=$rc; fi
done < "$TMP/con_ron_cmds.sh"
echo "con-ron all emitted commands combined exit=$ALL_OK"

echo "=== con-leche --olean --schedule-commands --compare --verified (control: REJECTS) ==="
"$CON_LECHE" --olean --schedule-commands --compare --verified \
  --search-path="$TMP/repro2_render_truncation/trusted" -- "$C" "$S" > "$TMP/con_leche_cmds.sh"
LECHE_FAIL=0
while IFS= read -r cmd; do
  sh -c "$cmd"
  rc=$?
  echo "  con-leche emitted cmd exit=$rc"
  if [ "$rc" -ne 0 ]; then LECHE_FAIL=$rc; fi
done < "$TMP/con_leche_cmds.sh"
echo "con-leche worst emitted command exit=$LECHE_FAIL"
