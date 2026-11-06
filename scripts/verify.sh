#!/usr/bin/env bash
# Offline verification: tests, selftest, gate, byte-identical receipt, shellcheck.
set -euo pipefail

here="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)" || exit 1
cd "$here" || exit 1
out="$here/.verify-out"
mkdir -p "$out"

echo "== pytest"
python3 -m pytest -q

echo "== selftest"
python3 harness.py --selftest

echo "== gate run 1 and run 2"
python3 harness.py run --receipt "$out/receipt1.json"
python3 harness.py run --receipt "$out/receipt2.json"
if cmp -s "$out/receipt1.json" "$out/receipt2.json" && [ -s "$out/receipt1.json" ]; then
  echo "receipt byte-identical: OK"
else
  echo "receipt byte-identical: FAIL" >&2
  exit 1
fi

echo "== shellcheck"
if command -v shellcheck >/dev/null 2>&1; then
  shellcheck "$here/scripts/verify.sh"
  echo "shellcheck rc 0"
else
  echo "shellcheck not installed: skipped" >&2
fi

echo "VERIFY GREEN"
