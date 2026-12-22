# AEGIS-RT — Kanonische Architekturentscheidungen (Sprint-0-Freeze)

Stand: 2026-12-20. Status: **Entwurf (Modus D)** — kein Build-Verdict, keine Sicherheitsaussage, keine Zertifizierung.

Dieses Dokument eliminiert die Widersprüche zwischen den beiden ICD-Entwürfen in `docs/ICD/` (`AEGIS-RT___Mikrofeingranulare_Schnittstellenspezifikation.md` = v1, `AEGIS-RT_ICD_v2_attachment.md` = v2) und legt die verbindliche Architektur, den Agenten-Workflow und die Umsetzungsreihenfolge fest.

---

## 1. Strategischer Fokus (Asymmetrische Zwei-Achsen-Strategie)

1. **Technischer Kalibrierungs-Spike zuerst über `aegis_cbf`:** Kleines, allokationsfreies Festkomma-Modul (22-Schritt-SSM, 7 Gelenkachsen, versiegeltes `ActuatorToken`). Dient dazu, die Agenten- und Proof-Pipeline gegen `bazel build` und `antt-core --kernel both` zu kalibrieren, bevor komplexe Parser angefasst werden.
2. **Kommerzieller Beachhead über Enterprise-MCP (Shadow-Mode-Orakel):** Kein gleichzeitiges Produktivsetzen von MCP-Governance und Robotik-Zertifizierung. Phase 1 liefert deterministische Verifikations-Orakel, Shadow-Mode-Audits und Policy-Digital-Twins — **keine** SIL-2/3-Zertifizierung.
3. **Ehrliche TCB-Grenze:** Rattle (`3237c1496bb7566637d2bacf51c67d8c984d4e56`) ist eine ungewartete, nicht sicherheitsauditierte Forschungsvorschau mit vertrautem Front-End und Cache-Risiken (`docs/TCB.md`). Domänenspezifikationen in `specs/*.antt` bleiben sauber abstrahiert.

---

## 2. Kanonische Bereinigung der 6 ICD-Konflikte

Bei Widersprüchen gilt ausschließlich die rechte Spalte:

| # | Konfliktpunkt | Verbindliche Entscheidung |
|---|---|---|
| 1 | **Fälschungssicherheit linearer Tokens** | **Private Felder (versiegelt)** wie in v1/v2-Konzept: `ActionPermit` (in `aegis_policy`) und `ActuatorToken` (in `aegis_cbf`). Offene `pub`-Felder in `aegis_types` sind verboten. |
| 2 | **Budget-Erhaltung** | Lineares `BudgetCoin` mit **`SettlementVault::absorb`** statt doppelter `split`+`burn`-Logik. |
| 3 | **Framing & Dateideskriptoren** | **FDs `3..7`** aus v2 (FD 3 IPC in, 4 IPC out, 5 Audit, 6 FSoE in, 7 FSoE out — FDs `0..2` bleiben frei) **kombiniert mit statischem Zero-Allocation-Hotpath** (keine `Vec`-Allokation im Hotpath). |
| 4 | **Mutex-Opazität & Lock-Freigabe** | Reine Funktion `evaluate_step(&mut SessionLedger)` **strikt getrennt** vom dünnen `Mutex`-Wrapper `authorize_locked`. `guard.unlock()` überall verpflichtend. |
| 5 | **ISO-10218-SSM-Rundung & FSoE-CRC** | Konservative Aufrundung via **`ceil_div_u64`** (inkl. Bremsterm `ceil_div (v_h * v_r) a_brake`, KD-01) und konfigurierbares **`FsoeCrcProfile`** (bis echte ETG.5100-Testvektoren vorliegen, Q-05). |
| 6 | **Scanner & MCP-Tiefe** | **4 Leadbytes** (`0x00`/`0xD8`/`0xE2`/`0xF3` inkl. BiDi) und detailliertes MCP-2026-07-28-Modell, aber **`aegis_mcp` in Mikro-Crates zerlegt**: `aegis_b64`, `aegis_json_lex`, `aegis_jcs`, `aegis_mcp_headers` (Ziel: 300–700 LOC pro Crate wegen AnTTs 50-Mio.-Schritt-Limit). |

---

## 3. Verifizierte Fakten aus dem lokalen Rattle-Checkout (`3237c14`)

Direkt geprüft gegen `/home/freddy/Projekte/rattle/rattle`:
- **SHA-256-Referenzspezifikation vorhanden:** `logic/semantics/denotation/src/Sha256.antt` existiert → `aegis_types::sha256_compress` soll direkt daran gekoppelt werden statt an einen Dummy-Stub.
- **Q-01 teilweise geklärt (`cast_signed` / `cast_unsigned`):**
  - `signed::cast_unsigned(self)` existiert (`library/core/src/num/signed/signs.rt:14`).
  - `unsigned::cast_signed` existiert **nicht** auf gewöhnlichen Ganzzahlen (nur auf `Simd` und `NonZero`). Für `u64`/`u32` → `i64`/`i32` sind beweisgeführte Konvertierungshelfer nötig.
