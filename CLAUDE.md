# CLAUDE.md — AEGIS-RT (`tern`)

Lies und befolge verbindlich [AGENTS.md](AGENTS.md) (Single Source of Truth für Rollen-Trennung, Rattle-/AnTT-Regeln, Toolchain-Pfade, System-Grenzen und destilliertes Ökosystem-Wissen).

## Schnellstart für Claude Code

- **Modus:** V-Kandidat — `rattle`, `rattle-run` und `bazel 9.3.1` sind installiert (`~/.local/bin/` + `../rattle/rattle/build/rattle`, Commit `3237c1496bb7566637d2bacf51c67d8c984d4e56`, `build --define checked=take`, `build --jobs=4`).
- **Kein Crate-Verdict bisher:** Prüfe [STATUS.md](STATUS.md) vor Aussagen über den Reifegrad.
- **System-Limit:** ~9,7 GiB RAM, ~27 GiB freier Speicher, `x86_64` mit `avx2`. **Keinen** eigenen Compiler-Bootstrap auf diesem Host starten (offiziell ~32 GiB RAM / 4–6 h).
- **Pflicht-Lektüre vor Code/Specs:**
  1. [docs/DECISIONS_CANONICAL.md](docs/DECISIONS_CANONICAL.md)
  2. [.claude/skills/rattle/SKILL.md](.claude/skills/rattle/SKILL.md)
  3. [.claude/skills/antt/SKILL.md](.claude/skills/antt/SKILL.md)
  4. [STATUS.md](STATUS.md) & [docs/DEVIATIONS.md](docs/DEVIATIONS.md)
- **Einzelfunktions-Portierung / Anti-Cheat-Checks:** `/home/freddy/Projekte/rattle-anything` (nur für reine Skalar-Helfer `u8`/`u16`/`u32`/`u64`/`bool`, Arity 1–3).
- **Offline-Stolperfalle:** `INDEX(6).md` und `docs/rattle/` lösen in `python3 tools/lint/lint.py .` `L020`-False-Positives aus.
