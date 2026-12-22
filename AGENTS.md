# AGENTS.md — AEGIS-RT (`tern`)

Status: **Modus V-Kandidat (Toolchain aktiv, noch kein Crate-Verdict)** — vorkompiliertes `../rattle/rattle/build/rattle` und voraufgezeichnete Logic-/Stdlib-Beweise (`checked=take`) sind installiert; `rattle-run --proved hello.rt` läuft in ~19 s. Für die `tern`-Crates selbst liegt noch **kein** Verdict vor (`STATUS.md`). Ein grüner Linter, `rattle-run` ohne `--proved`, `.dev` oder `bazel build --nobuild` ist **kein** Beweis und keine Sicherheitsaussage.

Vor jeder Arbeit an `.rt`-, `.antt`- oder `BUILD.bazel`-Dateien lesen:
1. [docs/DECISIONS_CANONICAL.md](docs/DECISIONS_CANONICAL.md) — verbindlicher Sprint-0-Architektur-Freeze (ersetzt widersprüchliche Stellen in `docs/ICD/`).
2. [.claude/skills/rattle/SKILL.md](.claude/skills/rattle/SKILL.md) — Rattle-Syntax, Verträge, Invarianten, Fehlerbehebung.
3. [.claude/skills/antt/SKILL.md](.claude/skills/antt/SKILL.md) — AnTT-Syntax, Taktiken, Importe, Schrittlimit.
4. [STATUS.md](STATUS.md) und [docs/DEVIATIONS.md](docs/DEVIATIONS.md) — bekannte Lücken (D-01 bis D-10, KD-01 bis KD-08).

---

## Verbindliche Rollen-Trennung (gegen Reward Hacking)

| Rolle | Darf bearbeiten | Darf **nicht** bearbeiten |
|---|---|---|
| **1. Spec-Architekt** | `specs/*.antt`, Funktionssignaturen und `requires`/`ensures`-Klauseln in `src/*.rt`, `docs/DECISIONS_CANONICAL.md` | Funktionskörper, `proofs/*` (optional Review) |
| **2. Implementierungs- & Proof-Agent** | Funktionskörper in `src/*.rt`, `proofs/Invariants.antt`, `proofs/*.antt` | `specs/*.antt`, Signaturen, `requires`/`ensures`, `BUILD.bazel`-Schutzflags |
| **3. CI-Gatekeeper & Mutations-Agent** | `tools/ci_gate.sh`, `tools/lint/*`, `tools/mutate/*`, `tests/*` | Produktionscode und Specs (nur testen und ablehnen) |

**Absolut verboten** (ohne explizite Freigabe des Projektleiters):
- `requires` verschärfen oder `ensures` abschwächen, damit ein Build durchläuft.
- `proved = False`, `unproved`, `axioms`, `extern "C"` oder ungenehmigtes `#[unconfined]` hinzufügen.
- `⊤`-, `true`-, `[]`- oder Identitäts-Stubs in `specs/*.antt` anlegen oder darauf aufbauen.
- `bazel run //PKG:NAME.dev` als fertiges Verdict verkaufen (`.dev` erlaubt `?`-Löcher und überspringt Tests).
- Unbelegte Sicherheits-, SIL-, ISO- oder IEC-Aussagen in Code oder Doku schreiben.

---

## Taktische Rattle- & AnTT-Regeln

- **Kleine Crates (300–700 LOC)** wegen AnTTs festem Limit von 50.000.000 Schritten pro Deklaration (`aegis_mcp` wird in `aegis_b64`, `aegis_json_lex`, `aegis_jcs`, `aegis_mcp_headers` zerlegt).
- **Kleine Spec-Helfer:** `abbrev pub`. **Komplexe Specs (Protokoll/Hash):** `unfoldable pub` + gezieltes `unfolding`.
- **Große `match`-Blöcke:** Jeden Arm mit frühem `return` beenden (vermeidet Join-Knoten-Explosion).
- **Schleifen:** Explizit labeln (`'scan: while ...`), zuerst `proofs/Invariants.antt` füllen, danach verbleibende Einzelziele gezielt via `pub f-GOAL : needs.f-GOAL-goal` schließen.
- **Reines `#![total]`-Rattle zuerst.** AVX-512-`asm fn` bleibt isoliert in `aegis_scan.avx512` (KD-07).
- **SHA-256:** Gegen `rattle/logic/semantics/denotation/src/Sha256.antt` koppeln.
- **Integer-Casts (Q-01):** `signed::cast_unsigned` existiert; `unsigned::cast_signed` existiert **nicht** auf `u32`/`u64` (nur `Simd`/`NonZero`).
- **Tokens & Concurrency:** `ActionPermit` (`aegis_policy`) und `ActuatorToken` (`aegis_cbf`) haben private Felder. `BudgetCoin` läuft über `SettlementVault::absorb`. `evaluate_step` bleibt vom `Mutex`-Wrapper getrennt (`guard.unlock()` Pflicht).
- **FDs & Rundung:** FDs `3..7` (FDs `0..2` frei), Zero-Allocation-Hotpath, `ceil_div_u64` im SSM, `FsoeCrcProfile` für FSoE-CRC.
- **Speicher-Limits in Sandboxes:** cgroups (`memory.max`) statt engem `ulimit -v` (vermeidet `SIGSEGV` durch `table_space`).

