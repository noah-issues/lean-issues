#!/usr/bin/env bash
set -euo pipefail

DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
NDJSON="$DIR/nanoda_nested_ctor_shadow_false.ndjson"
BIN="${1:-${LEAN_BIN:-}}"

resolve_bin() {
  if [ -n "$BIN" ] && [ -x "$BIN/$1" ]; then
    printf '%s\n' "$BIN/$1"
  elif command -v "$1" >/dev/null 2>&1; then
    command -v "$1"
  elif command -v elan >/dev/null 2>&1 && elan which "$1" >/dev/null 2>&1; then
    elan which "$1"
  elif [ -x "./target/release/$1" ]; then
    printf '%s\n' "./target/release/$1"
  elif [ -x "./target/debug/$1" ]; then
    printf '%s\n' "./target/debug/$1"
  else
    return 1
  fi
}

CFG="$(mktemp)"
trap 'rm -f "$CFG"' EXIT
cat > "$CFG" <<'EOF'
{
  "use_stdin": true,
  "nat_extension": false,
  "string_extension": false,
  "permitted_axioms": [],
  "unpermitted_axiom_hard_error": true,
  "unsafe_permit_all_axioms": false,
  "num_threads": 2,
  "stack_size_bytes": 268435456
}
EOF

echo "=== Target: $NDJSON (10 decls, 136 lines, 0 axioms, proves boom : False) ==="
printf "%-22s " "nanoda_bin (strict):"
NANODA_BIN="$(resolve_bin nanoda_bin)" || {
  echo "not found (put nanoda_bin on PATH, or run: LEAN_BIN=/path/to/lean/bin ./repro.sh)"
  exit 1
}
if "$NANODA_BIN" "$CFG" < "$NDJSON" >/dev/null 2>&1; then
  echo "ACCEPTED (exit 0)  <-- SOUNDNESS BUG!"
else
  echo "rejected (exit $?)"
fi

for pair in \
  "leanchecker:--from-export" \
  "leanchecker-paranoid:--from-export" \
  "con-leche:--verified" \
  "con-ron:--verified" \
  "lean4lean:--import"; do
  name="${pair%%:*}"
  flag="${pair#*:}"
  if tool="$(resolve_bin "$name")"; then
    printf "%-22s " "$name:"
    if out="$("$tool" "$flag" "$NDJSON" 2>&1)"; then
      echo "ACCEPTED (exit 0)"
    else
      rc=$?
      if printf '%s\n' "$out" | grep -qiE 'declin|unsupported|not implemented'; then
        echo "declined (exit $rc)"
      else
        echo "rejected (exit $rc)"
      fi
    fi
  fi
done