- **`⊤`-Stubs / Platzhalter (DEVIATIONS D-03):** Alle 8 bekannten vakuösen Platzhalter (`IsValidSep2243Decoded`, `MatchesMethodName`, `lists_equal`, `IsCanonicalJcs`, `HeadersAgreeWithBody`, `IsValidUtf8`, `encode_audit_128`, `fsoe_crc_step`) sind **vor** Beweisarbeit zu ersetzen/sperren.
- **Linter-Fund in `docs/rattle/`:** `python3 tools/lint/lint.py .` liefert `0 Fehler, 11 Warnungen` in `crates/`, aber 3 `L020`-Fehler in den importierten Referenzdokumenten `docs/rattle/The Rattle Language Specification*.md`.

---

## 4. Agenten-Governance & 7-Tore-Verifikations-Käfig

### Drei getrennte Rollen
1. **Spec-Architekt:** Bearbeitet ausschließlich `specs/*.antt`, Funktionssignaturen und `requires`/`ensures`-Klauseln. Danach schreibgeschützt für Implementierungs-Agenten.
2. **Implementierungs- & Proof-Agent:** Bearbeitet ausschließlich Funktionskörper, `proofs/Invariants.antt` und `proofs/*.antt`. Darf niemals Verträge abschwächen, `proved = False`, `unproved`, `axioms` oder `extern` hinzufügen.
3. **CI-Gatekeeper & Mutations-Runner:** Prüft unabhängig alle 7 Tore.

### Die 7 Tore (Merge-Bedingung pro Crate)
1. **Hygiene-Linter:** Keine `\r`-Bytes in `.antt`, keine `⊤`-Stubs in `specs/`, kein `proved = False`/`unproved`/`axioms`/`extern`, kein ungenehmigtes `#[unconfined]`.
2. **Cache-Reset:** `$ANTT_CACHE_DIR` vor jedem Merge-Gate leeren (Stale-Cache-Schutz).
3. **Voll-Verdict:** `bazel build //crates/<CRATE>:<CRATE>` (nicht `.dev`) mit Exit 0.
4. **Zero-Axiom-Gate:** `tools/axiom_gate.sh <CRATE>` — leere Axiomliste.
5. **Dual-Kernel-Nachprüfung:** `antt-core --kernel both` auf frischem Cache (sobald exakter Aufruf in Q-04 bestätigt).
6. **Negatives Mutations-Testing:** `tools/mutate/mutate.py --run` — jeder injizierte Bug muss mit Exit ≠ 0 abgelehnt werden.
7. **Laufzeit- & Stack-Test:** Echter Binary-Runner mit Goldvektoren, Fuzzing und begrenztem Stack (`ulimit -s`).

---

## 5. Taktische Rattle-Regeln für Agenten
- **Kleine Crates** (300–700 LOC), wegen festem 50-Mio.-Schritt-Limit pro Deklaration in AnTT.
- **Kleine Helfer** als `abbrev pub`; **komplexe Specs** (Protokoll/Hash) als `unfoldable pub` + gezieltes `unfolding`.
- **Große `match`-Blöcke** pro Arm mit frühem `return` beenden, um Join-Knoten-Explosion zu vermeiden.
- **Reines `#![total]`-Rattle zuerst**, `asm fn` (AVX-512 in `aegis_scan.avx512`) erst als isolierter Performance-Meilenstein ganz am Ende.
- **Speicher-Limits über cgroups (`memory.max`)**, nicht über enges `ulimit -v` (vermeidet `SIGSEGV` durch `table_space`).

---

## 6. Umsetzungs-Roadmap (Sprint 0 → Sprint 4)

| Sprint | Zeitraum | Lieferobjekt |
|---|---|---|
| **Sprint 0** | Woche 1 | ICD-Freeze (dieses Dokument), `build/rattle`-Image (auf ≥ 32 GiB x86-64-VM gebaut), 7-Tore-CI-Harness, Smoke-Test `aegis_types` (`SecLabel` + `BudgetCoin`). |
| **Sprint 1** | Wochen 2–3 | `aegis_cbf` komplett ohne Stubs (`ceil_div_u64`, 22-Schritt-SSM, 7-DoF-CBF, versiegeltes `ActuatorToken`, 67-Byte-FSoE-Encoder mit `FsoeCrcProfile` + CRC-Twin). |
| **Sprint 2** | Wochen 4–6 | `aegis_policy` (`evaluate_step` getrennt vom `Mutex`-Wrapper mit `guard.unlock()`) + `aegis_escrow` (`ActionPermit`-Konsum, `SettlementVault::absorb`, abbruchsichere `async fn`). |
| **Sprint 3** | Wochen 7–10 | `aegis_scan` rein in `#![total]`-Rattle (echtes `IsValidUtf8` + `NoForbiddenUnicode`) + modulares `aegis_mcp` (`aegis_b64`, `aegis_json_lex`, `aegis_jcs`, `aegis_mcp_headers`). |
| **Sprint 4** | Wochen 11–12 | `aegis_gateway` (echtes `Sha256.antt`, 128-Byte-Audit-Kette, `AEG1`-TLV auf FDs `3..7`), Rust-Edge-Proxy (TLS/OAuth/CIMD), `seccomp-BPF`, Shadow-Mode-Pilot; danach AVX-512-`asm fn`. |
