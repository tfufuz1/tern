#!/usr/bin/env bash
# Maturity gate for one crate. Needs a working Rattle toolchain (Mode V). [constructed — untested]
# Usage: tools/verify.sh <crate> [R1|R2|R3|R4]
set -euo pipefail
crate="${1:?crate name, e.g. aegis_types}"; level="${2:-R3}"
here="$(cd "$(dirname "$0")/.." && pwd)"; cd "$here"
command -v bazel >/dev/null || { echo "bazel missing: Mode D, cannot verify" >&2; exit 2; }
python3 tools/lint/lint.py . || exit 1                                   # R0
target="//crates/${crate}:${crate}"
bazel build --output_groups=code "$target"                               # R1 (no verdict)
[ "$level" = R1 ] && { echo "R1 ok (compiles, NO verdict)"; exit 0; }
bazel run "${target}.dev"                                                 # R2 (no verdict)
[ "$level" = R2 ] && { echo "R2 ok (no holes, NO verdict)"; exit 0; }
rm -rf "crates/${crate}/.cache"
bazel build "$target"                                                     # R3: exit 0 = verdict
tools/axiom_gate.sh "$crate"                                              # R3: empty axiom list
[ "$level" = R3 ] && { echo "R3 ok"; exit 0; }
echo "R4 needs: antt-core --kernel both on a fresh cache; command depends on the checkout, see docs/OPEN_QUESTIONS.md Q-04" >&2
exit 3
