#!/bin/bash
# Planted-failure demo for the README first screen: runs on a scratch copy or a temp file,
# never edits the tree. Expected exit code: 1.
sed 's/"min_accuracy": 0.9/"min_accuracy": 1.1/' thresholds.json > "${TMPDIR:-/tmp}/ch-th.json" && python3 harness.py run --thresholds "${TMPDIR:-/tmp}/ch-th.json" --receipt "${TMPDIR:-/tmp}/ch-receipt.json"
