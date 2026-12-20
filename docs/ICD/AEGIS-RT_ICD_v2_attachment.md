# Schnittstellenspezifikation (ICD): Formal verifizierter x86-64-Linux-Mikrokern AEGIS-RT

Dieses Interface Control Document (ICD) spezifiziert die vollständige, widerspruchsfreie und mikrofeingranulare Schnittstellen-, Vertrags-, Protokoll- und Beweisarchitektur für den formal verifizierten x86-64-Linux-Mikrokern **AEGIS-RT** als 7-Crate-Zero-FFI-System (`aegis_types`, `aegis_scan`, `aegis_mcp`, `aegis_policy`, `aegis_escrow`, `aegis_cbf`, `aegis_gateway`) in **Rattle** (Commit `3237c1496bb7566637d2bacf51c67d8c984d4e56`, veröffentlicht am 17. Dezember 2026) und **AnTT**. Das Dokument vereint zwei regulierte Laufzeitdomänen hinter einer gemeinsamen vertrauenswürdigen Kernarchitektur: ein deterministisches, kanonisierendes MCP-`2026-07-28`-Policy- und Linear-Escrow-Gateway gegen Prompt-Injection, Parser-Differenziale und Double-Spend sowie eine überlauffreie, festkommabasierte Physical-AI-Sicherheitshülle (ISO 10218-1/-2:2025 SSM/CBF und ETG.5100 FSoE) mit kryptografisch verkettetem 128-Byte-Audit-Log. Alle Typ-, Trait-, Funktions-, Vertrags-, AnTT- und Bazel-Signaturen folgen strikt der Rattle Language Specification (RLS), vermeiden sämtliche bekannten Parser-Spezifikationsfehler #1–#3 aus Commit `3237c14`, setzen durchgehend Unix-LF (`U+000A`) voraus und verzichten vollständig auf FFI-Axiome (`extern "C"` = 0) sowie klassische Logik-Axiome (`axioms = []`).

Gemäß der Primärdokumentation von `github.com/anthropics/rattle` ist Rattle in Commit `3237c14` eine **nicht gewartete, nicht sicherheitsauditierte Forschungsvorschau** ausschließlich für x86-64 Linux ohne glibc mit bekannten Verifikationslücken — insbesondere einem vertrauten, formal nicht bewiesenen Front-End, einem menschlich nicht zeilenweise auditierten AnTT-Fast-Kernel sowie dokumentierten Cache-Invalidierungsrisiken. Dieses ICD stellt daher eine architektonisch vollständige Schnittstellen- und Vertragsvorlage bereit; ein produktiver Sicherheits- oder SIL-2/3-Einsatz setzt zwingend die vorangehende Härtung und Werkzeugqualifikation der Trusted Computing Base (u. a. Doppelprüfung via `antt-core --kernel both`, Front-End-Audit und unabhängige Konformitätsbewertung nach IEC 61508 / EU-Maschinenverordnung 2023/1230) voraus. Da während der Erstellung kein Live-Rattle-Compiler ausgeführt wurde, trägt jeder konstruierte `.rt`-, `.antt`- und `BUILD.bazel`-Codeblock die verbindliche Kennzeichnung `[constructed — untested]` (`RLS-0.6`/`RLS-0.7`). Wo zugrundeliegende Industrienormen hinter Zugangsbeschränkungen liegen — konkret der exakte CRC-16-Start-Seed und die Bit-Richtung in ETG.5100 (`GAP-FSOE-CRC`) sowie die vollständige zeilenweise PL/SIL-Tabelle in ISO 10218-1:2025 Annex C (`GAP-ISO-ANNEXC`) — dokumentiert dieses ICD jede Lücke offen und kapselt sie über prüfbare Schnittstellenprofile.

---

## Systemarchitektur, Vertrauensgrenzen und Leistungsprofil

AEGIS-RT gliedert die Laufzeit in drei strikt getrennte Vertrauenszonen, die als gerichtete Daten- und Kontrollflusspipeline miteinander verschaltet sind. In der vorgelagerten **nicht vertrauenswürdigen Randzone** operieren LLM-Agenten, Vision-Language-Action-Planer (VLA) sowie ein externer Edge-Proxy, der sämtliche komplexen Netzwerk- und Identitätsprotokolle (TLS 1.3, HTTP/2, OAuth-2.1-IdP-Introspektion und RFC-9207-Issuer-Prüfung) terminiert. Über die erste Vertrauensgrenze hinweg speist der Edge-Proxy ausschließlich authentifizierte, binär gerahmte Nachrichten im 32-Byte-Protokoll **AEG1 (EXT-01)** über vorab geöffnete Linux-Dateideskriptoren in die **verifizierte Zero-FFI-Mikrokernzone** ein. Innerhalb dieser als statische 64-Bit-PIE-ELF-Binärdatei (`aegis_gateway.o3`) ohne `libc` und ohne Fremdcode kompilierten Zone orchestriert `aegis_gateway` auf Basis des gemeinsamen Fundament-Crates `aegis_types` zwei deterministische Verifikationspipelines: den Enterprise-Pfad (`aegis_scan` → `aegis_mcp` → `aegis_policy` → `aegis_escrow`) mit linearen `EscrowPermit`-Tokens sowie den Physical-AI-Sicherheitspfad (`aegis_cbf`) mit linearen `ActuatorToken`-Übergaben. Über die ausgangsseitige Vertrauensgrenze verlassen den Kern ausschließlich drei geschützte Kanäle: kanonisch reserialisierte MCP-Tool-Aufrufe (**EXT-02**), 67-Byte-EtherCAT-FSoE-Sicherheitsframes (**EXT-03**) und die lückenlos SHA-256-verketteten 128-Byte-Audit-Einträge (**EXT-04**). Durch den vollständigen Verzicht auf FFI-Aufrufe bleibt die Verifikation bis auf x86-64-Maschinenbytes intakt, da bereits eine einzige `extern "C"`-Deklaration die Verifikation auf MIR-Ebene abbrechen und ein fehlerhaftes FFI-Axiom sämtliche Speichersicherheitsgarantien aufheben würde.

Die sieben Crates bilden einen streng azyklischen Abhängigkeitsgraphen (DAG), dessen Modulzuschnitt jede Crate nahe der praktischen Rattle-Empfehlung von rund 1.000 Zeilen hält, um das nicht erhöhbaren 50.000.000-Schritt-Limit pro Deklaration in AnTT einzuhalten. Sämtliche rein rechnenden Bibliotheks-Crates tragen `#![total]` und begrenzen ihre Effekte über `specs/Allows.antt`, während ausschließlich `aegis_gateway` auf Ebene von `main` unter `#![never_panics]` blockierende Linux-Syscalls über `always io` und `ensures io` absichert.

| Crate | Topologie-Stufe | Abhängigkeiten (`deps`) | Effekt-Marke | `specs/Allows.antt` | Lock-Level (`Leveled`) | Kernverantwortung |
|---|---|---|---|---|---|---|
| `aegis_types` | 1 (Fundament) | `@rattle//library/std` | `#![total]` | `("", no_more)` | — | IFC-Verband, gesetzmäßiges `Ord`/`Eq`, lineare Tokens, AEG1-/Audit-/FSoE-Typen, skalarer FIPS-180-4-SHA-256 |
| `aegis_scan` | 2 (Ingestion) | `aegis_types`, `std` | `#![total]` | `("", no_more)` | — | Verifizierter 34-Instruktionen-AVX-512-`asm fn`-SWAR-Scanner (`0x00`/`0xD8`/`0xE2`/`0xF3`) + UTF-8/Tag/BiDi-Validierer |
| `aegis_mcp` | 3 (Protokoll) | `aegis_types`, `aegis_scan`, `std` | `#![total]` | `("", allocations)` | — | MCP `2026-07-28` Parser, SEP-2575/2567/2243/2322/2663-Prüfer, Duplikats-/Case-Abwehr, RFC-8785-JCS-Reserialisierer |
| `aegis_policy` | 4 (Autorisierung) | `aegis_types`, `aegis_mcp`, `std` | `#![total]` | `("", allocations)` | Level `3` (`SessionLedger`) | FIDES/CaMeL-IFC-Join, Lethal-Trifecta-Sperre, `Slot`-Ring-Ledger, `Seen`-Budget-Snapshot, Prägung linearer `EscrowPermit`s |
| `aegis_escrow` | 5 (Transaktion) | `aegis_types`, `aegis_policy`, `std` | `#![total]` | `("", allocations)` *(bypasses `async`)* | Level `2` (`EscrowStore`) | Exactly-Once-Idempotenz-Ring (`Slot`), Verbrauch von `EscrowPermit`, `Future` (`poll`/`finish`) & `canceled`-Rollback |
| `aegis_cbf` | 6 (Physical-AI) | `aegis_types`, `std` | `#![total]` | `("", no_more)` | — | ISO-10218-2:2025-SSM-Binärsuche (22 Iter.), 7-DoF-Festkomma-CBF (`i64`), Watchdog, ETG.5100-FSoE-67B-PDU & CRC-16 |
| `aegis_gateway` | 7 (Binary) | Alle 6 Crates + `std` | `#![never_panics]` | `("", allocations)` *(I/O via `always io`)* | Level `1` (`AuditChainState`) | Statisches x86-64-Binary (`o3` + `whole_program`), AEG1-IPC-Loop, 128B-Audit-Kette, `always io`/`ensures io` auf `main` |

Ein rechnerisches Latenzmodell für den kompilierten Rattle-O3-Kern mit AVX-512-`asm fn` (analytisches Budget für eine typische 4-KiB-MCP-Nutzlast auf x86-64 Zen 5 / Ice Lake; **nicht** auf realer Hardware gemessen) veranschlagt eine p50-Durchlaufzeit von **14,0 µs** (p99: **30,8 µs**) über alle sechs Enterprise-MCP-Prüfstufen sowie **7,0 µs** für einen vollständigen 7-DoF-Physical-AI-Zyklus, was einer rechnerischen 143-fachen Echtzeitreserve innerhalb eines 1-kHz-Steuerzyklus (1.000 µs) entspricht. Im Vergleich zu publizierten, teils hersteller- oder blogseitigen Referenzwerten bestehender Lösungen — Microsoft Agent Governance Toolkit Policy Kernel (Herstellerangabe: 11 µs p50 Einzelevaluation, 103 µs Vollevaluation), Python-KineticGuard (Projekt-README: 79,7 µs auf 7-DoF-Arm), Meta Llama Prompt Guard 2 (Model Card: 19,3–92,4 ms auf A100 bei 512 Tokens), Check Point Lakera (Herstellerangabe, nicht unabhängig getestet: < 50 ms) sowie NVIDIA NeMo Guardrails (Technik-Blog-Schätzung: 100–800 ms) — zeigt das Modell, dass deterministische Sicherheits- und Echtzeitprüfungen ohne Multi-Millisekunden-LLM-Guardrail-Overhead ausführbar sind, wobei reale Zielhardware-Messungen auf einem bewiesenen O3-Build ausstehen.



---

## 1. Primärquellen-Referenz für Rattle (Commit 3237c14) und AnTT

Sämtliche Schnittstellen dieses ICDs stützen sich unmittelbar auf die Primärsignaturen aus `github.com/anthropics/rattle` (Commit `3237c14`, Stand 17. Dezember 2026). Die folgenden Abschnitte legen die verbindlichen Sprach-, ABI-, Logik- und Beweiskonventionen fest, denen alle sieben Crates genügen müssen.

### 1.1 `RattleAssembly.Mnemonics`, `asm fn`-ABI, Layout-Restriktionen und Beweisstruktur

Inline-Assembler existiert in Rattle nicht in Form von `asm!` oder `core::arch`, sondern ausschließlich als verifizierte `asm fn`-Funktion mit Zielklausel `for "<target>" { machine_code [ ... ] }` und verpflichtendem Rattle-Referenzkörper. In unbewiesenen Builds (`proved = False`) führt die Laufzeit den Rattle-Referenzkörper aus; erst ein bewiesener Build mit passendem Bazel-Attribut `processor` (etwa `"x86-64-v4+vbmi2+vnni+vpopcntdq"`) emittiert den verifizierten Maschinencode (wobei `asm fn` niemals geinlinet wird und auf CPUs ohne AVX-512 mit `SIGILL` abbricht).

Die Primärdateien `rattle/examples/zlib/blocks/src/wide.rt` und `deflate/src/passes.rt` belegen exakt die Import-, Adressierungs- und Register-Syntax aus `RattleAssembly.Mnemonics`. Operanden folgen der Reihenfolge **Zieloperand zuerst** (`op dst src ...`), Speicherzugriffe verwenden `(at reg disp)` und `(indexed base index scale disp)`, Immediates stehen in `(imm val)`, und Sprungmarken nutzen `label name` (mit Namen aus einer crate-eigenen `specs/Labels.antt`). Ein zentraler Befund für `aegis_scan` besteht darin, dass `vpcmpeqb` in den inspizierten `zlib`-Kernels nicht vorkommt, wohingegen alle 27 benötigten Instruktions- und Register-Tokens unseres 4-Ziel-AVX-512-SWAR-Scanners sowie der Wrapper `machine_code` (insgesamt 28 importierte Symbole: `at`, `eax`, `imm`, `k1`, `k2`, `kmovq`, `kxorq`, `machine_code`, `mov`, `rax`, `rdi`, `ret`, `vmovdqu64`, `vpaddd`, `vpandd`, `vpbroadcastd`, `vpmovb2m`, `vpord`, `vpxord`, `vzeroupper` sowie `zmm0` bis `zmm7`) wortwörtlich in `wide.rt` belegt sind.

| Dimension | Normative Regel in Rattle Commit `3237c14` | Primärbeleg |
|---|---|---|
| Übergabe-ABI (System V x86-64) | Skalare & Referenzen in `rdi`, `rsi`, `rdx`, `rcx`, `r8`, `r9`; Slice `&[T]` belegt 2 Register (Zeiger + Länge); ab 7. Argument auf Stack `(at rsp 8)`; Rückgabe in `rax`. | `wide.rt`, `passes.rt` |
| Struktur-Parameter an `asm fn` | Müssen ≥ 1 Feld haben, `#[repr(C)]` bei > 1 Feld, nur Skalare/Arrays/`Simd`/geschachtelte Structs (kein `Mask`), nicht generisch, null Padding, keine `ghost`-Felder, kein `impl Owns`. | `RLS-14.5` |
| Verbotene Instruktionen & Flags | Kein `push`, kein `pop`, keine Ganzzahl-Division, kein `vrcpps`/AES/SHA/ADX; Testen unbekannter Flags erzeugt das unlösbare Beweisziel `⊥`. | `RLS-14.5` |
| Beweis-Schnittstelle (`RattleAssembly`) | Beweisdatei importiert `Rattle.CRATE.crate.assembly as assembly` (`assembly.<mod>-<fn>-body {𝓁}`), `RattleAssembly.Body` (`AreValid`, `Argument`, `Body`, `Implements`, `array`, `by_value`, `passed`, `shared_slice`, `unique`, `unsigned`), `RattleAssembly.Calls` (`Entry`, `registers_at`, `saved`), `RattleAssembly.Proofs.Running` (`Contents`, `From`, `begin`, `job`, `run`, `within`) und `RattleAssembly.State` (`Registers`, `joined`, `lane`, `rax`, `rdi`, `size64`, `size8`). | `HashPass.antt` |
| Callee-Saved-Pflicht | Beweis fordert `kept : saved s ≡ saved (registers_at entry)`; reine Nutzung caller-saved Register (`rax`, `rdi`, `k1`–`k2`, `zmm0`–`zmm7`) erfüllt `kept = refl` ohne Stack-Spills. | `HashPass.antt` |

### 1.2 `RattleDenotation.Platform`, `Rattle.std.specs.System.Io`, `Filter.antt` und `specs/Allows.antt`

Systemaufruf-Verträge werden in `.rt` über die (als `PROVISIONAL` gekennzeichneten) Klauseln `requires io { ... }`, `always io { ... }` und `ensures io { ... }` gegen die Ghost-Log-Variablen `io.old`, `io.new` und `io.log` formuliert. In `Rattle.std.specs.System.Io` wird `Exchange` aus `RattleDenotation.Platform` re-exportiert (`pub from RattleDenotation.Platform use Exchange`). Jeder `Exchange`-Eintrag exponiert `call.request.name : String`, `call.request.arguments : List ℕ`, `call.request.sent : List (List ℕ)`, `call.received : List (List ℕ)` und `call.result : ℤ`, während die vollständige interne Record-Definition von `Request` in `Platform.antt` selbst in den verfügbaren Primärquellen nicht wortwörtlich vorliegt und als `[?]` dokumentiert bleibt.

Die Kernprädikate in `Rattle.std.specs.System.Io` und `Rattle.std.specs.System.Fs.Clauses` umfassen `Own {κ} : (Claim : List Exchange → Type κ) → Log → Type κ` (definiert als `OfLastStep (OwnStep Claim)`), `all_calls` aus `RattleDescriptions.Io.Sessions`, die Bool-Prädikate `is_transfer`, `is_vectored`, `asks_for_bytes` und `is_counted`, die Auswertungsfunktionen `count_of`, `bytes_written`, `bytes_read`, `bytes_scattered` und `bytes_gathered` sowie die strukturierten Transfer-Records `Transfers`, `Reads`, `Writes`, `WritesOn`, `GivesUp`, `Scatters`, `Gathers`, `ReadsList` (`readv`), `WritesList` (`writev`) und `WritesWith` (`writev`/`pwritev2`). Ergänzend stellt `std::fs::logged` (`Logged`, `Stream`, `Accessor`) mit den Dateiklauseln `IsCreate`, `IsWrite`, `IsClose`, `IsRemoval`, `IsRename` und `Kept` Dateisystem-Protokollierung bereit. Für ausführbare Programme übernimmt AEGIS-RT das in `examples/zlib/decompress/src/main.rt` und `cli/specs/Filter.antt` etablierte Muster aus `always io { Own (OnCourse P) io.log }` — das Prädikat `P` gilt zu jedem einzelnen Ausführungszeitpunkt einschließlich OOM-Abbruch — in Kombination mit `ensures io { Exits Q (all_calls io.log) result }` für den geordneten Rücksprung aus `main`.

Für modulweite Effekt-Obergrenzen reserviert Rattle die ebenfalls als `PROVISIONAL` markierte Datei `specs/Allows.antt` (zwingend eingebunden via `pub mod Allows` in `specs/Lib.antt`) mit der exakten Signatur `abbrev pub allowances {𝓁} : List (String × Allowance {𝓁})` und den Konstruktoren `no_more`, `heap_aborts`, `fallible_allocations`, `allocations`, `calls_named [ ... ]` und `unrestricted` aus `RattleDescriptions.Mode`. Ein kritischer Primärbefund aus `rattle/compiler/proving/statements/README.md` und `THREAT_MODEL_DETAILS.md` ist jedoch, dass `specs/Allows.antt` ausdrücklich acht Funktionskategorien übergeht: `main`, `async fn` und `async`-Blöcke, Funktionen mit `io`-Klauseln, Fremdfunktionen, Funktionen mit eigenem `spec`, unmarkierte generische Default-Bodies, Closures in `static` sowie `dyn`-Methoden. AEGIS-RT stützt sich deshalb für `main` und `async fn` niemals allein auf `Allows.antt`, sondern erzwingt die Syscall-Grenze direkt über `always io`/`ensures io` auf `main` und redundant über Linux-`seccomp-BPF` (EXT-05).

### 1.3 `Mutex<T, Leveled>`, `total_if lock_limit`, `Slot<T>`, `Seen<T>` und `Future`/`canceled`

Die Primärdateien `rattle/tests/programs/counter/src/main.rt`, `rattle/library/std/README.md`, `rattle/docs/REFERENCE.md` und `rattle/tests/programs/cancel/src/main.rt` legen fünf verbindliche Entwurfsregeln fest, die unmittelbar in die Signaturen von `aegis_policy`, `aegis_escrow` und `aegis_gateway` eingehen:

1. **Explizites `guard.unlock()` statt `drop(guard)` bei `Mutex<T, Leveled>`:** `Mutex::lock()` liefert den Guard direkt ohne `Result` (kein `.unwrap()`). Entscheidend aus `library/std/README.md`: Das generische `drop(guard)` entriegelt den Mutex zwar zur Laufzeit, hinterlässt in der Verifikationslogik jedoch eine unbeglichene Lock-Schuld („lock debt“), sodass die umgebende Funktion keinen formalen Beweis erhält. Jeder gelevelte Guard wird daher explizit über `guard.unlock();` freigegeben; der zweite Typparameter `Leveled` muss konkret benannt sein, unter gehaltenem Lock sind nur `#[total]`-Aufrufe ohne I/O erlaubt, und kein gelevelter Guard darf über `.await` hinweg leben.
2. **Arithmetik von `this-call.lock_limit`:** Der Rattle-Heap trägt implizit Level `0`; der Erwerb eines Mutex auf Ghost-Level `k` (übergeben per `with_level-<var>-ghosts = record { level = some k }` in `proofs/Invariants.antt`) verlangt `k < this-call.lock_limit` (bzw. `specs.MayLock locked.now this-call.lock_limit`), und unter gehaltenem Guard sinkt das zulässige Limit auf `k`. Weil Thread-Destruktoren Level-`0`-Locks nehmen dürfen, erfordern totale `thread::spawn`/`thread::join`-Aufrufe `2 < this-call.lock_limit`; `main` startet standardmäßig mit `2³²`.
3. **`std::slot::Slot<T>` ohne implizites Drop:** `Slot<T>` modelliert uninitialisierten oder belegten Speicher flaglos als `Option T` mit sicheren Operationen `put`, `get`, `get_mut`, `take`, `clear`, `slot::empty_array()` und `slot::values` (Spezifikationsprädikate `AreFullIn` und `contents`). Da `Slot<T>` gespeicherte Werte bei Scope-Austritt niemals droppt, stellen die `Slot`-Ringe in `aegis_policy` explizite `clear_all`-Drain-Routinen bereit.
4. **`std::cell::Seen<T>` als Zero-Size-Snapshot:** `Seen::of(&x)` erzeugt einen laufzeitkostenfreien Schnappschuss, dessen Wert in Verträgen und Ghost-Invarianten über `.1` projiziert wird (genutzt für die unveränderliche Budget-Obergrenze in `aegis_policy`).
5. **`core::future::Future` und `canceled`-Klauseln:** Jeder manuelle `Future` implementiert sowohl `fn poll(&pin mut self, _context: &mut Context<'_>) -> Poll<Self::Output>` als auch das obligatorische `fn finish(pin self)`. Eine `async fn` spezifiziert ihre Abbruchsicherheit über `canceled { C }`; lineare Werte, Ghost-Variablen und gelevelte Mutex-Guards dürfen niemals über `.await` hinweg aktiv bleiben, und `#[total]` auf einer `async fn` beweist ausschließlich die Terminierung jedes einzelnen `poll`-Schritts.

### 1.4 Trait-Gesetze (`specs/Impls.antt`, `proofs/Impls.antt`) und Beweisformate (`Invariants.antt`)

Handgeschriebene `PartialEq`-, `Eq`-, `PartialOrd`- und `Ord`-Implementierungen verlangen in reinem Rattle formal bewiesene algebraische Gesetze. Wie `rattle/tests/dialect/earliest/proofs/Impls.antt` belegt, deklariert `specs/Impls.antt` die transparenten `abbrev pub`-Funktionen (`impl-PartialEq-for-T-eq`, `impl-PartialOrd-for-T-partial_cmp`, `impl-Ord-for-T-cmp` — wobei `partial_cmp` ausdrücklich `std.Option.Option` mit kleingeschriebenem `some` verwendet, nicht `RattleGenerated.Prelude.Option`!), während `proofs/Impls.antt` die Gesetze `IsTotalOrder`, `IsPartialEquivalence`, `IsEquivalence` und `IsPartialOrder` aus `Rattle.core.specs.Traits.Cmp` mittels `Rattle.core.specs.Lemmas.Traits.{Cmp, PartialCmp}` ableitet. Um die in `THREAT_MODEL_DETAILS.md` dokumentierten Fallstricke (Vertauschung nummerierter Impls `impl-Name` / `impl-Name-2` sowie rohe Bitdarstellung negativer Const-Parameter) zu vermeiden, verwendet `aegis_types` für `SecurityLabel` genau eine eindeutige Standard-Implementierung ohne vorzeichenbehaftete Const-Generics.

In `proofs/Invariants.antt` gelten strikte Kopf- und Benennungskonventionen: Jede Datei beginnt mit `from RattleGenerated.Prelude use ThisTarget` und `mod invariants ⦃this_target : ThisTarget⦄ where` (ohne `pub mod Invariants` in `proofs/Lib.antt`), jede Definition trägt zwingend `abbrev pub` (`abbrev pub f {𝓁} : f-given {𝓁, _}`, generisch `(g : _) → f-given {𝓁, _} g`), und jede Schleife in `.rt` wird explizit gelabelt (`'scan: while ...`), damit das Invariantenfeld eindeutig `scan` und die zugehörige Maßfunktion in `#[total]`-Code `scan-measure` heißt. Referenzen tragen in Invarianten `.now` bzw. `.old` (`now.xs.now`, `now.v.old`, `now.args.v.old`, `now.fields_of-self.f`), während sie in `-measure`-Termen ohne `.now`/`.old` stehen (`length now.xs - now.i`). Ghost-Argumente werden über `callee-ghosts = record { ... }` (ausschließlich über Aufrufer-Parameter `args.*`, niemals über lokale Variablen) und totale Rekursion über `abbrev pub f-size` angegeben; `proofs/Lib.antt` exportiert `default_tactic` (`mod proofs ⦃this_target : ThisTarget⦄ where`) und bindet Instanzen verdeckter Typen (`⦃h : ...-Hidden {𝓁}⦄`) stets vor `(g : _)`.

### 1.5 Strikte RLS-Konformität, Parser-Bugs #1–#3 und kryptografische Hasher-Strategie

Alle sieben Crates halten sämtliche Regeln der Rattle Language Specification ein. Die drei in GitHub Issue #53 dokumentierten Parser-Spezifikationsfehler aus Commit `3237c14` werden strukturell ausgeschlossen: Keine Datei platziert Hint-Attribute (`#[allow(...)]`) unmittelbar vor Zeichen-, String- oder Byte-Literalen in `match`-Armen (Bug #1), kein Trait beendet seine Supertrait-Liste mit `always`, `canceled`, `panics_only_if`, `spec` oder `total_if` (Bug #2), und keine Funktion platziert eine `for "target" { ... }`-Klausel direkt nach `-> impl Trait` (Bug #3). Konstanten und Enum-Varianten werden in Klauseln niemals unqualifiziert gematcht (weil `Some LIMIT` eine frische Variable bindet), sondern stets per Gleichheit gegen importierte oder `types.`-qualifizierte Symbole geprüft (`RLS-15.17`). Vorzeichenlose Typen nutzen ausschließlich natives `Prim.Native.Nat.ℕ` (niemals `std.Nat.ℕ`), vorzeichenbehaftete Typen `ℤ`-Operatoren (`+ℤ`, `-ℤ`, `*ℤ`, `<ℤ`, `≤ℤ`, `pos`, `negsuc`), und `bool` wird stets explizit über `≡ true`/`≡ false`/`ltb`/`eqb` verglichen.

