#!/usr/bin/env bash
set -euo pipefail
DIR="$(cd "$(dirname "$0")" && pwd)"
if [ -n "${LEAN_BIN:-}" ]; then
  export PATH="$LEAN_BIN:$PATH"
fi
TMP="$(mktemp -d)"
trap 'rm -rf "$TMP"' EXIT

echo "--- lean --run Repro.lean ---"
OUT_I="$(lean --run "$DIR/Repro.lean" 2>&1)"
echo "$OUT_I"
if [ "contradiction" = "contradiction" ]; then
  echo "$OUT_I" | grep -q "CONTRADICTION"
fi

echo "--- lean -c + leanc -O2 ---"
lean -c "$TMP/Repro.c" "$DIR/Repro.lean"
leanc -O2 -o "$TMP/repro" "$TMP/Repro.c"
RC=0
OUT_N="$("$TMP/repro" 2>&1)" || RC=$?
echo "native exit=$RC output=$OUT_N"
if [ "contradiction" = "contradiction" ]; then
  [ "$RC" -eq 0 ] && echo "$OUT_N" | grep -q "CONTRADICTION"
else
  [ "$RC" -ne 0 ]
fi
echo "VERIFIED: $(basename "$DIR")"
