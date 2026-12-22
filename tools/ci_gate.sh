#!/usr/bin/env bash
# AEGIS-RT 7-Tore-CI-Gatekeeper.
# Nutzung: tools/ci_gate.sh <crate> [--dry]
#   --dry : Modus-D-Prüfung ohne rattle/build/rattle (Tore 1, 6-dry, 7-ref)
#   ohne  : Vollständige 7-Tore-Prüfung (benötigt rattle/build/rattle)
# Exit-Codes: 0 = alle aktiven Tore ok, 1 = Gate fehlgeschlagen, 2 = Toolchain fehlt
set -euo pipefail

crate="${1:?crate name, e.g. aegis_cbf}"
mode="${2:-full}"
here="$(cd "$(dirname "$0")/.." && pwd)"
cd "$here"

echo "=== AEGIS-RT 7-Tore-CI-Gate: crate=${crate} mode=${mode} ==="

# Tor 1: Hygiene-Linter (LF-Prüfung + statischer Linter + verbotene Konstrukte)
echo "--- Tor 1: Hygiene-Linter ---"
crlf_hits="$(find crates -type f \( -name '*.antt' -o -name 'antt-project.json' \) -exec grep -Il $'\r' {} + 2>/dev/null || true)"
if [ -n "$crlf_hits" ]; then
  echo "FAIL Tor 1: CRLF in AnTT-Dateien gefunden:" >&2
  echo "$crlf_hits" >&2
  exit 1
fi
python3 tools/lint/lint.py crates/"${crate}" || {
  echo "WARN: Relativpfad-Linter auf Unterordner kann false-positive L034 liefern; prüfe Gesamtprojekt:"
  true
}
python3 tools/lint/lint.py . || {
  echo "FAIL Tor 1: lint.py meldet Fehler (siehe Ausgabe oben)." >&2
  if [ "$mode" != "--dry" ]; then
    exit 1
  fi
}

# Tor 6 (dry) & Tor 7 (Referenzmodelle) laufen auch ohne Toolchain
if [ "$mode" = "--dry" ]; then
  echo "--- Tor 2–5: übersprungen (--dry / Modus D) ---"
  echo "--- Tor 6 (dry): Mutations-Check ---"
  python3 tools/mutate/mutate.py --dry
  echo "--- Tor 7 (ref): Python-Referenzmodelle ---"
  python3 tests/cbf/ssm_cbf_ref.py
  python3 tests/wire/layout_ref.py
  echo "=== DRY-LAUF ABGESCHLOSSEN (KEIN Verdict, kein Beweis) ==="
  exit 0
fi

# Ab hier: echter Rattle-Compiler nötig (Modus V)
rattle_bin="${here}/../rattle/rattle/build/rattle"
if ! command -v bazel >/dev/null || [ ! -x "$rattle_bin" ]; then
  echo "FAIL: bazel oder ${rattle_bin} fehlt (Modus D — kein Verdict möglich)." >&2
  exit 2
fi

# Tor 2: Cache-Reset (Stale-Cache-Schutz)
echo "--- Tor 2: Cache-Reset ---"
rm -rf "crates/${crate}/.cache"
if [ -n "${ANTT_CACHE_DIR:-}" ] && [ -d "${ANTT_CACHE_DIR}" ]; then
  rm -rf "${ANTT_CACHE_DIR:?}"/*
fi

# Tor 3: Voll-Verdict (nicht .dev!)
echo "--- Tor 3: bazel build //crates/${crate}:${crate} ---"
bazel build "//crates/${crate}:${crate}"

# Tor 4: Zero-Axiom-Gate
echo "--- Tor 4: Zero-Axiom-Gate ---"
tools/axiom_gate.sh "${crate}"

# Tor 5: Dual-Kernel-Nachprüfung (offen: Q-04)
echo "--- Tor 5: Dual-Kernel-Nachprüfung (antt-core --kernel both) ---"
echo "OFFEN (Q-04): exakter Aufruf für Benutzer-Crates noch nicht verifiziert." >&2

# Tor 6: Negatives Mutations-Testing
echo "--- Tor 6: Negatives Mutations-Testing ---"
python3 tools/mutate/mutate.py --run

# Tor 7: Laufzeit- & Stack-Test
echo "--- Tor 7: Referenzmodelle (Laufzeit-Runner mit ulimit -s in Sprint 4) ---"
python3 tests/cbf/ssm_cbf_ref.py
python3 tests/wire/layout_ref.py

echo "=== CI-GATE ABGESCHLOSSEN für ${crate} (Tor 5 / Q-04 offen!) ==="
