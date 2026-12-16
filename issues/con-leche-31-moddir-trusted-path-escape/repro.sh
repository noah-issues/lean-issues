#!/usr/bin/env bash
set -euo pipefail
DIR="$(cd "$(dirname "$0")" && pwd)"
if [ -n "${LEAN_BIN:-}" ]; then
  export PATH="$LEAN_BIN:$PATH"
fi
echo "=== con-leche ==="
python3 "$DIR/repro_con_leche.py"
echo "=== con-ron ==="
python3 "$DIR/repro_con_ron.py"