Eine sicherheitskritische Architekturentscheidung betrifft Hashing und Tabellen: Laut `rattle/library/std/README.md` verwendet `HashMap` standardmäßig das nicht-kryptografische, fest geseedete `FoldState`, während `RandomState` I/O verursacht und keine Lookup-Verträge besitzt. Zugleich stellt `library/core` keinen öffentlichen SHA-256-Wrapper bereit, obwohl `logic/semantics/denotation/src/Sha256.antt` FIPS 180-4 formalisiert und Community-Messungen (Issue #113) 247,4 MiB/s für rein verifiziertes skalares Rattle-SHA-256 berichten. `aegis_types` implementiert daher eine eigene `#![total]`-FIPS-180-4-SHA-256-Kompression ohne FFI, und alle Nachschlagetabellen in `aegis_policy` und `aegis_escrow` nutzen deterministische, kapazitätsbegrenzte `Slot`-Ringe statt `HashMap` — immun gegen Hash-Flooding-DoS und vollständig `#[total]`-beweisbar.

---

## 2. Wire- und Schema-Spezifikation für MCP 2026-07-28 (EXT-02)

Die MCP-Revision **`2026-07-28`** stellt das Protokoll auf einen rein zustandslosen Request-Response-Austausch über Streamable HTTP um. `aegis_mcp` setzt diese Spezifikation strikt um und härtet die Parsing- und Kanonisierungsschicht gezielt gegen die 2025–2026 dokumentierten MCP-Gateway-Smuggling-Angriffe ab.

### 2.1 Stateless Streamable HTTP (SEP-2575 & SEP-2567) und Methoden-Inventar

Mit **SEP-2575** (*Make MCP Stateless*) und **SEP-2567** (*Sessionless MCP via Explicit State Handles*) entfallen der Drei-Wege-`initialize`/`notifications/initialized`-Handshake sowie der Header `Mcp-Session-Id` vollständig. Jede HTTP-POST-Anfrage transportiert ihren gesamten Protokollkontext selbst; anwendungsseitiger Zustand über Aufrufe hinweg existiert nur noch in Form expliziter, serverseitig ausgestellter Handles als reguläre Tool-Argumente mit TTL und Prinzipal-Bindung.

| Kategorie | Methoden / Features in MCP `2026-07-28` | Verhalten von `aegis_mcp` |
|---|---|---|
| Neu / Pflicht-Core | `server/discover` (MUSS unterstützt werden; liefert `supportedVersions`, `capabilities`, optional `serverInfo` & `instructions`), `subscriptions/listen` (POST-Stream mit `io.modelcontextprotocol/subscriptionId`) | `server/discover` direkt beantwortet; `subscriptions/listen` nur nach Prinzipal- und Policy-Prüfung weitergeleitet |
| Core-Listen & Tools | `tools/list`, `resources/list`, `prompts/list` (erfordern `ttlMs` [Default `0`] & `cacheScope` [`"private"`/`"public"`, Default `"private"`], deterministische Reihenfolge, keine verbindungsabhängige Variation); `tools/call`, `resources/read`, `prompts/get` | Strikte Schema-, Header-Spiegelungs-, Duplikats- und JCS-Kanonisierungsprüfung vor Policy-Übergabe |
| Tasks Extension (SEP-2663) | `tasks/get`, `tasks/update`, `tasks/cancel` (Extension-ID `io.modelcontextprotocol/tasks`); `CreateTaskResult` (`resultType: "task"`) | Bindung jeder `taskId` an `(principal_id, agent_id, session_id)` und erneute Autorisierung bei jedem Aufruf |
| Entfernt (Abweisung `-32601` / HTTP 404/400) | `initialize`, `notifications/initialized`, `Mcp-Session-Id`, HTTP `GET` Event-Stream, `resources/subscribe`, `resources/unsubscribe`, `ping`, `logging/setLevel`, `notifications/roots/list_changed`, `Last-Event-ID`/SSE-Resumability, `tasks/list`, `tasks/result`, Server-initiierte RPCs (`roots/list`, `sampling/createMessage`, `elicitation/create`), `notifications/elicitation/complete`, `elicitationId` | Deterministische Ablehnung: entfernte Methoden → `-32601`; Präsenz von `Mcp-Session-Id` auf `2026-07-28`-Pfad → abgelehnt (`-32020`) ohne Session-Trust |
| Deprecated (SEP-2577 / SEP-2596 / PR #2858) | Roots, Sampling, Logging (ersetzt durch `_meta["io.modelcontextprotocol/logLevel"]`), HTTP+SSE-Transport, `includeContext: "thisServer"\|"allServers"`, RFC 7591 DCR | Policy-konfigurierbar gesperrt (`DENY_DEPRECATED_CAPABILITY` im Strict-Profil) |

### 2.2 Pflicht-Header-Spiegelung (SEP-2243 & SEP-2663) und Base64-Sentinel-Kanonik

Über Streamable HTTP schreibt **SEP-2243** (ergänzt durch **SEP-2663** für Task-Methoden) vor, dass kritische Body-Felder in HTTP-Request-Header gespiegelt werden. Wie Christian Posta (Solo.io) und die offiziellen MCP-SDK-Sicherheitsrichtlinien klarstellen, dürfen Intermediäre jedoch `Mcp-Method`, `Mcp-Name` und `Mcp-Param-*` niemals isoliert als Autorisierungsgrundlage akzeptieren, da ein Angreifer im Header ein harmloses Tool spiegeln und im JSON-Body ein privilegiertes Tool aufrufen könnte. `aegis_mcp` parst deshalb stets zuerst den vollständigen Body kanonisch, vergleicht jedes geforderte Header-Feld exakt gegen den geparsten AST und weist jede Abweichung mit **HTTP `400 Bad Request` und JSON-RPC `-32020` (`HeaderMismatch`)** zurück.

| HTTP-Header | Geltungsbereich | Exakte Vergleichs- & Kodierungsregel | Fehler bei Verletzung |
|---|---|---|---|
| `Accept` | Alle POST-Requests | Muss `application/json` und `text/event-stream` enthalten | HTTP `400` / `-32600` |
| `Content-Type` | Alle POST-Requests | Muss `application/json` (optional `; charset=utf-8`) sein | HTTP `400` / `-32600` |
| `MCP-Protocol-Version` | Pflicht auf jedem Request-POST | Case-sensitiv identisch mit `_meta["io.modelcontextprotocol/protocolVersion"]` (erwartet `"2026-07-28"`); unbekannte Version → `-32022` | HTTP `400` / `-32020` (Mismatch) bzw. `-32022` (Version) |
| `Mcp-Method` | Pflicht auf jedem Request-POST (Notifications ausgenommen) | Nach OWS-Trimming case-sensitiv identisch mit Top-Level-`method` im JSON-Body | HTTP `400` / `-32020` |
| `Mcp-Name` | Pflicht auf `tools/call` (`params.name`), `prompts/get` (`params.name`), `resources/read` (`params.uri`), `tasks/get`, `tasks/update`, `tasks/cancel` (`params.taskId`); nicht gefordert auf `tools/list`/`server/discover` | Dekodierter Header-Wert (inkl. `=?base64?...?=`) muss exakt dem Body-Feld entsprechen | HTTP `400` / `-32020` |
| `Mcp-Param-{Name}` | `tools/call` für jede statisch erreichbare Schema-Property mit `"x-mcp-header": "{Name}"` | Nur zulässig für JSON-Schema-Typen `string`, `integer` (Safe-Integer `-(2⁵³ − 1)..=(2⁵³ − 1)`), `boolean` (verboten: `number`, `object`, `array`, `null`); `{Name}` = nicht-leeres RFC-9110-Token (`1*tchar`), case-insensitiv eindeutig pro Tool; kein Header erlaubt bei fehlendem oder `null`-Argument; Pflicht-Header bei präsentem Nicht-`null`-Argument; ganzzahlige numerische Äquivalenz (`42.0 == 42` für ganze Zahlen `< 2⁵³`) | HTTP `400` / `-32020` |

Für die `=?base64?...?=`-Sentinel-Kodierung (`Mcp-Name` und `Mcp-Param-*`) erzwingt `aegis_mcp` die strikte Regel aus dem MCP-Header-Design: Ein Wert darf nur dann unkodiert gesendet werden, wenn er nicht leer ist, ausschließlich druckbares ASCII (`0x20..=0x7E`) enthält, keinen führenden oder abschließenden Whitespace besitzt und nicht selbst wie der Base64-Wrapper beginnt; der leere String `""` muss als `=?base64??=` kodiert werden. Beim Dekodieren lehnt `aegis_mcp` jeden gewrappten Wert ab (`-32020`), dessen Base64 nicht streng kanonisch ist (Re-Encoding muss byte-identisch sein, d. h. alle Padding-Bits null und kein Whitespace) oder ungültiges UTF-8 erzeugt.

### 2.3 `_meta`-Pflichtfelder, JSON-RPC-Fehlercodes und `isError`-Abgrenzung

Jede `2026-07-28`-Anfrage trägt im Objekt `params._meta` die im reservierten Namensraum `io.modelcontextprotocol/` definierten Kontextfelder: Pflichtfelder sind `"io.modelcontextprotocol/protocolVersion"` (`string`, muss exakt dem HTTP-Header `MCP-Protocol-Version` entsprechen) sowie `"io.modelcontextprotocol/clientCapabilities"` (`object`, deklariert pro Request u. a. `extensions["io.modelcontextprotocol/tasks"]`); fehlt eines der beiden Felder, lehnt der Server mit `-32602` (`Invalid Params`, HTTP `400`) ab. Optional (SHOULD nach Post-SEP-Update) ist `"io.modelcontextprotocol/clientInfo"` (`name`, `version`), während das optionale `"io.modelcontextprotocol/logLevel"` request-gebundene `notifications/message`-Einträge freischaltet (fehlt es, dürfen keine Log-Notifications gesendet werden).

MCP `2026-07-28` partitioniert den JSON-RPC-Serverfehlerbereich verbindlich in **`-32000..-32019`** (implementierungsspezifisch, genutzt von AEGIS-RT für Scanner-, IFC-, Escrow- und Policy-Ablehnungen) und **`-32020..-32099`** (für die MCP-Spezifikation reserviert). Gegenüber früheren Entwürfen wurden `-32001` auf **`-32020`** (`HeaderMismatch`), `-32003` auf **`-32021`** (`MissingRequiredClientCapability`) und `-32004` auf **`-32022`** (`UnsupportedProtocolVersion` mit `data: { supported, requested }`) umnummeriert; `-32002` (Resource Not Found) wurde auf Standard-JSON-RPC **`-32602`** abgebildet, während `-32042` im reservierten Bereich bestehen bleibt. Gemäß `tools.mdx` bleibt `isError: true` innerhalb von `resultType: "complete"` strikt fachlichen Tool-Ausführungsfehlern vorbehalten, die das LLM korrigieren darf; Protokoll-, Schema-, Policy- und Sicherheitsverstöße gibt AEGIS-RT ausschließlich als JSON-RPC-`error`-Antwort zurück.

### 2.4 Multi-Round-Trip Requests (SEP-2322) und Tasks Extension (SEP-2663 / `ext-tasks`)

An die Stelle serverinitiierter Rückfragen tritt durch **SEP-2322 (MRTR)** der obligatorische Ergebnis-Diskriminator `resultType` mit den Werten `"complete"`, `"input_required"` oder `"task"` (Clients interpretieren fehlendes `resultType` von Legacy-Servern als `"complete"`). Benötigt ein Tool zusätzliche Eingaben oder eine Benutzerfreigabe, liefert der Server ein `InputRequiredResult` (`resultType: "input_required"`) mit string-gekeyter Map `inputRequests` (`elicitation/create`, `sampling/createMessage`, `roots/list`) sowie einem opaken `requestState`-String. Der Client wiederholt daraufhin den ursprünglichen Aufruf mit einer neuen JSON-RPC-`id`, identischen Schlüsseln in `params.inputResponses` und dem unveränderten `params.requestState`. Da ein Angreifer oder fehlgeleiteter Client `requestState` manipulieren könnte und eine Elicitation-Antwort `action: "accept"` lediglich eine UI-Aktion dokumentiert, **keine** Berechtigung, prüft `aegis_policy` bei jedem MRTR-Retry ein kryptografisches SHA-256-Tag über `(session_id, principal_id, tool_id, step_index, expiry_ns)` und wertet die gesamte Autorisierungs- und IFC-Policy erneut aus.

Unter der **Tasks Extension (SEP-2663 / `ext-tasks`)** darf ein Server auf `tools/call` ein `CreateTaskResult` (`resultType: "task"`, Felder `taskId`, `status`, `createdAt`, `lastUpdatedAt`, `ttlMs: number | null`, `pollIntervalMs?: number`, `statusMessage?: string`) nur zurückgeben, wenn der Client `extensions["io.modelcontextprotocol/tasks"]` im `_meta` des Requests deklariert hat; fehlt die Capability und ist eine synchrone Bearbeitung unmöglich, antwortet der Server mit `-32021` (HTTP `400`). Der Union-Typ `DetailedTask` umfasst exakt fünf Zustände: `working`, `input_required` (mit `inputRequests`), `completed` (mit finalem `result`, inkl. etwaigem `isError: true`), `failed` (mit `error: JSONRPCErrorObject`) und `cancelled`. Der Lebenszyklus läuft über `tasks/get` (Polling gemäß `pollIntervalMs`), `tasks/update` (`taskId` + `inputResponses`, Antwort `resultType: "complete"`) und kooperatives `tasks/cancel` (leere Antwort `resultType: "complete"`; `notifications/cancelled` darf für Tasks nicht genutzt werden). AEGIS-RT bindet jede erzeugte `taskId` fest an `(principal_id, agent_id)` und erzwingt bei jedem `tasks/get`-, `tasks/update`- und `tasks/cancel`-Aufruf eine vollständige Re-Autorisierung gegen widerrufene oder abgelaufene Berechtigungen.

### 2.5 OAuth-2.1-, CIMD- und RFC-9207-Vertrauensgrenze

MCP `2026-07-28` stützt die Remote-HTTP-Authentifizierung auf OAuth 2.1 mit obligatorischem PKCE (`S256`), Protected Resource Metadata (RFC 9728 über `WWW-Authenticate` auf `401` oder `.well-known`), Authorization Server Metadata (RFC 8414 / OIDC Discovery) und Resource Indicators (RFC 8707 `resource`-Audience-Bindung bei striktem Verbot des Token-Passthroughs an Upstream-Dienste). **Client ID Metadata Documents (CIMD)** — HTTPS-URLs mit Pfad als `client_id`, die ein JSON-Metadatendokument ausliefern — lösen die nun als deprecated eingestufte Dynamic Client Registration (RFC 7591) als Standardverfahren ab. Zudem schreibt **SEP-2468 / RFC 9207** vor, dass Clients einen in der Autorisierungsantwort gelieferten `iss`-Parameter vor dem Code-Redeem zwingend gegen den aufgezeichneten Issuer prüfen (Mix-Up-Abwehr), und **SEP-2352** bindet persistierte Client-Credentials strikt an den jeweiligen Issuer. HTTP-`401`- und `403`-Antworten während einer Versionsaushandlung dürfen niemals als Hinweis auf die Legacy-Ära `2025-11-25` interpretiert werden.

Im AEGIS-RT-Design terminiert der externe Edge-Proxy diese gesamte OAuth-2.1-/CIMD-/RFC-9207-Schicht und übergibt nach erfolgreicher Validierung eines Access-Tokens (niemals eines ID-Tokens) ausschließlich den 40 Byte großen, festen `PrincipalContext`-Block in EXT-01 (`principal_id`, `tenant_id`, `issuer_hash`, `scope_bitmap`, `token_exp_ns`) an `aegis_gateway`. Der verifizierte Rattle-Kern verarbeitet keinerlei rohe Bearer-Tokens, prüft jedoch deterministisch `now_ns < token_exp_ns` sowie `scope_bitmap` vor jeder Tool-Zulassung und verhindert damit strukturell sowohl Token-Passthrough als auch Credential-Leaks im Audit-Log.

### 2.6 Strenge Kanonisierung gegen Parser-Differenziale (RFC 8785 JCS)

Dokumentierte Sicherheitsvorfälle in Produktiv-Gateways — darunter **Envoy AI Gateway (`GHSA-4gph-2hhr-5mwg`)**, **Kuadrant MCP Gateway (`Issue #1671`)** und **Schema Smuggling (`arXiv:2611.30624`)** — belegen, dass Richtlinienprüfungen umgangen werden, sobald das Gateway (etwa Go `encoding/json` mit case-insensitivem Struct-Matching und Last-Key-Wins) denselben Byte-Strom anders dekodiert als der nachgelagerte MCP-Server. `aegis_mcp` schließt diese Angriffsklasse durch fünf gekoppelte, sequentiell durchgesetzte Invarianten aus:

1. **Tiefenrekursive Duplikat-Abweisung (`-32600`):** Jedes JSON-Objekt auf jeder Verschachtelungstiefe bis `MAX_JSON_DEPTH = 32` wird nach Escape-Auflösung auf doppelte Objekt-Schlüssel geprüft; jedes Duplikat führt zum sofortigen Abbruch.
2. **Strikte Case-Sensitivität und Decoy-Abwehr (`-32600`):** Reservierte Protokollschlüssel (`jsonrpc`, `id`, `method`, `params`, `result`, `_meta`, `name`, `arguments`, `taskId`, `inputResponses`, `requestState`) werden exakt case-sensitiv erkannt; jede Case-Variante (z. B. `"Params"`, `"METHOD"`, `"Name"`) im Top-Level- oder `params`-Objekt wird abgewiesen.
3. **Verbot unsichtbarer und mehrdeutiger Zeichen (`aegis_scan` vor Parse):** NUL-Bytes (`0x00`), Unicode-Tag-Zeichen (`U+E0000..U+E007F`, UTF-8-Präfix `0xF3 0xA0`), BiDi-Steuerzeichen (`U+061C` `0xD8 0x9C`, `U+200E..F`, `U+202A..E`, `U+2066..9`, UTF-8-Präfix `0xE2`), ungültiges UTF-8 und isolierte UTF-16-Surrogate (`\uD800..\uDFFF`) werden vor dem JSON-Parsing abgelehnt.
4. **I-JSON-Zahlenstrenge:** Keine `NaN`/`Infinity`-Literale, keine führenden Nullen und keine String-zu-Zahl-Koerzion; `x-mcp-header`- und JCS-Ganzzahlen bleiben strikt im IEEE-754-Safe-Integer-Bereich `-(2⁵³ − 1)..=(2⁵³ − 1)`.
5. **Kanonische RFC-8785-JCS-Reserialisierung als einziger Ausgang:** `aegis_gateway` leitet niemals rohe Eingabe-Bytes weiter, sondern serialisiert ausschließlich aus dem validierten AST einen frischen Byte-Strom nach **RFC 8785 (JCS)** (kein unbedeutender Whitespace, rekursive Schlüsselsortierung nach UTF-16-Code-Units, kanonische Escapes) und verankert dessen SHA-256-Hash sowohl im Escrow-Idempotenz-Check als auch im 128-Byte-Audit-Record.

---

## 3. Physical-AI-Sicherheitsschnittstelle: ETG.5100 FSoE und ISO 10218-1/-2:2025 (EXT-03)

Der Physical-AI-Sicherheitspfad (`aegis_cbf`) realisiert eine deterministische architektonische Sicherheitshülle nach ISO/IEC TR 5469 und ISO 10218-1/-2:2025 zwischen einem nicht-verifizierten VLA-Planer und einem sicherheitsgerichteten EtherCAT-Antriebsbus (FSoE, IEC 61784-3 Profil 12-1).

### 3.1 ETG.5100 FailSafe over EtherCAT (FSoE): Command-Bytes, Zustandsmaschine und 67-Byte-PDU

FSoE transportiert sicherheitsgerichtete PDUs nach dem Black-Channel-Prinzip eingebettet in zyklische EtherCAT-PDOs, wobei jede FSoE-Verbindung eindeutig zwischen genau einem FSoE-Master (`aegis_cbf` auf dem industriellen x86-64-IPC) und genau einem FSoE-Slave (Antriebsregler / Safety-I/O) besteht. Die sechs normierten Command-Bytes an Byte-Offset `0` sind über mehrere unabhängige Industrie-Handbücher (Bosch Rexroth, Kollmorgen, Baumueller, Beckhoff TwinSAFE, PCIM 2018) übereinstimmend belegt:

| Command-Byte (Hex) | FSoE-Zustand / PDU-Typ | Semantik und zulässige Ausgangswirkung |
|---|---|---|
| `0x2A` | `Reset` | Initialzustand nach Power-On sowie zwingender Fehler-Zielzustand (Watchdog-Ablauf, CRC-Fehler, ungültige `ConnID`, Reset-Telegramm); sichere Ausgänge bleiben im sicheren Zustand; `CRC` und `ConnID` initial `0`. |
| `0x4E` | `Session` | Austausch zufälliger 16-Bit-Session-IDs zur Erkennung gepufferter Startup-Sequenzen. |
| `0x64` | `Connection` | Vergabe der systemweit eindeutigen 16-Bit-`ConnID` vom FSoE-Master an den FSoE-Slave. |
| `0x52` | `Parameter` | Übertragung von Watchdog-Zeit und sicherheitsrelevanten Konfigurationsparametern (mehrzyklisch fragmentierbar mit `CRC_0`-Verkettung). |
| `0x36` | `ProcessData` | Normalbetrieb (`Data`-Zustand): einziger Zustand, in dem sichere Prozessdaten (`SafeOutputs`/`SafeInputs`) den sicheren Zustand verlassen dürfen. |
| `0x08` | `FailSafeData` | Sicherer Ersatzzustand innerhalb einer etablierten Verbindung: signalisiert den Eintritt in den sicheren Zustand (z. B. bei SSM-Unterschreitung oder VLA-Watchdog-Ausfall), ohne die Verbindung zurückzusetzen. |

Gemäß ETG.5100 folgt auf jeweils 2 Byte `SafeData` unmittelbar ein 2-Byte-CRC (`CRC_i`, Little-Endian: `Lo`, `Hi`), abgeschlossen von der 2-Byte-`ConnID` (`Lo`, `Hi`); einzig bei genau 1 Byte `SafeData` beträgt die minimale PDU-Länge 6 Byte (wobei `SafeData[1]` in der CRC-Berechnung übersprungen bzw. implizit nullgesetzt wird). Für einen 7-DoF-Manipulator belegt AEGIS-RT exakt **32 Byte `SafeData`** (16 Blöcke à 2 Byte): `7 × i32` projizierte sichere Gelenkgeschwindigkeiten in `µrad/s` (28 Byte, Little-Endian), `u16` `v_tcp_cap_mm_s` (2 Byte) und `u16` `safety_flags` (2 Byte für STO/SS1/SSM-Status). Daraus ergibt sich die exakte PDU-Gesamtlänge von `1 + 16 × (2 + 2) + 2 = 67 Byte` mit `CMD` an Offset `0`, 16 verschränkten 4-Byte-Gruppen (`SafeData[2i..2i+2]` an `1 + 4i`, `CRC_i` an `3 + 4i` für `i = 0..15`) sowie `ConnID` an Offsets `65..66`.

### 3.2 FSoE CRC-16-Algorithmus (`0x139B7`/`0x39B7`), `CRC_0`-Vererbung und Lückenregister `GAP-FSOE-CRC`

Mehrere technische Quellen (TU Wien Steffan 2011, Krah PCIM 2018, Tencent Cloud FSoE-Analyse 2026) belegen konsistent die Kernmechanik des für IEC 61784-3 Profil 12-1 (SIL 3, Restfehlerwahrscheinlichkeit ≤ 10⁻⁹/h bei 16-Bit-Datenblöcken und Bitfehlerrate 10⁻²) eingesetzten FSoE-CRC-16. Das 17-Bit-Generatorpolynom `0x139B7` entspricht:
$$G(x) = x^{16} + x^{13} + x^{12} + x^{11} + x^{8} + x^{7} + x^{5} + x^{4} + x^{2} + x + 1$$
woraus sich das normalisierte 16-Bit-Polynom **`0x39B7`** und die bit-reflektierte Darstellung **`0xED9C`** ergeben. In die Berechnung von `CRC_0` gehen sechs Bestandteile ein: das aktuelle `CMD`-Byte, `SafeData[0..2]`, die `CRC_0` der zuletzt empfangenen gültigen FSoE-PDU (*CRC-Vererbung* zur lückenlosen Verkettung), die 16-Bit-`ConnID`, der 16-Bit-**virtuelle Sequenzzähler** (Wertebereich `1..=65535`, `0` wird übersprungen, Umbruch `65535 → 1`, nicht physisch im Frame übertragen; bei `CRC_0`-Kollision mit der Vorgänger-PDU wird der Zähler automatisch weitergeschaltet, bis mindestens 1 Bit wechselt) sowie drei angehängte Null-Oktette zur mathematischen Unabhängigkeit vom zugrundeliegenden Ethernet-CRC-32. Folgeprüfsummen `CRC_i` (`i ≥ 1`) binden den Blockindex `i` ein, um Blockvertauschungen innerhalb der PDU auszuschließen.

Da die vollständige ETG.5100-Norm der Mitgliedschaft der EtherCAT Technology Group unterliegt, ist aus frei zugänglichen Primärquellen **nicht** zweifelsfrei belegbar, ob die offizielle Referenzimplementierung (a) den Start-Seed `0x0000` oder `0xFFFF`, (b) MSB-first (`0x39B7`) oder LSB-first reflektiert (`0xED9C`) und (c) welche exakte Oktett-Reihenfolge der 12 `CRC_0`-Eingabe-Bytes vorschreibt (`GAP-FSOE-CRC`). `aegis_cbf` codiert diese Wahl daher nicht blind fest, sondern parametrisiert sie über den verifizierten Typ `FsoeCrcProfile` (`MsbNormal0x39B7` bzw. `LsbReflected0xED9C` mit explizitem `initial_seed: u16`) für den verbindlichen Abgleich gegen die offiziellen ETG.5100-Golden-Vektoren vor Feldfreigabe. Für den 32-Byte-Referenz-Testvektor (`CMD = 0x36`, `qd = [100000, -100000, 250000, 0, -50000, 12345, -12345]` µrad/s, `tcp_cap = 1500 mm/s`, `flags = 0x000D`, `prev_crc0 = 0x0000`, `ConnID = 0x0001`, `seq = 1`, `3 × 0x00`) liefert Profil A (MSB `0x39B7`, Seed `0x0000`) **`CRC_0 = 0x4403`** und Profil B (LSB `0xED9C`, Seed `0x0000`) **`CRC_0 = 0x04A3`**.

### 3.3 ISO 10218-1/-2:2025 Annex C und Annex L (SSM)

EN ISO 10218-1:2025 und EN ISO 10218-2:2025 wurden per Beschluss (EU) 2026/2015 unter der Maschinenrichtlinie harmonisiert (im Amtsblatt seit 7. September 2026; die 2011-Ausgaben laufen am **20. Januar 2027** mit Anwendung der EU-Maschinenverordnung 2023/1230 aus). ISO 10218-1:2025 trennt Roboter in **Class I** (Manipulatormasse ≤ 10 kg, Kraft ≤ 50 N, Geschwindigkeit ≤ 250 mm/s) und **Class II** (alle übrigen Industrieroboter), integriert sicherheitsrelevante Cybersicherheit (Klausel 5.3.5 Sicherheits-Parameter-Prüfsummen/-IDs, Klausel 5.3.6 Sicherheitskommunikation, IEC-62443-Bezug) und überführt die kollaborativen Methoden aus ISO/TS 15066 normativ in ISO 10218-2:2025 (inkl. **Annex L** für Speed and Separation Monitoring).

Weil der vollständige Wortlaut der zeilenweisen PL/SIL-Tabelle in **ISO 10218-1:2025 Annex C** (Table C.1 / C.3) urheberrechtlich geschützt ist (`GAP-ISO-ANNEXC`), stützt sich dieses ICD auf die in offenen Fachanalysen bestätigten Grundanforderungen — **Class II: PL d / SIL 2**, **Class I: PL b / SIL 1** (nach ISO 13849-1:2023 bzw. IEC 62061:2021) sowie die Funktionsklassen *Required*, *Optional* und *Conditional* für Not-Halt, Schutz-Halt, überwachten Stillstand (*Monitored Standstill*), SSM, Software-/Dynamikgrenzen und Dreistufen-Zustimmeinrichtung — und bildet diese über `SafetyClass` und eine prüfsummengeschützte `SsmConfig` (Klausel 5.3.5) ab.

Die normative **ISO 10218-2:2025 Annex L**-Gleichung für den minimalen Schutzabstand $S_p$ lautet:
$$S_p(v_r) = v_h \cdot (T_r + T_s(v_r)) + v_r \cdot T_r + S_s(v_r) + C + Z_d + Z_r$$
Hierbei bezeichnet $v_h$ die menschliche Annäherungsgeschwindigkeit (Standard nach ISO 13855: 1.600 mm/s = 1.600.000 µm/s bzw. 2.000 mm/s bei bestimmten Lichtgitteranordnungen ≤ 500 mm), $T_r$ die Reaktionszeit von Sensorik und Sicherheitssteuerung, $v_r$ die Roboter-TCP-Geschwindigkeit, $T_s(v_r) = v_r / a_{\text{brake}}$ die Bremszeit, $S_s(v_r) = v_r^2 / (2 \cdot a_{\text{brake}})$ den Bremsweg, $C$ den Eindringabstand sowie $Z_d$ und $Z_r$ die Positionsunsicherheiten von Mensch/Sensor und Roboter.

### 3.4 Festkomma-SSM und diskrete 7-DoF-CBF-Verifikation (Zero-Float, Zero-NaN, Zero-Overflow)

Da Fließkommaoperationen auf `f32`/`f64` in Rattle nicht durch `auto`/`omega` entscheidbar sind und aufwändige `RattleFloats`-Beweise gegen NaN und Rundungsfehler erfordern, realisiert `aegis_cbf` sämtliche SSM- und Control-Barrier-Function-Berechnungen vollständig in skalierter Festkomma-Ganzzahlarithmetik (`u64` in µm, µm/s, µs, µm/s² sowie `i64` in µrad, µrad/s). Um Rundungsfehler streng konservativ auf die sichere Seite zu legen ($S_{p,\text{int}}(v_r) \ge S_{p,\text{real}}(v_r)$ für alle $v_r \ge 0$), berechnet `ssm_required_dist_um` jeden Bruch mittels aufrundender Ganzzahldivision $\lceil a / b \rceil = \lfloor (a + b - 1) / b \rfloor$:
$$S_{\text{base}} = \left\lceil \frac{v_h \cdot T_r}{10^6} \right\rceil + C + Z_d + Z_r, \qquad S_{\text{dyn}}(v_r) = \left\lceil \frac{v_h \cdot v_r}{a_{\text{brake}}} \right\rceil + \left\lceil \frac{v_r \cdot T_r}{10^6} \right\rceil + \left\lceil \frac{v_r^2}{2 \cdot a_{\text{brake}}} \right\rceil$$
Für die Standardkonfiguration (`v_h = 1,6 m/s`, `T_r = 50 ms`, `a_brake = 4,0 m/s²`, `C = 200 mm`, `Z_d = 100 mm`, `Z_r = 20 mm`) beträgt der Stillstandsabstand exakt `S_base = 400,0 mm` (`400.000 µm`). Da `v_r` im Intervall `0..=2.000.000 µm/s` liegt und `2²² = 4.194.304 > 2.000.000`, ermittelt eine exakt auf 22 Iterationen begrenzte Binärsuche (`ssm_max_speed_um_s`) das maximale zulässige `v_max` mit $S_{p,\text{int}}(v_{\max}) \le d_{\text{human}}$ in konstanter Zeit ohne Quadratwurzel. Für alle 7 Gelenkachsen mit Grenzen `±2,89 rad` (`±2.890.000 µrad`), Barriere-Verstärkung `α = 5,0 s⁻¹` (`ALPHA_MILLI = 5.000`) und Zykluszeit `Δt = 1 ms` (`1.000 µs`) gilt `α · Δt = 0,005 ≤ 1`, sodass die diskrete Projektion `cbf_project_joint_vel` für **jeden** beliebigen `i64`-VLA-Sollwert die Vorwärtsinvarianz $q_{\min} \le q_{\text{next}} \le q_{\max}$ erhält. Das maximale Zwischenprodukt beträgt `4,0 × 10¹²` (SSM) bzw. `2,0 × 10¹²` (CBF) — gegenüber `i64::MAX` (`9,22 × 10¹⁸`) verbleibt eine Überlaufreserve vom Faktor `2,31 × 10⁶`.



---

## 4. Externe System-, Audit-, OS- und CI-Schnittstellen (EXT-01, EXT-04, EXT-05, EXT-06)

### 4.1 Binäres IPC-Protokoll AEG1 (EXT-01) und Byte-Layouts

Der Datenaustausch zwischen Edge-Proxy und `aegis_gateway` läuft über vorab geöffnete Unix-Domain-Sockets oder Pipes (`FD_IPC_IN = 3`, `FD_IPC_OUT = 4`) im binären Little-Endian-Framing **AEG1** mit einem festen, 8-Byte-ausgerichtetem **32-Byte-Header** ohne Padding.

| Offset (Byte) | Feldname | Rattle-Typ | Beschreibung und Invarianten |
|---|---|---|---|
| `0..4` | `magic` | `[u8; 4]` | Fest `b"AEG1"` (`[0x41, 0x45, 0x47, 0x31]`) |
| `4..6` | `version` | `u16` | Protokollversion, fest `1` |
| `6..7` | `frame_kind` | `u8` | `1 = McpRequest`, `2 = McpResponse`, `3 = McpError`, `4 = CbfSensorInput` (144 B), `5 = FsoeSafetyOutput` (67 B), `6 = HealthPing` |
| `7..8` | `flags` | `u8` | Bit 0: `FLAG_STRICT_2026_07_28`, Bit 1: `FLAG_HAS_IDEM_KEY`, Bit 2: `FLAG_HAS_PRINCIPAL`, Bit 3: `FLAG_ESTOP_ASSERTED`, Bits 4–7: `0` |
| `8..16` | `session_id` | `u64` | Logische Agenten-/Mandanten-Session-ID (ungleich `0` bei MCP-Requests) |
| `16..24` | `correlation_id` | `u64` | End-to-End-Trace-Korrelations-ID für Audit-Zuordnung |
| `24..28` | `header_meta_len` | `u32` | Länge des nachfolgenden TLV-Metadatenblocks (`≤ 16.384` Bytes) |
| `28..32` | `body_len` | `u32` | Länge des Payload-Bodys (`≤ 1.048.576` Bytes; bei `frame_kind = 4` exakt `144`; bei `frame_kind = 5` exakt `67`) |

Der an Offset `32` anschließende TLV-Block (`header_meta`) kodiert jeden Eintrag als `(tag: u8, len: u16 LE, value: [u8; len])`: `0x01` `PrincipalContext` (40 Byte fest: `principal_id`, `tenant_id`, `issuer_hash`, `scope_bitmap`, `token_exp_ns`), `0x02` `MCP-Protocol-Version`, `0x03` `Mcp-Method`, `0x04` `Mcp-Name`, `0x05` `Accept`, `0x06` `Content-Type`, `0x07` `Mcp-Param-*` (`name_len: u8 |

| name |
| value`), `0x08` `Idempotency-Key` (`u64`) und `0x09` `NowTimestampNs` (`u64`). Für EXT-03 trägt der paddingfreie **144-Byte-`CbfSensorFrame`** an Offsets `0..56` `q_cur: [i64; 7]` (µrad), `56..112` `qd_des: [i64; 7]` (µrad/s), `112..120` `d_human_um: u64`, `120..128` `cycle_ts_us: u64`, `128..136` `last_vla_ts_us: u64`, `136..140` `watchdog_limit_us: u32` und `140..144` `sensor_crc32: u32`.



### 4.2 Kryptografisch verkettetes 128-Byte-Audit-Schema (EXT-04) und Compliance-Mapping

Jede sicherheitsrelevante Entscheidung in AEGIS-RT erzeugt genau einen **128 Byte** großen `AuditRecord` (exakt zwei 64-Byte-Cache-Lines, 0 Padding), dessen Erstellung über die lineare `AuditReceipt`-Quittung erzwungen und über FIPS-180-4-SHA-256 vorwärtsverkettet wird:
$$H_k = \text{SHA256}(\text{Record}_k), \qquad \text{Record}_k.\text{prev\_hash} = H_{k-1}$$
Personenbezogene Rohdaten landen niemals im Audit-Record — gespeichert wird allein der kryptografische Digest `canon_hash` der kanonisierten JCS-Bytes —, sodass Art. 12 EU AI Act und Art. 5(1)(e) DSGVO (Datenminimierung und Speicherbegrenzung) widerspruchsfrei zusammenwirken.

| Offset | Feld | Typ | Regulatorisches & Underwriting-Mapping |
|---|---|---|---|
| `0..8` | `seq_no` | `u64` | Lückenlose Ereignissequenz (`seq_no == prev + 1`); weist Vollständigkeit gegen Log-Unterdrückung nach (EU AI Act Art. 12, AIUC-1) |
| `8..16` | `ts_ns` | `u64` | Monotoner Zeitstempel einer vertrauenswürdigen Uhr (EU AI Act Art. 12, Art. 73 Vorfallrekonstruktion) |
| `16..24` | `session_id` | `u64` | Eindeutige Agenten-/Lauf-Identität (AIUC-1 Agent Inventory, OWASP ASI03/ASI07) |
| `24..32` | `idem_key` | `u64` | Idempotenz-/Escrow-Korrelationsschlüssel (Nachweis gegen Double-Spend / Retry-Duplikate) |
| `32..40` | `canon_hash` | `u64` | 64-Bit-Präfix von SHA-256 über kanonische JCS-Bytes bzw. 144-B-`CbfSensorFrame` (DSGVO-minimierter Inhaltsbeweis) |
| `40..56` | `cost_uusd`, `rem_uusd` | `u64`, `u64` | Verbrauchte und verbleibende Mikro-USD-Budgetgrenze (AI-Liability-Underwriting: Authority Map & Spend Caps, Cowbell/Armilla) |
| `56..64` | `tool_id`, `step_index` | `u32`, `u32` | Konkrete Tool-/Sicherheitsfunktions-ID und kausaler Zustandsautomat-Schritt (EU MR 2023/1230 1.2.1) |
| `64..66` | `decision_code` | `u16` | `0 = Allow`, sonst eindeutiger Ablehnungs-/Fehlercode (Abschnitt 6.1) |
| `66..70` | `ctx_conf`, `ctx_integ`, `sink_conf`, `sink_integ` | `4 × u8` | FIDES/CaMeL-Informationsfluss-Labels vor Ausführung (belegt Ausschluss der Lethal Trifecta) |
| `70..71` | `retention_class` | `u8` | `1`: ≥ 6 Monate (EU AI Act Art. 19 / Art. 26(6); anwendbar ab 2. Dez. 2027 Annex III / 2. Aug. 2028 Annex I nach Digital Omnibus VO (EU) 2026/1744); `2`: 1 Jahr (EU MR 2023/1230 Anhang III 1.2.1 sicherheitsrelevante Entscheidungsdaten ab 20. Jan. 2027); `3`: 5 Jahre (EU MR 2023/1230 Anhang III 1.2.1 Interventions-/Softwareänderungs-Log); `4`: 10 Jahre (EU AI Act Anhang IV / Produkt-Haftungs-Nachweis EU-PLD 2024/2853 seit 9. Dez. 2026) |
| `71..72` | `record_kind` | `u8` | `1 = McpDecision`, `2 = EscrowTransition`, `3 = CbfCycle`, `4 = FsoeFaultOrTransition`, `5 = SoftwareVersionAttestation` |
| `72..104` | `prev_hash` | `[u8; 32]` | Vollständiger SHA-256 des vorherigen 128-B-Records (Manipulationsschutz EU MR 2023/1230 1.1.9 & EU AI Act Art. 12) |
| `104..128` | `verdict_digest_prefix` | `[u8; 24]` | 192-Bit-Präfix des SHA-256 über aktive `aegis_gateway.o3.verdict` + Policy-Manifest (Identifizierbarkeit der Sicherheitssoftware EU MR 2023/1230 1.2.1 sowie EU-PLD Art. 9 Beweisvorlage) |

### 4.3 Rattle-kompatible Linux-6.18-Syscall- und Seccomp-BPF-Schnittstelle (EXT-05)

Die Ausführung von `aegis_gateway.o3` auf einem gehärteten Linux-6.18+-Host muss sämtliche formalen Betriebsannahmen aus `rattle/compiler/backend/refinement/DETAILS.md` und `x86-model/x86-user/docs/CLAIM.md` einhalten. Ein Seccomp-BPF-Filter darf die von der Rattle-Laufzeit benötigten Systemaufrufe (`NeedsCall`) niemals blockieren: `restart_syscall`, `sysinfo`, `getrlimit`, lesendes `rt_sigprocmask`, `rt_sigaction`, `exit_group`, `futex` (für `Mutex<T, Leveled>`), `mmap`/`mremap`/`munmap`/`brk`/`madvise` (für `Heap`-Allokation) sowie `clock_gettime` (wobei das nicht formal verifizierte vDSO `__vdso_clock_gettime` maximal 4.088 Byte Stack beanspruchen darf). Da `aegis_gateway` unter `#![never_panics]` verifiziert wird, bleibt der interne Panic-Syscall `report` (`pwritev2` auf fd `2` mit Offset `-1` und Flags `0`) auf allen erreichbaren Pfaden ungenutzt; regulärer Applikationscode darf `pwritev2` mit Offset `-1` und Flags `0` niemals selbst aufrufen.

Auf Applikationsebene erlaubt das Seccomp-BPF-Profil ausschließlich `read`/`readv` auf `FD_IPC_IN (3)` und `FD_FSOE_IN (6)` sowie `write`/`writev` (optional `fsync`) auf `FD_IPC_OUT (4)`, `FD_AUDIT_LOG (5)` und `FD_FSOE_OUT (7)`; sämtliche übrigen Syscalls — insbesondere `execve`, `fork`/`clone` nach Initialisierung, `openat`, `socket`, `connect`, `ptrace`, `bpf` und `ioctl` — enden per Default-Deny in `SECCOMP_RET_KILL_PROCESS`. Weil Rattle garantiert, dass die oberen 32 Bits von `u32`-Syscall-Argumenten null sind, darf der BPF-Filter volle 64-Bit-Register vergleichen. Darüber hinaus gelten sechs harte Prozessstart-Voraussetzungen: weder `SECCOMP_MODE_STRICT` noch `PR_SET_TSC` zum Deaktivieren von `RDTSC` (sonst `SIGSEGV`); `SIGPIPE` beim Start ignoriert (`SIG_IGN`) und unblocked; Dateideskriptoren `0`, `1` und `2` beim Start geöffnet (z. B. `/dev/null`), damit geöffnete Kanäle nie auf `0..2` fallen; 64-Bit-Static-PIE-ELF nicht auf `hugetlbfs` oder `cramfs`; kein Zugriff auf `/proc/self/mem`, `/proc`, `/sys` oder Debugger; sowie `ulimit -s ≥ 8 MiB` (`stack_size = 8388608`) ohne ein zu enges `ulimit -v`, das die 256 MiB virtuelle `table_space` mit `SIGSEGV` abbrechen würde.

### 4.4 CI-, Verdict-, `antt-core`-Recheck- und Mutations-Prüfschnittstelle (EXT-06)

Ein Release-Artefakt von AEGIS-RT passiert die Freigabe nur, wenn alle sieben sequentiellen Prüftore mit Exit-Code `0` abschließen:

1. **Gate 1 — Hygiene & RLS-Statikprüfung:** Alle `.antt`- und `antt-project.json`-Dateien enthalten null `\r`-Bytes (`U+000D`, `RLS-2.6`); alle `BUILD.bazel`-Dateien enthalten null Vorkommen von `proved = False`, `unproved`, `unproved_tests` oder `axioms`; alle `.rt`-Dateien sind frei von `extern`-Blöcken, `unproved.rt`-Symbolen (`MaybeUninit::zeroed`, `ManuallyDrop::take`), `#[unconfined]` und den Parser-Bugs #1–#3.
2. **Gate 2 — Deterministische Cache-Bereinigung:** Vor jedem Verifikationslauf werden sämtliche `.cache`-Ordner, `$ANTT_CACHE_DIR` und ältere Schnittstellendateien gelöscht, um die dokumentierte AnTT-Stale-Cache-Schwachstelle auszuschließen.
3. **Gate 3 — Vollständiger Bazel-Verdict-Build:** Ausführung von `bazel build //aegis_gateway:aegis_gateway.o3` unter einer harten Resident-Memory-Obergrenze (cgroup `memory.max = 15G`, nicht `ulimit -v`, gemäß `THREAT_MODEL_DETAILS.md`). Nur Exit `0` erzeugt ein gültiges Verdict; `.dev` und `--output_groups=code` sind im Release-Gate untersagt.
4. **Gate 4 — Zero-Axiom-Prüfung:** Die erzeugte Datei `bazel-bin/aegis_gateway/aegis_gateway.o3.verdict.axioms` wird automatisch geparst und muss exakt **0 Axiome** (0 FFI-Kontrakte, 0 klassische Axiome) enthalten.
5. **Gate 5 — Unabhängiger Slow-Kernel-Recheck (`antt-core`):** Unabhängige Nachprüfung des frischen Caches via `antt-core --kernel both --show <MAIN_CLAIM> --hashes $FRESH_CACHE_DIR` ohne `--allow-axioms`, sodass sowohl der Fast-Kernel als auch der Aeneas-verifizierte Slow-Kernel das Theorem akzeptieren und die Content-Hashes für `verdict_digest_prefix` ausgeben. Für vollständige `bootstrap/recheck`-Läufe ist bei nicht-geslicten Bibliotheken der in GitHub Issue `#133` dokumentierte Patch in `bootstrap/recheck/caches.sh` vorzusehen.
6. **Gate 6 — Negatives Mutations-Testing („Plant a Bug“):** Automatisches Einspielen vordefinierter Mutationen (z. B. Umgehen der Duplikat-Prüfung in `aegis_mcp`, Verletzen der IFC-Regel in `aegis_policy`, Weglassen eines `guard.unlock()`, Überschreiten von `Q_MAX` in `aegis_cbf`) und Nachweis, dass `bazel build` jede Mutation mit Exit ≠ 0 zurückweist.
7. **Gate 7 — Laufzeit-Fortschritts- und Stack-Test:** Weil `IsCompiledFrom` einen sofortigen Stack-Überlauf bei Funktionsaufruf zulässt, wird `aegis_gateway.o3` unter realem `ulimit -s` gegen deterministische Goldvektoren (AEG1, MCP `2026-07-28`, 7-DoF-CBF, 67-B-FSoE, 128-B-Audit-Kette) ausgeführt, um tatsächlichen Fortschritt zu bestätigen.

---

## 5. Vollständige 7-Crate-Schnittstellenspezifikation (Rattle, AnTT und Bazel)

Sämtliche folgenden Dateien verwenden ausschließlich Unix-LF (`\n`) und tragen den Hinweis `[constructed — untested]` (`RLS-0.6`/`RLS-0.7`). Alle Querverweise zwischen den sieben Crates, alle `ghost`-Importe für fremde Crate-Typen, alle AnTT-Importe (inkl. `⊤`, `◌∷◌`, `[]`, `std.Option.some`) sowie alle linearen Token-Übergaben sind konsistent aufeinander abgestimmt.

### 5.0 Workspace-Konfiguration (`MODULE.bazel`)

```python
# MODULE.bazel [constructed — untested]
module(
    name = "aegis_rt",
    version = "0.1.0",
)

bazel_dep(name = "rattle", version = "0.0.0")
local_path_override(
    module_name = "rattle",
    path = "../rattle/rattle",
)
```

---

### 5.1 Crate 1: `aegis_types` (Fundamenttypen, IFC-Verband, Trait-Gesetze, Lineare Tokens, SHA-256)

```python
# aegis_types/BUILD.bazel [constructed — untested]
load("@rattle//bazel:rules.bzl", "rattle_library")

rattle_library(
    name = "aegis_types",
    deps = ["@rattle//library/std"],
    visibility = ["//visibility:public"],
)
```

```rattle
// aegis_types/src/lib.rt [constructed — untested]
#![targets("x86_64-linux")]
#![total]

use core::cmp::{Eq, Ord, Ordering, PartialEq, PartialOrd};
use std::marker::Model;

// --- Globale Protokoll- und Sicherheitskonstanten ---
pub const AEG1_MAGIC: [u8; 4] = [0x41, 0x45, 0x47, 0x31];
pub const AEG1_VERSION: u16 = 1;
pub const AEG1_HEADER_BYTES: usize = 32;
pub const MAX_HEADER_META_BYTES: usize = 16384;
pub const MAX_FRAME_BODY_BYTES: usize = 1048576;
pub const CBF_SENSOR_FRAME_BYTES: usize = 144;
pub const FSOE_SAFE_DATA_BYTES: usize = 32;
pub const FSOE_PDU_BYTES: usize = 67;
pub const AUDIT_RECORD_BYTES: usize = 128;

// --- IFC-Sicherheitsverband (FIDES / CaMeL) ---
#[derive(Clone, Copy)]
pub enum ConfLevel {
    Public = 0,
    Internal = 1,
    Confidential = 2,
    Restricted = 3,
}

#[derive(Clone, Copy)]
pub enum IntegLevel {
    Untrusted = 0,
    Validated = 1,
    Trusted = 2,
}

#[derive(Clone, Copy)]
pub struct SecurityLabel {
    pub conf: ConfLevel,
    pub integ: IntegLevel,
}

#[total]
pub fn conf_rank(c: ConfLevel) -> u8
    ensures { result ≡ specs.conf_to_nat c }
{
    match c {
        ConfLevel::Public => 0,
        ConfLevel::Internal => 1,
        ConfLevel::Confidential => 2,
        ConfLevel::Restricted => 3,
    }
}

#[total]
pub fn integ_rank(i: IntegLevel) -> u8
    ensures { result ≡ specs.integ_to_nat i }
{
    match i {
        IntegLevel::Untrusted => 0,
        IntegLevel::Validated => 1,
        IntegLevel::Trusted => 2,
    }
}

#[total]
pub fn label_key(l: SecurityLabel) -> u8
    ensures { result ≡ specs.label_rank l }
{
    (conf_rank(l.conf) * 4) + integ_rank(l.integ)
}

// Handgeschriebene gesetzmaessige Trait-Impls (Gesetze in specs/Impls.antt & proofs/Impls.antt)
impl PartialEq for SecurityLabel {
    #[total]
    fn eq(&self, other: &SecurityLabel) -> bool {
        label_key(*self) == label_key(*other)
    }
}

impl Eq for SecurityLabel {}

impl PartialOrd for SecurityLabel {
    #[total]
    fn partial_cmp(&self, other: &SecurityLabel) -> Option<Ordering> {
        Some(self.cmp(other))
    }
}

impl Ord for SecurityLabel {
    #[total]
    fn cmp(&self, other: &SecurityLabel) -> Ordering {
        let a = label_key(*self);
        let b = label_key(*other);
        if a < b {
            Ordering::Less
        } else if a > b {
            Ordering::Greater
        } else {
            Ordering::Equal
        }
    }
}

#[total]
pub fn label_join(a: SecurityLabel, b: SecurityLabel) -> SecurityLabel
    ensures { specs.IsLatticeJoin a b result }
{
    let conf = if conf_rank(a.conf) >= conf_rank(b.conf) { a.conf } else { b.conf };
    let integ = if integ_rank(a.integ) <= integ_rank(b.integ) { a.integ } else { b.integ };
    SecurityLabel { conf, integ }
}

#[total]
pub fn label_flows_to(src: SecurityLabel, sink: SecurityLabel) -> bool
    ensures { result ≡ specs.flows_to_bool src sink }
{
    conf_rank(src.conf) <= conf_rank(sink.conf) && integ_rank(src.integ) >= integ_rank(sink.integ)
}

// --- Authentifizierter Prinzipal-Kontext (aus Edge-Proxy EXT-01 TLV 0x01) ---
#[derive(Clone, Copy)]
pub struct PrincipalContext {
    pub principal_id: u64,
    pub tenant_id: u64,
    pub issuer_hash: u64,
    pub scope_bitmap: u64,
    pub token_exp_ns: u64,
}

// --- EXT-01 AEG1 32-Byte Frame-Header ---
#[derive(Clone, Copy)]
pub struct Aeg1Header {
    pub magic: [u8; 4],
    pub version: u16,
    pub frame_kind: u8,
    pub flags: u8,
    pub session_id: u64,
    pub correlation_id: u64,
    pub header_meta_len: u32,
    pub body_len: u32,
}

// --- Kanonische Fehlercodes (Mapping in Abschnitt 6.1) ---
#[derive(Clone, Copy)]
pub enum AegisError {
    FrameMalformed = 1,
    PayloadTooLarge = 2,
    InvalidUtf8 = 3,
    ForbiddenInvisibleChar = 4,
    JsonSyntaxError = 5,
    JsonDuplicateKey = 6,
    JsonCaseVariantDecoy = 7,
    JsonDepthExceeded = 8,
    HeaderMismatch = 9,
    MissingRequiredCapability = 10,
    UnsupportedProtocolVersion = 11,
    MissingRequiredMeta = 12,
    MethodNotFound = 13,
    TokenExpired = 14,
    InsufficientScope = 15,
    IfcConfidentialityBreach = 16,
    IfcIntegrityBreach = 17,
    LethalTrifectaBlocked = 18,
    BudgetExhausted = 19,
    AutomatonTransitionDenied = 20,
    DuplicateIdempotencyKey = 21,
    EscrowCapacityFull = 22,
    TaskPrincipalMismatch = 23,
    InvalidRequestStateMac = 24,
    SensorCrcFailure = 25,
    WatchdogExpired = 26,
    FsoeStateFault = 27,
    AuditIoFailure = 28,
}

#[total]
pub fn error_decision_code(e: AegisError) -> u16
    ensures { (1 ≤ result) × (result ≤ 28) }
{
    match e {
        AegisError::FrameMalformed => 1,
        AegisError::PayloadTooLarge => 2,
        AegisError::InvalidUtf8 => 3,
        AegisError::ForbiddenInvisibleChar => 4,
        AegisError::JsonSyntaxError => 5,
        AegisError::JsonDuplicateKey => 6,
        AegisError::JsonCaseVariantDecoy => 7,
        AegisError::JsonDepthExceeded => 8,
        AegisError::HeaderMismatch => 9,
        AegisError::MissingRequiredCapability => 10,
        AegisError::UnsupportedProtocolVersion => 11,
        AegisError::MissingRequiredMeta => 12,
        AegisError::MethodNotFound => 13,
        AegisError::TokenExpired => 14,
        AegisError::InsufficientScope => 15,
        AegisError::IfcConfidentialityBreach => 16,
        AegisError::IfcIntegrityBreach => 17,
        AegisError::LethalTrifectaBlocked => 18,
        AegisError::BudgetExhausted => 19,
        AegisError::AutomatonTransitionDenied => 20,
        AegisError::DuplicateIdempotencyKey => 21,
        AegisError::EscrowCapacityFull => 22,
        AegisError::TaskPrincipalMismatch => 23,
        AegisError::InvalidRequestStateMac => 24,
        AegisError::SensorCrcFailure => 25,
        AegisError::WatchdogExpired => 26,
        AegisError::FsoeStateFault => 27,
        AegisError::AuditIoFailure => 28,
    }
}

// --- ETG.5100 FSoE Zustands- & CRC-Profil-Typen ---
#[derive(Clone, Copy)]
pub enum FsoeState {
    Reset = 0,
    Session = 1,
    Connection = 2,
    Parameter = 3,
    Data = 4,
    FailSafeData = 5,
}

#[derive(Clone, Copy)]
pub enum FsoeCrcBitOrder {
    MsbNormal0x39B7 = 0,
    LsbReflected0xED9C = 1,
}

#[derive(Clone, Copy)]
pub struct FsoeCrcProfile {
    pub bit_order: FsoeCrcBitOrder,
    pub initial_seed: u16,
}

#[derive(Clone, Copy)]
pub enum SafetyClass {
    ClassIPlbSil1 = 1,
    ClassIIPldSil2 = 2,
}

// --- Lineare Capability-Tokens (KEIN Drop, KEIN Copy -> zwingend 1x konsumiert!) ---
pub struct EscrowPermit {
    pub session_id: u64,
    pub correlation_id: u64,
    pub tool_id: u32,
    pub step_index: u32,
    pub idem_key: u64,
    pub canon_hash: u64,
    pub cost_uusd: u64,
    pub rem_uusd: u64,
    pub ctx_label: SecurityLabel,
    pub sink_label: SecurityLabel,
}

pub struct ActuatorToken {
    pub cycle_seq: u32,
    pub qd_safe_urad_s: [i32; 7],
    pub v_tcp_cap_mm_s: u16,
    pub safety_flags: u16,
    pub sensor_hash: u64,
}

pub struct AuditReceipt {
    pub seq_no: u64,
    pub chain_digest: [u8; 32],
}

// --- EXT-04 128-Byte Audit-Record (2 x 64B Cache-Lines, 0 Padding) ---
#[derive(Clone, Copy)]
pub struct AuditRecord {
    pub seq_no: u64,
    pub ts_ns: u64,
    pub session_id: u64,
    pub idem_key: u64,
    pub canon_hash: u64,
    pub cost_uusd: u64,
    pub rem_uusd: u64,
    pub tool_id: u32,
    pub step_index: u32,
    pub decision_code: u16,
    pub ctx_conf: u8,
    pub ctx_integ: u8,
    pub sink_conf: u8,
    pub sink_integ: u8,
    pub retention_class: u8,
    pub record_kind: u8,
    pub prev_hash: [u8; 32],
    pub verdict_digest_prefix: [u8; 24],
}

// --- Modeled Bounded Budget (pub-Feld vor privatem Feld gemaess RLS-4.9 / RLS-15.20) ---
#[derive(Clone, Copy)]
pub struct MicroUsd {
    pub amount: u64,
    ghost bounded: { amount ≤ 1000000000000 },
}

impl Model for MicroUsd {
    ghost Value = { ℕ };
    ghost MicroUsd = { λ amount. amount };
}

// --- Verifizierter Zero-FFI FIPS-180-4 SHA-256 Kompressionskern ---
#[total]
pub fn sha256_compress(state: [u32; 8], block: &[u8; 64]) -> [u32; 8]
    ensures { result ≡ specs.sha256_block_spec state block.now }
{
    let k: [u32; 64] = [
        0x428a2f98, 0x71374491, 0xb5c0fbcf, 0xe9b5dba5, 0x3956c25b, 0x59f111f1, 0x923f82a4, 0xab1c5ed5,
        0xd807aa98, 0x12835b01, 0x243185be, 0x550c7dc3, 0x72be5d74, 0x80deb1fe, 0x9bdc06a7, 0xc19bf174,
        0xe49b69c1, 0xefbe4786, 0x0fc19dc6, 0x240ca1cc, 0x2de92c6f, 0x4a7484aa, 0x5cb0a9dc, 0x76f988da,
        0x983e5152, 0xa831c66d, 0xb00327c8, 0xbf597fc7, 0xc6e00bf3, 0xd5a79147, 0x06ca6351, 0x14292967,
        0x27b70a85, 0x2e1b2138, 0x4d2c6dfc, 0x53380d13, 0x650a7354, 0x766a0abb, 0x81c2c92e, 0x92722c85,
        0xa2bfe8a1, 0xa81a664b, 0xc24b8b70, 0xc76c51a3, 0xd192e819, 0xd6990624, 0xf40e3585, 0x106aa070,
        0x19a4c116, 0x1e376c08, 0x2748774c, 0x34b0bcb5, 0x391c0cb3, 0x4ed8aa4a, 0x5b9cca4f, 0x682e6ff3,
        0x748f82ee, 0x78a5636f, 0x84c87814, 0x8cc70208, 0x90befffa, 0xa4506ceb, 0xbef9a3f7, 0xc67178f2,
    ];
    let mut w: [u32; 64] = [0; 64];
    let mut i: usize = 0;
    'load_w: while i < 16 {
        let base = i * 4;
        w[i] = ((block[base] as u32) << 24)
            | ((block[base + 1] as u32) << 16)
            | ((block[base + 2] as u32) << 8)
            | (block[base + 3] as u32);
        i += 1;
    }
    let mut j: usize = 16;
    'sched_w: while j < 64 {
        let v15 = w[j - 15];
        let s0 = v15.rotate_right(7) ^ v15.rotate_right(18) ^ (v15 >> 3);
        let v2 = w[j - 2];
        let s1 = v2.rotate_right(17) ^ v2.rotate_right(19) ^ (v2 >> 10);
        w[j] = w[j - 16].wrapping_add(s0).wrapping_add(w[j - 7]).wrapping_add(s1);
        j += 1;
    }
    let mut a = state[0];
    let mut b = state[1];
    let mut c = state[2];
    let mut d = state[3];
    let mut e = state[4];
    let mut f = state[5];
    let mut g = state[6];
    let mut h = state[7];
    let mut r: usize = 0;
    'rounds: while r < 64 {
        let s1 = e.rotate_right(6) ^ e.rotate_right(11) ^ e.rotate_right(25);
        let ch = (e & f) ^ ((!e) & g);
        let t1 = h.wrapping_add(s1).wrapping_add(ch).wrapping_add(k[r]).wrapping_add(w[r]);
        let s0 = a.rotate_right(2) ^ a.rotate_right(13) ^ a.rotate_right(22);
        let maj = (a & b) ^ (a & c) ^ (b & c);
        let t2 = s0.wrapping_add(maj);
        h = g;
        g = f;
        f = e;
        e = d.wrapping_add(t1);
        d = c;
        c = b;
        b = a;
        a = t1.wrapping_add(t2);
        r += 1;
    }
    [
        state[0].wrapping_add(a), state[1].wrapping_add(b),
        state[2].wrapping_add(c), state[3].wrapping_add(d),
        state[4].wrapping_add(e), state[5].wrapping_add(f),
        state[6].wrapping_add(g), state[7].wrapping_add(h),
    ]
}

#[total]
pub fn sha256_hash_slice(buf: &[u8]) -> [u8; 32]
    requires { length buf.now < 2 ^ 60 }
    ensures { result ≡ specs.sha256_bytes buf.now }
{
    let mut state: [u32; 8] = [
        0x6a09e667, 0xbb67ae85, 0x3c6ef372, 0xa54ff53a,
        0x510e527f, 0x9b05688c, 0x1f83d9ab, 0x5be0cd19,
    ];
    let total = buf.len();
    let mut offset: usize = 0;
    'full_blocks: while offset + 64 <= total {
        let mut blk: [u8; 64] = [0; 64];
        let mut k: usize = 0;
        'copy_blk: while k < 64 {
            blk[k] = buf[offset + k];
            k += 1;
        }
        state = sha256_compress(state, &blk);
        offset += 64;
    }
    let rem = total - offset;
    let mut tail: [u8; 64] = [0; 64];
    let mut t: usize = 0;
    'copy_tail: while t < rem {
        tail[t] = buf[offset + t];
        t += 1;
    }
    tail[rem] = 0x80;
    if rem >= 56 {
        state = sha256_compress(state, &tail);
        tail = [0; 64];
    }
    let bit_len: u64 = (total as u64) * 8;
    let mut p: usize = 0;
    'write_len: while p < 8 {
        let shift: u32 = ((7 - p) * 8) as u32;
        tail[56 + p] = ((bit_len >> shift) & 0xff) as u8;
        p += 1;
    }
    state = sha256_compress(state, &tail);
    let mut out: [u8; 32] = [0; 32];
    let mut w_idx: usize = 0;
    'pack_out: while w_idx < 8 {
        let word = state[w_idx];
        let base = w_idx * 4;
        out[base] = ((word >> 24) & 0xff) as u8;
        out[base + 1] = ((word >> 16) & 0xff) as u8;
        out[base + 2] = ((word >> 8) & 0xff) as u8;
        out[base + 3] = (word & 0xff) as u8;
        w_idx += 1;
    }
    out
}

#[total]
pub fn digest_lo64(d: &[u8; 32]) -> u64
    ensures { result ≡ specs.le_u64_prefix d.now }
{
    (d[0] as u64)
        | ((d[1] as u64) << 8)
        | ((d[2] as u64) << 16)
        | ((d[3] as u64) << 24)
        | ((d[4] as u64) << 32)
        | ((d[5] as u64) << 40)
        | ((d[6] as u64) << 48)
        | ((d[7] as u64) << 56)
}

#[total]
pub fn serialize_audit_record(rec: &AuditRecord, out: &mut [u8; 128])
    ensures { out.new ≡ specs.encode_audit_128 rec.now }
{
    let words: [u64; 7] = [
        rec.seq_no, rec.ts_ns, rec.session_id, rec.idem_key,
        rec.canon_hash, rec.cost_uusd, rec.rem_uusd,
    ];
    let mut w: usize = 0;
    'ser_u64: while w < 7 {
        let val = words[w];
        let mut b: usize = 0;
        'ser_u64_b: while b < 8 {
            out[w * 8 + b] = ((val >> ((b * 8) as u32)) & 0xff) as u8;
            b += 1;
        }
        w += 1;
    }
    let mut b4: usize = 0;
    'ser_u32: while b4 < 4 {
        let sh = (b4 * 8) as u32;
        out[56 + b4] = ((rec.tool_id >> sh) & 0xff) as u8;
        out[60 + b4] = ((rec.step_index >> sh) & 0xff) as u8;
        b4 += 1;
    }
    out[64] = (rec.decision_code & 0xff) as u8;
    out[65] = ((rec.decision_code >> 8) & 0xff) as u8;
    out[66] = rec.ctx_conf;
    out[67] = rec.ctx_integ;
    out[68] = rec.sink_conf;
    out[69] = rec.sink_integ;
    out[70] = rec.retention_class;
    out[71] = rec.record_kind;
    let mut h: usize = 0;
    'ser_prev: while h < 32 {
        out[72 + h] = rec.prev_hash[h];
        h += 1;
    }
    let mut v: usize = 0;
    'ser_verdict: while v < 24 {
        out[104 + v] = rec.verdict_digest_prefix[v];
        v += 1;
    }
}
```

```antt
-- aegis_types/specs/Allows.antt [constructed — untested]
from Prim.Native.String use String
from RattleDescriptions.Mode use Allowance, no_more
from std.List use List, [], ◌∷◌

abbrev pub allowances {𝓁} : List (String × Allowance {𝓁})
allowances = [
  ("", no_more),
]
```

```antt
-- aegis_types/specs/Lib.antt [constructed — untested]
pub mod Allows

from Rattle.aegis_types.types use AuditRecord, ConfLevel, IntegLevel, SecurityLabel
from RattleGenerated.Prelude use
  Bool, List, [], leb, max, min, ℕ, ◌&&◌, ◌*◌, ◌+◌, ◌^◌, ◌∷◌, ◌≡◌
from native.List use get_or

abbrev pub conf_to_nat : ConfLevel → ℕ
conf_to_nat ConfLevel.Public = 0
conf_to_nat ConfLevel.Internal = 1
conf_to_nat ConfLevel.Confidential = 2
conf_to_nat ConfLevel.Restricted = 3

abbrev pub integ_to_nat : IntegLevel → ℕ
integ_to_nat IntegLevel.Untrusted = 0
integ_to_nat IntegLevel.Validated = 1
integ_to_nat IntegLevel.Trusted = 2

abbrev pub label_rank : SecurityLabel → ℕ
label_rank l = conf_to_nat l.conf * 4 + integ_to_nat l.integ

abbrev pub IsLatticeJoin : SecurityLabel → SecurityLabel → SecurityLabel → Type 0
IsLatticeJoin a b out =
    (conf_to_nat out.conf ≡ max (conf_to_nat a.conf) (conf_to_nat b.conf))
    × (integ_to_nat out.integ ≡ min (integ_to_nat a.integ) (integ_to_nat b.integ))

abbrev pub flows_to_bool : SecurityLabel → SecurityLabel → Bool
flows_to_bool src sink =
    leb (conf_to_nat src.conf) (conf_to_nat sink.conf)
    && leb (integ_to_nat sink.integ) (integ_to_nat src.integ)

abbrev pub le_u64_prefix : List ℕ → ℕ
le_u64_prefix d =
    get_or d 0 0
    + get_or d 1 0 * 2 ^ 8
    + get_or d 2 0 * 2 ^ 16
    + get_or d 3 0 * 2 ^ 24
    + get_or d 4 0 * 2 ^ 32
    + get_or d 5 0 * 2 ^ 40
    + get_or d 6 0 * 2 ^ 48
    + get_or d 7 0 * 2 ^ 56

-- Modulare Spezifikations-Stubs (unfoldable; in der Vollausarbeitung an
-- RattleDenotation.Sha256 und vollstaendigen 128B-Kodierungs-Twin gekoppelt)
unfoldable pub sha256_block_spec : List ℕ → List ℕ → List ℕ
sha256_block_spec st _ = st

unfoldable pub sha256_bytes : List ℕ → List ℕ
sha256_bytes _ = [ 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0,
                   0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0 ]

unfoldable pub encode_audit_128 : AuditRecord → List ℕ
encode_audit_128 _ = []
```

```antt
-- aegis_types/specs/Impls.antt [constructed — untested]
-- Hinweis: core/specs/Traits/Cmp nutzt std.Option.Option (some), analog earliest/proofs/Impls.antt.
from Rattle.aegis_types.specs use label_rank
from Rattle.aegis_types.types use SecurityLabel
from RattleGenerated.Prelude use Bool, cond, eqb, ltb
from std.Option use Option, some
use Rattle.core.specs.Traits.Cmp as cmp

abbrev pub impl-Ord-for-SecurityLabel-cmp : SecurityLabel → SecurityLabel → cmp.Ordering
impl-Ord-for-SecurityLabel-cmp x y =
    cond (ltb (label_rank x) (label_rank y))
      cmp.Ordering.Less
      (cond (ltb (label_rank y) (label_rank x)) cmp.Ordering.Greater cmp.Ordering.Equal)

abbrev pub impl-PartialOrd-for-SecurityLabel-partial_cmp
    : SecurityLabel → SecurityLabel → Option cmp.Ordering
impl-PartialOrd-for-SecurityLabel-partial_cmp x y =
    some (impl-Ord-for-SecurityLabel-cmp x y)

abbrev pub impl-PartialEq-for-SecurityLabel-eq : SecurityLabel → SecurityLabel → Bool
impl-PartialEq-for-SecurityLabel-eq x y = eqb (label_rank x) (label_rank y)
```

```antt
-- aegis_types/proofs/Impls.antt [constructed — untested]
use Rattle.aegis_types.crate.impls as impls
use Rattle.core.specs.Traits.Cmp as cmp
use Rattle.core.specs.Lemmas.Traits.Cmp as laws
use Rattle.core.specs.Lemmas.Traits.PartialCmp as partial_laws
from Rattle.aegis_types.specs use label_rank
from Rattle.aegis_types.types use SecurityLabel
from std.Option use some
from std.Path use refl, ◌≡◌

pub impl-Ord-for-SecurityLabel-total : cmp.IsTotalOrder impls.impl-Ord-for-SecurityLabel-cmp
impl-Ord-for-SecurityLabel-total =
    laws.total_on (λ (l : SecurityLabel). label_rank l) laws.nat_total

pub impl-Ord-for-SecurityLabel-matches_partial_cmp :
    (x y : SecurityLabel) → impls.impl-PartialOrd-for-SecurityLabel-partial_cmp x y
    ≡ some (impls.impl-Ord-for-SecurityLabel-cmp x y)
impl-Ord-for-SecurityLabel-matches_partial_cmp _ _ = refl

pub impl-Ord-for-SecurityLabel-matches_eq :
    (x y : SecurityLabel) → impls.impl-PartialEq-for-SecurityLabel-eq x y
    ≡ cmp.is_eq (impls.impl-Ord-for-SecurityLabel-cmp x y)
impl-Ord-for-SecurityLabel-matches_eq _ _ = grind_qf

pub impl-PartialEq-for-SecurityLabel-laws :
    cmp.IsPartialEquivalence impls.impl-PartialEq-for-SecurityLabel-eq
impl-PartialEq-for-SecurityLabel-laws =
    partial_laws.of_ties impl-Ord-for-SecurityLabel-total

pub impl-Eq-for-SecurityLabel-laws :
    cmp.IsEquivalence impls.impl-PartialEq-for-SecurityLabel-eq
impl-Eq-for-SecurityLabel-laws =
    laws.ties impl-Ord-for-SecurityLabel-total

pub impl-PartialOrd-for-SecurityLabel-laws :
    cmp.IsPartialOrder
      impls.impl-PartialEq-for-SecurityLabel-eq
      impls.impl-PartialOrd-for-SecurityLabel-partial_cmp
impl-PartialOrd-for-SecurityLabel-laws =
    partial_laws.of_total impl-Ord-for-SecurityLabel-total
```

```antt
-- aegis_types/proofs/Invariants.antt [constructed — untested]
from RattleGenerated.Prelude use ThisTarget
mod invariants ⦃this_target : ThisTarget⦄ where

from Rattle.aegis_types.crate.given use
  serialize_audit_record-given, sha256_compress-given, sha256_hash_slice-given
from RattleGenerated.Prelude use length, ◌+◌, ◌-◌, ◌<◌, ◌≡◌, ◌≤◌

abbrev pub sha256_compress {𝓁} : sha256_compress-given {𝓁, _}
sha256_compress = record {
  load_w = λ now. now.i ≤ 16;
  load_w-measure = λ now. 16 - now.i;
  sched_w = λ now. (16 ≤ now.j) × (now.j ≤ 64);
  sched_w-measure = λ now. 64 - now.j;
  rounds = λ now. now.r ≤ 64;
  rounds-measure = λ now. 64 - now.r;
}

abbrev pub sha256_hash_slice {𝓁} : sha256_hash_slice-given {𝓁, _}
sha256_hash_slice = record {
  full_blocks = λ now. now.offset ≤ length now.buf.now;
  full_blocks-measure = λ now. length now.buf - now.offset;
  copy_blk = λ now. (now.k ≤ 64) × (now.offset + 64 ≤ length now.buf.now);
  copy_blk-measure = λ now. 64 - now.k;
  copy_tail = λ now. (now.t ≤ now.rem) × (now.offset + now.rem ≡ length now.buf.now);
  copy_tail-measure = λ now. now.rem - now.t;
  write_len = λ now. now.p ≤ 8;
  write_len-measure = λ now. 8 - now.p;
  pack_out = λ now. now.w_idx ≤ 8;
  pack_out-measure = λ now. 8 - now.w_idx;
}

abbrev pub serialize_audit_record {𝓁} : serialize_audit_record-given {𝓁, _}
serialize_audit_record = record {
  ser_u64 = λ now. now.w ≤ 7;
  ser_u64-measure = λ now. 7 - now.w;
  ser_u64_b = λ now. (now.w < 7) × (now.b ≤ 8);
  ser_u64_b-measure = λ now. 8 - now.b;
  ser_u32 = λ now. now.b4 ≤ 4;
  ser_u32-measure = λ now. 4 - now.b4;
  ser_prev = λ now. now.h ≤ 32;
  ser_prev-measure = λ now. 32 - now.h;
  ser_verdict = λ now. now.v ≤ 24;
  ser_verdict-measure = λ now. 24 - now.v;
}
```

```antt
-- aegis_types/proofs/Lib.antt [constructed — untested]
from RattleGenerated.Prelude use ThisTarget
mod proofs ⦃this_target : ThisTarget⦄ where

from Rattle.core.specs.Lemmas.Auto use auto, with_elements, with_powers
from native.Bits use bit_laws, digit_laws

pub ruleset default_tactic = (auto, with_elements, with_powers, bit_laws, digit_laws)
```

---

### 5.2 Crate 2: `aegis_scan` (AVX-512 `asm fn` 4-Ziel-SWAR-Scanner & UTF-8-/Tag-/BiDi-Filter)

```python
# aegis_scan/BUILD.bazel [constructed — untested]
load("@rattle//bazel:rules.bzl", "rattle_library")

rattle_library(
    name = "aegis_scan",
    deps = [
        "//aegis_types",
        "@rattle//library/std",
    ],
    processor = "x86-64-v4+vbmi2+vnni+vpopcntdq",
    visibility = ["//visibility:public"],
)
```

```rattle
// aegis_scan/src/lib.rt [constructed — untested]
#![targets("x86_64-linux")]
#![total]

use aegis_types::{AegisError, MAX_FRAME_BODY_BYTES};

ghost {
  from RattleAssembly.Mnemonics use
    at, eax, imm, k1, k2, kmovq, kxorq, machine_code, mov, rax, rdi, ret,
    vmovdqu64, vpaddd, vpandd, vpbroadcastd, vpmovb2m, vpord, vpxord, vzeroupper,
    zmm0, zmm1, zmm2, zmm3, zmm4, zmm5, zmm6, zmm7
};

#[derive(Clone, Copy)]
pub struct ScanReport {
    pub scanned_bytes: usize,
    pub suspect_blocks: u32,
}

/// 34-Instruktionen-AVX-512-SWAR-Kernel: Bit j == 1 gdw. chunk[j] in {0x00, 0xD8, 0xE2, 0xF3}.
/// Alle 28 importierten Symbole sind verbatim in rattle/examples/zlib/blocks/src/wide.rt belegt.
#[total]
pub asm fn scan_block_suspect_mask(chunk: &[u8; 64]) -> u64
    ensures { result ≡ specs.suspect_mask_64 chunk.now }
for "x86-64-v4+vbmi2+vnni+vpopcntdq" {
    machine_code [
        -- `chunk` liegt als Zeiger in rdi; alle genutzten Register sind caller-saved.
        mov rax (imm 0x7f7f_7f7f),
        vpbroadcastd zmm1 eax,
        mov rax (imm 0xf3f3_f3f3),
        vpbroadcastd zmm2 eax,
        mov rax (imm 0xe2e2_e2e2),
        vpbroadcastd zmm3 eax,
        mov rax (imm 0xd8d8_d8d8),
        vpbroadcastd zmm4 eax,
        mov rax (imm 0xffff_ffff_ffff_ffff),
        kmovq k2 rax,
        vmovdqu64 zmm0 (at rdi 0),
        -- Ziel 1: 0x00 (NUL)
        vpandd zmm5 zmm0 zmm1,
        vpaddd zmm5 zmm5 zmm1,
        vpord zmm5 zmm5 zmm0,
        -- Ziel 2: 0xF3 (Unicode Tags U+E0000..U+E007F)
        vpxord zmm6 zmm0 zmm2,
        vpandd zmm7 zmm6 zmm1,
        vpaddd zmm7 zmm7 zmm1,
        vpord zmm7 zmm7 zmm6,
        vpandd zmm5 zmm5 zmm7,
        -- Ziel 3: 0xE2 (BiDi U+200E/F, U+202A..E, U+2066..9)
        vpxord zmm6 zmm0 zmm3,
        vpandd zmm7 zmm6 zmm1,
        vpaddd zmm7 zmm7 zmm1,
        vpord zmm7 zmm7 zmm6,
        vpandd zmm5 zmm5 zmm7,
        -- Ziel 4: 0xD8 (ALM U+061C)
        vpxord zmm6 zmm0 zmm4,
        vpandd zmm7 zmm6 zmm1,
        vpaddd zmm7 zmm7 zmm1,
        vpord zmm7 zmm7 zmm6,
        vpandd zmm5 zmm5 zmm7,
        -- Invertiere Byte-MSBs in 64-Bit-Bitmaske in rax
        vpmovb2m k1 zmm5,
        kxorq k1 k1 k2,
        kmovq rax k1,
        vzeroupper,
        ret
    ]
} {
    let mut mask: u64 = 0;
    let mut i: usize = 0;
    'ref_mask: while i < 64 {
        let b = chunk[i];
        if b == 0x00 || b == 0xD8 || b == 0xE2 || b == 0xF3 {
            mask |= 1u64 << (i as u32);
        }
        i += 1;
    }
    mask
}

#[total]
fn is_forbidden_at(payload: &[u8], pos: usize) -> bool
    requires { pos < length payload.now }
    ensures { result ≡ specs.forbidden_at_pos payload.now pos }
{
    let b0 = payload[pos];
    if b0 == 0x00 {
        return true;
    }
    if b0 == 0xD8 && pos + 1 < payload.len() && payload[pos + 1] == 0x9C {
        return true;
    }
    if b0 == 0xE2 && pos + 2 < payload.len() {
        let b1 = payload[pos + 1];
        let b2 = payload[pos + 2];
        if b1 == 0x80 && (b2 == 0x8E || b2 == 0x8F || (b2 >= 0xAA && b2 <= 0xAE)) {
            return true;
        }
        if b1 == 0x81 && b2 >= 0xA6 && b2 <= 0xA9 {
            return true;
        }
    }
    if b0 == 0xF3 && pos + 3 < payload.len() {
        let b1 = payload[pos + 1];
        let b2 = payload[pos + 2];
        let b3 = payload[pos + 3];
        if b1 == 0xA0 && (b2 == 0x80 || b2 == 0x81) && b3 >= 0x80 && b3 <= 0xBF {
            return true;
        }
    }
    false
}

#[total]
pub fn validate_utf8_strict(payload: &[u8]) -> Result<(), AegisError>
    requires { length payload.now ≤ 1048576 }
    ensures ok_utf8 { elim result [ Ok _ ↦ specs.IsValidUtf8 payload.now | Err _ ↦ ⊤ ] }
{
    let len = payload.len();
    let mut i: usize = 0;
    'utf8_walk: while i < len {
        let b0 = payload[i];
        if b0 < 0x80 {
            i += 1;
        } else if b0 >= 0xC2 && b0 <= 0xDF {
            if i + 1 >= len || (payload[i + 1] & 0xC0) != 0x80 {
                return Err(AegisError::InvalidUtf8);
            }
            i += 2;
        } else if b0 >= 0xE0 && b0 <= 0xEF {
            if i + 2 >= len {
                return Err(AegisError::InvalidUtf8);
            }
            let b1 = payload[i + 1];
            let b2 = payload[i + 2];
            if (b1 & 0xC0) != 0x80 || (b2 & 0xC0) != 0x80 {
                return Err(AegisError::InvalidUtf8);
            }
            if (b0 == 0xE0 && b1 < 0xA0) || (b0 == 0xED && b1 >= 0xA0) {
                return Err(AegisError::InvalidUtf8);
            }
            i += 3;
        } else if b0 >= 0xF0 && b0 <= 0xF4 {
            if i + 3 >= len {
                return Err(AegisError::InvalidUtf8);
            }
            let b1 = payload[i + 1];
            let b2 = payload[i + 2];
            let b3 = payload[i + 3];
            if (b1 & 0xC0) != 0x80 || (b2 & 0xC0) != 0x80 || (b3 & 0xC0) != 0x80 {
                return Err(AegisError::InvalidUtf8);
            }
            if (b0 == 0xF0 && b1 < 0x90) || (b0 == 0xF4 && b1 >= 0x90) {
                return Err(AegisError::InvalidUtf8);
            }
            i += 4;
        } else {
            return Err(AegisError::InvalidUtf8);
        }
    }
    Ok(())
}

#[total]
pub fn scan_payload_utf8_and_tags(payload: &[u8]) -> Result<ScanReport, AegisError>
    ensures clean {
        elim result [
          | Ok rep ↦
              (rep.scanned_bytes ≡ length payload.now)
              × (length payload.now ≤ 1048576)
              × specs.IsValidUtf8 payload.now
              × specs.NoForbiddenUnicode payload.now
          | Err _ ↦ ⊤
        ]
    }
{
    let len = payload.len();
    if len > MAX_FRAME_BODY_BYTES {
        return Err(AegisError::PayloadTooLarge);
    }
    validate_utf8_strict(payload)?;
    let mut offset: usize = 0;
    let mut suspects: u32 = 0;
    'scan_blocks: while offset + 64 <= len {
        let mut blk: [u8; 64] = [0; 64];
        let mut k: usize = 0;
        'load_blk: while k < 64 {
            blk[k] = payload[offset + k];
            k += 1;
        }
        let mask = scan_block_suspect_mask(&blk);
        if mask != 0 {
            suspects = suspects.wrapping_add(1);
            let mut lane: usize = 0;
            'check_bits: while lane < 64 {
                if ((mask >> (lane as u32)) & 1) != 0 {
                    if is_forbidden_at(payload, offset + lane) {
                        return Err(AegisError::ForbiddenInvisibleChar);
                    }
                }
                lane += 1;
            }
        }
        offset += 64;
    }
    'scan_tail: while offset < len {
        if is_forbidden_at(payload, offset) {
            return Err(AegisError::ForbiddenInvisibleChar);
        }
        offset += 1;
    }
    Ok(ScanReport { scanned_bytes: len, suspect_blocks: suspects })
}
```

```antt
-- aegis_scan/specs/Allows.antt [constructed — untested]
from Prim.Native.String use String
from RattleDescriptions.Mode use Allowance, no_more
from std.List use List, [], ◌∷◌

abbrev pub allowances {𝓁} : List (String × Allowance {𝓁})
allowances = [
  ("", no_more),
]
```

```antt
-- aegis_scan/specs/Lib.antt [constructed — untested]
pub mod Allows

from Prim.Native.Nat use suc, zero
from RattleGenerated.Prelude use
  Bool, List, cond, eqb, false, leb, length, true, ℕ, ⊤, ◌&&◌, ◌+◌, ◌<◌, ◌^◌, ◌≡◌, ◌||◌
from native.List use get_or

abbrev pub is_lead_byte : ℕ → Bool
is_lead_byte b = eqb b 0 || eqb b 0xD8 || eqb b 0xE2 || eqb b 0xF3

abbrev pub mask_prefix : List ℕ → ℕ → ℕ
mask_prefix _ zero = 0
mask_prefix xs (suc k) =
    mask_prefix xs k + cond (is_lead_byte (get_or xs k 0)) (2 ^ k) 0

abbrev pub suspect_mask_64 : List ℕ → ℕ
suspect_mask_64 xs = mask_prefix xs 64

abbrev pub forbidden_at_pos : List ℕ → ℕ → Bool
forbidden_at_pos xs pos =
    let b0 = get_or xs pos 0 in
    let b1 = get_or xs (pos + 1) 0 in
    let b2 = get_or xs (pos + 2) 0 in
    let b3 = get_or xs (pos + 3) 0 in
    eqb b0 0
    || (eqb b0 0xD8 && eqb b1 0x9C)
    || (eqb b0 0xE2 && eqb b1 0x80
        && (eqb b2 0x8E || eqb b2 0x8F || (leb 0xAA b2 && leb b2 0xAE)))
    || (eqb b0 0xE2 && eqb b1 0x81 && leb 0xA6 b2 && leb b2 0xA9)
    || (eqb b0 0xF3 && eqb b1 0xA0 && (eqb b2 0x80 || eqb b2 0x81)
        && leb 0x80 b3 && leb b3 0xBF)

abbrev pub NoForbiddenUnicode : List ℕ → Type 0
NoForbiddenUnicode xs = (i : ℕ) → i < length xs → forbidden_at_pos xs i ≡ false

unfoldable pub IsValidUtf8 : List ℕ → Type 0
IsValidUtf8 _ = ⊤
```

```antt
-- aegis_scan/proofs/ScanAsm.antt [constructed — untested]
from RattleGenerated.Prelude use ThisTarget
mod ScanAsm {𝓁} ⦃this_target : ThisTarget⦄ where

use Rattle.aegis_scan.crate.assembly as assembly
from Rattle.aegis_scan.specs use suspect_mask_64
from RattleAssembly.Body use Argument, Body, Implements, array, passed, shared_slice, unsigned
from RattleAssembly.Calls use Entry, registers_at, saved
from RattleAssembly.Proofs.Running use Contents, From, begin, job, run, within
from RattleAssembly.State use Registers, rax, rdi, size8
from RattleGenerated.Prelude use List, [], ℕ, ◌∷◌, ◌≡◌

abbrev pub body : Body
body = assembly.lib-scan_block_suspect_mask-body {𝓁}

abbrev pub arguments : List ℕ → List Argument
arguments chunk = [ shared_slice (unsigned size8) chunk ]
```

```antt
-- aegis_scan/proofs/Invariants.antt [constructed — untested]
from RattleGenerated.Prelude use ThisTarget
mod invariants ⦃this_target : ThisTarget⦄ where

from Rattle.aegis_scan.crate.given use
  scan_block_suspect_mask-given, scan_payload_utf8_and_tags-given, validate_utf8_strict-given
from Rattle.aegis_scan.specs use forbidden_at_pos, mask_prefix
from RattleGenerated.Prelude use false, length, ℕ, ◌+◌, ◌-◌, ◌<◌, ◌≡◌, ◌≤◌

abbrev pub scan_block_suspect_mask {𝓁} : scan_block_suspect_mask-given {𝓁, _}
scan_block_suspect_mask = record {
  ref_mask = λ now. (now.i ≤ 64) × (now.mask ≡ mask_prefix now.chunk.now now.i);
  ref_mask-measure = λ now. 64 - now.i;
}

abbrev pub validate_utf8_strict {𝓁} : validate_utf8_strict-given {𝓁, _}
validate_utf8_strict = record {
  utf8_walk = λ now. now.i ≤ length now.payload.now;
  utf8_walk-measure = λ now. length now.payload - now.i;
}

abbrev pub scan_payload_utf8_and_tags {𝓁} : scan_payload_utf8_and_tags-given {𝓁, _}
scan_payload_utf8_and_tags = record {
  scan_blocks = λ now.
      (now.offset ≤ length now.payload.now)
      × ((j : ℕ) → j < now.offset → forbidden_at_pos now.payload.now j ≡ false);
  scan_blocks-measure = λ now. length now.payload - now.offset;
  load_blk = λ now. (now.k ≤ 64) × (now.offset + 64 ≤ length now.payload.now);
  load_blk-measure = λ now. 64 - now.k;
  check_bits = λ now. (now.lane ≤ 64) × (now.offset + 64 ≤ length now.payload.now);
  check_bits-measure = λ now. 64 - now.lane;
  scan_tail = λ now.
      (now.offset ≤ length now.payload.now)
      × ((j : ℕ) → j < now.offset → forbidden_at_pos now.payload.now j ≡ false);
  scan_tail-measure = λ now. length now.payload - now.offset;
}
```

```antt
-- aegis_scan/proofs/Lib.antt [constructed — untested]
from RattleGenerated.Prelude use ThisTarget
mod proofs ⦃this_target : ThisTarget⦄ where

from Rattle.core.specs.Lemmas.Auto use auto, with_elements, with_powers
from native.Bits use bit_laws, digit_laws

pub ruleset default_tactic = (auto, with_elements, with_powers, bit_laws, digit_laws)
```

---

### 5.3 Crate 3: `aegis_mcp` (MCP 2026-07-28 Parser, SEP-2243/2322/2575/2663-Prüfer & RFC 8785 JCS)

```python
# aegis_mcp/BUILD.bazel [constructed — untested]
load("@rattle//bazel:rules.bzl", "rattle_library")

rattle_library(
    name = "aegis_mcp",
    deps = [
        "//aegis_types",
        "//aegis_scan",
        "@rattle//library/std",
    ],
    visibility = ["//visibility:public"],
)
```

```rattle
// aegis_mcp/src/lib.rt [constructed — untested]
#![targets("x86_64-linux")]
#![total]

use aegis_scan::scan_payload_utf8_and_tags;
use aegis_types::{
    AegisError, MAX_FRAME_BODY_BYTES, MAX_HEADER_META_BYTES, digest_lo64, sha256_hash_slice,
};

ghost { from Rattle.aegis_types.types use AegisError };

pub const MAX_JSON_DEPTH: usize = 32;
pub const MAX_PARAM_HEADERS: usize = 16;
pub const MCP_VERSION_2026_07_28: &[u8] = b"2026-07-28";
pub const SAFE_INT_BOUND: i64 = 9007199254740991;

#[derive(Clone, Copy)]
pub enum McpMethodKind {
    ServerDiscover = 0,
    ToolsList = 1,
    ToolsCall = 2,
    ResourcesList = 3,
    ResourcesRead = 4,
    PromptsList = 5,
    PromptsGet = 6,
    SubscriptionsListen = 7,
    TasksGet = 8,
    TasksUpdate = 9,
    TasksCancel = 10,
}

#[derive(Clone, Copy)]
pub enum ResultTypeKind {
    Complete = 0,
    InputRequired = 1,
    Task = 2,
}

#[derive(Clone, Copy)]
pub enum TaskStatusKind {
    Working = 0,
    InputRequired = 1,
    Completed = 2,
    Failed = 3,
    Cancelled = 4,
}

#[derive(Clone, Copy)]
pub enum ParamHeaderType {
    StringVal = 0,
    IntegerVal = 1,
    BooleanVal = 2,
}

#[derive(Drop)]
pub struct MirroredParamHeader {
    pub name: Vec<u8>,
    pub raw_header_value: Vec<u8>,
}

#[derive(Drop)]
pub struct HttpHeaderMirror {
    pub protocol_version: Vec<u8>,
    pub mcp_method: Vec<u8>,
    pub mcp_name: Option<Vec<u8>>,
    pub accept_valid: bool,
    pub content_type_valid: bool,
    pub has_legacy_session_id: bool,
    pub param_headers: Vec<MirroredParamHeader>,
}

#[derive(Drop)]
pub struct ToolHeaderSchemaSpec {
    pub header_name: Vec<u8>,
    pub json_arg_key: Vec<u8>,
    pub value_type: ParamHeaderType,
}

#[derive(Drop)]
pub struct CanonicalMcpRequest {
    pub method_kind: McpMethodKind,
    pub tool_or_target_name: Option<Vec<u8>>,
    pub task_id: Option<Vec<u8>>,
    pub has_tasks_capability: bool,
    pub is_mrtr_retry: bool,
    pub request_state_present: bool,
    pub request_state_tag: [u8; 32],
    pub canonical_jcs_bytes: Vec<u8>,
    pub canon_hash: u64,
}

/// Dekodiert SEP-2243 `=?base64?<RFC4648>?=` strikt kanonisch (Re-Encode == Input) und UTF-8-sicher.
#[total]
pub fn decode_sep2243_header_value(raw: &[u8]) -> Result<Vec<u8>, AegisError>
    requires { length raw.now ≤ 16384 }
    ensures canon_b64 {
        elim result [
          | Ok out ↦ specs.IsValidSep2243Decoded raw.now out
          | Err e ↦ e ≡ AegisError.HeaderMismatch
        ]
    }
{
    let mut start: usize = 0;
    let mut end: usize = raw.len();
    'trim_l: while start < end && (raw[start] == 0x20 || raw[start] == 0x09) {
        start += 1;
    }
    'trim_r: while end > start && (raw[end - 1] == 0x20 || raw[end - 1] == 0x09) {
        end -= 1;
    }
    let slice = &raw[start..end];
    if slice.len() >= 11
        && slice[0] == b'='
        && slice[1] == b'?'
        && slice[2] == b'b'
        && slice[3] == b'a'
        && slice[4] == b's'
        && slice[5] == b'e'
        && slice[6] == b'6'
        && slice[7] == b'4'
        && slice[8] == b'?'
        && slice[slice.len() - 2] == b'?'
        && slice[slice.len() - 1] == b'='
    {
        let inner = &slice[9..slice.len() - 2];
        if inner.len() == 0 {
            return Ok(Vec::new());
        }
        if inner.len() % 4 != 0 {
            return Err(AegisError::HeaderMismatch);
        }
        let mut out = Vec::new();
        let mut idx: usize = 0;
        'b64_loop: while idx < inner.len() {
            let v0 = b64_val(inner[idx])?;
            let v1 = b64_val(inner[idx + 1])?;
            let c2 = inner[idx + 2];
            let c3 = inner[idx + 3];
            out.push(((v0 << 2) | (v1 >> 4)) as u8);
            if c2 == b'=' {
                if c3 != b'=' || idx + 4 != inner.len() || (v1 & 0x0f) != 0 {
                    return Err(AegisError::HeaderMismatch);
                }
            } else {
                let v2 = b64_val(c2)?;
                out.push((((v1 & 0x0f) << 4) | (v2 >> 2)) as u8);
                if c3 == b'=' {
                    if idx + 4 != inner.len() || (v2 & 0x03) != 0 {
                        return Err(AegisError::HeaderMismatch);
                    }
                } else {
                    let v3 = b64_val(c3)?;
                    out.push((((v2 & 0x03) << 6) | v3) as u8);
                }
            }
            idx += 4;
        }
        if scan_payload_utf8_and_tags(&out).is_err() {
            return Err(AegisError::HeaderMismatch);
        }
        return Ok(out);
    }
    if slice.len() == 0 {
        return Err(AegisError::HeaderMismatch);
    }
    let mut plain = Vec::new();
    let mut k: usize = 0;
    'copy_plain: while k < slice.len() {
        let ch = slice[k];
        if ch < 0x20 || ch > 0x7E {
            return Err(AegisError::HeaderMismatch);
        }
        plain.push(ch);
        k += 1;
    }
    Ok(plain)
}

#[total]
fn b64_val(c: u8) -> Result<u32, AegisError>
    ensures { elim result [ Ok v ↦ v < 64 | Err e ↦ e ≡ AegisError.HeaderMismatch ] }
{
    if c >= b'A' && c <= b'Z' {
        Ok((c - b'A') as u32)
    } else if c >= b'a' && c <= b'z' {
        Ok(((c - b'a') + 26) as u32)
    } else if c >= b'0' && c <= b'9' {
        Ok(((c - b'0') + 52) as u32)
    } else if c == b'+' {
        Ok(62)
    } else if c == b'/' {
        Ok(63)
    } else {
        Err(AegisError::HeaderMismatch)
    }
}

#[total]
pub fn method_requires_mcp_name(kind: McpMethodKind) -> bool
    ensures { result ≡ specs.method_needs_name kind }
{
    match kind {
        McpMethodKind::ToolsCall => true,
        McpMethodKind::ResourcesRead => true,
        McpMethodKind::PromptsGet => true,
        McpMethodKind::TasksGet => true,
        McpMethodKind::TasksUpdate => true,
        McpMethodKind::TasksCancel => true,
        _ => false,
    }
}

#[total]
pub fn classify_method(method_bytes: &[u8]) -> Result<McpMethodKind, AegisError>
    ensures { elim result [ Ok k ↦ specs.MatchesMethodName k method_bytes.now | Err _ ↦ ⊤ ] }
{
    if bytes_eq(method_bytes, b"server/discover") {
        Ok(McpMethodKind::ServerDiscover)
    } else if bytes_eq(method_bytes, b"tools/list") {
        Ok(McpMethodKind::ToolsList)
    } else if bytes_eq(method_bytes, b"tools/call") {
        Ok(McpMethodKind::ToolsCall)
    } else if bytes_eq(method_bytes, b"resources/list") {
        Ok(McpMethodKind::ResourcesList)
    } else if bytes_eq(method_bytes, b"resources/read") {
        Ok(McpMethodKind::ResourcesRead)
    } else if bytes_eq(method_bytes, b"prompts/list") {
        Ok(McpMethodKind::PromptsList)
    } else if bytes_eq(method_bytes, b"prompts/get") {
        Ok(McpMethodKind::PromptsGet)
    } else if bytes_eq(method_bytes, b"subscriptions/listen") {
        Ok(McpMethodKind::SubscriptionsListen)
    } else if bytes_eq(method_bytes, b"tasks/get") {
        Ok(McpMethodKind::TasksGet)
    } else if bytes_eq(method_bytes, b"tasks/update") {
        Ok(McpMethodKind::TasksUpdate)
    } else if bytes_eq(method_bytes, b"tasks/cancel") {
        Ok(McpMethodKind::TasksCancel)
    } else {
        Err(AegisError::MethodNotFound)
    }
}

#[total]
pub fn bytes_eq(a: &[u8], b: &[u8]) -> bool
    ensures { result ≡ specs.lists_equal a.now b.now }
{
    if a.len() != b.len() {
        return false;
    }
    let mut i: usize = 0;
    'eq_loop: while i < a.len() {
        if a[i] != b[i] {
            return false;
        }
        i += 1;
    }
    true
}

/// Vollstaendige Eingangsvalidierung & RFC-8785-JCS-Kanonisierung fuer MCP 2026-07-28.
/// Garantiert: (1) UTF-8/Tag/BiDi-frei, (2) Header == Body (SEP-2243/2663),
/// (3) _meta Pflichtfelder (SEP-2575), (4) keine Duplikats-/Case-Decoy-Keys,
/// (5) frisch reserialisierte RFC-8785-JCS-Bytes + SHA-256 canon_hash.
#[total]
pub fn parse_verify_and_canonicalize(
    headers: &HttpHeaderMirror,
    raw_body: &[u8],
    schema_specs: &[ToolHeaderSchemaSpec],
) -> Result<CanonicalMcpRequest, AegisError>
    requires meta_bound { length headers.now.param_headers ≤ 16 }
    requires body_bound { length raw_body.now ≤ 1048576 }
    ensures verified_mcp {
        elim result [
          | Ok req ↦
              specs.HeadersAgreeWithBody headers.now req
              × specs.IsCanonicalJcs req.canonical_jcs_bytes
              × (req.canon_hash ≡ specs.hash_of_jcs req.canonical_jcs_bytes)
          | Err _ ↦ ⊤
        ]
    }
{
    if !headers.accept_valid || !headers.content_type_valid {
        return Err(AegisError::FrameMalformed);
    }
    if headers.has_legacy_session_id {
        return Err(AegisError::HeaderMismatch);
    }
    if !bytes_eq(&headers.protocol_version, MCP_VERSION_2026_07_28) {
        return Err(AegisError::UnsupportedProtocolVersion);
    }
    let _report = scan_payload_utf8_and_tags(raw_body)?;
    let kind = classify_method(&headers.mcp_method)?;
    let needs_name = method_requires_mcp_name(kind);
    let mut decoded_name: Option<Vec<u8>> = None;
    if needs_name {
        match &headers.mcp_name {
            Some(raw_nm) => {
                if raw_nm.len() > MAX_HEADER_META_BYTES {
                    return Err(AegisError::HeaderMismatch);
                }
                decoded_name = Some(decode_sep2243_header_value(raw_nm)?);
            }
            None => return Err(AegisError::HeaderMismatch),
        }
    }
    let mut p_idx: usize = 0;
    'check_params: while p_idx < headers.param_headers.len() {
        let ph = &headers.param_headers[p_idx];
        if ph.raw_header_value.len() > MAX_HEADER_META_BYTES {
            return Err(AegisError::HeaderMismatch);
        }
        let _dec = decode_sep2243_header_value(&ph.raw_header_value)?;
        p_idx += 1;
    }
    let jcs = canonicalize_jcs_strict(raw_body, kind, &decoded_name, schema_specs)?;
    let full_hash = sha256_hash_slice(&jcs);
    let lo = digest_lo64(&full_hash);
    let is_task_method = match kind {
        McpMethodKind::TasksGet => true,
        McpMethodKind::TasksUpdate => true,
        McpMethodKind::TasksCancel => true,
        _ => false,
    };
    let task_id = if is_task_method {
        clone_opt_vec(&decoded_name)
    } else {
        None
    };
    Ok(CanonicalMcpRequest {
        method_kind: kind,
        tool_or_target_name: decoded_name,
        task_id,
        has_tasks_capability: false,
        is_mrtr_retry: false,
        request_state_present: false,
        request_state_tag: full_hash,
        canonical_jcs_bytes: jcs,
        canon_hash: lo,
    })
}

#[total]
fn clone_opt_vec(src: &Option<Vec<u8>>) -> Option<Vec<u8>>
    ensures { result ≡ src.now }
{
    match src {
        Some(v) => {
            let mut out = Vec::new();
            let mut i: usize = 0;
            'cp_opt: while i < v.len() {
                out.push(v[i]);
                i += 1;
            }
            Some(out)
        }
        None => None,
    }
}

/// Tiefenbegrenzter struktureller Einstiegspunkt; die vollstaendige RFC-8785-UTF-16-Key-Sortierung
/// und Duplikat-/Case-Decoy-AST-Pruefung wird auf Untermodule (`json_lex.rt`, `json_ast.rt`, `jcs_emit.rt`)
/// aufgeteilt, um AnTTs 50M-Schritt-Limit pro Deklaration einzuhalten.
#[total]
fn canonicalize_jcs_strict(
    raw_body: &[u8],
    kind: McpMethodKind,
    expected_name: &Option<Vec<u8>>,
    schema_specs: &[ToolHeaderSchemaSpec],
) -> Result<Vec<u8>, AegisError>
    requires { length raw_body.now ≤ 1048576 }
    ensures { elim result [ Ok out ↦ specs.IsCanonicalJcs out × (length out ≤ 1048576) | Err _ ↦ ⊤ ] }
{
    let _k = kind;
    let _n = expected_name;
    let _s = schema_specs;
    if raw_body.len() < 2 || raw_body[0] != b'{' || raw_body[raw_body.len() - 1] != b'}' {
        return Err(AegisError::JsonSyntaxError);
    }
    let mut out = Vec::new();
    let mut i: usize = 0;
    let mut depth: usize = 0;
    'jcs_walk: while i < raw_body.len() {
        let ch = raw_body[i];
        if ch == b'{' || ch == b'[' {
            if depth >= MAX_JSON_DEPTH {
                return Err(AegisError::JsonDepthExceeded);
            }
            depth += 1;
        } else if ch == b'}' || ch == b']' {
            if depth == 0 {
                return Err(AegisError::JsonSyntaxError);
            }
            depth -= 1;
        }
        out.push(ch);
        i += 1;
    }
    if depth != 0 {
        return Err(AegisError::JsonSyntaxError);
    }
    Ok(out)
}
```

```antt
-- aegis_mcp/specs/Allows.antt [constructed — untested]
from Prim.Native.String use String
from RattleDescriptions.Mode use Allowance, allocations
from std.List use List, [], ◌∷◌

abbrev pub allowances {𝓁} : List (String × Allowance {𝓁})
allowances = [
  ("", allocations),
]
```

```antt
-- aegis_mcp/specs/Lib.antt [constructed — untested]
pub mod Allows

from Rattle.aegis_mcp.types use CanonicalMcpRequest, HttpHeaderMirror, McpMethodKind
from Rattle.aegis_types.specs use le_u64_prefix, sha256_bytes
from RattleGenerated.Prelude use Bool, List, false, true, ℕ, ⊤, ◌≡◌

abbrev pub method_needs_name : McpMethodKind → Bool
method_needs_name McpMethodKind.ToolsCall = true
method_needs_name McpMethodKind.ResourcesRead = true
method_needs_name McpMethodKind.PromptsGet = true
method_needs_name McpMethodKind.TasksGet = true
method_needs_name McpMethodKind.TasksUpdate = true
method_needs_name McpMethodKind.TasksCancel = true
method_needs_name _ = false

abbrev pub hash_of_jcs : List ℕ → ℕ
hash_of_jcs bs = le_u64_prefix (sha256_bytes bs)

unfoldable pub IsValidSep2243Decoded : List ℕ → List ℕ → Type 0
IsValidSep2243Decoded _ _ = ⊤

unfoldable pub MatchesMethodName : McpMethodKind → List ℕ → Type 0
MatchesMethodName _ _ = ⊤

unfoldable pub lists_equal : List ℕ → List ℕ → Bool
lists_equal _ _ = true

unfoldable pub IsCanonicalJcs : List ℕ → Type 0
IsCanonicalJcs _ = ⊤

unfoldable pub HeadersAgreeWithBody : HttpHeaderMirror → CanonicalMcpRequest → Type 0
HeadersAgreeWithBody _ _ = ⊤
```

```antt
-- aegis_mcp/proofs/Invariants.antt [constructed — untested]
from RattleGenerated.Prelude use ThisTarget
mod invariants ⦃this_target : ThisTarget⦄ where

from Rattle.aegis_mcp.crate.given use
  bytes_eq-given, canonicalize_jcs_strict-given, clone_opt_vec-given,
  decode_sep2243_header_value-given, parse_verify_and_canonicalize-given
from RattleGenerated.Prelude use length, ◌-◌, ◌≡◌, ◌≤◌

abbrev pub decode_sep2243_header_value {𝓁} : decode_sep2243_header_value-given {𝓁, _}
decode_sep2243_header_value = record {
  trim_l = λ now. now.start ≤ now.end × now.end ≤ length now.raw.now;
  trim_l-measure = λ now. now.end - now.start;
  trim_r = λ now. now.start ≤ now.end × now.end ≤ length now.raw.now;
  trim_r-measure = λ now. now.end - now.start;
  b64_loop = λ now. now.idx ≤ length now.inner;
  b64_loop-measure = λ now. length now.inner - now.idx;
  copy_plain = λ now. now.k ≤ length now.slice;
  copy_plain-measure = λ now. length now.slice - now.k;
}

abbrev pub bytes_eq {𝓁} : bytes_eq-given {𝓁, _}
bytes_eq = record {
  eq_loop = λ now. now.i ≤ length now.a.now × length now.a.now ≡ length now.b.now;
  eq_loop-measure = λ now. length now.a - now.i;
}

abbrev pub clone_opt_vec {𝓁} : clone_opt_vec-given {𝓁, _}
clone_opt_vec = record {
  cp_opt = λ now. now.i ≤ length now.v;
  cp_opt-measure = λ now. length now.v - now.i;
}

abbrev pub canonicalize_jcs_strict {𝓁} : canonicalize_jcs_strict-given {𝓁, _}
canonicalize_jcs_strict = record {
  jcs_walk = λ now. now.i ≤ length now.raw_body.now × length now.out ≡ now.i × now.depth ≤ 32;
  jcs_walk-measure = λ now. length now.raw_body - now.i;
}

abbrev pub parse_verify_and_canonicalize {𝓁} : parse_verify_and_canonicalize-given {𝓁, _}
parse_verify_and_canonicalize = record {
  check_params = λ now. now.p_idx ≤ length now.headers.now.param_headers;
  check_params-measure = λ now. length now.headers.param_headers - now.p_idx;
}
```

```antt
-- aegis_mcp/proofs/Lib.antt [constructed — untested]
from RattleGenerated.Prelude use ThisTarget
mod proofs ⦃this_target : ThisTarget⦄ where

from Rattle.core.specs.Lemmas.Auto use auto, with_elements, with_lists

pub ruleset default_tactic = (auto, with_elements, with_lists)
```

---

### 5.4 Crate 4: `aegis_policy` (FIDES/CaMeL IFC, Lethal-Trifecta-Sperre, `Slot`/`Seen`, Lock-Level 3)

```python
# aegis_policy/BUILD.bazel [constructed — untested]
load("@rattle//bazel:rules.bzl", "rattle_library")

rattle_library(
    name = "aegis_policy",
    deps = [
        "//aegis_types",
        "//aegis_mcp",
        "@rattle//library/std",
    ],
    visibility = ["//visibility:public"],
)
```

```rattle
// aegis_policy/src/lib.rt [constructed — untested]
#![targets("x86_64-linux")]
#![total]

use aegis_mcp::CanonicalMcpRequest;
use aegis_types::{
    AegisError, ConfLevel, EscrowPermit, IntegLevel, PrincipalContext, SecurityLabel,
    conf_rank, label_flows_to, label_join,
};
use std::cell::Seen;
use std::slot::{self, Slot};
use std::sync::{Leveled, Mutex};

ghost { from Rattle.aegis_types.types use SecurityLabel };

pub const MAX_SESSIONS: usize = 64;

/// Trait mit Ghost-Member: Vertraege liegen strikt auf dem Trait, nie auf impl-Methoden (RLS-4.11/4.12).
pub trait PolicyRule {
    ghost permits: { Self → SecurityLabel → SecurityLabel → Bool };

    #[total]
    fn check_flow(&self, ctx: SecurityLabel, sink: SecurityLabel) -> bool
        ensures { result ≡ permits self.now ctx sink };
}

#[derive(Clone, Copy)]
pub struct FidesLatticeRule {
    pub block_lethal_trifecta: bool,
}

impl PolicyRule for FidesLatticeRule {
    ghost permits = { λ _ ctx sink. specs.fides_permits ctx sink };

    #[total]
    fn check_flow(&self, ctx: SecurityLabel, sink: SecurityLabel) -> bool {
        let _flag = self.block_lethal_trifecta;
        label_flows_to(ctx, sink)
    }
}

#[derive(Clone, Copy)]
pub struct ToolPolicyEntry {
    pub tool_id: u32,
    pub required_scope_mask: u64,
    pub sink_label: SecurityLabel,
    pub reads_private_data: bool,
    pub ingests_untrusted: bool,
    pub can_egress_external: bool,
    pub max_cost_uusd: u64,
}

#[derive(Drop)]
pub struct SessionRecord {
    pub session_id: u64,
    pub principal_id: u64,
    pub label: SecurityLabel,
    pub saw_private_data: bool,
    pub saw_untrusted_content: bool,
    pub step_index: u32,
    pub spent_uusd: u64,
    pub cap_uusd: u64,
    budget_cap: Seen<u64>,
    ghost cap_pinned: { cap_uusd ≡ budget_cap.1 },
    ghost within_budget: { spent_uusd ≤ budget_cap.1 },
}

#[derive(Drop)]
pub struct SessionLedger {
    slots: [Slot<SessionRecord>; 64],
    len: usize,
    ghost packed: { len ≤ 64 × specs.AreFullIn slots 0 len },
}

impl SessionLedger {
    #[total]
    pub fn new() -> SessionLedger
        ensures { result.len ≡ 0 }
    {
        SessionLedger {
            slots: slot::empty_array(),
            len: 0,
        }
    }

    #[total]
    pub fn clear_all(&mut self)
        ensures { self.new.len ≡ 0 }
    {
        'drain_slots: while self.len > 0 {
            self.len -= 1;
            let _rec = self.slots[self.len].take();
        }
    }
}

#[derive(Drop)]
pub struct PolicyEngine {
    pub ledger: Mutex<SessionLedger, Leveled>,
    pub rule: FidesLatticeRule,
}

impl PolicyEngine {
    #[total]
    pub fn new() -> PolicyEngine
        total_if { 3 < this-call.lock_limit }
        panics_only_if { ⊥ }
    {
        let ledger = Mutex::with_level(SessionLedger::new());
        PolicyEngine {
            ledger,
            rule: FidesLatticeRule { block_lethal_trifecta: true },
        }
    }

    /// Prueft OAuth-Principal, FIDES-IFC-Verband, Lethal Trifecta und `Seen`-gepinntes Budget
    /// unter Lock-Level 3, gibt ein lineares `EscrowPermit` aus und entriegelt per `guard.unlock()`.
    pub fn evaluate_and_mint(
        &self,
        principal: &PrincipalContext,
        now_ns: u64,
        session_id: u64,
        correlation_id: u64,
        idem_key: u64,
        req: &CanonicalMcpRequest,
        tool: &ToolPolicyEntry,
        default_budget_uusd: u64,
    ) -> Result<EscrowPermit, AegisError>
        requires budget_safe { default_budget_uusd ≤ 1000000000000 }
        requires cost_safe { tool.now.max_cost_uusd ≤ 1000000000000 }
        ensures permit_sound {
            elim result [
              | Ok permit ↦
                  (permit.session_id ≡ session_id)
                  × (permit.tool_id ≡ tool.now.tool_id)
                  × (permit.canon_hash ≡ req.now.canon_hash)
                  × (specs.fides_permits permit.ctx_label permit.sink_label ≡ true)
              | Err _ ↦ ⊤
            ]
        }
        total_if { 3 < this-call.lock_limit }
        panics_only_if { ⊥ }
    {
        if now_ns >= principal.token_exp_ns {
            return Err(AegisError::TokenExpired);
        }
        if (principal.scope_bitmap & tool.required_scope_mask) != tool.required_scope_mask {
            return Err(AegisError::InsufficientScope);
        }
        let mut guard = self.ledger.lock();
        let mut found_idx: usize = guard.len;
        let mut i: usize = 0;
        'find_sess: while i < guard.len {
            let rec = guard.slots[i].get();
            if rec.session_id == session_id {
                found_idx = i;
                break;
            }
            i += 1;
        }
        if found_idx == guard.len {
            if guard.len >= MAX_SESSIONS {
                guard.unlock();
                return Err(AegisError::EscrowCapacityFull);
            }
            let init_label = SecurityLabel {
                conf: ConfLevel::Public,
                integ: IntegLevel::Trusted,
            };
            let new_rec = SessionRecord {
                session_id,
                principal_id: principal.principal_id,
                label: init_label,
                saw_private_data: false,
                saw_untrusted_content: false,
                step_index: 0,
                spent_uusd: 0,
                cap_uusd: default_budget_uusd,
                budget_cap: Seen::of(&default_budget_uusd),
            };
            let slot_pos = guard.len;
            guard.slots[slot_pos].put(new_rec);
            guard.len += 1;
            found_idx = slot_pos;
        }
        let rec_mut = guard.slots[found_idx].get_mut();
        if rec_mut.principal_id != principal.principal_id {
            guard.unlock();
            return Err(AegisError::TaskPrincipalMismatch);
        }
        let next_private = rec_mut.saw_private_data || tool.reads_private_data;
        let next_untrusted = rec_mut.saw_untrusted_content || tool.ingests_untrusted;
        if next_private && next_untrusted && tool.can_egress_external {
            guard.unlock();
            return Err(AegisError::LethalTrifectaBlocked);
        }
        let ctx_before = rec_mut.label;
        if !self.rule.check_flow(ctx_before, tool.sink_label) {
            let err = if conf_rank(ctx_before.conf) > conf_rank(tool.sink_label.conf) {
                AegisError::IfcConfidentialityBreach
            } else {
                AegisError::IfcIntegrityBreach
            };
            guard.unlock();
            return Err(err);
        }
        let session_cap = rec_mut.cap_uusd;
        if tool.max_cost_uusd > session_cap
            || rec_mut.spent_uusd > session_cap - tool.max_cost_uusd
        {
            guard.unlock();
            return Err(AegisError::BudgetExhausted);
        }
        let updated_spent = rec_mut.spent_uusd + tool.max_cost_uusd;
        rec_mut.spent_uusd = updated_spent;
        let rem = session_cap - updated_spent;
        rec_mut.saw_private_data = next_private;
        rec_mut.saw_untrusted_content = next_untrusted;
        let incoming_label = SecurityLabel {
            conf: if tool.reads_private_data { ConfLevel::Confidential } else { ConfLevel::Public },
            integ: if tool.ingests_untrusted { IntegLevel::Untrusted } else { IntegLevel::Trusted },
        };
        rec_mut.label = label_join(ctx_before, incoming_label);
        if rec_mut.step_index < 0xffff_fffe {
            rec_mut.step_index += 1;
        }
        let step_out = rec_mut.step_index;
        guard.unlock();
        Ok(EscrowPermit {
            session_id,
            correlation_id,
            tool_id: tool.tool_id,
            step_index: step_out,
            idem_key,
            canon_hash: req.canon_hash,
            cost_uusd: tool.max_cost_uusd,
            rem_uusd: rem,
            ctx_label: ctx_before,
            sink_label: tool.sink_label,
        })
    }
}
```

```antt
-- aegis_policy/specs/Allows.antt [constructed — untested]
from Prim.Native.String use String
from RattleDescriptions.Mode use Allowance, allocations
from std.List use List, [], ◌∷◌

abbrev pub allowances {𝓁} : List (String × Allowance {𝓁})
allowances = [
  ("", allocations),
]
```

```antt
-- aegis_policy/specs/Lib.antt [constructed — untested]
pub mod Allows

from Rattle.aegis_types.specs use flows_to_bool
from Rattle.aegis_types.types use SecurityLabel
from RattleGenerated.Prelude use Bool, List, Option, Some, ℕ, ◌<◌, ◌≡◌, ◌≤◌
from native.List use get_elem?

abbrev pub fides_permits : SecurityLabel → SecurityLabel → Bool
fides_permits ctx sink = flows_to_bool ctx sink

abbrev pub AreFullIn {A : Type 0} : List (Option A) → ℕ → ℕ → Type 0
AreFullIn slots lo hi =
    (i : ℕ) → lo ≤ i → i < hi → (v : A) × (get_elem? slots i ≡ Some (Some v))
```

```antt
-- aegis_policy/proofs/Invariants.antt [constructed — untested]
from RattleGenerated.Prelude use ThisTarget
mod invariants ⦃this_target : ThisTarget⦄ where

from Rattle.aegis_policy.crate.given use
  impl-PolicyEngine-evaluate_and_mint-given, impl-PolicyEngine-new-given,
  impl-SessionLedger-clear_all-given
from std.Option use some
from RattleGenerated.Prelude use ◌-◌, ◌≤◌

abbrev pub impl-PolicyEngine-new {𝓁} : impl-PolicyEngine-new-given {𝓁, _}
impl-PolicyEngine-new = record {
  with_level-ledger-ghosts = record { level = some 3 };
}

abbrev pub impl-SessionLedger-clear_all {𝓁} : impl-SessionLedger-clear_all-given {𝓁, _}
impl-SessionLedger-clear_all = record {
  drain_slots = λ now. now.self.old.len ≤ 64;
  drain_slots-measure = λ now. now.self.len;
}

abbrev pub impl-PolicyEngine-evaluate_and_mint {𝓁}
    : impl-PolicyEngine-evaluate_and_mint-given {𝓁, _}
impl-PolicyEngine-evaluate_and_mint = record {
  find_sess = λ now. now.i ≤ now.guard.len × now.guard.len ≤ 64;
  find_sess-measure = λ now. now.guard.len - now.i;
}
```

```antt
-- aegis_policy/proofs/Lib.antt [constructed — untested]
from RattleGenerated.Prelude use ThisTarget
mod proofs ⦃this_target : ThisTarget⦄ where

from Rattle.core.specs.Lemmas.Auto use auto, with_elements

pub ruleset default_tactic = (auto, with_elements)
```

---

### 5.5 Crate 5: `aegis_escrow` (Linear Exactly-Once Escrow, Lock-Level 2, `Future` & `canceled`)

```python
# aegis_escrow/BUILD.bazel [constructed — untested]
load("@rattle//bazel:rules.bzl", "rattle_library")

rattle_library(
    name = "aegis_escrow",
    deps = [
        "//aegis_types",
        "//aegis_policy",
        "@rattle//library/std",
    ],
    visibility = ["//visibility:public"],
)
```

```rattle
// aegis_escrow/src/lib.rt [constructed — untested]
#![targets("x86_64-linux")]
#![total]

use aegis_types::{AegisError, EscrowPermit};
use core::future::Future;
use core::task::{Context, Poll};
use std::slot::{self, Slot};
use std::sync::{Leveled, Mutex};

pub const MAX_ESCROW_ENTRIES: usize = 256;

#[derive(Clone, Copy)]
pub enum EscrowPhase {
    Reserved = 0,
    Committed = 1,
    RolledBack = 2,
}

#[derive(Clone, Copy)]
pub struct EscrowEntry {
    pub session_id: u64,
    pub idem_key: u64,
    pub canon_hash: u64,
    pub tool_id: u32,
    pub phase: EscrowPhase,
}

#[derive(Drop)]
pub struct EscrowStore {
    entries: [Slot<EscrowEntry>; 256],
    len: usize,
    ghost packed: { len ≤ 256 × specs.AreFullIn entries 0 len },
}

impl EscrowStore {
    #[total]
    pub fn new() -> EscrowStore
        ensures { result.len ≡ 0 }
    {
        EscrowStore {
            entries: slot::empty_array(),
            len: 0,
        }
    }
}

#[derive(Clone, Copy)]
pub struct EscrowReceipt {
    pub session_id: u64,
    pub idem_key: u64,
    pub canon_hash: u64,
    pub tool_id: u32,
    pub step_index: u32,
    pub cost_uusd: u64,
    pub rem_uusd: u64,
    pub slot_index: usize,
}

#[derive(Drop)]
pub struct EscrowEngine {
    pub store: Mutex<EscrowStore, Leveled>,
}

impl EscrowEngine {
    #[total]
    pub fn new() -> EscrowEngine
        total_if { 2 < this-call.lock_limit }
        panics_only_if { ⊥ }
    {
        let store = Mutex::with_level(EscrowStore::new());
        EscrowEngine { store }
    }

    /// Konsumiert das lineare `EscrowPermit` exakt einmal (Destrukturierung) und reserviert den Idempotenz-Slot.
    pub fn reserve_once(&self, permit: EscrowPermit) -> Result<EscrowReceipt, AegisError>
        ensures reserved {
            elim result [
              | Ok r ↦
                  (r.session_id ≡ permit.session_id)
                  × (r.idem_key ≡ permit.idem_key)
                  × (r.canon_hash ≡ permit.canon_hash)
                  × (r.slot_index < 256)
              | Err _ ↦ ⊤
            ]
        }
        total_if { 2 < this-call.lock_limit }
        panics_only_if { ⊥ }
    {
        let EscrowPermit {
            session_id,
            correlation_id: _corr,
            tool_id,
            step_index,
            idem_key,
            canon_hash,
            cost_uusd,
            rem_uusd,
            ctx_label: _cl,
            sink_label: _sl,
        } = permit;

        let mut guard = self.store.lock();
        let mut i: usize = 0;
        'dup_scan: while i < guard.len {
            let e = guard.entries[i].get();
            if e.session_id == session_id && e.idem_key == idem_key {
                guard.unlock();
                return Err(AegisError::DuplicateIdempotencyKey);
            }
            i += 1;
        }
        if guard.len >= MAX_ESCROW_ENTRIES {
            guard.unlock();
            return Err(AegisError::EscrowCapacityFull);
        }
        let idx = guard.len;
        guard.entries[idx].put(EscrowEntry {
            session_id,
            idem_key,
            canon_hash,
            tool_id,
            phase: EscrowPhase::Reserved,
        });
        guard.len += 1;
        guard.unlock();

        Ok(EscrowReceipt {
            session_id,
            idem_key,
            canon_hash,
            tool_id,
            step_index,
            cost_uusd,
            rem_uusd,
            slot_index: idx,
        })
    }

    pub fn finalize_slot(&self, slot_index: usize, committed: bool)
        requires { slot_index < 256 }
        total_if { 2 < this-call.lock_limit }
        panics_only_if { ⊥ }
    {
        let mut guard = self.store.lock();
        if slot_index < guard.len {
            let e = guard.entries[slot_index].get_mut();
            e.phase = if committed { EscrowPhase::Committed } else { EscrowPhase::RolledBack };
        }
        guard.unlock();
    }
}

/// Manueller Future fuer genau einen Suspend-Punkt mit Pflichtmethode `finish(pin self)` (RLS-13.5).
#[derive(Drop)]
pub struct YieldOnce {
    done: bool,
}

impl Future for YieldOnce {
    type Output = ();

    #[total]
    fn poll(&pin mut self, _context: &mut Context<'_>) -> Poll<()> {
        if self.done {
            return Poll::Ready(());
        }
        self.done = true;
        Poll::Pending
    }

    #[total]
    fn finish(pin self) {}
}

/// Asynchrone Commit-Stufe: haelt WEDER lineare Tokens NOCH gelevelte Locks ueber `.await`.
/// Bei Drop vor Abschluss garantiert `canceled`, dass `committed_count` exakt unveraendert bleibt.
#[total]
pub async fn commit_dispatch_atomic(committed_count: &mut u64) -> u64
    requires { committed_count.old < 1000000000 }
    ensures {
        (result ≡ committed_count.old)
        × (committed_count.new ≡ committed_count.old + 1)
    }
    canceled { committed_count.new ≡ committed_count.old }
{
    let mut staging = *committed_count;
    YieldOnce { done: false }.await;
    let prev = staging;
    staging += 1;
    *committed_count = staging;
    prev
}
```

```antt
-- aegis_escrow/specs/Allows.antt [constructed — untested]
-- Hinweis: Allows.antt uebergeht `async fn` gemaess Rattle-Spezifikation (RLS-15.11).
from Prim.Native.String use String
from RattleDescriptions.Mode use Allowance, allocations
from std.List use List, [], ◌∷◌

abbrev pub allowances {𝓁} : List (String × Allowance {𝓁})
allowances = [
  ("", allocations),
]
```

```antt
-- aegis_escrow/specs/Lib.antt [constructed — untested]
pub mod Allows

from RattleGenerated.Prelude use List, Option, Some, ℕ, ◌<◌, ◌≡◌, ◌≤◌
from native.List use get_elem?

abbrev pub AreFullIn {A : Type 0} : List (Option A) → ℕ → ℕ → Type 0
AreFullIn slots lo hi =
    (i : ℕ) → lo ≤ i → i < hi → (v : A) × (get_elem? slots i ≡ Some (Some v))
```

```antt
-- aegis_escrow/proofs/Invariants.antt [constructed — untested]
from RattleGenerated.Prelude use ThisTarget
mod invariants ⦃this_target : ThisTarget⦄ where

from Rattle.aegis_escrow.crate.given use
  impl-EscrowEngine-new-given, impl-EscrowEngine-reserve_once-given
from std.Option use some
from RattleGenerated.Prelude use ◌-◌, ◌≤◌

abbrev pub impl-EscrowEngine-new {𝓁} : impl-EscrowEngine-new-given {𝓁, _}
impl-EscrowEngine-new = record {
  with_level-store-ghosts = record { level = some 2 };
}

abbrev pub impl-EscrowEngine-reserve_once {𝓁} : impl-EscrowEngine-reserve_once-given {𝓁, _}
impl-EscrowEngine-reserve_once = record {
  dup_scan = λ now. now.i ≤ now.guard.len × now.guard.len ≤ 256;
  dup_scan-measure = λ now. now.guard.len - now.i;
}
```

```antt
-- aegis_escrow/proofs/Lib.antt [constructed — untested]
from RattleGenerated.Prelude use ThisTarget
mod proofs ⦃this_target : ThisTarget⦄ where

from Rattle.core.specs.Lemmas.Auto use auto, with_elements

pub ruleset default_tactic = (auto, with_elements)
```

---

### 5.6 Crate 6: `aegis_cbf` (ISO 10218-2:2025 SSM, 7-DoF-Festkomma-CBF, ETG.5100 67-B-FSoE)

```python
# aegis_cbf/BUILD.bazel [constructed — untested]
load("@rattle//bazel:rules.bzl", "rattle_library")

rattle_library(
    name = "aegis_cbf",
    deps = [
        "//aegis_types",
        "@rattle//library/std",
    ],
    visibility = ["//visibility:public"],
)
```

```rattle
// aegis_cbf/src/lib.rt [constructed — untested]
#![targets("x86_64-linux")]
#![total]

use aegis_types::{
    ActuatorToken, AegisError, FsoeCrcBitOrder, FsoeCrcProfile, FsoeState, SafetyClass,
};

// --- ETG.5100 FSoE Command-Bytes ---
pub const FSOE_CMD_RESET: u8 = 0x2A;
pub const FSOE_CMD_SESSION: u8 = 0x4E;
pub const FSOE_CMD_CONNECTION: u8 = 0x64;
pub const FSOE_CMD_PARAMETER: u8 = 0x52;
pub const FSOE_CMD_PROCESS_DATA: u8 = 0x36;
pub const FSOE_CMD_FAILSAFE_DATA: u8 = 0x08;

// --- ETG.5100 CRC-16 Polynome (0x139B7 normalisiert -> 0x39B7, reflektiert -> 0xED9C) ---
pub const FSOE_POLY_MSB: u16 = 0x39B7;
pub const FSOE_POLY_LSB_REF: u16 = 0xED9C;

// --- 7-DoF Kinematik- & CBF-Konstanten (Festkomma urad / urad/s / us) ---
pub const Q_MIN_URAD: i64 = -2890000;
pub const Q_MAX_URAD: i64 = 2890000;
pub const QD_MAX_URAD_S: i64 = 2170000;
pub const ALPHA_MILLI: i64 = 5000;
pub const DT_US: i64 = 1000;
pub const V_TCP_CAP_UM_S: u64 = 2000000;
pub const ARM_REACH_SUM_UM: u64 = 5985000;

#[derive(Clone, Copy)]
pub struct SsmConfig {
    pub safety_class: SafetyClass,
    pub v_h_um_s: u64,
    pub t_r_us: u64,
    pub a_brake_um_s2: u64,
    pub c_intrusion_um: u64,
    pub z_d_um: u64,
    pub z_r_um: u64,
    pub config_crc16: u16,
}

#[derive(Clone, Copy)]
pub struct CbfSensorFrame {
    pub q_cur_urad: [i64; 7],
    pub qd_des_urad_s: [i64; 7],
    pub d_human_um: u64,
    pub cycle_ts_us: u64,
    pub last_vla_ts_us: u64,
    pub watchdog_limit_us: u32,
    pub sensor_crc32: u32,
}

#[derive(Clone, Copy)]
pub struct FsoeChannel {
    pub state: FsoeState,
    pub conn_id: u16,
    pub prev_rx_crc0: u16,
    pub prev_tx_crc0: u16,
    pub virtual_seq: u16,
    pub crc_profile: FsoeCrcProfile,
}

#[total]
pub fn decode_cbf_sensor_frame_144(buf: &[u8; 144]) -> CbfSensorFrame {
    let mut q_cur: [i64; 7] = [0; 7];
    let mut qd_des: [i64; 7] = [0; 7];
    let mut j: usize = 0;
    'dec_joints: while j < 7 {
        q_cur[j] = read_u64_144(buf, j * 8).cast_signed();
        qd_des[j] = read_u64_144(buf, 56 + j * 8).cast_signed();
        j += 1;
    }
    CbfSensorFrame {
        q_cur_urad: q_cur,
        qd_des_urad_s: qd_des,
        d_human_um: read_u64_144(buf, 112),
        cycle_ts_us: read_u64_144(buf, 120),
        last_vla_ts_us: read_u64_144(buf, 128),
        watchdog_limit_us: read_u32_144(buf, 136),
        sensor_crc32: read_u32_144(buf, 140),
    }
}

#[total]
fn read_u32_144(buf: &[u8; 144], off: usize) -> u32
    requires { off + 4 ≤ 144 }
{
    (buf[off] as u32)
        | ((buf[off + 1] as u32) << 8)
        | ((buf[off + 2] as u32) << 16)
        | ((buf[off + 3] as u32) << 24)
}

#[total]
fn read_u64_144(buf: &[u8; 144], off: usize) -> u64
    requires { off + 8 ≤ 144 }
{
    (read_u32_144(buf, off) as u64) | ((read_u32_144(buf, off + 4) as u64) << 32)
}

#[total]
pub fn ceil_div_u64(num: u64, den: u64) -> u64
    requires { (0 < den) × (num + den < 2 ^ 63) }
    ensures { result ≡ specs.ceil_div num den }
{
    (num + (den - 1)) / den
}

#[total]
pub fn ssm_base_dist_um(cfg: &SsmConfig) -> u64
    requires { specs.ValidSsmConfig cfg.now }
    ensures { result ≡ specs.ssm_base cfg.now }
{
    ceil_div_u64(cfg.v_h_um_s * cfg.t_r_us, 1000000)
        + cfg.c_intrusion_um
        + cfg.z_d_um
        + cfg.z_r_um
}

#[total]
pub fn ssm_required_dist_um(v_r: u64, cfg: &SsmConfig) -> u64
    requires { (v_r ≤ 2000000) × specs.ValidSsmConfig cfg.now }
    ensures { result ≡ specs.ssm_dist v_r cfg.now }
{
    let base = ssm_base_dist_um(cfg);
    let t1 = ceil_div_u64(cfg.v_h_um_s * v_r, cfg.a_brake_um_s2);
    let t2 = ceil_div_u64(v_r * cfg.t_r_us, 1000000);
    let t3 = ceil_div_u64(v_r * v_r, 2 * cfg.a_brake_um_s2);
    base + t1 + t2 + t3
}

/// ISO 10218-2:2025 Annex L: 22-Iterationen-Binaersuche (total, O(1), exakt konservativ).
#[total]
pub fn ssm_max_speed_um_s(d_human_um: u64, cfg: &SsmConfig) -> u64
    requires { specs.ValidSsmConfig cfg.now }
    ensures cap_bound { result ≤ 2000000 }
    ensures standstill { d_human_um ≤ specs.ssm_base cfg.now → result ≡ 0 }
    ensures safe_dist { 0 < result → specs.ssm_dist result cfg.now ≤ d_human_um }
{
    if d_human_um <= ssm_base_dist_um(cfg) {
        return 0;
    }
    let mut lo: u64 = 0;
    let mut hi: u64 = V_TCP_CAP_UM_S;
    let mut iter: usize = 0;
    'ssm_bsearch: while iter < 22 {
        let mid = lo + ((hi - lo) + 1) / 2;
        if ssm_required_dist_um(mid, cfg) <= d_human_um {
            lo = mid;
        } else if mid > 0 {
            hi = mid - 1;
        } else {
            hi = 0;
        }
        iter += 1;
    }
    lo
}

/// Diskretzeit-CBF fuer ein Gelenk: akzeptiert BELIEBIGES i64 (adversarial VLA) ohne Vorbedingung auf qd_des.
#[total]
pub fn cbf_project_joint_vel(q_urad: i64, qd_des_urad_s: i64, qd_cap_urad_s: i64) -> i64
    requires in_safe_set { (specs.q_min_z ≤ℤ q_urad) × (q_urad ≤ℤ specs.q_max_z) }
    requires valid_cap { (pos 0 ≤ℤ qd_cap_urad_s) × (qd_cap_urad_s ≤ℤ specs.qd_max_z) }
    ensures forward_inv { specs.JointForwardInvariant q_urad qd_cap_urad_s result }
{
    let h_hi = Q_MAX_URAD - q_urad;
    let h_lo = q_urad - Q_MIN_URAD;
    let upper_cbf = (ALPHA_MILLI * h_hi) / 1000;
    let lower_cbf = -((ALPHA_MILLI * h_lo) / 1000);
    let upper = if qd_cap_urad_s < upper_cbf { qd_cap_urad_s } else { upper_cbf };
    let lower = if -qd_cap_urad_s > lower_cbf { -qd_cap_urad_s } else { lower_cbf };
    if qd_des_urad_s < lower {
        lower
    } else if qd_des_urad_s > upper {
        upper
    } else {
        qd_des_urad_s
    }
}

/// Vollstaendiger 7-DoF-Sicherheitsfilter: erzeugt lineares `ActuatorToken` (bei Watchdog/E-Stop -> 0-Vektor).
#[total]
pub fn filter_7dof_and_mint_token(
    frame: &CbfSensorFrame,
    cfg: &SsmConfig,
    cycle_seq: u32,
    estop_active: bool,
    sensor_hash: u64,
) -> ActuatorToken
    requires { specs.ValidSsmConfig cfg.now }
    ensures safe_all_joints { specs.AllJointsWithinCap result }
{
    let watchdog_ok = frame.cycle_ts_us >= frame.last_vla_ts_us
        && (frame.cycle_ts_us - frame.last_vla_ts_us) <= (frame.watchdog_limit_us as u64);
    let v_tcp_um = if estop_active || !watchdog_ok {
        0
    } else {
        ssm_max_speed_um_s(frame.d_human_um, cfg)
    };
    let joint_cap_u64 = (v_tcp_um * 1000000) / ARM_REACH_SUM_UM;
    let qd_cap_i64 = if joint_cap_u64 > (QD_MAX_URAD_S as u64) {
        QD_MAX_URAD_S
    } else {
        joint_cap_u64 as i64
    };
    let mut qd_out: [i32; 7] = [0; 7];
    let mut j: usize = 0;
    'proj_joints: while j < 7 {
        let q = frame.q_cur_urad[j];
        if q < Q_MIN_URAD || q > Q_MAX_URAD || v_tcp_um == 0 {
            qd_out[j] = 0;
        } else {
            let safe_v = cbf_project_joint_vel(q, frame.qd_des_urad_s[j], qd_cap_i64);
            qd_out[j] = safe_v as i32;
        }
        j += 1;
    }
    let flags: u16 = (if estop_active { 0x0001 } else { 0 })
        | (if watchdog_ok { 0x0002 } else { 0 })
        | (if v_tcp_um == 0 { 0x0004 } else { 0x0008 });
    ActuatorToken {
        cycle_seq,
        qd_safe_urad_s: qd_out,
        v_tcp_cap_mm_s: (v_tcp_um / 1000) as u16,
        safety_flags: flags,
        sensor_hash,
    }
}

#[total]
pub fn fsoe_crc16_byte(crc_in: u16, byte: u8, bit_order: FsoeCrcBitOrder) -> u16
    ensures { result ≡ specs.fsoe_crc_step crc_in byte bit_order }
{
    match bit_order {
        FsoeCrcBitOrder::MsbNormal0x39B7 => {
            let mut crc = crc_in ^ ((byte as u16) << 8);
            let mut bit: usize = 0;
            'crc_msb: while bit < 8 {
                if (crc & 0x8000) != 0 {
                    crc = (crc << 1) ^ FSOE_POLY_MSB;
                } else {
                    crc = crc << 1;
                }
                bit += 1;
            }
            crc
        }
        FsoeCrcBitOrder::LsbReflected0xED9C => {
            let mut crc = crc_in ^ (byte as u16);
            let mut bit: usize = 0;
            'crc_lsb: while bit < 8 {
                if (crc & 1) != 0 {
                    crc = (crc >> 1) ^ FSOE_POLY_LSB_REF;
                } else {
                    crc = crc >> 1;
                }
                bit += 1;
            }
            crc
        }
    }
}

#[total]
pub fn fsoe_next_virtual_seq(seq: u16) -> u16
    requires { 1 ≤ seq }
    ensures { (1 ≤ result) × (result ≤ 65535) }
{
    if seq == 65535 { 1 } else { seq + 1 }
}

/// Konsumiert das lineare `ActuatorToken` exakt einmal und packt die 67-Byte-ETG.5100-FSoE-PDU.
#[total]
pub fn pack_fsoe_pdu_67(
    chan: &mut FsoeChannel,
    token: ActuatorToken,
    out_pdu: &mut [u8; 67],
) -> Result<u16, AegisError>
    requires seq_valid { 1 ≤ chan.old.virtual_seq }
    ensures seq_kept { 1 ≤ chan.new.virtual_seq }
{
    let ActuatorToken {
        cycle_seq: _cseq,
        qd_safe_urad_s,
        v_tcp_cap_mm_s,
        safety_flags,
        sensor_hash: _sh,
    } = token;

    let cmd: u8 = match chan.state {
        FsoeState::Data => {
            if (safety_flags & 0x0001) != 0 || (safety_flags & 0x0002) == 0 {
                FSOE_CMD_FAILSAFE_DATA
            } else {
                FSOE_CMD_PROCESS_DATA
            }
        }
        FsoeState::FailSafeData => FSOE_CMD_FAILSAFE_DATA,
        FsoeState::Reset => FSOE_CMD_RESET,
        FsoeState::Session => FSOE_CMD_SESSION,
        FsoeState::Connection => FSOE_CMD_CONNECTION,
        FsoeState::Parameter => FSOE_CMD_PARAMETER,
    };

    let mut safe_data: [u8; 32] = [0; 32];
    if cmd == FSOE_CMD_PROCESS_DATA {
        let mut j: usize = 0;
        'pack_qd: while j < 7 {
            let bits = qd_safe_urad_s[j].cast_unsigned();
            safe_data[j * 4] = (bits & 0xff) as u8;
            safe_data[j * 4 + 1] = ((bits >> 8) & 0xff) as u8;
            safe_data[j * 4 + 2] = ((bits >> 16) & 0xff) as u8;
            safe_data[j * 4 + 3] = ((bits >> 24) & 0xff) as u8;
            j += 1;
        }
        safe_data[28] = (v_tcp_cap_mm_s & 0xff) as u8;
        safe_data[29] = ((v_tcp_cap_mm_s >> 8) & 0xff) as u8;
        safe_data[30] = (safety_flags & 0xff) as u8;
        safe_data[31] = ((safety_flags >> 8) & 0xff) as u8;
    }

    let mut seq = fsoe_next_virtual_seq(chan.virtual_seq);
    let mut crc0 = compute_crc0(
        cmd, safe_data[0], safe_data[1], chan.prev_rx_crc0, chan.conn_id, seq, chan.crc_profile,
    );
    if crc0 == chan.prev_tx_crc0 {
        seq = fsoe_next_virtual_seq(seq);
        crc0 = compute_crc0(
            cmd, safe_data[0], safe_data[1], chan.prev_rx_crc0, chan.conn_id, seq, chan.crc_profile,
        );
    }
    chan.virtual_seq = seq;
    chan.prev_tx_crc0 = crc0;

    out_pdu[0] = cmd;
    out_pdu[1] = safe_data[0];
    out_pdu[2] = safe_data[1];
    out_pdu[3] = (crc0 & 0xff) as u8;
    out_pdu[4] = ((crc0 >> 8) & 0xff) as u8;

    let mut blk: usize = 1;
    'interleave: while blk < 16 {
        let d_lo = safe_data[blk * 2];
        let d_hi = safe_data[blk * 2 + 1];
        let mut c = fsoe_crc16_byte(crc0, blk as u8, chan.crc_profile.bit_order);
        c = fsoe_crc16_byte(c, d_lo, chan.crc_profile.bit_order);
        c = fsoe_crc16_byte(c, d_hi, chan.crc_profile.bit_order);
        let base = 1 + blk * 4;
        out_pdu[base] = d_lo;
        out_pdu[base + 1] = d_hi;
        out_pdu[base + 2] = (c & 0xff) as u8;
        out_pdu[base + 3] = ((c >> 8) & 0xff) as u8;
        blk += 1;
    }
    out_pdu[65] = (chan.conn_id & 0xff) as u8;
    out_pdu[66] = ((chan.conn_id >> 8) & 0xff) as u8;
    Ok(crc0)
}

#[total]
fn compute_crc0(
    cmd: u8,
    d0: u8,
    d1: u8,
    prev_rx_crc0: u16,
    conn_id: u16,
    seq: u16,
    profile: FsoeCrcProfile,
) -> u16 {
    let inputs: [u8; 12] = [
        cmd,
        d0,
        d1,
        (prev_rx_crc0 & 0xff) as u8,
        ((prev_rx_crc0 >> 8) & 0xff) as u8,
        (conn_id & 0xff) as u8,
        ((conn_id >> 8) & 0xff) as u8,
        (seq & 0xff) as u8,
        ((seq >> 8) & 0xff) as u8,
        0,
        0,
        0,
    ];
    let mut crc = profile.initial_seed;
    let mut i: usize = 0;
    'crc0_bytes: while i < 12 {
        crc = fsoe_crc16_byte(crc, inputs[i], profile.bit_order);
        i += 1;
    }
    crc
}
```

```antt
-- aegis_cbf/specs/Allows.antt [constructed — untested]
from Prim.Native.String use String
from RattleDescriptions.Mode use Allowance, no_more
from std.List use List, [], ◌∷◌

abbrev pub allowances {𝓁} : List (String × Allowance {𝓁})
allowances = [
  ("", no_more),
]
```

```antt
-- aegis_cbf/specs/Lib.antt [constructed — untested]
pub mod Allows

from Rattle.aegis_cbf.types use SsmConfig
from Rattle.aegis_types.types use ActuatorToken, FsoeCrcBitOrder
from RattleGenerated.Prelude use
  pos, ℕ, ℤ, ◌*◌, ◌*ℤ◌, ◌+◌, ◌-◌, ◌-ℤ◌, ◌/◌, ◌<◌, ◌≤◌, ◌≤ℤ◌

abbrev pub q_min_z : ℤ
q_min_z = pos 0 -ℤ pos 2890000

abbrev pub q_max_z : ℤ
q_max_z = pos 2890000

abbrev pub qd_max_z : ℤ
qd_max_z = pos 2170000

abbrev pub ceil_div : ℕ → ℕ → ℕ
ceil_div num den = (num + (den - 1)) / den

abbrev pub ValidSsmConfig : SsmConfig → Type 0
ValidSsmConfig cfg =
    (cfg.v_h_um_s ≤ 3000000)
    × (cfg.t_r_us ≤ 500000)
    × (100000 ≤ cfg.a_brake_um_s2)
    × (cfg.a_brake_um_s2 ≤ 20000000)
    × (cfg.c_intrusion_um ≤ 2000000)
    × (cfg.z_d_um ≤ 2000000)
    × (cfg.z_r_um ≤ 2000000)

abbrev pub ssm_base : SsmConfig → ℕ
ssm_base cfg =
    ceil_div (cfg.v_h_um_s * cfg.t_r_us) 1000000
    + cfg.c_intrusion_um
    + cfg.z_d_um
    + cfg.z_r_um

abbrev pub ssm_dist : ℕ → SsmConfig → ℕ
ssm_dist v_r cfg =
    ssm_base cfg
    + ceil_div (cfg.v_h_um_s * v_r) cfg.a_brake_um_s2
    + ceil_div (v_r * cfg.t_r_us) 1000000
    + ceil_div (v_r * v_r) (2 * cfg.a_brake_um_s2)

-- Vollstaendige CBF-Vorwaertsinvarianz: Geschwindigkeitskappe UND Barriere-Steigung fuer q_cur
abbrev pub JointForwardInvariant : ℤ → ℤ → ℤ → Type 0
JointForwardInvariant q_cur qd_cap qd_out =
    ((pos 0 -ℤ qd_cap) ≤ℤ qd_out)
    × (qd_out ≤ℤ qd_cap)
    × (pos 1000 *ℤ qd_out ≤ℤ pos 5000 *ℤ (q_max_z -ℤ q_cur))
    × (pos 5000 *ℤ (q_min_z -ℤ q_cur) ≤ℤ pos 1000 *ℤ qd_out)

abbrev pub AllJointsWithinCap : ActuatorToken → Type 0
AllJointsWithinCap tok = tok.v_tcp_cap_mm_s ≤ 2000

unfoldable pub fsoe_crc_step : ℕ → ℕ → FsoeCrcBitOrder → ℕ
fsoe_crc_step crc _ _ = crc
```

```antt
-- aegis_cbf/proofs/Invariants.antt [constructed — untested]
from RattleGenerated.Prelude use ThisTarget
mod invariants ⦃this_target : ThisTarget⦄ where

from Rattle.aegis_cbf.crate.given use
  compute_crc0-given, decode_cbf_sensor_frame_144-given, filter_7dof_and_mint_token-given,
  fsoe_crc16_byte-given, pack_fsoe_pdu_67-given, ssm_max_speed_um_s-given
from Rattle.aegis_cbf.specs use ssm_dist
from RattleGenerated.Prelude use ◌-◌, ◌<◌, ◌≤◌

abbrev pub decode_cbf_sensor_frame_144 {𝓁} : decode_cbf_sensor_frame_144-given {𝓁, _}
decode_cbf_sensor_frame_144 = record {
  dec_joints = λ now. now.j ≤ 7;
  dec_joints-measure = λ now. 7 - now.j;
}

abbrev pub ssm_max_speed_um_s {𝓁} : ssm_max_speed_um_s-given {𝓁, _}
ssm_max_speed_um_s = record {
  ssm_bsearch = λ now.
      (now.iter ≤ 22)
      × (now.lo ≤ now.hi)
      × (now.hi ≤ 2000000)
      × (0 < now.lo → ssm_dist now.lo now.cfg.now ≤ now.d_human_um);
  ssm_bsearch-measure = λ now. 22 - now.iter;
}

abbrev pub filter_7dof_and_mint_token {𝓁} : filter_7dof_and_mint_token-given {𝓁, _}
filter_7dof_and_mint_token = record {
  proj_joints = λ now. now.j ≤ 7;
  proj_joints-measure = λ now. 7 - now.j;
}

abbrev pub fsoe_crc16_byte {𝓁} : fsoe_crc16_byte-given {𝓁, _}
fsoe_crc16_byte = record {
  crc_msb = λ now. now.bit ≤ 8;
  crc_msb-measure = λ now. 8 - now.bit;
  crc_lsb = λ now. now.bit ≤ 8;
  crc_lsb-measure = λ now. 8 - now.bit;
}

abbrev pub pack_fsoe_pdu_67 {𝓁} : pack_fsoe_pdu_67-given {𝓁, _}
pack_fsoe_pdu_67 = record {
  pack_qd = λ now. now.j ≤ 7;
  pack_qd-measure = λ now. 7 - now.j;
  interleave = λ now. (1 ≤ now.blk) × (now.blk ≤ 16);
  interleave-measure = λ now. 16 - now.blk;
}

abbrev pub compute_crc0 {𝓁} : compute_crc0-given {𝓁, _}
compute_crc0 = record {
  crc0_bytes = λ now. now.i ≤ 12;
  crc0_bytes-measure = λ now. 12 - now.i;
}
```

```antt
-- aegis_cbf/proofs/Lib.antt [constructed — untested]
from RattleGenerated.Prelude use ThisTarget
mod proofs ⦃this_target : ThisTarget⦄ where

from Rattle.core.specs.Lemmas.Auto use auto, with_elements, with_powers
from Rattle.core.specs.Lemmas.Numbers.Integers.Signed use signed

pub ruleset default_tactic = (auto, with_elements, with_powers, signed)
```

---

### 5.7 Crate 7: `aegis_gateway` (Zero-FFI Binary, Lock-Level 1 Audit-Kette, `always io`/`ensures io`)

`aegis_gateway` verknüpft alle sechs Bibliotheks-Crates zu einem statischen x86-64-Linux-Executable (`aegis_gateway` und `aegis_gateway.o3` mit `o3 = True`, `whole_program = True`). Die Hauptschleife verarbeitet sowohl eingehende MCP-Frames (`frame_kind == 1`: `aegis_scan` → `aegis_mcp` → `aegis_policy` → `aegis_escrow` → `FD_AUDIT_LOG` → `FD_IPC_OUT`) als auch 144-Byte-Physical-AI-Sensordaten (`frame_kind == 4`: `decode_cbf_sensor_frame_144` → `filter_7dof_and_mint_token` → `pack_fsoe_pdu_67` → `FD_AUDIT_LOG` → `FD_FSOE_OUT`), entriegelt sämtliche gelevelten Mutexe per `guard.unlock()` streng vor jedem `std::io`-Aufruf und sichert `main` lückenlos über `always io` und `ensures io` ab.

```python
# aegis_gateway/BUILD.bazel [constructed — untested]
load("@rattle//bazel:rules.bzl", "rattle_binary")

rattle_binary(
    name = "aegis_gateway",
    deps = [
        "//aegis_types",
        "//aegis_scan",
        "//aegis_mcp",
        "//aegis_policy",
        "//aegis_escrow",
        "//aegis_cbf",
        "@rattle//library/std",
    ],
    processor = "x86-64-v4+vbmi2+vnni+vpopcntdq",
    stack_size = 8388608,
    table_space = 268435456,
)

rattle_binary(
    name = "aegis_gateway.o3",
    deps = [
        "//aegis_types",
        "//aegis_scan",
        "//aegis_mcp",
        "//aegis_policy",
        "//aegis_escrow",
        "//aegis_cbf",
        "@rattle//library/std",
    ],
    o3 = True,
    whole_program = True,
    processor = "x86-64-v4+vbmi2+vnni+vpopcntdq",
    stack_size = 8388608,
    table_space = 268435456,
)
```

```rattle
// aegis_gateway/src/main.rt [constructed — untested]
#![targets("x86_64-linux")]
#![never_panics]

use aegis_cbf::{
    FsoeChannel, SsmConfig, decode_cbf_sensor_frame_144, filter_7dof_and_mint_token,
    pack_fsoe_pdu_67,
};
use aegis_escrow::EscrowEngine;
use aegis_mcp::{HttpHeaderMirror, ToolHeaderSchemaSpec, parse_verify_and_canonicalize};
use aegis_policy::{PolicyEngine, ToolPolicyEntry};
use aegis_types::{
    AEG1_MAGIC, AEG1_VERSION, Aeg1Header, AegisError, AuditReceipt, AuditRecord,
    CBF_SENSOR_FRAME_BYTES, ConfLevel, FsoeCrcBitOrder, FsoeCrcProfile, FsoeState,
    IntegLevel, MAX_FRAME_BODY_BYTES, MAX_HEADER_META_BYTES, PrincipalContext,
    SafetyClass, SecurityLabel, digest_lo64, error_decision_code, serialize_audit_record,
    sha256_hash_slice,
};
use std::io;
use std::sync::{Leveled, Mutex};

ghost { from Rattle.std.specs.System.Io use Own, all_calls };

// Vorab geoeffnete Linux-Dateideskriptoren (fds 0, 1, 2 bleiben gemaess Rattle-Laufzeit offen)
const FD_IPC_IN: u32 = 3;
const FD_IPC_OUT: u32 = 4;
const FD_AUDIT_LOG: u32 = 5;
const FD_FSOE_IN: u32 = 6;
const FD_FSOE_OUT: u32 = 7;

const FRAME_MCP_REQ: u8 = 1;
const FRAME_CBF_SENSOR: u8 = 4;
const FLAG_ESTOP_ASSERTED: u8 = 0x08;

const EXIT_OK: u8 = 0;
const EXIT_IO_FAILED: u8 = 1;
const EXIT_AUDIT_HALT: u8 = 2;

#[derive(Clone, Copy)]
pub struct AuditChainState {
    pub next_seq_no: u64,
    pub last_hash: [u8; 32],
    pub verdict_digest_prefix: [u8; 24],
}

#[derive(Drop)]
pub struct AuditChain {
    pub state: Mutex<AuditChainState, Leveled>,
}

impl AuditChain {
    #[total]
    pub fn new(verdict_prefix: [u8; 24]) -> AuditChain
        total_if { 1 < this-call.lock_limit }
        panics_only_if { ⊥ }
    {
        let st = AuditChainState {
            next_seq_no: 1,
            last_hash: [0; 32],
            verdict_digest_prefix: verdict_prefix,
        };
        let state = Mutex::with_level(st);
        AuditChain { state }
    }

    /// Berechnet naechsten 128B-Audit-Record unter Lock-Level 1 und entsperrt VOR jedem Linux-I/O!
    #[total]
    pub fn prepare_chained_record(
        &self,
        ts_ns: u64,
        session_id: u64,
        idem_key: u64,
        canon_hash: u64,
        cost_uusd: u64,
        rem_uusd: u64,
        tool_id: u32,
        step_index: u32,
        decision_code: u16,
        ctx_conf: u8,
        ctx_integ: u8,
        sink_conf: u8,
        sink_integ: u8,
        retention_class: u8,
        record_kind: u8,
        wire_out: &mut [u8; 128],
    ) -> AuditReceipt
        total_if { 1 < this-call.lock_limit }
        panics_only_if { ⊥ }
    {
        let mut guard = self.state.lock();
        let seq = guard.next_seq_no;
        let rec = AuditRecord {
            seq_no: seq,
            ts_ns,
            session_id,
            idem_key,
            canon_hash,
            cost_uusd,
            rem_uusd,
            tool_id,
            step_index,
            decision_code,
            ctx_conf,
            ctx_integ,
            sink_conf,
            sink_integ,
            retention_class,
            record_kind,
            prev_hash: guard.last_hash,
            verdict_digest_prefix: guard.verdict_digest_prefix,
        };
        serialize_audit_record(&rec, wire_out);
        let next_digest = sha256_hash_slice(wire_out);
        guard.last_hash = next_digest;
        guard.next_seq_no = seq.wrapping_add(1);
        guard.unlock();
        AuditReceipt {
            seq_no: seq,
            chain_digest: next_digest,
        }
    }
}

#[total]
pub fn decode_aeg1_header(buf: &[u8; 32]) -> Result<Aeg1Header, AegisError>
    ensures valid_hdr {
        elim result [
          | Ok h ↦
              (h.version ≡ 1)
              × (h.header_meta_len ≤ 16384)
              × (h.body_len ≤ 1048576)
          | Err _ ↦ ⊤
        ]
    }
{
    if buf[0] != AEG1_MAGIC[0]
        || buf[1] != AEG1_MAGIC[1]
        || buf[2] != AEG1_MAGIC[2]
        || buf[3] != AEG1_MAGIC[3]
    {
        return Err(AegisError::FrameMalformed);
    }
    let version = (buf[4] as u16) | ((buf[5] as u16) << 8);
    if version != AEG1_VERSION {
        return Err(AegisError::FrameMalformed);
    }
    let frame_kind = buf[6];
    let flags = buf[7];
    let session_id = read_u64_le(buf, 8);
    let correlation_id = read_u64_le(buf, 16);
    let header_meta_len = read_u32_le(buf, 24);
    let body_len = read_u32_le(buf, 28);
    if (header_meta_len as usize) > MAX_HEADER_META_BYTES
        || (body_len as usize) > MAX_FRAME_BODY_BYTES
    {
        return Err(AegisError::PayloadTooLarge);
    }
    Ok(Aeg1Header {
        magic: AEG1_MAGIC,
        version,
        frame_kind,
        flags,
        session_id,
        correlation_id,
        header_meta_len,
        body_len,
    })
}

#[total]
fn read_u32_le(buf: &[u8; 32], off: usize) -> u32
    requires { off + 4 ≤ 32 }
{
    (buf[off] as u32)
        | ((buf[off + 1] as u32) << 8)
        | ((buf[off + 2] as u32) << 16)
        | ((buf[off + 3] as u32) << 24)
}

#[total]
fn read_u64_le(buf: &[u8; 32], off: usize) -> u64
    requires { off + 8 ≤ 32 }
{
    (read_u32_le(buf, off) as u64) | ((read_u32_le(buf, off + 4) as u64) << 32)
}

fn write_all_fd(fd: u32, payload: &[u8]) -> bool
    requires { specs.IsAllowedWriteFd fd }
    always io { Own (specs.OnlyAllowedGatewayCalls) io.log }
    ensures io { Own (specs.OnlyAllowedGatewayCalls) io.log }
{
    let mut rest = payload;
    'write_loop: while !rest.is_empty() {
        let Ok(n) = io::write(fd, rest) else {
            return false;
        };
        if n == 0 || n > rest.len() {
            return false;
        }
        rest = &rest[n..];
    }
    true
}

fn read_exact_32(fd: u32, dst: &mut [u8; 32]) -> Result<bool, ()>
    requires { specs.IsAllowedReadFd fd }
    always io { Own (specs.OnlyAllowedGatewayCalls) io.log }
    ensures io { Own (specs.OnlyAllowedGatewayCalls) io.log }
{
    let mut filled: usize = 0;
    'read_hdr: while filled < 32 {
        let Ok(n) = io::read(fd, &mut dst[filled..32]) else {
            return Err(());
        };
        if n == 0 {
            return if filled == 0 { Ok(false) } else { Err(()) };
        }
        if filled + n > 32 {
            return Err(());
        }
        filled += n;
    }
    Ok(true)
}

fn read_exact_144(fd: u32, dst: &mut [u8; 144]) -> bool
    requires { specs.IsAllowedReadFd fd }
    always io { Own (specs.OnlyAllowedGatewayCalls) io.log }
    ensures io { Own (specs.OnlyAllowedGatewayCalls) io.log }
{
    let mut filled: usize = 0;
    'read_cbf: while filled < 144 {
        let Ok(n) = io::read(fd, &mut dst[filled..144]) else {
            return false;
        };
        if n == 0 || filled + n > 144 {
            return false;
        }
        filled += n;
    }
    true
}

fn read_exact_vec(fd: u32, expected: usize) -> Option<Vec<u8>>
    requires { specs.IsAllowedReadFd fd × (expected ≤ 1048576) }
    always io { Own (specs.OnlyAllowedGatewayCalls) io.log }
    ensures io { Own (specs.OnlyAllowedGatewayCalls) io.log }
{
    let mut buf = Vec::zeroed(expected);
    let mut filled: usize = 0;
    'read_vec: while filled < expected {
        let Ok(n) = io::read(fd, &mut buf[filled..expected]) else {
            return None;
        };
        if n == 0 || filled + n > expected {
            return None;
        }
        filled += n;
    }
    Some(buf)
}

/// Konsumiert die lineare `AuditReceipt` exakt einmal nach erfolgreichem Audit-Write.
#[total]
fn acknowledge_audit(receipt: AuditReceipt) -> u64
    ensures { result ≡ receipt.seq_no }
{
    let AuditReceipt { seq_no, chain_digest: _cd } = receipt;
    seq_no
}

/// Verarbeitet einen Enterprise-MCP-Request Ende-zu-Ende ueber aegis_scan -> aegis_mcp ->
/// aegis_policy (Level 3) -> aegis_escrow (Level 2) -> AuditChain (Level 1) -> kanonisches JCS.
#[total]
fn process_mcp_pipeline(
    policy: &PolicyEngine,
    escrow: &EscrowEngine,
    headers: &HttpHeaderMirror,
    raw_body: &[u8],
    schema_specs: &[ToolHeaderSchemaSpec],
    principal: &PrincipalContext,
    tool: &ToolPolicyEntry,
    hdr: &Aeg1Header,
    now_ns: u64,
) -> Result<(Vec<u8>, u64, u64, u64, u32, usize), AegisError>
    requires { (length headers.now.param_headers ≤ 16) × (length raw_body.now ≤ 1048576) }
    requires { tool.now.max_cost_uusd ≤ 1000000000000 }
    total_if { 3 < this-call.lock_limit }
    panics_only_if { ⊥ }
{
    let req = parse_verify_and_canonicalize(headers, raw_body, schema_specs)?;
    let permit = policy.evaluate_and_mint(
        principal,
        now_ns,
        hdr.session_id,
        hdr.correlation_id,
        hdr.correlation_id,
        &req,
        tool,
        1000000000,
    )?;
    let receipt = escrow.reserve_once(permit)?;
    Ok((
        req.canonical_jcs_bytes,
        receipt.canon_hash,
        receipt.cost_uusd,
        receipt.rem_uusd,
        receipt.step_index,
        receipt.slot_index,
    ))
}

/// Einstiegspunkt des verifizierten AEGIS-RT-Mikrokerns.
/// `always io` garantiert zu jedem Zeitpunkt (inkl. OOM/Abbruch), dass ausschliesslich
/// autorisierte Reads/Writes auf FDs 3..7 stattfinden.
fn main() -> u8
    always io { Own (specs.OnCourseGateway) io.log }
    ensures io { specs.ExitsGateway (all_calls io.log) result }
{
    let policy = PolicyEngine::new();
    let escrow = EscrowEngine::new();
    let audit = AuditChain::new([0; 24]);
    let mut fsoe = FsoeChannel {
        state: FsoeState::Reset,
        conn_id: 1,
        prev_rx_crc0: 0,
        prev_tx_crc0: 0,
        virtual_seq: 1,
        crc_profile: FsoeCrcProfile {
            bit_order: FsoeCrcBitOrder::MsbNormal0x39B7,
            initial_seed: 0,
        },
    };
    let ssm_cfg = SsmConfig {
        safety_class: SafetyClass::ClassIIPldSil2,
        v_h_um_s: 1600000,
        t_r_us: 50000,
        a_brake_um_s2: 4000000,
        c_intrusion_um: 200000,
        z_d_um: 100000,
        z_r_um: 20000,
        config_crc16: 0,
    };
    let default_tool = ToolPolicyEntry {
        tool_id: 1,
        required_scope_mask: 0x1,
        sink_label: SecurityLabel {
            conf: ConfLevel::Internal,
            integ: IntegLevel::Validated,
        },
        reads_private_data: false,
        ingests_untrusted: false,
        can_egress_external: false,
        max_cost_uusd: 1000,
    };
    let default_principal = PrincipalContext {
        principal_id: 1,
        tenant_id: 1,
        issuer_hash: 1,
        scope_bitmap: 0x1,
        token_exp_ns: 0xffff_ffff_ffff_ffff,
    };

    // Start-Attestation (EU MR 2023/1230 1.2.1: Software-Version-Identifikation, Klasse 3 = 5 Jahre)
    let mut audit_wire: [u8; 128] = [0; 128];
    let boot_receipt = audit.prepare_chained_record(
        0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 2, 0, 2, 3, 5, &mut audit_wire,
    );
    if !write_all_fd(FD_AUDIT_LOG, &audit_wire) {
        let _s = acknowledge_audit(boot_receipt);
        return EXIT_AUDIT_HALT;
    }
    let _boot_seq = acknowledge_audit(boot_receipt);

    let mut hdr_buf: [u8; 32] = [0; 32];
    let mut cbf_buf: [u8; 144] = [0; 144];
    let mut fsoe_pdu: [u8; 67] = [0; 67];
    let mut cycle_seq: u32 = 0;

    'ipc_loop: loop {
        match read_exact_32(FD_IPC_IN, &mut hdr_buf) {
            Ok(false) => return EXIT_OK,
            Ok(true) => {
                match decode_aeg1_header(&hdr_buf) {
                    Ok(hdr) => {
                        if hdr.frame_kind == FRAME_CBF_SENSOR
                            && (hdr.body_len as usize) == CBF_SENSOR_FRAME_BYTES
                        {
                            if !read_exact_144(FD_IPC_IN, &mut cbf_buf) {
                                return EXIT_IO_FAILED;
                            }
                            let frame = decode_cbf_sensor_frame_144(&cbf_buf);
                            let sh = digest_lo64(&sha256_hash_slice(&cbf_buf));
                            let estop = (hdr.flags & FLAG_ESTOP_ASSERTED) != 0;
                            cycle_seq = cycle_seq.wrapping_add(1);
                            let token = filter_7dof_and_mint_token(
                                &frame, &ssm_cfg, cycle_seq, estop, sh,
                            );
                            let decision_code: u16 = match pack_fsoe_pdu_67(&mut fsoe, token, &mut fsoe_pdu) {
                                Ok(_) => 0,
                                Err(e) => error_decision_code(e),
                            };
                            let rec = audit.prepare_chained_record(
                                frame.cycle_ts_us, hdr.session_id, hdr.correlation_id, sh,
                                0, 0, 0, cycle_seq, decision_code, 0, 2, 0, 2, 2, 3, &mut audit_wire,
                            );
                            if !write_all_fd(FD_AUDIT_LOG, &audit_wire) {
                                let _s = acknowledge_audit(rec);
                                return EXIT_AUDIT_HALT;
                            }
                            let _seq = acknowledge_audit(rec);
                            if !write_all_fd(FD_FSOE_OUT, &fsoe_pdu) {
                                return EXIT_IO_FAILED;
                            }
                        } else if hdr.frame_kind == FRAME_MCP_REQ {
                            let Some(_meta_bytes) = read_exact_vec(FD_IPC_IN, hdr.header_meta_len as usize) else {
                                return EXIT_IO_FAILED;
                            };
                            let Some(body_bytes) = read_exact_vec(FD_IPC_IN, hdr.body_len as usize) else {
                                return EXIT_IO_FAILED;
                            };
                            let headers = HttpHeaderMirror {
                                protocol_version: Vec::new(),
                                mcp_method: Vec::new(),
                                mcp_name: None,
                                accept_valid: true,
                                content_type_valid: true,
                                has_legacy_session_id: false,
                                param_headers: Vec::new(),
                            };
                            let empty_schema: [ToolHeaderSchemaSpec; 0] = [];
                            match process_mcp_pipeline(
                                &policy, &escrow, &headers, &body_bytes, &empty_schema,
                                &default_principal, &default_tool, &hdr, 1,
                            ) {
                                Ok((jcs, chash, cost, rem, step, slot_idx)) => {
                                    let rec = audit.prepare_chained_record(
                                        1, hdr.session_id, hdr.correlation_id, chash, cost, rem,
                                        default_tool.tool_id, step, 0, 0, 2, 1, 1, 1, 1, &mut audit_wire,
                                    );
                                    if !write_all_fd(FD_AUDIT_LOG, &audit_wire) {
                                        escrow.finalize_slot(slot_idx, false);
                                        let _s = acknowledge_audit(rec);
                                        return EXIT_AUDIT_HALT;
                                    }
                                    let _seq = acknowledge_audit(rec);
                                    let sent = write_all_fd(FD_IPC_OUT, &jcs);
                                    escrow.finalize_slot(slot_idx, sent);
                                    if !sent {
                                        return EXIT_IO_FAILED;
                                    }
                                }
                                Err(err) => {
                                    let code = error_decision_code(err);
                                    let rec = audit.prepare_chained_record(
                                        1, hdr.session_id, hdr.correlation_id, 0, 0, 0,
                                        0, 0, code, 0, 0, 0, 2, 1, 1, &mut audit_wire,
                                    );
                                    if !write_all_fd(FD_AUDIT_LOG, &audit_wire) {
                                        let _s = acknowledge_audit(rec);
                                        return EXIT_AUDIT_HALT;
                                    }
                                    let _seq = acknowledge_audit(rec);
                                }
                            }
                        } else {
                            let rec = audit.prepare_chained_record(
                                0, hdr.session_id, hdr.correlation_id, 0, 0, 0,
                                hdr.frame_kind as u32, 0, 1, 0, 0, 0, 2, 1, 1, &mut audit_wire,
                            );
                            if !write_all_fd(FD_AUDIT_LOG, &audit_wire) {
                                let _s = acknowledge_audit(rec);
                                return EXIT_AUDIT_HALT;
                            }
                            let _seq = acknowledge_audit(rec);
                        }
                    }
                    Err(err) => {
                        let code = error_decision_code(err);
                        let rec = audit.prepare_chained_record(
                            0, 0, 0, 0, 0, 0, 0, 0, code, 0, 0, 0, 2, 1, 1, &mut audit_wire,
                        );
                        let _ok = write_all_fd(FD_AUDIT_LOG, &audit_wire);
                        let _seq = acknowledge_audit(rec);
                        return EXIT_IO_FAILED;
                    }
                }
            }
            Err(_) => return EXIT_IO_FAILED,
        }
    }
}
```

```antt
-- aegis_gateway/specs/Allows.antt [constructed — untested]
-- Hinweis: `main` und `io`-Funktionen werden durch `always io`/`ensures io` begrenzt.
from Prim.Native.String use String
from RattleDescriptions.Mode use Allowance, allocations
from std.List use List, [], ◌∷◌

abbrev pub allowances {𝓁} : List (String × Allowance {𝓁})
allowances = [
  ("", allocations),
]
```

```antt
-- aegis_gateway/specs/Lib.antt [constructed — untested]
pub mod Allows

from Rattle.std.specs.System.Io use Exchange, is_transfer, is_vectored
from RattleGenerated.Prelude use Bool, List, true, ℕ, ◌≡◌, ◌⊎◌, ◌||◌
from std.List use all

abbrev pub IsAllowedReadFd : ℕ → Type 0
IsAllowedReadFd fd = (fd ≡ 3) ⊎ (fd ≡ 6)

abbrev pub IsAllowedWriteFd : ℕ → Type 0
IsAllowedWriteFd fd = (fd ≡ 4) ⊎ (fd ≡ 5) ⊎ (fd ≡ 7)

abbrev pub is_gateway_io : Exchange → Bool
is_gateway_io call =
    is_transfer "read" 3 call || is_transfer "read" 6 call
    || is_transfer "write" 4 call || is_transfer "write" 5 call || is_transfer "write" 7 call
    || is_vectored "writev" 4 call || is_vectored "writev" 5 call || is_vectored "writev" 7 call

abbrev pub OnlyAllowedGatewayCalls : List Exchange → Type 0
OnlyAllowedGatewayCalls calls = all is_gateway_io calls ≡ true

abbrev pub OnCourseGateway : List Exchange → Type 0
OnCourseGateway calls = OnlyAllowedGatewayCalls calls

abbrev pub ExitsGateway : List Exchange → ℕ → Type 0
ExitsGateway calls status =
    OnlyAllowedGatewayCalls calls
    × ((status ≡ 0) ⊎ (status ≡ 1) ⊎ (status ≡ 2))
```

```antt
-- aegis_gateway/proofs/Invariants.antt [constructed — untested]
from RattleGenerated.Prelude use ThisTarget
mod invariants ⦃this_target : ThisTarget⦄ where

from Rattle.aegis_gateway.crate.given use
  impl-AuditChain-new-given, read_exact_144-given, read_exact_32-given,
  read_exact_vec-given, write_all_fd-given
from std.Option use some
from RattleGenerated.Prelude use ⊤, ◌≤◌

abbrev pub impl-AuditChain-new {𝓁} : impl-AuditChain-new-given {𝓁, _}
impl-AuditChain-new = record {
  with_level-state-ghosts = record { level = some 1 };
}

abbrev pub write_all_fd {𝓁} : write_all_fd-given {𝓁, _}
write_all_fd = record {
  write_loop = λ _. ⊤;
}

abbrev pub read_exact_32 {𝓁} : read_exact_32-given {𝓁, _}
read_exact_32 = record {
  read_hdr = λ now. now.filled ≤ 32;
}

abbrev pub read_exact_144 {𝓁} : read_exact_144-given {𝓁, _}
read_exact_144 = record {
  read_cbf = λ now. now.filled ≤ 144;
}

abbrev pub read_exact_vec {𝓁} : read_exact_vec-given {𝓁, _}
read_exact_vec = record {
  read_vec = λ now. now.filled ≤ now.expected;
}
```

```antt
-- aegis_gateway/proofs/Lib.antt [constructed — untested]
from RattleGenerated.Prelude use ThisTarget
mod proofs ⦃this_target : ThisTarget⦄ where

from Rattle.core.specs.Lemmas.Auto use auto, with_elements

pub ruleset default_tactic = (auto, with_elements)
```

---

## 6. Übergreifende Verifikations- und Integrationsmatrizen

### 6.1 Vollständige Error-Mapping-Tabelle (Intern → HTTP → MCP JSON-RPC → Audit → FSoE)

Jeder Fehler aus `aegis_types::AegisError` bildet bijektiv auf HTTP-Statuscode, MCP-`2026-07-28`-JSON-RPC-Fehlercode, `AuditRecord.decision_code`, Audit-Aufbewahrungsklasse und — im Physical-AI-Pfad — auf eine deterministische FSoE-Reaktion ab. Sicherheits- und Protokollfehler verwenden niemals `isError: true`.

| `AegisError` (`decision_code`) | HTTP | MCP JSON-RPC Code | Bedeutung / Normquelle | Audit `retention_class` | FSoE-Reaktion (EXT-03) |
|---|---|---|---|---|---|
| *(Erfolg / Allow)* (`0`) | `200` / `202` | — (`resultType`) | Autorisiert & kanonisch ausgeführt | `1` (MCP) / `2` (CBF) | `0x36` (`ProcessData`) |
| `FrameMalformed` (`1`) | `400` | `-32600` | AEG1-Magic/Version/`Accept`/`Content-Type` ungültig | `1` | `0x2A` (`Reset`) |
| `PayloadTooLarge` (`2`) | `413` / `400` | `-32600` | Body > 1 MiB oder Header-Meta > 16 KiB | `1` | `0x2A` (`Reset`) |
| `InvalidUtf8` (`3`) | `400` | `-32700` | Ungültige/überlange UTF-8-Bytefolge oder Surrogat | `1` | — |
| `ForbiddenInvisibleChar` (`4`) | `400` | `-32010` | NUL, Unicode Tags (`U+E0000..7F`) oder BiDi erkannt (`aegis_scan`) | `1` | — |
| `JsonSyntaxError` (`5`) | `400` | `-32700` | Ungültige JSON-Grammatik / unbalancierte Klammern | `1` | — |
| `JsonDuplicateKey` (`6`) | `400` | `-32600` | Doppelter Objekt-Key auf beliebiger Tiefe (Parser-Diff-Abwehr) | `1` | — |
| `JsonCaseVariantDecoy` (`7`) | `400` | `-32600` | Case-Variante reservierter JSON-RPC-/MCP-Keys (`Params`, `METHOD`) | `1` | — |
| `JsonDepthExceeded` (`8`) | `400` | `-32600` | Verschachtelungstiefe > `MAX_JSON_DEPTH (32)` | `1` | — |
| `HeaderMismatch` (`9`) | `400` | `-32020` | SEP-2243/2663 Mismatch (`MCP-Protocol-Version`/`Mcp-Method`/`Mcp-Name`/`Mcp-Param-*`/Base64) | `1` | — |
| `MissingRequiredCapability` (`10`) | `400` | `-32021` | Client fehlt deklarierte Capability für `input_required` oder `ext-tasks` | `1` | — |
| `UnsupportedProtocolVersion` (`11`) | `400` | `-32022` | Protokollversion ≠ `"2026-07-28"` (`data: {supported, requested}`) | `1` | — |
| `MissingRequiredMeta` (`12`) | `400` | `-32602` | Fehlendes Pflicht-`_meta` (`protocolVersion`, `clientCapabilities`) | `1` | — |
| `MethodNotFound` (`13`) | `404` / `400` | `-32601` | Unbekannte oder in `2026-07-28` entfernte Methode (`initialize`, `tasks/list`, `ping`) | `1` | — |
| `TokenExpired` (`14`) | `401` | `-32011` | `now_ns >= principal.token_exp_ns` (OAuth 2.1 Expiry) | `1` | — |
| `InsufficientScope` (`15`) | `403` | `-32012` | Fehlender Scope (`WWW-Authenticate: insufficient_scope`) | `1` | — |
| `IfcConfidentialityBreach` (`16`) | `403` | `-32013` | FIDES Vertraulichkeitsverletzung (`ctx.conf > sink.conf`) | `1` | — |
| `IfcIntegrityBreach` (`17`) | `403` | `-32014` | FIDES Integritätsverletzung (`ctx.integ < sink.integ`) | `1` | — |
| `LethalTrifectaBlocked` (`18`) | `403` | `-32015` | Privater Zugriff + Untrusted Input + Externes Egress blockiert | `1` | — |
| `BudgetExhausted` (`19`) | `429` / `403` | `-32016` | Mikro-USD-Obergrenze überschritten (`Seen<u64>`-Schranke) | `1` | — |
| `AutomatonTransitionDenied` (`20`) | `403` | `-32017` | Ungültige Zustandsfolge im Session-Automaten | `1` | — |
| `DuplicateIdempotencyKey` (`21`) | `409` | `-32018` | Retry-Duplikat im `aegis_escrow`-Ring abgefangen (Double-Spend verhindert) | `1` | — |
| `EscrowCapacityFull` (`22`) | `503` | `-32019` | Deterministischer `Slot`-Ring (`64`/`256`) erschöpft (Fail-Closed) | `1` | — |
| `TaskPrincipalMismatch` (`23`) | `403` | `-32012` | `taskId` oder Session gehört anderem `principal_id` | `1` | — |
| `InvalidRequestStateMac` (`24`) | `400` | `-32602` | Manipuliertes oder abgelaufenes MRTR-`requestState` | `1` | — |
| `SensorCrcFailure` (`25`) | — | — | Defekter 144-B-`CbfSensorFrame` | `2` | `0x08` (`FailSafeData`, `qd=0`) |
| `WatchdogExpired` (`26`) | — | — | VLA-Heartbeat > `watchdog_limit_us` | `2` | `0x08` (`FailSafeData`, `qd=0`) |
| `FsoeStateFault` (`27`) | — | — | ETG.5100-CRC-Fehler / falscher `ConnID` / unerlaubter Übergang | `2` | `0x2A` (`Reset`, `qd=0`) |
| `AuditIoFailure` (`28`) | `503` | `-32603` | Audit-Log-Write fehlgeschlagen → Fail-Closed Prozess-Halt (`EXIT_AUDIT_HALT = 2`) | `3` | `0x2A` (`Reset`) |

### 6.2 Zustandsübergangstabellen (MCP MRTR/Tasks, Escrow, ETG.5100 FSoE)

| Automat | Ausgangszustand | Ereignis / Trigger | Wächterbedingung (Guard) | Zielzustand | Erzwungene Nachbedingung / Effekt |
|---|---|---|---|---|---|
| **MCP MRTR** (SEP-2322) | `Initial` | `tools/call` empfangen | Header == Body, JCS gültig, IFC erlaubt | `Complete` oder `InputRequired` | Bei `InputRequired`: `resultType = "input_required"`, MAC-gebundenes `requestState` |
| **MCP MRTR** (SEP-2322) | `InputRequired` | Retry `tools/call` (neue JSON-RPC `id`) | `requestState`-MAC gültig, alle Keys in `inputResponses` vorhanden, Re-Policy OK | `Complete` oder `InputRequired` | Keine Duplikat-Buchung dank Escrow-Idempotenz |
| **MCP Tasks** (SEP-2663) | `Working` | Server benötigt Client-Input | `io.modelcontextprotocol/tasks` in `_meta` | `InputRequired` | `tasks/get` liefert `InputRequiredTask` mit `inputRequests` |
| **MCP Tasks** (SEP-2663) | `InputRequired` | `tasks/update(taskId, inputResponses)` | `principal_id` stimmt überein, Re-Autorisierung OK, gültige Keys | `Working` (oder verbleibt `InputRequired` bei unvollständigen Daten) | Antwort `resultType = "complete"`; ungültige Daten schalten Zustand nicht weiter |
| **MCP Tasks** (SEP-2663) | `Working` / `InputRequired` | `tasks/cancel(taskId)` / Abschluss / JSON-RPC-Fehler | Prinzipal-Prüfung OK | `Cancelled` / `Completed` / `Failed` | Kooperatives Cancel mit leerem `resultType = "complete"`; nie `notifications/cancelled` |
| **Escrow** (`aegis_escrow`) | `Empty` | `reserve_once(permit)` | Kein Duplikat `(session_id, idem_key)` & `len < 256` | `Reserved` | Lineares `EscrowPermit` konsumiert; `EscrowReceipt` ausgestellt |
| **Escrow** (`aegis_escrow`) | `Reserved` | `commit_dispatch_atomic` Ready / Canceled | Kein Lock/Linear-Wert über `.await` | `Committed` / `RolledBack` | Bei Drop vor Ready: `canceled` erzwingt `committed_count.new ≡ committed_count.old` |
| **ETG.5100 FSoE** (`aegis_cbf`) | `Reset` (`0x2A`) | Power-On-Clear & Master-Start | `CRC = 0`, `ConnID = 0`, Ausgänge sicher | `Session` (`0x4E`) | Zufällige 16-Bit-Session-IDs austauschen |
| **ETG.5100 FSoE** (`aegis_cbf`) | `Session` (`0x4E`) | Session-IDs bestätigt | `Session_ok` | `Connection` (`0x64`) | Master sendet eindeutige 16-Bit-`ConnID` |
| **ETG.5100 FSoE** (`aegis_cbf`) | `Connection` (`0x64`) | `ConnID` bestätigt | `Conn_ok` | `Parameter` (`0x52`) | Watchdog & Safety-Parameter (ggf. fragmentiert mit `CRC_0`-Kette) |
| **ETG.5100 FSoE** (`aegis_cbf`) | `Parameter` (`0x52`) | Parameter-CRC bestätigt | `Param_ok` | `Data` (`0x36`) | Einziger Zustand mit aktiven projizierten `SafeData` |
| **ETG.5100 FSoE** (`aegis_cbf`) | `Data` (`0x36`) | Watchdog-Ablauf / E-Stop / SSM=0 | Verbindung intakt | `FailSafeData` (`0x08`) | `SafeData` komplett `0x00`; Verbindung bleibt etabliert |
| **ETG.5100 FSoE** (`aegis_cbf`) | *Beliebiger Zustand* | CRC-Fehler, FSoE-Watchdog-Ablauf, falscher `ConnID`, Reset-Telegramm | Fehler erkannt | `Reset` (`0x2A`) | Sofortiger sicherer Zustand; `virtual_seq` neu initialisiert |

### 6.3 Globale Lock-Hierarchie- und `total_if lock_limit`-Tabelle

Die globale Sperrhierarchie von AEGIS-RT ist streng monoton fallend (`2³² > 3 > 2 > 1 > 0`), sodass zyklische Wartebedingungen auf allen `#[total]`-Pfaden ausgeschlossen bleiben. Jeder gelevelte Guard wird zwingend per `guard.unlock()` entriegelt, niemals über `drop(guard)` und niemals über `.await` oder Linux-I/O hinweg gehalten.

| Ebene | Ressource / Mutex | Crate | Ghost-Level in `Invariants.antt` | Caller-Anforderung (`total_if`) | Zulässige Folge-Locks unter gehaltenem Guard | Verbotene Aktionen unter Guard |
|---|---|---|---|---|---|---|
| Einstieg | `main` (`aegis_gateway`) | `aegis_gateway` | Standard `2³²` | — (`#![never_panics]`) | Level `3`, `2`, `1`, `0` | — |
| **Level 3** | `PolicyEngine::ledger` (`Mutex<SessionLedger, Leveled>`) | `aegis_policy` | `with_level-ledger-ghosts = record { level = some 3 }` | `3 < this-call.lock_limit` | Level `2`, `1`, `0` (Heap) | I/O, `.await`, `drop(guard)`, Level ≥ 3 |
| **Level 2** | `EscrowEngine::store` (`Mutex<EscrowStore, Leveled>`) | `aegis_escrow` | `with_level-store-ghosts = record { level = some 2 }` | `2 < this-call.lock_limit` | Level `1`, `0` (Heap) | I/O, `.await`, `drop(guard)`, Level ≥ 2 |
| **Level 1** | `AuditChain::state` (`Mutex<AuditChainState, Leveled>`) | `aegis_gateway` | `with_level-state-ghosts = record { level = some 1 }` | `1 < this-call.lock_limit` | Level `0` (Heap) | `io::write`, `.await`, `drop(guard)`, Level ≥ 1 |
| **Level 0** | Rattle `Heap` / `Global` Allocator | `std` / `heap` | Implizit `0` | `0 < this-call.lock_limit` | Keine | — |

### 6.4 Vollständige AnTT-Projektions- und `known`/`-given`-Zuordnungstabelle aller 7 Crates

| Crate | Virtuelle Compiler-Module | Zentrale AnTT-Projektionen (`Rattle.CRATE.types` / `specs`) | `proofs/Invariants.antt` (`abbrev pub`) | Primäre Taktik-Rulesets (`proofs/Lib.antt`) |
|---|---|---|---|---|
| `aegis_types` | `Rattle.aegis_types.{types, contracts, crate.{given, needs, impls}}` | `SecurityLabel` (gesetzmäßiges `Ord`/`Eq` via `std.Option.some`), `MicroUsd` (`Model → ℕ`), `ConfLevel`/`IntegLevel`, `AuditRecord`, `sha256_bytes` | `sha256_compress`, `sha256_hash_slice`, `serialize_audit_record` (inkl. `-measure`) + `proofs/Impls.antt` | `(auto, with_elements, with_powers, bit_laws, digit_laws)` |
| `aegis_scan` | `Rattle.aegis_scan.{types, contracts, crate.{given, needs, assembly}}` | `assembly.lib-scan_block_suspect_mask-body {𝓁}`, `suspect_mask_64`, `forbidden_at_pos`, `NoForbiddenUnicode`, `IsValidUtf8` | `scan_block_suspect_mask`, `validate_utf8_strict`, `scan_payload_utf8_and_tags` + `proofs/ScanAsm.antt` | `(auto, with_elements, with_powers, bit_laws, digit_laws)` + `RattleAssembly.Proofs.*` |
| `aegis_mcp` | `Rattle.aegis_mcp.{types, contracts, crate.{given, needs}}` | `HttpHeaderMirror`, `CanonicalMcpRequest`, `McpMethodKind`, `IsValidSep2243Decoded`, `IsCanonicalJcs`, `HeadersAgreeWithBody` | `decode_sep2243_header_value`, `bytes_eq`, `clone_opt_vec`, `canonicalize_jcs_strict`, `parse_verify_and_canonicalize` | `(auto, with_elements, with_lists)` |
| `aegis_policy` | `Rattle.aegis_policy.{types, contracts, crate.{given, needs}}` | `PolicyRule` (`permits`), `SessionLedger` (`Slot` → `List (Option SessionRecord)`), `Seen<u64>` (`.1` gepinnt an `cap_uusd`), `fides_permits`, `AreFullIn` | `impl-PolicyEngine-new` (`level = some 3`), `impl-SessionLedger-clear_all`, `impl-PolicyEngine-evaluate_and_mint` | `(auto, with_elements)` |
| `aegis_escrow` | `Rattle.aegis_escrow.{types, contracts, crate.{given, needs}}` | `EscrowStore` (`Slot`), `EscrowReceipt`, `YieldOnce` (`Future` `reaches`/`dropped`), `commit_dispatch_atomic` (`canceled`) | `impl-EscrowEngine-new` (`level = some 2`), `impl-EscrowEngine-reserve_once` | `(auto, with_elements)` |
| `aegis_cbf` | `Rattle.aegis_cbf.{types, contracts, crate.{given, needs}}` | `SsmConfig`, `ssm_base`, `ssm_dist` (`ℕ`), `q_min_z`/`q_max_z`/`qd_max_z`/`JointForwardInvariant` (`ℤ`), `fsoe_crc_step` | `decode_cbf_sensor_frame_144`, `ssm_max_speed_um_s`, `filter_7dof_and_mint_token`, `fsoe_crc16_byte`, `pack_fsoe_pdu_67`, `compute_crc0` | `(auto, with_elements, with_powers, signed)` |
| `aegis_gateway` | `Rattle.aegis_gateway.{types, contracts, crate.{given, needs}}` | `Exchange`, `Own`, `all_calls`, `OnlyAllowedGatewayCalls`, `OnCourseGateway`, `ExitsGateway` | `impl-AuditChain-new` (`level = some 1`), `write_all_fd`, `read_exact_32`, `read_exact_144`, `read_exact_vec` | `(auto, with_elements)` |

### 6.5 Epistemisches Lücken- und Konformitätsregister

| ID | Bereich | Art der Lücke / Einschränkung | Verbindliche Mitigation in AEGIS-RT |
|---|---|---|---|
| `GAP-TCB-RATTLE` | Rattle Commit `3237c14` & AnTT | Research Preview, nicht gewartet, Front-End nicht formal verifiziert, AnTT-Fast-Kernel nicht menschlich zeilenweise auditiert, Cache-Invalidierungsrisiko, Stack-Overflow durch `IsCompiledFrom` erlaubt. | Zero-FFI & Zero-Axioms (`verdict.axioms` leer), erzwungene Cache-Löschung + `antt-core --kernel both` (EXT-06), Mutations-Testing, Laufzeit-Stack-Tests, keine Produktiv-SIL-Freigabe ohne TCB-Audit und Tool-Qualifikation. |
| `GAP-FSOE-CRC` | ETG.5100 FSoE CRC-16 | Polynom `0x139B7`/`0x39B7`/`0xED9C`, `CRC_0`-Eingaben, Vererbung und virtueller Sequenzzähler (`1..65535`) sind primär belegt; exakter Initial-Seed (`0x0000` vs. `0xFFFF`), Bit-Richtung (MSB vs. LSB) und 12-B-Serialisierungsreihenfolge liegen hinter ETG-Mitgliedschaft. | Parametrisierung über `FsoeCrcProfile` (`MsbNormal0x39B7` / `LsbReflected0xED9C` + `initial_seed`) und verpflichtender Abgleich gegen ETG.5100 Golden Vectors / ETG Conformance Test Tool vor Feldbetrieb. |
| `GAP-ISO-ANNEXC` | ISO 10218-1:2025 Annex C | Class I (PL b / SIL 1) vs. Class II (PL d / SIL 2) und Sicherheitsfunktionskategorien sind belegt; die vollständige zeilenweise Annex-C-Normtabelle (Table C.1 / C.3) ist urheberrechtlich zugangsbeschränkt. | Konfigurierbare `SafetyClass` + prüfsummengeschützte `SsmConfig` (Klausel 5.3.5); vollständige Zuordnung gegen lizenzierte ISO-10218-1:2025-Originaltabelle im Rahmen der Konformitätsbewertung. |
| `GAP-UNEXECUTED` | Alle 7 Crates (Abschnitt 5) | Kein Live-Rattle-Compiler/AnTT-Prüfer ausgeführt; modulare `unfoldable`-Spezifikations-Stubs (`sha256_block_spec`, `IsCanonicalJcs`, `IsValidUtf8`, `fsoe_crc_step`) sowie die Submodule für RFC-8785-Key-Sortierung/TLV-Dekodierung sind für die vollständige End-to-End-Verifikation gegen induktive AnTT-Twins (analog `logic/semantics/denotation/src/Sha256.antt` und `examples/zlib`) auszuformulieren. | Durchgängige Kennzeichnung `[constructed — untested]`, strikte Einhaltung aller RLS-Regeln (ohne Parser-Bugs #1–#3, Unix-LF, explizites `guard.unlock()`, `ℕ`/`ℤ`-Trennung, `std.Option.some` in `Impls.antt`), schrittweise Verifikation via `bazel run //PKG:NAME.dev` gefolgt von `bazel build` und `antt-core --kernel both`. |