---

## Standard-Arbeitsbefehle

```sh
# Offline (Modus D, jederzeit ausführbar):
python3 tools/lint/lint.py .
python3 tools/lint/lint.py --selftest
python3 tests/cbf/ssm_cbf_ref.py
python3 tests/wire/layout_ref.py
python3 tools/mutate/mutate.py --dry
tools/ci_gate.sh aegis_cbf --dry

# Mit gebautem rattle/build/rattle (Modus V):
bazel run //crates/aegis_cbf:aegis_cbf.dev -- --only <prefix>   # nur Iteration, KEIN Verdict
bazel build //crates/aegis_cbf:aegis_cbf                         # R3-Build-Verdict-Kandidat
tools/ci_gate.sh aegis_cbf                                       # alle 7 Tore
```

Lokale Rattle-Toolchain: `../rattle/rattle` (Commit `3237c1496bb7566637d2bacf51c67d8c984d4e56`), Bazel `9.3.1` (`~/.local/bin/bazel`), `user.bazelrc` mit `build --jobs=4` und `build --define checked=take`.

---

## Installierte Toolchain & System-Grenzen

- **Quelle (inoffiziell, aber kreuzgeprüft):** `mikamika06/rattleup` (`rattle-3237c1496`), installiert nach `/home/freddy/.rattle`, Symlinks `rattle`, `rattle-run`, `rattle-bazel-setup` in `~/.local/bin/`.
- **Integrität:** `bin/rattle` SHA-256 `f33002fbf311d44a0c1d4df229dbcbed5bdb06e401a992fb12f615fdc35747e0` (identisch mit dem unabhängig gebauten `rattle-tools/rattle-toolchain v0.2.0`). Upstream (`anthropics/rattle`) liefert keine offiziellen Binaries, Releases oder Docker-Images.
- **Bazel-Integration:** `rattle-bazel-setup ../rattle/rattle` hat `../rattle/rattle/build/rattle` und `../rattle/rattle/build/checked` (voraufgezeichnete Logic-/Stdlib-Beweise) platziert und `build --define checked=take` in `user.bazelrc` aktiviert.
- **Host-Ressourcen:** `x86_64`, `avx2` vorhanden, **9,7 GiB RAM**, ~**27 GiB freier Speicher** (Stand 2026-12-22). **Keinen** eigenen Bootstrap starten (offiziell ~32 GiB RAM / 4–6 h). Der frühere Hintergrund-Build (`build/rattle_bg/build.log`) lief >210 min in `stage1` und belegte fast den gesamten RAM/Swap.
- **Offene Toolchain-Lücke:** `antt-core` ist noch nicht separat installiert (nur für Tor 5 / Dual-Kernel / `R4`, siehe `Q-04`; bei Bedarf `antt-3237c1496` aus `mikamika06/rattleup`).
- **Smoke-Test:** `rattle-run ~/.rattle/examples/hello.rt` und `rattle-run --proved ~/.rattle/examples/hello.rt` (letzterer läuft in ~19 s). `tools/env_probe.sh` meldet `MODE: V (verify) candidate`.

---

## Rattle-Ökosystem & Wiederverwendbare Tools (destilliert aus `INDEX(6).md`)

Quelle: `safdafang/rattle-index` (1214 Einträge, 435 static-scan clean, 391 CI proof-checked auf Linux x86-64). Alle Links sind Community-Repos (vor Nutzung Commit-Hash, Lizenz und Axiom-Freiheit prüfen).

