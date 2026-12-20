#!/usr/bin/env bash
# Prints the facts that decide Mode V vs Mode D. Safe to run anywhere.
set -u
echo "date: $(date -u +%FT%TZ)"
echo "uname -m: $(uname -m)"; echo "uname -r: $(uname -r)"
echo "avx: $(grep -o 'avx2\|avx512[a-z]*' /proc/cpuinfo 2>/dev/null | sort -u | tr '\n' ' ')"
free -g 2>/dev/null | sed -n 1,2p; df -h . | tail -1
for t in bazel bazelisk gcc git rustup cargo python3 zip unzip sha256sum curl rattle antt-core; do
  printf '%s: ' "$t"; command -v "$t" || echo MISSING
done
if command -v rattle >/dev/null 2>&1 && command -v bazel >/dev/null 2>&1; then echo "MODE: V (verify) candidate"; else echo "MODE: D (draft)"; fi
