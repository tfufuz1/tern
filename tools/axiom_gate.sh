#!/usr/bin/env bash
# Fails if NAME.verdict.axioms is not empty. [constructed — untested]
set -euo pipefail
crate="${1:?crate}"; cd "$(dirname "$0")/.."
f="$(bazel cquery --output=files "//crates/${crate}:${crate}.verdict.axioms" 2>/dev/null | head -1)"
[ -n "$f" ] && [ -f "$f" ] || { echo "no axioms file found for ${crate}: no verdict yet" >&2; exit 2; }
if [ -s "$f" ]; then echo "AXIOM GATE FAILED for ${crate}:"; cat "$f"; exit 1; fi
echo "axiom gate ok for ${crate}"