### Toolchains, Prebuilts & Forks
- **Prebuilt / Setup:** `mikamika06/rattleup` (installiert), `rattle-tools/rattle-toolchain` (v0.2.0, `slim`/`full`/`dev` Docker + Checksums), `rattle-tools/setup-rattle` (CI Action), `Decryptu/rattle-prebuilt` (zstd-Archiv), `Zdgsd/rattle-doctor` (Host-Preflight).
- **Schnelle Iteration:** `ANRGUSC/rattlec` (Dev-Compiler mit Runtime-Contract-Checks).
- **Community-Forks:** `openrattleorg/rattle` (aktivster Fork, RFCs), `rattlelang/rattle` & `Tom-R-Main/OpenRattle` (beide auf Commit `3237c1496`), `New1Direction/rattle` (hardened Fork mit `rattle-gate` Spec-Locking).

### Verifikation, Anti-Reward-Hacking & Proof-Hilfen
- `dhruvildarji/rattle-audit` (`rattle-audit` + `rattle-mutate`: Trust-Base-Audit & Mutations-Tests).
- `EuanSmith2/rattle-assure` (Diff-Check gegen abgeschwächte Contracts, verlorene `#[total]`, Axiome, `proved = False`).
- `ozayyyy/Rattle-Attest` (Proof-SBOM & CI-Gate über Verdict-Axiom-Artefakte).
- `DevModee/rattle-specguard`, `ozayyyy/SpecGuard`, `flisk-sh/codeql-rattle` (statische Analyzer / SARIF).
- `TheTradoor/rattle-contract-review` (Contract-Diff mit Rattles eigenem Parser + Symlink-Check).
- `rattle-stack/tools` (Offline-Skripte + VS-Code-Extension für fehlgeschlagene Proof-Goals).
- `ozayyyy/AnTT-lemma-search` (Hoogle/Loogle-artige Suche über AnTT-Stdlib + 230k Mathlib-Lemmas).

### Für `tern` relevante CI-geprüfte Referenz-Crates (`end-to-end`, `CI proved`)
- **SHA-256:** `martinshane/rattle-sha256` (FIPS 180-4, Streaming/One-Shot), `mikekelly/rattle-sha2`.
- **Base64 / Hex / Byteorder:** `jiayaoqijia/base64-rattle`, `jiayaoqijia/byteorder-rattle`, `MacHatter1/rattle-bytes`, `iluebbe/coilback`.
- **CRC:** `jiayaoqijia/crc-rattle` (bis 128 Bit, aus Polynomdivision bewiesen — Referenz für `FsoeCrcProfile`).
- **JSON (`aegis_json_lex` / `aegis_jcs`):** `iluebbe/coilson` (RFC 8259), `martinshane/rattle-json-library` (explizite Größenlimits, lehnt doppelte Keys ab).

### Lokales Zusatz-Tool: `/home/freddy/Projekte/rattle-anything`
- Rust-CLI (`cargo run -q -- selftest`, MIT) für das Portieren **einzelner reiner, deterministischer Funktionen** (`u8`/`u16`/`u32`/`u64`/`bool`, Arity 1–3) aus Python/CLI nach Rattle inkl. JSONL-Recording, Contract-Inference (`infer`), Freezing (`accept --all`), Beweis (`prove`) und Replay (`gate`).
- **Geeignet für:** isolierte Skalar-Helfer in `tern` (z. B. `ceil_div_u64` / Bounds-Mathematik in `aegis_cbf` gegen `tests/cbf/ssm_cbf_ref.py`) und als Muster für die **16 Anti-Cheat-Checks** (Zero-Width, Lifetime-Strings, Makro-Aliase, manipulierte Testfälle/`BUILD.bazel`, extra `.rs`, Axiome).
- **Nicht geeignet für:** ganze System-Crates (keine Slices, Structs, signed Ints oder I/O). Berichte enden ehrlich mit `not proved: equivalence with the original`.

### Bekannte Stolperfallen im Repo
- `INDEX(6).md` (5 Treffer) und `docs/rattle/` (3 Treffer) lösen in `python3 tools/lint/lint.py .` `L020`-False-Positives aus (Dokumentationstexte statt Produktcode).
- `rattle` kennt keine offizielle Package-Registry; externe Crates werden per Bazel `local_path_override` / `MODULE.bazel` eingebunden.
- `rattle-run` ohne `--proved` druckt `note: this build checks no proof` — niemals als Beweis werten.
