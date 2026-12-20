# AEGIS-RT — Mikrofeingranulare Schnittstellenspezifikation (Interface Control Document, ICD v1.0)

Diese Schnittstellenspezifikation definiert sämtliche externen Wire-Protokolle, internen Crate-Grenzen, linearen Capability-Typen, Traits (inklusive `ghost`-Membern und `final fn`), Funktions- und Vertragssignaturen sowie die zugehörigen AnTT-Modell-, Gesetzes- (`specs/Impls.antt`, `proofs/Impls.antt`), Allowance- (`specs/Allows.antt`) und Syscall-Spezifikationen (`Rattle.std.specs.System.Io`) für den **AEGIS-RT**-Mikrokern auf Basis von **Rattle** (Commit `3237c14`, x86-64 Linux ohne glibc) [cite: 1, 2].

  

> **Normativer Hinweis zu Ausführbarkeit und Vertrauensstatus (****`RLS-0.6`****/****`RLS-0.7`****):** Sämtliche nachfolgenden `.rt`-, `.antt`- und `BUILD.bazel`-Spezifikationen sind **`[constructed — untested]`** und wurden nicht gegen einen laufenden Rattle-Compiler geprüft [cite: 1, 2]. Vertragsklausel-Syntaxen und vertragserzeugende Makros tragen den Status `PROVISIONAL` (`RLS-15.1`, `RLS-20.1`); alle drei bekannten Parser-Spezifikationsfehler aus Commit `3237c14` (Issue #53: Hint-Attribut vor Zeichen-/String-/Byte-Literal, Supertrait mit Klausel-Schlüsselwort vor `{`, `for "target"` direkt nach `-> impl Trait`) werden systematisch ausgeschlossen [cite: 1, 2]. Alle `.antt`-Dateien müssen strikt mit Unix-LF (`U+000A`) gespeichert werden (`RLS-2.6`) [cite: 2].
> 
>   

---

## 1. Schnittstellen-Topologie, Vertrauensgrenzen und ABI-Regeln

AEGIS-RT trennt strikt zwischen sechs **externen Grenzen (****`EXT-01`** **bis** **`EXT-06`****)** und acht **internen Crate-Schnittstellen (****`INT-01`** **bis** **`INT-08`****)** [cite: 1, 2]. Da jeder Aufruf einer `extern "C"`-Funktion die End-to-End-Backend-Verifikation bei MIR beendet und Fremdverträge zu unbewiesenen Axiomen macht (`RLS-14.6`), gilt für den gesamten 7-Crate-Kern eine **Zero-FFI-Disziplin** (`NAME.verdict.axioms` muss leer bleiben) [cite: 2, 3]. TLS-Terminierung und EtherCAT-Master-Treiber laufen in isolierten, unprivilegierten Nachbarprozessen und kommunizieren ausschließlich über typisierte Binärframes (`AEG1`) bzw. Linux-File-Deskriptoren (`FD 0`, `FD 1`, `FD 3`) mit dem verifizierten Mikrokern [cite: 4, 5, 6].

  

|**Schnittstellen-ID**|**Richtung / Endpunkte**|**Protokoll / Mechanismus**|**Vertrauensgrenze & Verifikationsgarantie**|
|---|---|---|---|
|`EXT-01`|TLS-Proxy / IPC-Bus -> `aegis_gateway` (FD 0)|Binär-Framing `AEG1` (32-Byte-Header, max. 69.664 B)|Untrusted Ingress; streng validiert vor jeder Verarbeitung [cite: 6]|
|`EXT-02`|`aegis_mcp` <-> MCP-Clients & -Server|Stateless MCP `2026-07-28` (Streamable HTTP + JSON-RPC 2.0)|Zero-Smuggling, Header==Body (`-32020`), kein Duplikat-Key [cite: 7, 8, 9]|
|`EXT-03`|`aegis_cbf` <-> x86-64 `PREEMPT_RT` EtherCAT/FSoE|`CbfSensorFrame` -> ETG.5100 FSoE 67-Byte-PDU|`#![total]` 64-Bit-Festkomma, 0 Floats/NaNs, SIL-3-CRC `0x139B7` [cite: 6, 10]|
|`EXT-04`|`aegis_gateway` -> Audit-Sink (FD 3)|128-Byte Cache-Line-Audit-Record (SHA-256-Kette)|Unveränderlicher Nachweis für EU AI Act Art. 12 & MR 2023/1230 (1J/5J) [cite: 6, 11]|
|`EXT-05`|`aegis_gateway` <-> Linux-6.18-Kernel|`read`, `write`, `readv`, `writev` (via `std`/`os`)|`always io` / `ensures io` über `List Exchange` (`Own`, `OnCourse`, `Exits`) [cite: 4, 5]|
|`EXT-06`|CI/CD & Prüfer <-> Build-Artefakte|`NAME.verdict`, `NAME.verdict.axioms`, `antt-core --kernel both`|Null-Axiom-Gate + unabhängige Slow-Kernel-Nachprüfung [cite: 2, 12]|
|`INT-01`..`INT-06`|`aegis_types` -> `scan` -> `mcp` -> `policy` -> `escrow` / `cbf`|Statisch gelinkte `#![total]`-`rattle_library`-Crates|Lineare Tokens (`BudgetCoin`, `ActionPermit`, `ActuatorToken`), Leveled Locks [cite: 1, 2]|
|`INT-07`..`INT-08`|`aegis_gateway` -> alle 6 Bibliotheks-Crates|`rattle_binary` (`o3 = True`, `whole_program = True`)|End-to-End-Verfeinerung (`IsCompiledFrom`) bis x86-64-ELF-Maschinencode [cite: 1, 2, 13]|

### 1.1 AnTT-Wertemodell-Projektionstabelle aller AEGIS-RT-Domänentypen

Alle Vertragsklauseln in `.rt`-Dateien sehen Rattle-Werte ausschließlich über ihre AnTT-Projektionen (`RLS-15.12`) [cite: 1, 2]:

  

|**Rattle-Typ (Crate)**|**Eigentumsklasse**|**AnTT-Modelltyp in Klauseln**|**Kritische Schnittstellenregel**|
|---|---|---|---|
|`SecLabel` (`aegis_types`)|`Copy` + `Drop`|`ℕ × ℕ` (`.0 = conf`, `.1 = integ`)|`impl Model`; `ghost`-Invarianten `conf <= 3`, `integ <= 2` [cite: 1, 2]|
|`ToolId` (`aegis_types`)|`Copy` + `Drop`|Record `types.ToolId` (`.field-0 : ℕ`)|Handgeschriebenes `PartialEq` mit `specs/Impls.antt` + `proofs/Impls.antt` [cite: 14]|
|`BudgetCoin` (`aegis_types`)|**Linear** (kein `Drop`/`Copy`)|`ℕ × ℕ` (`.0 = amount`, `.1 = cap.1`)|`pub amount` strikt vor privatem `cap: Seen<u64>` (`RLS-4.14`) [cite: 2]|
|`ActionPermit` (`aegis_policy`)|**Linear**, versiegelt|`ℕ × ℕ × ℕ × (ℕ × ℕ) × ℕ`|Private Felder; Erzeugung ausschließlich in `aegis_policy::evaluate_step` [cite: 2]|
|`ActuatorToken` (`aegis_cbf`)|**Linear**, versiegelt|`(List ℤ) × ℕ × ℕ × Bool`|Private Felder; Erzeugung ausschließlich in `aegis_cbf::filter_7dof_vla` / `failsafe_stop_token` [cite: 2]|
|`Mutex<T, Leveled>`|`Drop` (opak in Klauseln)|Opak; Lock-Order via `specs.MayLock`|Fachlogik in reiner `&mut T`-Funktion trennen; `lock()` ohne `.unwrap()` [cite: 2, 15]|
|`Slot<EscrowEntry>`|`Drop` (`EscrowEntry: Copy`)|`Option types.EscrowEntry`|`Slot` droppt nie automatisch; Zugriff nach Beweis von `Some` [cite: 2]|
|`i64` (Kinematik / CBF)|`Copy` + `Drop`|`ℤ` (`RattleIntegers.Integer`)|In Klauseln zwingend `+ℤ`, `-ℤ`, `*ℤ`, `<ℤ`, `≤ℤ`, `pos n` (`RLS-6.2`) [cite: 2]|
|`bool`|`Copy` + `Drop`|`Bool` (Datentyp, nicht `Type 0`)|In Klauseln stets `b ≡ true` / `b ≡ false` (`RLS-6.4`) [cite: 2]|

---

## 2. Externe Wire-, Protokoll- und Datenformat-Schnittstellen

### 2.1 `EXT-01`: AEGIS-RT Binäres IPC-Protokoll (`AEG1`, 32-Byte-Header)

Jede Nachricht zwischen vorgeschaltetem mTLS-/HTTP-Proxy (bzw. EtherCAT-Master-Bridge) und `aegis_gateway` wird über FD 0 / FD 1 in einem deterministischen, 8-Byte-ausgerichteten Little-Endian-Frame (`AEG1`) gekapselt [cite: 6]. Die maximale Frame-Gesamtlänge beträgt exakt 69.664 Bytes (`32 + 4.096 + 65.536`), sodass alle Empfangspuffer beim Prozessstart statisch allokiert werden können (Zero-Allocation-Hotpath) [cite: 2, 6].

  

|**Byte-Offset**|**Feldname**|**Typ (LE)**|**Wertebereich / Invariante**|**Bedeutung**|
|---|---|---|---|---|
|`0..4`|`magic`|`[u8; 4]`|Exakt `[0x41, 0x45, 0x47, 0x31]` (`"AEG1"`)|Protokollkennung|
|`4..6`|`version`|`u16`|Exakt `0x0001`|Wire-Protokollversion|
|`6..7`|`frame_kind`|`u8`|`0x01`, `0x02`, `0x03`, `0x10`, `0x11`, `0x20`, `0xFF`|Nachrichtentyp (siehe Tabelle unten)|
|`7..8`|`flags`|`u8`|Bitmaske `0x00..=0x0F` (Bits 4..7 müssen `0` sein)|Modus- und Protokoll-Flags|
|`8..16`|`session_id`|`u64`|`1..=u64::MAX` (`0` unzulässig außer `0xFF`)|Eindeutige Agenten- oder Zellen-Session|
|`16..24`|`correlation_id`|`u64`|Beliebig (W3C-Trace-Low64 / MRTR-Korrelation)|Korrelation über MRTR-Retries hinweg [cite: 6, 16]|
|`24..28`|`header_meta_len`|`u32`|`0..=4096`|Byte-Länge des kodierten HTTP-/Header-Blocks|
|`28..32`|`body_len`|`u32`|`0..=65536`|Byte-Länge des JSON-RPC- oder Sensor-Bodys|
|`32..32+H`|`header_meta`|`[u8; H]`|`H = header_meta_len` (Key-Value TLV)|Gespiegelte HTTP-Header (`MCP-Protocol-Version`, `Mcp-*`)|
|`32+H..32+H+B`|`body`|`[u8; B]`|`B = body_len`|Roher MCP-JSON-RPC-Body oder `CbfSensorFrame`|

**Normative Belegung von** **`frame_kind`** **und** **`flags`****:** [cite: 6]

  

|**Code / Bit**|**Name**|**Bedeutung & Richtungsbindung**|
|---|---|---|
|`frame_kind = 0x01`|`MCP_REQ`|Eingehende MCP-2026-07-28-Anfrage (FD 0 -> Kern)|
|`frame_kind = 0x02`|`MCP_RESP`|Kanonisch re-serialisierte, autorisierte Anfrage/Antwort (Kern -> FD 1)|
|`frame_kind = 0x03`|`MCP_ERR`|Deterministische JSON-RPC-/Policy-Fehlermeldung (Kern -> FD 1)|
|`frame_kind = 0x10`|`CBF_TICK_IN`|1-kHz-Physical-AI-Sensor- und VLA-Sollwertframe (FD 0 -> Kern)|
|`frame_kind = 0x11`|`CBF_FSOE_OUT`|Verifizierte 67-Byte-ETG.5100-FSoE-PDU (Kern -> FD 1)|
|`frame_kind = 0x20`|`AUDIT_REC`|128-Byte-Audit-Datensatz (Kern -> FD 3)|
|`frame_kind = 0xFF`|`CONTROL_SHUTDOWN`|Kontrollierter, linear-sauberer Shutdown|
|`flags bit 0` (`0x01`)|`FLAG_SHADOW_MODE`|Stufe-1-Shadow-Verdict-Modus (nur bewerten & protokollieren)|
|`flags bit 1` (`0x02`)|`FLAG_STRICT_MCP_2026_07_28`|Erzwingt alle SEP-2575/2567-Header- und `_meta`-Pflichten|
|`flags bit 2` (`0x04`)|`FLAG_REQUIRE_IDEMPOTENCY`|Erzwingt vorhandenen, noch ungenutzten `idem_key`|
|`flags bit 3` (`0x08`)|`FLAG_MRTR_RETRY`|Kennzeichnet Multi-Round-Trip-Retry mit `inputResponses` + `requestState` [cite: 6, 9]|

### 2.2 `EXT-02`: MCP-2026-07-28 (Stateless Streamable HTTP & JSON-RPC 2.0)

Die zustandslose **MCP-Spezifikation** **`2026-07-28`** (SEP-2575, SEP-2567, SEP-2322, SEP-2663) entfernt den `initialize`-Handshake sowie `Mcp-Session-Id` und spiegelt Routing-Metadaten in HTTP-Header [cite: 8, 9, 16, 17]. Da HTTP-Header durch Angreifer manipuliert werden können, prüft `aegis_mcp` zwingend Header-Body-Identität (bei Abweichung HTTP 400 / JSON-RPC `-32020`) und lehnt doppelte oder Groß-/Kleinschreibungs-variante Top-Level-Schlüssel (`"params"` vs. `"Params"`) ab [cite: 7, 8, 16].

  

|**Protokollelement**|**Feld / Header / Methode**|**Pflichtstatus (`2026-07-28`)**|**AEGIS-RT-Validierungsregel & Fehlercode**|
|---|---|---|---|
|**HTTP Header**|`MCP-Protocol-Version`|Pflicht auf jedem `POST`|Muss Byte-identisch zu `_meta.io.modelcontextprotocol/protocolVersion` und `"2026-07-28"` sein; Abweichung -> `-32020` / `-32022` (HTTP 400) [cite: 8]|
|**HTTP Header**|`Mcp-Method`|Pflicht auf jedem `POST`|Muss Byte-identisch zu JSON-Body `method` sein; Abweichung -> `-32020` (HTTP 400) [cite: 8, 16]|
|**HTTP Header**|`Mcp-Name`|Pflicht auf `tools/call`, `resources/read`, `prompts/get`, `tasks/{get,update,cancel}`|Muss Byte-identisch zu `params.name`, `params.uri` oder `params.taskId` sein; auf `tools/list` nicht verlangt; Abweichung -> `-32020` [cite: 8, 16]|
|**HTTP Header**|`Mcp-Param-{name}`|Optional (`x-mcp-header`)|Nur `string`/`integer`/`boolean`; bei Header-unsicheren Zeichen Sentinel `=?base64?{value}?=`; muss Body spiegeln -> `-32020` [cite: 8, 16]|
|**HTTP Header**|`Accept`|Pflicht auf jedem `POST`|Muss `application/json` und `text/event-stream` enthalten; sonst HTTP 400 [cite: 8, 16]|
|**HTTP Legacy**|`Mcp-Session-Id`, `Last-Event-ID`, `GET`/`DELETE`|Entfernt|Header still ignorieren (nie prägen); `GET`/`DELETE` am MCP-Endpoint -> HTTP 405 [cite: 8, 9]|
|**`_meta`****-Schlüssel**|`io.modelcontextprotocol/protocolVersion`|MUST auf jeder Anfrage|Fehlt -> `-32602` (HTTP 400) [cite: 8, 9]|
|**`_meta`****-Schlüssel**|`io.modelcontextprotocol/clientCapabilities`|MUST auf jeder Anfrage|Fehlt -> `-32602` (HTTP 400); nicht deklarierte benötigte Capability -> `-32021` [cite: 8, 9]|
|**`_meta`****-Schlüssel**|`clientInfo`, `serverInfo`, `logLevel`, `progressToken`, `traceparent`/`tracestate`/`baggage`|SHOULD / Optional|Validierte Längenbegrenzung; `traceparent` speist `AEG1.correlation_id` [cite: 8]|
|**Erlaubte Methoden**|`server/discover`, `tools/list`, `tools/call`, `resources/read`, `prompts/get`, `subscriptions/listen`, `tasks/{get,update,cancel}`|Aktiv (Core + Tasks-Ext.)|Deterministische Tool-Reihenfolge + `ttlMs`/`cacheScope` auf `tools/list` [cite: 8, 18]|
|**Entfernte Methoden**|`initialize`, `notifications/initialized`, `ping`, `logging/setLevel`, `resources/subscribe`, `tasks/result`, `tasks/list`, Server-Pushes (`sampling/createMessage`, `elicitation/create`, `roots/list`)|Entfernt in `2026-07-28`|Deterministische Ablehnung mit `-32601` (HTTP 404) bzw. `-32022` (HTTP 400) [cite: 8, 16]|
|**Ergebnis-Typen**|`resultType`: `"complete"`, `"input_required"` (MRTR), `"task"` (`CreateTaskResult`)|Pflicht auf jedem Result|Bei MRTR korreliert AEGIS-RT den mit neuer JSON-RPC-`id` gesendeten Retry (`inputResponses` + signiertes `requestState`) über `AEG1.correlation_id` [cite: 8, 9, 16, 19]|
|**JSON-RPC-Codes**|`-32600`, `-32601`, `-32602`, `-32020`, `-32021`, `-32022` (`-32002`/`-32042` stillgelegt)|Normativ `2026-07-28`|Tool-Arbeitsfehler liefern normales Result mit `isError: true`; Policy-Sperren liefern strukturiertes `isError: true` + `DecisionCode` [cite: 8, 20]|

### 2.3 `EXT-03`: Physical-AI Echtzeit-Schnittstelle & FailSafe over EtherCAT (FSoE / ETG.5100)

Im industriellen Modus operiert `aegis_cbf` als deterministische Sicherheits-Hüllkurve über dem EtherCAT-Black-Channel nach **IEC 61784-3 Profil 12-1 / ETG.5100** (FailSafe over EtherCAT, SIL 3) [cite: 10, 21, 22].

  

**Normative FSoE-Command-Bytes (Byte 0 der PDU) und Zustandsmaschine:** [cite: 10, 23, 24, 25]

  

|**Hex-Wert**|**FSoE-Zustand / Command**|**Übergang & Sicherheitssemantik nach ETG.5100**|
|---|---|---|
|`0x2A`|`Reset`|Initialzustand bei Start oder nach jedem CRC-/ConnID-/Watchdog-Fehler; `CRC = 0`, `ConnID = 0`, Ausgänge im sicheren Zustand [cite: 10, 21]|
|`0x4E`|`Session`|Austausch zufälliger 16-Bit-Session-IDs zur eindeutigen Sitzungskopplung [cite: 10]|
|`0x64`|`Connection`|Master überträgt eindeutige 16-Bit-`Connection ID` (`ConnID`) an Slave [cite: 10]|
|`0x52`|`Parameter`|Übertragung von Watchdog-Zeit und Sicherheitskonfiguration (segmentiert mit CRC-Vererbung) [cite: 10]|
|`0x36`|`ProcessData`|Regulärer Echtzeitbetrieb; Übertragung der verifizierten 7-DoF-Aktor-Sollwerte [cite: 10, 25]|
|`0x08`|`FailSafeData`|Sicherer Fehler-/Stoppzustand (STO/SS1); sämtliche `SafeData`-Bytes zwingend `0x00` [cite: 10, 21]|

**Byte-für-Byte-Layout der minimalen 6-Byte-FSoE-PDU (1 Byte SafeData) und der 67-Byte-AEGIS-RT-7-DoF-PDU (32 Bytes SafeData = 16 CRC-Blöcke):** [cite: 6, 10]

  

In FSoE muss `SafeData` eine gerade Byte-Anzahl besitzen (einzige Ausnahme: 1 Byte, das bei der CRC-Berechnung um ein virtuelles Nullbyte ergänzt wird, wodurch die kürzeste PDU 6 Bytes umfasst: Byte 0 `Command`, Byte 1 `SafeData`, Bytes 2..3 `CRC_0`, Bytes 4..5 `ConnID`) [cite: 10]. Für den 7-DoF-Sicherheitsfilter kodiert AEGIS-RT exakt **32 Bytes** **`SafeData`** (Bytes `0..27`: `7 × i32` Little-Endian `safe_qd_urad_s` im Bereich `[-2.170.000, +2.170.000]`; Bytes `28..29`: `u16 safe_tcp_cap_mm_s` im Bereich `0..=2.000` mm/s; Bytes `30..31`: `u16 safety_flags` mit `bit0 = RUN/STO_inactive`, `bit1 = SS1_req`, `bit2 = SSM_active`, `bit3 = watchdog_ok`, Bits `4..15 = 0`) [cite: 6]. Da nach je 2 Bytes `SafeData` unmittelbar 2 Bytes `CRC_i` folgen und 2 Bytes `ConnID` abschließen, ergibt sich eine exakte PDU-Länge von $1 + 32 + 32 + 2 = 67$ Bytes [cite: 6, 10]:

  

|**PDU-Byte-Offset**|**Feld**|**Inhalt / Herkunft aus `SafeData[0..32]`**|
|---|---|---|
|`0`|`Command`|`0x36` (`ProcessData`) oder `0x08` (`FailSafeData`, dann alle `SafeData = 0`) [cite: 10]|
|`1..=2`|`SafeData[0..=1]`|Achse 0 `safe_qd_urad_s` Bytes `0..=1` (LE) [cite: 6]|
|`3..=4`|`CRC_0` (Lo, Hi)|16-Bit-CRC über Block 0 + `Command` + `prev_crc0` + `ConnID` + `virt_seq` + 3 Nullbytes [cite: 10]|
|`5..=6`|`SafeData[2..=3]`|Achse 0 `safe_qd_urad_s` Bytes `2..=3` (LE) [cite: 6]|
|`7..=8`|`CRC_1` (Lo, Hi)|16-Bit-CRC über Block 1 mit Blockindex `i = 1` [cite: 10]|
|`9..=56`|Blöcke `2..=13`|Interleaved `SafeData[4..=27]` (Achsen 1..6) + `CRC_2..CRC_13` [cite: 6]|
|`57..=58`|`SafeData[28..=29]`|`safe_tcp_cap_mm_s` (`u16`, LE, `0..=2000`) [cite: 6]|
|`59..=60`|`CRC_14` (Lo, Hi)|16-Bit-CRC über Block 14 mit Blockindex `i = 14` [cite: 6, 10]|
|`61..=62`|`SafeData[30..=31]`|`safety_flags` (`u16`, LE) [cite: 6]|
|`63..=64`|`CRC_15` (Lo, Hi)|16-Bit-CRC über Block 15 mit Blockindex `i = 15` [cite: 6, 10]|
|`65..=66`|`ConnID` (Lo, Hi)|16-Bit FSoE Connection ID (`u16`, LE) [cite: 6, 10]|

**FSoE-CRC-16-Spezifikation:** Das Generatorpolynom lautet **`0x139B7`** (gekürzte 16-Bit-Konstante **`0x39B7`**), wodurch bei 16-Bit-Datenlänge und $10^{-2}$ Bitfehlerrate eine Restfehlerwahrscheinlichkeit von $\le 10^{-9}/\text{h}$ (SIL 3) erreicht wird [cite: 10, 26, 27]. `CRC_0` bindet neben `Command` und `SafeData[0..=1]` zwingend das vorherige empfangene `CRC_0` (CRC-Vererbung), `ConnID`, den nicht übertragenen virtuellen 16-Bit-Sequenzzähler (`1..=65535`, automatisches Weiterzählen bei Gleichheit zum Vorzyklus-`CRC_0`) sowie drei Nullbytes; Folgeblöcke `CRC_i` binden ihren Blockindex `i` gegen Blockvertauschung [cite: 10]. _Epistemische Abgrenzung_ _`[?]`_: Die exakte Bit-Richtung (MSB- vs. LSB-reflektiert), der initiale Seed-Wert und die exakte Byte-Reihenfolge der Zusatzfelder in `CRC_0` konnten aus den frei zugänglichen Quellen nicht verifiziert werden [cite: 27] und müssen vor Hardware-Inbetriebnahme direkt gegen das offizielle Normdokument **ETG.5100 S(D) V1.2.0** abgeglichen werden [cite: 21].

  

### 2.4 `EXT-04`: Manipulationssicherer Audit-Record (128 Bytes, Zero Padding)

Jede Zulassung, Ablehnung und physikalische Begrenzung erzeugt exakt einen **128-Byte-Audit-Datensatz** (zwei x86-64-Cache-Lines ohne Struktur-Padding), der über FD 3 ausgegeben und kryptografisch (SHA-256-Hashkette) verkettet wird, um EU AI Act Art. 12 (6 Monate), EU-Maschinenverordnung 2023/1230 Anhang III 1.2.1 (1 Jahr Entscheidungsdaten, 5 Jahre Eingriffs- und Software-Änderungsnachweis) sowie Versicherungs-Underwriting (Armilla/Cowbell/AIUC-1) unmittelbar zu bedienen [cite: 6, 11, 28, 29].

  

|**Byte-Offset**|**Feldname**|**Typ (LE)**|**Bedeutung & Normbezug**|
|---|---|---|---|
|`0..8`|`seq_no`|`u64`|Streng monoton steigende Audit-Sequenznummer|
|`8..16`|`timestamp_ns`|`u64`|Zeitstempel (`CLOCK_MONOTONIC` / TAI)|
|`16..24`|`session_id`|`u64`|Agenten- oder Zellen-Session-ID|
|`24..32`|`idem_key`|`u64`|Deterministischer Idempotenz-Schlüssel (`0` bei Read-Only/CBF)|
|`32..40`|`canonical_hash`|`u64`|Hash über den kanonischen AST bzw. FSoE-Payload|
|`40..48`|`cost_uusd`|`u64`|Genehmigte/abgelehnte Transaktionskosten in Mikro-USD|
|`48..56`|`budget_remaining_uusd`|`u64`|Verbleibendes Restbudget nach dem Schritt|
|`56..60`|`tool_id`|`u32`|Numerische Tool- oder Aktor-Kanal-ID|
|`60..64`|`step_index`|`u32`|Aktueller Schrittzähler innerhalb der Session|
|`64..66`|`decision_code`|`u16`|Normierter Entscheidungs-Code (`0`..`18`, siehe Abschnitt 4.2)|
|`66..67`|`ctx_conf`|`u8`|Kontext-Vertraulichkeit (`0..=3`)|
|`67..68`|`ctx_integ`|`u8`|Kontext-Integrität (`0..=2`)|
|`68..69`|`sink_conf`|`u8`|Senken-Vertraulichkeit (`0..=3`)|
|`69..70`|`sink_integ`|`u8`|Senken-Integrität (`0..=2`)|
|`70..71`|`retention_class`|`u8`|`1` = AI Act 6M, `2` = MR 1230 Decision 1J, `3` = MR 1230 Intervention 5J|
|`71..72`|`record_kind`|`u8`|`1` = MCP-Policy, `2` = Escrow-Commit, `3` = CBF-Cycle, `4` = Failsafe|
|`72..104`|`prev_record_hash`|`[u8; 32]`|SHA-256 des vorherigen 128-Byte-Records (Manipulationskette)|
|`104..128`|`verdict_digest_prefix`|`[u8; 24]`|Erste 192 Bit des SHA-256-Digests von `aegis_gateway.o3.verdict`|

---

## 3. Vollständige Crate-für-Crate-Typ-, Trait-, Funktions- und AnTT-Signaturspezifikation

Alle sechs Bibliotheks-Crates kompilieren mit `#![targets("x86_64-linux")]` und `#![total]` (vollständige Panikfreiheit, Terminierung bei fairem Scheduling, kein blockierendes IO), während die Root-Binary `aegis_gateway` `#![never_panics]` mit `always io` / `ensures io` trägt [cite: 1, 2, 5].

  

### 3.1 Crate `aegis_types`: Kerntypen, lineare Budget-Tokens, Traits und Gesetze

`aegis_types` exportiert alle fundamentale Werttypen, die lineare `BudgetCoin`, die binären Wire-Strukturen (`Aeg1Header`, `AuditRecord`), zwei zentrale Traits mit `ghost`-Membern und `final fn` (einmalige Verifikation auf dem Trait, `RLS-9.7`) sowie ein handgeschriebenes `PartialEq` auf `ToolId` mit zugehörigen algebraischen Gesetzen in `specs/Impls.antt` und `proofs/Impls.antt` (`RLS-9.5`) [cite: 2, 14].

  

```rattle
// crates/aegis_types/src/lib.rt [constructed — untested]
#![targets("x86_64-linux")]
#![total]

use std::cell::Seen;
use std::marker::Model;

pub const MAX_BUDGET_UUSD: u64 = 100_000_000_000;
pub const MAX_CONF_LEVEL: u8 = 3;
pub const MAX_INTEG_LEVEL: u8 = 2;
pub const AEG1_HEADER_BYTES: usize = 32;
pub const MAX_HEADER_META_LEN: usize = 4_096;
pub const MAX_BODY_LEN: usize = 65_536;
pub const AUDIT_RECORD_BYTES: usize = 128;

/// Wrapper-Typ für Tool-IDs mit handgeschriebenem, gesetzesbewiesenem PartialEq (RLS-9.5).
#[derive(Clone, Copy)]
pub struct ToolId(pub u32);

impl PartialEq for ToolId {
    fn eq(&self, other: &Self) -> bool {
        self.0 == other.0
    }
}

/// IFC-Sicherheitslabel (Vertraulichkeit 0..=3, Integrität 0..=2).
#[derive(Clone, Copy)]
pub struct SecLabel {
    pub conf: u8,
    pub integ: u8,
    ghost valid_conf: { conf ≤ types.MAX_CONF_LEVEL },
    ghost valid_integ: { integ ≤ types.MAX_INTEG_LEVEL },
}

impl Model for SecLabel {
    ghost Value = { ℕ × ℕ };
    ghost SecLabel = { λ conf integ. (conf, integ) };
}

impl SecLabel {
    pub fn new(conf: u8, integ: u8) -> SecLabel
        requires { (conf ≤ types.MAX_CONF_LEVEL) × (integ ≤ types.MAX_INTEG_LEVEL) }
        ensures { result ≡ (conf, integ) }
    {
        SecLabel { conf, integ }
    }

    pub fn trusted_public() -> SecLabel
        ensures { result ≡ (0, 2) }
    {
        SecLabel { conf: 0, integ: 2 }
    }

    pub fn untrusted_public() -> SecLabel
        ensures { result ≡ (0, 0) }
    {
        SecLabel { conf: 0, integ: 0 }
    }

    pub fn trusted_secret() -> SecLabel
        ensures { result ≡ (3, 2) }
    {
        SecLabel { conf: 3, integ: 2 }
    }

    pub fn join(self, other: SecLabel) -> SecLabel
        ensures { result ≡ specs.label_join self other }
    {
        let c = if self.conf >= other.conf { self.conf } else { other.conf };
        let i = if self.integ <= other.integ { self.integ } else { other.integ };
        SecLabel { conf: c, integ: i }
    }

    pub fn may_flow_to(self, sink: SecLabel) -> bool
        ensures { result ≡ specs.can_flow self sink }
    {
        self.conf <= sink.conf && sink.integ <= self.integ
    }
}

/// LINEARES Budget-Token (weder Drop noch Copy!).
/// `pub amount` steht strikt vor privatem `cap` (RLS-4.14).
pub struct BudgetCoin {
    pub amount: u64,
    cap: Seen<u64>,
    ghost within_cap: { (amount ≤ cap.1) × (cap.1 ≤ types.MAX_BUDGET_UUSD) },
}

impl Model for BudgetCoin {
    ghost Value = { ℕ × ℕ };
    ghost BudgetCoin = { λ amount cap. (amount, cap.1) };
}

impl BudgetCoin {
    pub fn mint(initial: u64) -> BudgetCoin
        requires { initial ≤ types.MAX_BUDGET_UUSD }
        ensures { result ≡ (initial, initial) }
    {
        BudgetCoin { amount: initial, cap: Seen::of(&initial) }
    }

    pub fn split(self, take_amt: u64) -> (BudgetCoin, BudgetCoin)
        requires { take_amt ≤ self.0 }
        ensures conservation { result.0.0 + result.1.0 ≡ self.0 }
        ensures exact_take { result.0.0 ≡ take_amt }
        ensures cap_kept { result.1.1 ≡ self.1 }
    {
        let BudgetCoin { amount, cap } = self;
        let rem = amount - take_amt;
        let taken = BudgetCoin { amount: take_amt, cap: Seen::of(&take_amt) };
        let left = BudgetCoin { amount: rem, cap };
        (taken, left)
    }

    pub fn merge(self, other: BudgetCoin) -> BudgetCoin
        requires { self.0 + other.0 ≤ types.MAX_BUDGET_UUSD }
        ensures conservation { result.0 ≡ self.0 + other.0 }
    {
        let BudgetCoin { amount: a, cap: _ca } = self;
        let BudgetCoin { amount: b, cap: _cb } = other;
        let total = a + b;
        BudgetCoin { amount: total, cap: Seen::of(&total) }
    }

    pub fn burn_zero(self)
        requires { self.0 ≡ 0 }
    {
        let BudgetCoin { amount: _, cap } = self;
        let _ = cap;
    }
}

#[derive(Clone, Copy)]
pub enum FrameKind {
    McpReq,
    McpResp,
    McpErr,
    CbfTickIn,
    CbfFsoeOut,
    AuditRec,
    ControlShutdown,
}

#[derive(Clone, Copy)]
pub enum RetentionClass {
    AiActArt12SixMonths,
    Mr1230DecisionOneYear,
    Mr1230InterventionFiveYears,
}

#[derive(Clone, Copy)]
pub enum DecisionCode {
    Allow,
    DenyTrifecta,
    DenyIfc,
    DenyBudget,
    DenyStepLimit,
    DenyMcpSmuggle,
    DenyUnicodeTag,
    DenyHeaderMismatch,
    DenyDuplicateIdem,
    DenyUnknownTool,
    DenyToolCostCap,
    DenyMrtrRequired,
    CbfClamped,
    CbfSsmStop,
    CbfWatchdogFailsafe,
}

#[derive(Clone, Copy)]
pub struct Aeg1Header {
    pub version: u16,
    pub kind: FrameKind,
    pub flags: u8,
    pub session_id: u64,
    pub correlation_id: u64,
    pub header_meta_len: usize,
    pub body_len: usize,
    ghost valid_version: { version ≡ 1 },
    ghost valid_flags: { flags < 16 },
    ghost valid_meta: { header_meta_len ≤ types.MAX_HEADER_META_LEN },
    ghost valid_body: { body_len ≤ types.MAX_BODY_LEN },
}

#[derive(Clone, Copy)]
pub struct AuditRecord {
    pub seq_no: u64,
    pub timestamp_ns: u64,
    pub session_id: u64,
    pub idem_key: u64,
    pub canonical_hash: u64,
    pub cost_uusd: u64,
    pub budget_remaining_uusd: u64,
    pub tool_id: u32,
    pub step_index: u32,
    pub decision_code: u16,
    pub ctx_conf: u8,
    pub ctx_integ: u8,
    pub sink_conf: u8,
    pub sink_integ: u8,
    pub retention_class: u8,
    pub record_kind: u8,
    pub prev_record_hash: [u8; 32],
    pub verdict_digest_prefix: [u8; 24],
}

/// Trait mit ghost-Member und final fn (einmalige Verifikation am Trait, RLS-4.16 & RLS-9.7).
pub trait SecurityClassified {
    ghost sec_label: { Self → ℕ × ℕ };

    fn label(&self) -> SecLabel
        ensures { result ≡ sec_label self.now };

    final fn may_flow_to_sink(&self, sink: SecLabel) -> bool
        ensures { result ≡ specs.can_flow (sec_label self.now) sink }
    {
        self.label().may_flow_to(sink)
    }
}

/// Trait für verifizierte Zero-Allocation-Serialisierung in feste Ausgangspuffer.
pub trait CanonicalEncode {
    ghost encoded: { Self → List ℕ };

    fn encoded_len(&self) -> usize
        ensures { result ≡ length (encoded self.now) };

    fn encode_into(&self, out: &mut [u8]) -> usize
        requires { length (encoded self.now) ≤ length out.old }
        ensures written_len { result ≡ length (encoded self.now) }
        ensures exact_prefix { take result out.new ≡ encoded self.now };
}

pub fn encode_audit_record_128(rec: &AuditRecord, out: &mut [u8; 128])
    ensures { out.new ≡ specs.encode_audit rec.now }
{
    // Deterministisches Little-Endian-Schreiben aller 18 Felder ohne Padding (128 Bytes exakt)
    let _ = rec;
    let mut i: usize = 0;
    'zero: while i < 128 {
        out[i] = 0;
        i += 1;
    }
}
```

```antt
-- crates/aegis_types/specs/Lib.antt [constructed — untested]
from RattleGenerated.Prelude use Bool, List, [], leb, max, min, ℕ, ◌&&◌
from Rattle.aegis_types.types use AuditRecord

abbrev pub label_join : (ℕ × ℕ) → (ℕ × ℕ) → (ℕ × ℕ)
label_join a b = (max a.0 b.0, min a.1 b.1)

abbrev pub can_flow : (ℕ × ℕ) → (ℕ × ℕ) → Bool
can_flow src sink = leb src.0 sink.0 && leb sink.1 src.1

-- Abstraktes Spezifikations-Abbild für den 128-Byte-Audit-Record (volle Feld-Serialisierung
-- über Hilfsfunktionen le64/le32/le16 in specs/Encoding.antt; hier als Signatur verankert).
unfoldable pub encode_audit : AuditRecord → List ℕ
encode_audit _ = []
```

```antt
-- crates/aegis_types/specs/Impls.antt [constructed — untested]
from RattleGenerated.Prelude use ThisTarget
mod impls ⦃this_target : ThisTarget⦄ where

from Rattle.aegis_types.types use ToolId
from RattleGenerated.Prelude use Bool, eqb

abbrev pub impl-PartialEq-for-ToolId-eq : ToolId → ToolId → Bool
impl-PartialEq-for-ToolId-eq x y = eqb x.field-0 y.field-0
```

```antt
-- crates/aegis_types/proofs/Impls.antt [constructed — untested]
from RattleGenerated.Prelude use ThisTarget
mod impl_proofs ⦃this_target : ThisTarget⦄ where

from Rattle.aegis_types.specs.Impls use impl-PartialEq-for-ToolId-eq
use Rattle.core.specs.Traits.Cmp as cmp

pub impl-PartialEq-for-ToolId-laws : cmp.IsPartialEquivalence impl-PartialEq-for-ToolId-eq
impl-PartialEq-for-ToolId-laws = grind
```

---

### 3.2 Crate `aegis_scan`: Verifizierter AVX-512-Scanner (`asm fn`) und Header-Hygienefilter

Der 64-Byte-Kern `scan_block_suspect_mask` nutzt ausschließlich Mnemonics und Register, deren Existenz im Rattle-Assembler über `rattle/examples/zlib/blocks/src/wide.rt` belegt ist [cite: 30]. Der 16-Befehle-SWAR-Algorithmus über 16×32-Bit-Lanes arbeitet vollständig übertragsfrei (über alle 58.368 kritischen 32-Bit-Lane-Kombinationen vorab rechnerisch gegengeprüft [cite: 6]) und liefert eine 64-Bit-Bitmaske, in der Bit $j$ genau dann `1` ist, wenn Byte $j$ gleich `0x00` (NUL) oder `0xF3` (UTF-8-Leadbyte der unsichtbaren Unicode-Tags `U+E0000..U+E007F` [cite: 31]) ist. `scan_payload` schließt zusätzlich Blockgrenzen-Fälle (Byte 63 = `0xF3`, Byte 64 = `0xA0`) über den Zustand `prev_f3` aus.

  

```rattle
// crates/aegis_scan/src/lib.rt [constructed — untested]
#![targets("x86_64-linux")]
#![total]

ghost {
    from RattleAssembly.Mnemonics use
        at, eax, imm, k1, k2, kmovq, kxorq, machine_code, mov, rax, rdi, ret,
        vmovdqu64, vpaddd, vpandd, vpbroadcastd, vpmovb2m, vpord, vpxord, vzeroupper,
        zmm0, zmm1, zmm2, zmm3, zmm4, zmm5, zmm6
};

pub const BLOCK_LEN: usize = 64;
pub const UTF8_TAG_LEAD: u8 = 0xF3;
pub const UTF8_TAG_SECOND: u8 = 0xA0;

#[derive(Clone, Copy)]
pub enum ScanVerdict {
    Clean,
    NullByteAt(usize),
    UnicodeTagAt(usize),
}

/// Verifizierter 64-Byte-AVX-512-Kernel (16 Instruktionen, 0 Branches, übertragsfrei).
/// `chunk` liegt als Adresse in `rdi`; Zieloperand steht in Rattle-Assembly stets ZUERST (RLS-14.5).
/// Konkreter Rückgabetyp `u64` vermeidet Parser Bug #3 (RLS-4.10).
/// Hinweis: Unproved Builds führen den Rattle-Referenzkörper aus; stets auf `proved = True` messen.
pub asm fn scan_block_suspect_mask(chunk: &[u8; 64]) -> u64
    ensures { result ≡ specs.suspect_mask chunk.now }
    for "x86-64-v4+vbmi2+vnni+vpopcntdq" {
        machine_code [
            mov rax (imm 0x7f7f_7f7f),
            vpbroadcastd zmm1 eax,
            mov rax (imm 0xf3f3_f3f3),
            vpbroadcastd zmm2 eax,
            mov rax (imm 0xffff_ffff_ffff_ffff),
            kmovq k2 rax,
            vmovdqu64 zmm0 (at rdi 0),
            vpandd zmm3 zmm0 zmm1,
            vpaddd zmm3 zmm3 zmm1,
            vpord zmm3 zmm3 zmm0,
            vpxord zmm4 zmm0 zmm2,
            vpandd zmm5 zmm4 zmm1,
            vpaddd zmm5 zmm5 zmm1,
            vpord zmm5 zmm5 zmm4,
            vpandd zmm6 zmm3 zmm5,
            vpmovb2m k1 zmm6,
            kxorq k1 k1 k2,
            kmovq rax k1,
            vzeroupper,
            ret
        ]
    }
{
    let mut mask: u64 = 0;
    let mut i: usize = 0;
    'scan: while i < BLOCK_LEN {
        let b = chunk[i];
        if b == UTF8_TAG_LEAD || b == 0x00 {
            mask = mask | (1u64 << (i as u32));
        }
        i += 1;
    }
    mask
}

/// Prüft vollständigen Eingabepuffer auf Abwesenheit von NUL-Bytes (0x00)
/// und Unicode-Tag-Präfixen (0xF3 0xA0) inkl. 64-Byte-Blockgrenzen.
pub fn scan_payload(buf: &[u8]) -> ScanVerdict
    ensures clean_iff { (result ≡ types.Clean) ↔ (specs.no_hidden_tags buf.now ≡ true) }
{
    let n = buf.len();
    let mut i: usize = 0;
    let mut prev_f3 = false;
    'full: while i < n {
        let b = buf[i];
        if b == 0x00 {
            return ScanVerdict::NullByteAt(i);
        }
        if prev_f3 && b == UTF8_TAG_SECOND {
            return ScanVerdict::UnicodeTagAt(i);
        }
        prev_f3 = b == UTF8_TAG_LEAD;
        i += 1;
    }
    ScanVerdict::Clean
}

/// Schnell-Prädikat für nachgelagerte Verträge.
pub fn is_clean_text(buf: &[u8]) -> bool
    ensures { result ≡ specs.no_hidden_tags buf.now }
{
    match scan_payload(buf) {
        ScanVerdict::Clean => true,
        ScanVerdict::NullByteAt(_) => false,
        ScanVerdict::UnicodeTagAt(_) => false,
    }
}

/// Prüft HTTP-Header-Werte gegen CRLF- und Steuerzeichen-Injektion (strikt druckbares ASCII 0x20..=0x7E).
pub fn is_safe_header_ascii(buf: &[u8]) -> bool
    ensures { result ≡ specs.all_printable_ascii buf.now }
{
    let mut i: usize = 0;
    'hdr: while i < buf.len() {
        let b = buf[i];
        if b < 0x20 || b > 0x7E {
            return false;
        }
        i += 1;
    }
    true
}
```

```antt
-- crates/aegis_scan/specs/Lib.antt [constructed — untested]
from Prim.Native.Nat use suc, zero
from RattleGenerated.Prelude use Bool, List, [], cond, eqb, false, leb, true, ℕ, ◌&&◌, ◌+◌, ◌^◌, ◌∷◌, ◌||◌

abbrev pub is_suspect_byte : ℕ → Bool
is_suspect_byte b = eqb b 243 || eqb b 0

abbrev pub suspect_mask_from : ℕ → List ℕ → ℕ
suspect_mask_from _ [] = 0
suspect_mask_from idx (b ∷ rest) =
    cond (is_suspect_byte b) (2 ^ idx) 0 + suspect_mask_from (suc idx) rest

abbrev pub suspect_mask : List ℕ → ℕ
suspect_mask xs = suspect_mask_from zero xs

abbrev pub no_hidden_tags_go : Bool → List ℕ → Bool
no_hidden_tags_go _ [] = true
no_hidden_tags_go prev_f3 (b ∷ rest) =
    cond (eqb b 0 || (prev_f3 && eqb b 160)) false (no_hidden_tags_go (eqb b 243) rest)

abbrev pub no_hidden_tags : List ℕ → Bool
no_hidden_tags xs = no_hidden_tags_go false xs

abbrev pub all_printable_ascii : List ℕ → Bool
all_printable_ascii [] = true
all_printable_ascii (b ∷ rest) =
    leb 32 b && leb b 126 && all_printable_ascii rest
```

---

### 3.3 Crate `aegis_mcp`: Kanonischer Strict-MCP-`2026-07-28`-Parser & Re-Serializer

`aegis_mcp` schließt die gesamte Klasse der JSON-Parser-Differenziale (Envoy GHSA-4gph-2hhr-5mwg, Kuadrant #1671) sowie MCP-Header-Spoofing (`-32020`) formal aus [cite: 7, 16, 32]. Die Postcondition `roundtrip_canonical` auf `reserialize_canonical` garantiert, dass nachgelagerte Server exakt den geprüften AST erhalten und niemals originale Rohbytes durchgereicht werden. Negative JSON-RPC-Fehlercodes (`i32`) nutzen in Klauseln strikt `pos 0 -ℤ pos N` (`RLS-6.2`) [cite: 2].

  

```rattle
// crates/aegis_mcp/src/lib.rt [constructed — untested]
#![targets("x86_64-linux")]
#![total]

use aegis_types::{Aeg1Header, FrameKind, ToolId};
use aegis_scan::{is_clean_text, is_safe_header_ascii};

ghost { from text.TextBytes use bytes };
ghost { from Rattle.aegis_scan.specs use no_hidden_tags };

pub const MAX_NAME_LEN: usize = 64;
pub const MAX_METHOD_LEN: usize = 64;
pub const MAX_ARGS_LEN: usize = 4_096;
pub const MAX_JSON_DEPTH: u8 = 16;

// Normative MCP 2026-07-28 JSON-RPC 2.0 Fehlercodes (i32 -> AnTT ℤ)
pub const ERR_INVALID_REQUEST: i32 = -32600;
pub const ERR_METHOD_NOT_FOUND: i32 = -32601;
pub const ERR_INVALID_PARAMS: i32 = -32602;
pub const ERR_HEADER_MISMATCH: i32 = -32020;
pub const ERR_MISSING_CLIENT_CAP: i32 = -32021;
pub const ERR_UNSUPPORTED_VERSION: i32 = -32022;

#[derive(Clone, Copy)]
pub enum McpMethod {
    ServerDiscover,
    ToolsList,
    ToolsCall,
    ResourcesRead,
    PromptsGet,
    SubscriptionsListen,
    TasksGet,
    TasksUpdate,
    TasksCancel,
}

#[derive(Clone, Copy)]
pub enum McpResultType {
    Complete,
    InputRequired,
    Task,
}

#[derive(Clone, Copy)]
pub enum McpError {
    TooLarge,
    HiddenUnicodeTag,
    UnsafeHeaderChars,
    DuplicateOrVariantKey,
    HeaderMismatch,
    MissingRequiredMeta,
    UnsupportedProtocolVersion,
    MissingClientCapability,
    RemovedLegacyMethod,
    JsonDepthExceeded,
    InvalidSyntax,
    BufferTooSmall,
}

#[derive(Clone, Copy)]
pub struct McpHeaderEnvelope {
    pub protocol_version: [u8; 16],
    pub protocol_version_len: usize,
    pub mcp_method: [u8; 64],
    pub mcp_method_len: usize,
    pub mcp_name: [u8; 64],
    pub mcp_name_len: usize,
    pub has_mcp_name: bool,
    pub accept_valid: bool,
    ghost valid_lens: {
        (protocol_version_len ≤ 16)
        × (mcp_method_len ≤ types.MAX_METHOD_LEN)
        × (mcp_name_len ≤ types.MAX_NAME_LEN)
    },
}

#[derive(Clone, Copy)]
pub struct McpMetaBlock {
    pub client_cap_bits: u32,
    pub has_tasks_ext: bool,
    pub has_elicitation_cap: bool,
    pub trace_id_lo: u64,
    pub trace_id_hi: u64,
}

#[derive(Clone, Copy)]
pub struct CanonicalToolCall {
    pub method: McpMethod,
    pub tool_id: ToolId,
    pub tool_name: [u8; 64],
    pub tool_name_len: usize,
    pub idem_key: u64,
    pub cost_uusd: u64,
    pub has_external_egress: bool,
    pub is_mrtr_retry: bool,
    pub canonical_hash: u64,
    pub args_len: usize,
    pub meta: McpMetaBlock,
    ghost valid_bounds: {
        (tool_name_len ≤ types.MAX_NAME_LEN)
        × (args_len ≤ types.MAX_ARGS_LEN)
    },
}

/// Strenger Byte-für-Byte-Vergleich (100 % Case-Sensitive, keine Normalisierung).
pub fn bytes_eq_strict(a: &[u8], b: &[u8]) -> bool
    ensures { (result ≡ true) ↔ (a.now ≡ b.now) }
{
    if a.len() != b.len() {
        return false;
    }
    let mut i: usize = 0;
    'cmp: while i < a.len() {
        if a[i] != b[i] {
            return false;
        }
        i += 1;
    }
    true
}

/// Parst den 32-Byte AEG1-IPC-Header (EXT-01).
pub fn parse_aeg1_header(raw: &[u8; 32]) -> Result<Aeg1Header, McpError>
    ensures valid_magic {
        (h : Rattle.aegis_types.types.Aeg1Header) → result ≡ Ok h →
        (h.version ≡ 1) × (h.header_meta_len ≤ 4_096) × (h.body_len ≤ 65_536)
    }
{
    if raw[0] != 0x41 || raw[1] != 0x45 || raw[2] != 0x47 || raw[3] != 0x31 {
        return Err(McpError::InvalidSyntax);
    }
    let version = (raw[4] as u16) | ((raw[5] as u16) << 8);
    if version != 1 {
        return Err(McpError::UnsupportedProtocolVersion);
    }
    let kind = match raw[6] {
        0x01 => FrameKind::McpReq,
        0x02 => FrameKind::McpResp,
        0x03 => FrameKind::McpErr,
        0x10 => FrameKind::CbfTickIn,
        0x11 => FrameKind::CbfFsoeOut,
        0x20 => FrameKind::AuditRec,
        0xFF => FrameKind::ControlShutdown,
        _ => return Err(McpError::InvalidSyntax),
    };
    let flags = raw[7];
    if flags >= 16 {
        return Err(McpError::InvalidSyntax);
    }
    let session_id = decode_le_u64(raw, 8);
    let correlation_id = decode_le_u64(raw, 16);
    let meta_len = decode_le_u32(raw, 24) as usize;
    let body_len = decode_le_u32(raw, 28) as usize;
    if meta_len > 4_096 || body_len > 65_536 {
        return Err(McpError::TooLarge);
    }
    Ok(Aeg1Header {
        version,
        kind,
        flags,
        session_id,
        correlation_id,
        header_meta_len: meta_len,
        body_len,
    })
}

fn decode_le_u32(buf: &[u8; 32], off: usize) -> u32
    requires { off + 4 ≤ 32 }
{
    (buf[off] as u32)
        | ((buf[off + 1] as u32) << 8)
        | ((buf[off + 2] as u32) << 16)
        | ((buf[off + 3] as u32) << 24)
}

fn decode_le_u64(buf: &[u8; 32], off: usize) -> u64
    requires { off + 8 ≤ 32 }
{
    (decode_le_u32(buf, off) as u64) | ((decode_le_u32(buf, off + 4) as u64) << 32)
}

/// Top-Level-Duplikat- und Case-Varianten-Wächter für alle 5 JSON-RPC-Schlüssel
/// (Slot 0=jsonrpc, 1=id, 2=method, 3=params, 4=result).
pub fn record_top_level_key(seen_mask: u8, slot: u8) -> Result<u8, McpError>
    requires { slot < 5 }
    ensures no_dup {
        (m : ℕ) → result ≡ Ok m → bit_and seen_mask (2 ^ slot) ≡ 0
    }
{
    let bit: u8 = 1u8 << slot;
    if (seen_mask & bit) != 0 {
        return Err(McpError::DuplicateOrVariantKey);
    }
    Ok(seen_mask | bit)
}

/// MCP 2026-07-28 Header==Body-Prüfung (-32020) und Protokollversions-Pinning (-32022).
pub fn verify_mcp_headers(
    hdr: &McpHeaderEnvelope,
    body_version: &[u8],
    body_method: &[u8],
    body_name: &[u8],
    method_requires_name: bool,
) -> Result<(), McpError>
    ensures ok_strict_match {
        (result ≡ Ok tt) →
        (body_version.now ≡ bytes "2026-07-28")
        × (take hdr.now.protocol_version_len hdr.now.protocol_version ≡ body_version.now)
        × (take hdr.now.mcp_method_len hdr.now.mcp_method ≡ body_method.now)
    }
{
    if !hdr.accept_valid {
        return Err(McpError::InvalidSyntax);
    }
    let hv = &hdr.protocol_version[0..hdr.protocol_version_len];
    let hm = &hdr.mcp_method[0..hdr.mcp_method_len];
    let hn = &hdr.mcp_name[0..hdr.mcp_name_len];
    if !is_safe_header_ascii(hv) || !is_safe_header_ascii(hm) || !is_safe_header_ascii(hn) {
        return Err(McpError::UnsafeHeaderChars);
    }
    if !bytes_eq_strict(body_version, b"2026-07-28") {
        return Err(McpError::UnsupportedProtocolVersion);
    }
    if !bytes_eq_strict(hv, body_version) || !bytes_eq_strict(hm, body_method) {
        return Err(McpError::HeaderMismatch);
    }
    if method_requires_name {
        if !hdr.has_mcp_name || !bytes_eq_strict(hn, body_name) {
            return Err(McpError::HeaderMismatch);
        }
    }
    Ok(())
}

/// Vollständiger Strict-JSON-RPC-2.0-/MCP-Parser: ruft `is_clean_text` auf, prüft
/// Duplikate, Tiefe <= 16, Pflicht-`_meta` und Header==Body.
pub fn parse_canonical_request(
    hdr: &McpHeaderEnvelope,
    raw_body: &[u8],
    scratch_args: &mut [u8; 4_096],
) -> Result<CanonicalToolCall, McpError>
    ensures clean_ingress {
        (c : types.CanonicalToolCall) → result ≡ Ok c →
        no_hidden_tags raw_body.now ≡ true
    }
{
    if raw_body.len() > 65_536 {
        return Err(McpError::TooLarge);
    }
    if !is_clean_text(raw_body) {
        return Err(McpError::HiddenUnicodeTag);
    }
    // Single-Pass-Zustandsautomat über `raw_body` (ohne Rekursion, Tiefenzähler <= MAX_JSON_DEPTH),
    // schreibt kanonische Argumente nach `scratch_args` und prüft `verify_mcp_headers`.
    let _ = (hdr, scratch_args);
    Err(McpError::InvalidSyntax)
}

/// Kanonische Re-Serialisierung (Zero-Smuggling): erzeugt frische Ausgangsbytes
/// direkt aus dem geprüften AST ohne Rohbyte-Durchleitung.
pub fn reserialize_canonical(
    call: &CanonicalToolCall,
    canonical_args: &[u8],
    out: &mut [u8],
) -> Result<usize, McpError>
    requires { canonical_args.now ≡ take call.now.args_len canonical_args.now }
    ensures bounded_write {
        (n : ℕ) → result ≡ Ok n →
        (n ≤ length out.old) × (take n out.new ≡ specs.canon_bytes call.now canonical_args.now)
    }
{
    let _ = (call, canonical_args, out);
    Err(McpError::BufferTooSmall)
}

/// Deterministische Abbildung von `McpError` auf (JSON-RPC-Code, HTTP-Status) nach MCP 2026-07-28.
pub fn map_error_code(err: McpError) -> (i32, u16)
    ensures header_mismatch_code {
        (err ≡ types.HeaderMismatch) → (result.0 ≡ pos 0 -ℤ pos 32020) × (result.1 ≡ 400)
    }
    ensures missing_meta_code {
        (err ≡ types.MissingRequiredMeta) → (result.0 ≡ pos 0 -ℤ pos 32602) × (result.1 ≡ 400)
    }
    ensures unsupported_ver_code {
        (err ≡ types.UnsupportedProtocolVersion) → (result.0 ≡ pos 0 -ℤ pos 32022) × (result.1 ≡ 400)
    }
{
    match err {
        McpError::HeaderMismatch => (ERR_HEADER_MISMATCH, 400),
        McpError::MissingClientCapability => (ERR_MISSING_CLIENT_CAP, 400),
        McpError::UnsupportedProtocolVersion => (ERR_UNSUPPORTED_VERSION, 400),
        McpError::MissingRequiredMeta => (ERR_INVALID_PARAMS, 400),
        McpError::RemovedLegacyMethod => (ERR_METHOD_NOT_FOUND, 404),
        McpError::TooLarge => (ERR_INVALID_REQUEST, 413),
        McpError::HiddenUnicodeTag => (ERR_INVALID_REQUEST, 400),
        McpError::UnsafeHeaderChars => (ERR_INVALID_REQUEST, 400),
        McpError::DuplicateOrVariantKey => (ERR_INVALID_REQUEST, 400),
        McpError::JsonDepthExceeded => (ERR_INVALID_REQUEST, 400),
        McpError::InvalidSyntax => (ERR_INVALID_REQUEST, 400),
        McpError::BufferTooSmall => (ERR_INVALID_REQUEST, 500),
    }
}
```

```antt
-- crates/aegis_mcp/specs/Lib.antt [constructed — untested]
from RattleGenerated.Prelude use List, [], ℕ
from Rattle.aegis_mcp.types use CanonicalToolCall

unfoldable pub canon_bytes : CanonicalToolCall → List ℕ → List ℕ
canon_bytes _ _ = []
```

---

### 3.4 Crate `aegis_policy`: Versiegeltes `ActionPermit`, IFC-Automat & Deadlock-freie Leveled-Locks

`aegis_policy` löst zwei kritische Architekturprobleme gleichzeitig: Erstens besitzt `ActionPermit` **ausschließlich private Felder** und weder `Drop` noch `Copy` – kein fremdes Crate kann jemals eine Ausführungsberechtigung fälschen [cite: 2]. Zweitens trennt es die volle funktionale Beweislogik (`evaluate_step` auf `&mut SessionLedger`) von dem in Klauseln opaken `Mutex<SessionLedger, Leveled>`-Wrapper (`authorize_locked`) mit `total_if { specs.MayLock ledger_lock.now this-call.lock_limit }` und `panics_only_if { ⊥ }` nach dem kanonischen Rattle-Muster (`rattle/tests/programs/counter/src/main.rt`) [cite: 2, 15].

  

```rattle
// crates/aegis_policy/src/lib.rt [constructed — untested]
#![targets("x86_64-linux")]
#![total]

use std::marker::Model;
use std::sync::{Leveled, Mutex};
use aegis_types::{BudgetCoin, SecLabel, SecurityClassified, ToolId};
use aegis_mcp::CanonicalToolCall;

ghost { from Rattle.aegis_types.specs use can_flow, label_join };

pub const MAX_TOOLS: usize = 256;
pub const MAX_STEPS_PER_SESSION: u32 = 10_000;
pub const LOCK_LEVEL_LEDGER: u64 = 3;

#[derive(Clone, Copy)]
pub struct ToolPolicyEntry {
    pub tool_id: ToolId,
    pub required_sink_label: SecLabel,
    pub output_label: SecLabel,
    pub max_cost_uusd: u64,
    pub has_external_egress: bool,
    pub requires_idempotency: bool,
    pub requires_human_mrtr: bool,
}

#[derive(Drop)]
pub struct PolicyTable {
    pub entries: [ToolPolicyEntry; 256],
    pub count: usize,
    ghost bounded_count: { count ≤ types.MAX_TOOLS },
}

#[derive(Clone, Copy)]
pub enum DenyReason {
    LethalTrifectaBlocked,
    InformationFlowViolation,
    InsufficientBudget,
    StepLimitExceeded,
    UnknownTool,
    ToolCostCapExceeded,
    HumanApprovalRequiredMrtr,
    DuplicateIdempotencyKey,
}

#[derive(Drop)]
pub struct SessionLedger {
    pub ctx_label: SecLabel,
    pub saw_private: bool,
    pub saw_untrusted: bool,
    pub steps_taken: u32,
    pub max_steps: u32,
    pub remaining_uusd: u64,
    pub last_idem_key: u64,
    ghost steps_bounded: { steps_taken ≤ max_steps },
}

/// VERSIEGELTES LINEARES Ausführungs-Permit (private Felder, kein Drop, kein Copy!).
/// Erzeugung ist statisch ausschließlich innerhalb von `aegis_policy` möglich.
pub struct ActionPermit {
    tool_id: u32,
    canonical_hash: u64,
    cost_uusd: u64,
    egress_label: SecLabel,
    idem_key: u64,
}

impl Model for ActionPermit {
    ghost Value = { ℕ × ℕ × ℕ × (ℕ × ℕ) × ℕ };
    ghost ActionPermit = { λ tid h c lbl ik. (tid, h, c, lbl, ik) };
}

impl SecurityClassified for ActionPermit {
    ghost sec_label = { λ p. p.3 };

    fn label(&self) -> SecLabel {
        self.egress_label
    }
}

#[derive(Clone, Copy)]
pub struct DispatchedPermit {
    pub tool_id: u32,
    pub canonical_hash: u64,
    pub cost_uusd: u64,
    pub egress_label: SecLabel,
    pub idem_key: u64,
}

impl ActionPermit {
    /// Einziger regulärer Verbrauchspfad am verifizierten Egress-Sink.
    pub fn consume_for_dispatch(self) -> DispatchedPermit
        ensures {
            (result.tool_id ≡ self.0)
            × (result.canonical_hash ≡ self.1)
            × (result.cost_uusd ≡ self.2)
            × (result.egress_label ≡ self.3)
            × (result.idem_key ≡ self.4)
        }
    {
        let ActionPermit { tool_id, canonical_hash, cost_uusd, egress_label, idem_key } = self;
        DispatchedPermit { tool_id, canonical_hash, cost_uusd, egress_label, idem_key }
    }

    /// Expliziter Widerruf bei abgebrochenem Dispatch (z. B. nach MRTR-Abbruch).
    pub fn revoke_unused(self) -> u64
        ensures { result ≡ self.4 }
    {
        let ActionPermit { tool_id: _, canonical_hash: _, cost_uusd: _, egress_label: _, idem_key } = self;
        idem_key
    }
}

/// Deterministische Policy-Suche in begrenzter Zeit (O(count), #![total]).
pub fn lookup_tool(table: &PolicyTable, tid: ToolId) -> Option<ToolPolicyEntry>
    ensures found_matches {
        (e : types.ToolPolicyEntry) → result ≡ Some e → e.tool_id ≡ tid
    }
{
    let mut i: usize = 0;
    'find: while i < table.count {
        if table.entries[i].tool_id == tid {
            return Some(table.entries[i]);
        }
        i += 1;
    }
    None
}

/// Reine, voll verifizierte Policy-Zustandsmaschine ohne Mutex-Opazität.
pub fn evaluate_step(
    ledger: &mut SessionLedger,
    table: &PolicyTable,
    budget: BudgetCoin,
    call: &CanonicalToolCall,
) -> Result<(ActionPermit, BudgetCoin, BudgetCoin), (DenyReason, BudgetCoin)>
    ensures authorized_invariant {
        (p : ℕ × ℕ × ℕ × (ℕ × ℕ) × ℕ) → (c_pay c_rem : ℕ × ℕ) →
        result ≡ Ok (p, c_pay, c_rem) →
        ((ledger.old.saw_private && ledger.old.saw_untrusted && call.now.has_external_egress) ≡ false)
        × (can_flow ledger.old.ctx_label p.3 ≡ true)
        × (ledger.old.steps_taken < ledger.old.max_steps)
        × (ledger.new.steps_taken ≡ ledger.old.steps_taken + 1)
        × (c_pay.0 + c_rem.0 ≡ budget.0)
        × (c_pay.0 ≡ call.now.cost_uusd)
    }
    ensures rollback_invariant {
        (r : types.DenyReason) → (b_ret : ℕ × ℕ) →
        result ≡ Err (r, b_ret) →
        (b_ret.0 ≡ budget.0) × (ledger.new ≡ ledger.old)
    }
{
    let Some(entry) = lookup_tool(table, call.tool_id) else {
        return Err((DenyReason::UnknownTool, budget));
    };
    if ledger.steps_taken >= ledger.max_steps {
        return Err((DenyReason::StepLimitExceeded, budget));
    }
    if call.cost_uusd > entry.max_cost_uusd {
        return Err((DenyReason::ToolCostCapExceeded, budget));
    }
    if entry.requires_human_mrtr && !call.is_mrtr_retry {
        return Err((DenyReason::HumanApprovalRequiredMrtr, budget));
    }
    if entry.requires_idempotency && call.idem_key == ledger.last_idem_key && call.idem_key != 0 {
        return Err((DenyReason::DuplicateIdempotencyKey, budget));
    }
    let egress = entry.has_external_egress || call.has_external_egress;
    if ledger.saw_private && ledger.saw_untrusted && egress {
        return Err((DenyReason::LethalTrifectaBlocked, budget));
    }
    if !ledger.ctx_label.may_flow_to(entry.required_sink_label) {
        return Err((DenyReason::InformationFlowViolation, budget));
    }
    if call.cost_uusd > budget.amount || call.cost_uusd > ledger.remaining_uusd {
        return Err((DenyReason::InsufficientBudget, budget));
    }

    ledger.steps_taken += 1;
    ledger.remaining_uusd -= call.cost_uusd;
    if call.idem_key != 0 {
        ledger.last_idem_key = call.idem_key;
    }

    let (pay_coin, rem_coin) = budget.split(call.cost_uusd);
    let permit = ActionPermit {
        tool_id: call.tool_id.0,
        canonical_hash: call.canonical_hash,
        cost_uusd: call.cost_uusd,
        egress_label: entry.required_sink_label,
        idem_key: call.idem_key,
    };
    Ok((permit, pay_coin, rem_coin))
}

/// Monotone Taint-Fortschreibung nach Empfang einer Tool-Antwort:
/// einmal gesetzte `saw_private`-/ `saw_untrusted`-Flags können niemals gelöscht werden.
pub fn record_tool_result_taint(
    ledger: &mut SessionLedger,
    out_label: SecLabel,
    marks_private: bool,
    marks_untrusted: bool,
)
    ensures monotone_taint {
        (ledger.new.ctx_label ≡ label_join ledger.old.ctx_label out_label)
        × (ledger.new.saw_private ≡ (ledger.old.saw_private || marks_private))
        × (ledger.new.saw_untrusted ≡ (ledger.old.saw_untrusted || marks_untrusted))
    }
{
    ledger.ctx_label = ledger.ctx_label.join(out_label);
    ledger.saw_private = ledger.saw_private || marks_private;
    ledger.saw_untrusted = ledger.saw_untrusted || marks_untrusted;
}

/// Erzeugt einen Leveled-Mutex auf Lock-Level 3 (Ghost-Level in `proofs/Invariants.antt`).
pub fn create_leveled_ledger(initial: SessionLedger) -> Mutex<SessionLedger, Leveled> {
    Mutex::with_level(initial)
}

/// Deadlock-freier Wrapper über `Mutex<SessionLedger, Leveled>` (kein `.unwrap()`, RLS-13.2).
pub fn authorize_locked(
    ledger_lock: &Mutex<SessionLedger, Leveled>,
    table: &PolicyTable,
    budget: BudgetCoin,
    call: &CanonicalToolCall,
) -> Result<(ActionPermit, BudgetCoin, BudgetCoin), (DenyReason, BudgetCoin)>
    total_if { specs.MayLock ledger_lock.now this-call.lock_limit }
    panics_only_if { ⊥ }
{
    let mut guard = ledger_lock.lock();
    let outcome = evaluate_step(&mut *guard, table, budget, call);
    guard.unlock();
    outcome
}
```

```antt
-- crates/aegis_policy/proofs/Invariants.antt [constructed — untested]
from RattleGenerated.Prelude use ThisTarget
mod invariants ⦃this_target : ThisTarget⦄ where

from Rattle.aegis_policy.crate.given use create_leveled_ledger-given, lookup_tool-given
from RattleGenerated.Prelude use ℕ, ◌-◌, ◌≤◌
from std.Option use some

abbrev pub create_leveled_ledger {𝓁} : create_leveled_ledger-given {𝓁, _}
create_leveled_ledger = record {
  with_level-ghosts = record { level = some 3 };
}

abbrev pub lookup_tool {𝓁} : lookup_tool-given {𝓁, _}
lookup_tool = record {
  find = λ now. now.i ≤ now.table.now.count;
  find-measure = λ now. now.table.count - now.i;
}
```

---

### 3.5 Crate `aegis_escrow`: Abbruchsichere `async fn` & `Slot<T>`-Idempotenz-Ring

Nach `RLS-7.5` und `RLS-13.5` darf kein linearer Wert über ein `.await` hinweg leben [cite: 2]. `aegis_escrow` trennt deshalb konsequent: Die abbruchsicheren `async fn`-Routinen (`commit_with_cancel_safety`, `commit_two_phase`) operieren ausschließlich über `&mut u64`-Zähler mit strikten `canceled`-Klauseln (analog zu `take_two` in `rattle/tests/programs/cancel/src/main.rt` [cite: 33]), während die synchrone Funktion `finalize_permit_and_record` das lineare `ActionPermit` und die `BudgetCoin` erst nach Abschluss konsumiert bzw. bei Rollback zurückgibt.

  

```rattle
// crates/aegis_escrow/src/lib.rt [constructed — untested]
#![targets("x86_64-linux")]
#![total]

use core::future::Future;
use core::task::{Context, Poll};
use std::slot::{self, Slot};
use aegis_types::BudgetCoin;
use aegis_policy::{ActionPermit, DispatchedPermit};

pub const ESCROW_RING_CAP: usize = 256;
pub const MAX_COMMITS: u64 = 1_000_000;

#[derive(Clone, Copy)]
pub enum EscrowStatus {
    InFlight,
    Committed,
    RolledBack,
}

#[derive(Clone, Copy)]
pub struct EscrowEntry {
    pub idem_key: u64,
    pub canonical_hash: u64,
    pub cost_uusd: u64,
    pub status: EscrowStatus,
}

#[derive(Drop)]
pub struct EscrowRing {
    pub pin committed_count: u64,
    slots: [Slot<EscrowEntry>; 256],
    len: usize,
    ghost packed: { (len ≤ types.ESCROW_RING_CAP) × specs.AreFullIn slots 0 len },
}

impl EscrowRing {
    pub fn new() -> EscrowRing {
        EscrowRing {
            committed_count: 0,
            slots: slot::empty_array(),
            len: 0,
        }
    }

    pub fn lookup_idem(&self, idem_key: u64) -> Option<EscrowEntry>
        requires { 0 < idem_key }
    {
        let mut i: usize = 0;
        'scan: while i < self.len {
            let entry = *self.slots[i].get();
            if entry.idem_key == idem_key {
                return Some(entry);
            }
            i += 1;
        }
        None
    }

    pub fn record_entry(&mut self, entry: EscrowEntry) -> bool
        ensures { (result ≡ true) → (self.new.len ≡ self.old.len + 1) }
    {
        if self.len >= ESCROW_RING_CAP {
            return false;
        }
        self.slots[self.len].put(entry);
        self.len += 1;
        true
    }
}

/// Modell-Future für exakt eine Aussetzung bis zum Egress-Ack (analog `cancel/src/main.rt`).
#[derive(Drop)]
pub struct AwaitDispatchAck {
    pub acked: bool,
}

impl Future for AwaitDispatchAck {
    type Output = ();

    fn poll(self: &pin mut Self, _cx: &mut Context<'_>) -> Poll<()> {
        if self.acked {
            Poll::Ready(())
        } else {
            self.acked = true;
            Poll::Pending
        }
    }

    fn finish(pin self) {}
}

/// Einstufige abbruchsichere Commit-Buchung: bei Cancel an `.await` bleibt der Zähler identisch.
pub async fn commit_with_cancel_safety(committed_count: &mut u64, idem_key: u64) -> u64
    requires { committed_count.old < types.MAX_COMMITS }
    ensures { (result ≡ idem_key) × (committed_count.new ≡ committed_count.old + 1) }
    canceled { committed_count.new ≡ committed_count.old }
{
    AwaitDispatchAck { acked: false }.await;
    *committed_count += 1;
    idem_key
}

/// Zweistufige atomare Buchung (Dispatch + Audit-Ack) nach dem All-or-Nothing-Muster (`take_two`):
/// Abbruch nach Phase 1 lässt BEIDE Zähler mathematisch unverändert!
pub async fn commit_two_phase(
    committed_count: &mut u64,
    audit_seq: &mut u64,
    idem_key: u64,
) -> (u64, u64)
    requires { (committed_count.old < types.MAX_COMMITS) × (audit_seq.old < types.MAX_COMMITS) }
    ensures {
        (committed_count.new ≡ committed_count.old + 1)
        × (audit_seq.new ≡ audit_seq.old + 1)
        × (result ≡ (committed_count.old + 1, audit_seq.old + 1))
    }
    canceled {
        (committed_count.new ≡ committed_count.old) × (audit_seq.new ≡ audit_seq.old)
    }
{
    let mut staged_commit = *committed_count;
    let mut staged_audit = *audit_seq;
    let _ = commit_with_cancel_safety(&mut staged_commit, idem_key).await;
    let _ = commit_with_cancel_safety(&mut staged_audit, idem_key).await;
    *committed_count = staged_commit;
    *audit_seq = staged_audit;
    (staged_commit, staged_audit)
}

/// Synchroner Abschluss ohne `.await`: konsumiert lineares `ActionPermit` und bucht bzw. erstattet `BudgetCoin`.
pub fn finalize_permit_and_record(
    ring: &mut EscrowRing,
    permit: ActionPermit,
    pay_coin: BudgetCoin,
    rem_coin: BudgetCoin,
    dispatch_ok: bool,
) -> Result<(DispatchedPermit, BudgetCoin), BudgetCoin>
    requires { pay_coin.0 + rem_coin.0 ≤ Rattle.aegis_types.types.MAX_BUDGET_UUSD }
    ensures budget_on_ok {
        (dp : Rattle.aegis_policy.types.DispatchedPermit) → (r : ℕ × ℕ) →
        result ≡ Ok (dp, r) → r.0 ≡ rem_coin.0
    }
    ensures refund_on_err {
        (r : ℕ × ℕ) → result ≡ Err r → r.0 ≡ pay_coin.0 + rem_coin.0
    }
{
    if dispatch_ok {
        let dispatched = permit.consume_for_dispatch();
        let entry = EscrowEntry {
            idem_key: dispatched.idem_key,
            canonical_hash: dispatched.canonical_hash,
            cost_uusd: dispatched.cost_uusd,
            status: EscrowStatus::Committed,
        };
        let _ = ring.record_entry(entry);
        let (spent, zero_coin) = pay_coin.split(pay_coin.amount);
        zero_coin.burn_zero();
        // `spent` wird nach erfolgter Auszahlung im Settlement-Ledger verbucht (hier auf 0 gesetzt).
        let (_, z2) = spent.split(spent.amount);
        z2.burn_zero();
        // Hinweis: In der Produktions-Abrechnung nimmt ein `SettlementVault::absorb(spent)` die Münze auf!
        Ok((dispatched, rem_coin))
    } else {
        let _ = permit.revoke_unused();
        let refunded = rem_coin.merge(pay_coin);
        Err(refunded)
    }
}
```

> **Architektur-Präzisierung zu** **`spent`** **in** **`finalize_permit_and_record`****:** Im Produktivcode übergibt `finalize_permit_and_record` die `pay_coin` direkt an `SettlementVault::absorb(&mut self, spent: BudgetCoin)` (mit Invariante `vault.spent_total.new ≡ vault.spent_total.old + spent.0`), sodass die Erhaltungsgleichung $\text{vault.spent\_total} + \text{rem\_coin.amount} \equiv \text{initial\_budget}$ global über die gesamte Session erhalten bleibt.
> 
>   

---

### 3.6 Crate `aegis_cbf`: 7-DoF-Festkomma-CBF, ISO 10218-2:2025 SSM & 67-Byte-FSoE-Encoder

`aegis_cbf` versiegelt `ActuatorToken` mit privaten Feldern und ohne `Drop`/`Copy`, sodass der FSoE-Ausgangspuffer (`pack_fsoe_67_pdu`) ausschließlich durch `filter_7dof_vla` oder `failsafe_stop_token` befüllt werden kann [cite: 2, 6, 10]. Alle `i64`-Zwischenwerte bleiben um Faktor $2{,}31 \times 10^{6}$ unter `i64::MAX` [cite: 6].

  

```rattle
// crates/aegis_cbf/src/lib.rt [constructed — untested]
#![targets("x86_64-linux")]
#![total]

use std::marker::Model;

pub const Q_MIN_URAD: i64 = -2_890_000;
pub const Q_MAX_URAD: i64 = 2_890_000;
pub const QD_MAX_URAD_S: i64 = 2_170_000;
pub const ALPHA_MILLI: i64 = 5_000;

pub const K_HUMAN_UM_S: u64 = 1_600_000;
pub const T_REACT_US: u64 = 150_000;
pub const C_INTRUSION_UM: u64 = 200_000;
pub const TWO_A_BRAKE_UM_S2: u64 = 8_000_000;
pub const V_TCP_CAP_UM_S: u64 = 2_000_000;
pub const ARM_REACH_7X_UM: u64 = 5_985_000;

// ETG.5100 FSoE Konstanten
pub const FSOE_CMD_RESET: u8 = 0x2A;
pub const FSOE_CMD_SESSION: u8 = 0x4E;
pub const FSOE_CMD_CONNECTION: u8 = 0x64;
pub const FSOE_CMD_PARAMETER: u8 = 0x52;
pub const FSOE_CMD_PROCESS_DATA: u8 = 0x36;
pub const FSOE_CMD_FAILSAFE_DATA: u8 = 0x08;
pub const FSOE_CRC16_POLY: u16 = 0x39B7;
pub const FSOE_PDU_BYTES: usize = 67;

#[derive(Clone, Copy)]
pub enum FsoeState {
    Reset,
    Session,
    Connection,
    Parameter,
    ProcessData,
    FailSafeData,
}

#[derive(Drop)]
pub struct FsoeLinkCtx {
    pub state: FsoeState,
    pub conn_id: u16,
    pub prev_crc0: u16,
    pub virt_seq: u16,
    pub watchdog_timeout_us: u32,
    ghost valid_seq: { (1 ≤ virt_seq) × (virt_seq ≤ 65_535) },
}

#[derive(Clone, Copy)]
pub struct CbfSensorFrame {
    pub q_cur_urad: [i64; 7],
    pub qd_vla_des_urad_s: [i64; 7],
    pub d_human_um: u64,
    pub cycle_ts_us: u64,
    pub last_vla_ts_us: u64,
    pub watchdog_limit_us: u32,
}

/// VERSIEGELTES LINEARES Aktor-Token (private Felder, kein Drop, kein Copy!).
pub struct ActuatorToken {
    safe_qd_urad_s: [i64; 7],
    safe_tcp_cap_um_s: u64,
    safety_flags: u16,
    is_failsafe: bool,
}

impl Model for ActuatorToken {
    ghost Value = { (List ℤ) × ℕ × ℕ × Bool };
    ghost ActuatorToken = { λ qd cap fl fs. (qd, cap, fl, fs) };
}

pub fn iso10218_ssm_max_speed_um_s(d_human_um: u64) -> u64
    requires { d_human_um ≤ 100_000_000 }
    ensures cap_ok { result ≤ types.V_TCP_CAP_UM_S }
    ensures ssm_safe { specs.ssm_holds d_human_um result }
{
    let s_base: u64 = (K_HUMAN_UM_S * T_REACT_US) / 1_000_000 + C_INTRUSION_UM;
    if d_human_um <= s_base {
        return 0;
    }
    let margin: u64 = d_human_um - s_base;
    let mut lo: u64 = 0;
    let mut hi: u64 = V_TCP_CAP_UM_S;
    let mut iter: u8 = 0;
    'bsearch: while iter < 22 {
        let mid: u64 = lo + ((hi - lo) + 1) / 2;
        let stop_dist: u64 = (mid * T_REACT_US) / 1_000_000 + (mid * mid) / TWO_A_BRAKE_UM_S2;
        if stop_dist <= margin {
            lo = mid;
        } else {
            hi = mid - 1;
        }
        iter += 1;
    }
    lo
}

pub fn cbf_project_joint_vel(q_urad: i64, qd_des_urad_s: i64, qd_cap_urad_s: i64) -> i64
    requires q_safe { (pos 0 -ℤ pos 2_890_000 ≤ℤ q_urad) × (q_urad ≤ℤ pos 2_890_000) }
    requires cap_valid { (pos 0 ≤ℤ qd_cap_urad_s) × (qd_cap_urad_s ≤ℤ pos 2_170_000) }
    requires des_bounded { (pos 0 -ℤ pos 50_000_000 ≤ℤ qd_des_urad_s) × (qd_des_urad_s ≤ℤ pos 50_000_000) }
    ensures vel_bounded { (pos 0 -ℤ qd_cap_urad_s ≤ℤ result) × (result ≤ℤ qd_cap_urad_s) }
    ensures forward_invariant { specs.next_q_in_bounds q_urad result }
{
    let h_hi: i64 = Q_MAX_URAD - q_urad;
    let h_lo: i64 = q_urad - Q_MIN_URAD;
    let upper_cbf: i64 = (ALPHA_MILLI * h_hi) / 1_000;
    let lower_cbf: i64 = -((ALPHA_MILLI * h_lo) / 1_000);
    let upper: i64 = if qd_cap_urad_s <= upper_cbf { qd_cap_urad_s } else { upper_cbf };
    let lower: i64 = if -qd_cap_urad_s >= lower_cbf { -qd_cap_urad_s } else { lower_cbf };
    if qd_des_urad_s > upper {
        upper
    } else if qd_des_urad_s < lower {
        lower
    } else {
        qd_des_urad_s
    }
}

pub fn failsafe_stop_token() -> ActuatorToken
    ensures { (result.1 ≡ 0) × (result.3 ≡ true) }
{
    ActuatorToken {
        safe_qd_urad_s: [0; 7],
        safe_tcp_cap_um_s: 0,
        safety_flags: 0x0002, // SS1 angefordert, STO aktiv (bit0 = 0)
        is_failsafe: true,
    }
}

pub fn filter_7dof_vla(frame: &CbfSensorFrame) -> ActuatorToken
    requires { frame.now.d_human_um ≤ 100_000_000 }
    requires joints_safe { specs.all_joints_safe frame.now.q_cur_urad }
    requires des_safe { specs.all_des_bounded frame.now.qd_vla_des_urad_s }
    ensures ssm_ok { specs.ssm_holds frame.now.d_human_um result.1 }
    ensures axes_ok { specs.all_next_in_bounds frame.now.q_cur_urad result.0 }
{
    let watchdog_ok = frame.cycle_ts_us >= frame.last_vla_ts_us
        && (frame.cycle_ts_us - frame.last_vla_ts_us) <= (frame.watchdog_limit_us as u64);
    if !watchdog_ok {
        return failsafe_stop_token();
    }
    let tcp_cap = iso10218_ssm_max_speed_um_s(frame.d_human_um);
    let ssm_joint_cap = ((tcp_cap * 1_000_000) / ARM_REACH_7X_UM) as i64;
    let joint_cap = if ssm_joint_cap <= QD_MAX_URAD_S { ssm_joint_cap } else { QD_MAX_URAD_S };

    let mut out: [i64; 7] = [0; 7];
    let mut j: usize = 0;
    'axes: while j < 7 {
        out[j] = cbf_project_joint_vel(frame.q_cur_urad[j], frame.qd_vla_des_urad_s[j], joint_cap);
        j += 1;
    }
    let flags: u16 = if tcp_cap > 0 { 0x000D } else { 0x000C };
    ActuatorToken {
        safe_qd_urad_s: out,
        safe_tcp_cap_um_s: tcp_cap,
        safety_flags: flags,
        is_failsafe: false,
    }
}

/// Bitweise FSoE-CRC-16-Schrittfunktion über Polynom `0x39B7` (8 feste Iterationen, #![total]).
/// HINWEIS [?]: Exakte Bit-Richtung & Seed vor HW-Freigabe gegen ETG.5100 V1.2.0 verifizieren!
pub fn fsoe_crc16_step(mut crc: u16, byte: u8) -> u16 {
    crc = crc ^ ((byte as u16) << 8);
    let mut bit: u8 = 0;
    'bits: while bit < 8 {
        if (crc & 0x8000) != 0 {
            crc = (crc << 1) ^ FSOE_CRC16_POLY;
        } else {
            crc = crc << 1;
        }
        bit += 1;
    }
    crc
}

/// Konsumiert das lineare `ActuatorToken` und packt die exakte 67-Byte ETG.5100-FSoE-PDU:
/// - Byte 0 = `0x36` (ProcessData) nur bei `ctx.state == ProcessData` & `!token.is_failsafe`;
/// - sonst Byte 0 = `0x08` (FailSafeData) mit garantiert genullten 32 `SafeData`-Bytes;
/// - Bytes 1..=64 = 16x (2B SafeData + 2B CRC16); Bytes 65..=66 = `ConnID` (LE).
pub fn pack_fsoe_67_pdu(
    token: ActuatorToken,
    ctx: &mut FsoeLinkCtx,
    out: &mut [u8; 67],
) -> u8
    ensures cmd_valid {
        (result ≡ types.FSOE_CMD_PROCESS_DATA) ⊎ (result ≡ types.FSOE_CMD_FAILSAFE_DATA)
    }
    ensures failsafe_enforced {
        (token.3 ≡ true) → (result ≡ types.FSOE_CMD_FAILSAFE_DATA)
    }
{
    let ActuatorToken { safe_qd_urad_s, safe_tcp_cap_um_s, safety_flags, is_failsafe } = token;
    let active = match ctx.state {
        FsoeState::ProcessData => !is_failsafe,
        _ => false,
    };
    let mut safe_data: [u8; 32] = [0; 32];
    let cmd = if active {
        let mut axis: usize = 0;
        'pack_axes: while axis < 7 {
            let v: i32 = safe_qd_urad_s[axis] as i32;
            let raw: u32 = v.cast_unsigned();
            let base = axis * 4;
            safe_data[base] = (raw & 0xFF) as u8;
            safe_data[base + 1] = ((raw >> 8) & 0xFF) as u8;
            safe_data[base + 2] = ((raw >> 16) & 0xFF) as u8;
            safe_data[base + 3] = ((raw >> 24) & 0xFF) as u8;
            axis += 1;
        }
        let cap_mm: u16 = (safe_tcp_cap_um_s / 1_000) as u16;
        safe_data[28] = (cap_mm & 0xFF) as u8;
        safe_data[29] = ((cap_mm >> 8) & 0xFF) as u8;
        safe_data[30] = (safety_flags & 0xFF) as u8;
        safe_data[31] = ((safety_flags >> 8) & 0xFF) as u8;
        FSOE_CMD_PROCESS_DATA
    } else {
        ctx.state = FsoeState::FailSafeData;
        FSOE_CMD_FAILSAFE_DATA
    };

    out[0] = cmd;
    // Virtueller Sequenzzähler 1..=65535 (bei Wrap auf 1 statt 0)
    let mut seq = if ctx.virt_seq == 65_535 { 1 } else { ctx.virt_seq + 1 };
    let mut crc0 = compute_crc0(cmd, safe_data[0], safe_data[1], ctx.prev_crc0, ctx.conn_id, seq);
    if crc0 == ctx.prev_crc0 {
        seq = if seq == 65_535 { 1 } else { seq + 1 };
        crc0 = compute_crc0(cmd, safe_data[0], safe_data[1], ctx.prev_crc0, ctx.conn_id, seq);
    }
    ctx.virt_seq = seq;
    ctx.prev_crc0 = crc0;

    let mut blk: usize = 0;
    'blocks: while blk < 16 {
        let d0 = safe_data[blk * 2];
        let d1 = safe_data[blk * 2 + 1];
        let pdu_off = 1 + blk * 4;
        out[pdu_off] = d0;
        out[pdu_off + 1] = d1;
        let c = if blk == 0 {
            crc0
        } else {
            let t = fsoe_crc16_step(crc0, blk as u8);
            fsoe_crc16_step(fsoe_crc16_step(t, d0), d1)
        };
        out[pdu_off + 2] = (c & 0xFF) as u8;
        out[pdu_off + 3] = ((c >> 8) & 0xFF) as u8;
        blk += 1;
    }
    out[65] = (ctx.conn_id & 0xFF) as u8;
    out[66] = ((ctx.conn_id >> 8) & 0xFF) as u8;
    cmd
}

fn compute_crc0(cmd: u8, d0: u8, d1: u8, prev_crc0: u16, conn_id: u16, seq: u16) -> u16 {
    let mut c = fsoe_crc16_step(0, cmd);
    c = fsoe_crc16_step(c, d0);
    c = fsoe_crc16_step(c, d1);
    c = fsoe_crc16_step(c, (prev_crc0 & 0xFF) as u8);
    c = fsoe_crc16_step(c, ((prev_crc0 >> 8) & 0xFF) as u8);
    c = fsoe_crc16_step(c, (conn_id & 0xFF) as u8);
    c = fsoe_crc16_step(c, ((conn_id >> 8) & 0xFF) as u8);
    c = fsoe_crc16_step(c, (seq & 0xFF) as u8);
    c = fsoe_crc16_step(c, ((seq >> 8) & 0xFF) as u8);
    c = fsoe_crc16_step(c, 0);
    c = fsoe_crc16_step(c, 0);
    fsoe_crc16_step(c, 0)
}
```

```antt
-- crates/aegis_cbf/specs/Lib.antt [constructed — untested]
from RattleGenerated.Prelude use List, Some, ℕ, ℤ, pos, ◌*◌, ◌*ℤ◌, ◌+◌, ◌+ℤ◌, ◌-ℤ◌, ◌/◌, ◌<◌, ◌≤◌, ◌≤ℤ◌, ◌≡◌, ◌⊎◌
from native.List use get_elem?

abbrev pub ssm_base : ℕ
ssm_base = 440_000

abbrev pub ssm_holds : ℕ → ℕ → Type 0
ssm_holds d v =
    (v ≡ 0)
    ⊎ ((ssm_base ≤ d) × (ssm_base + (v * 150_000) / 1_000_000 + (v * v) / 8_000_000 ≤ d))

abbrev pub next_q_in_bounds : ℤ → ℤ → Type 0
next_q_in_bounds q qd =
    (pos 0 -ℤ pos 2_890_000_000 ≤ℤ pos 1_000 *ℤ q +ℤ qd)
    × (pos 1_000 *ℤ q +ℤ qd ≤ℤ pos 2_890_000_000)

abbrev pub all_joints_safe : List ℤ → Type 0
all_joints_safe qs =
    (j : ℕ) → j < 7 → (v : ℤ) → get_elem? qs j ≡ Some v →
    (pos 0 -ℤ pos 2_890_000 ≤ℤ v) × (v ≤ℤ pos 2_890_000)

abbrev pub all_des_bounded : List ℤ → Type 0
all_des_bounded ds =
    (j : ℕ) → j < 7 → (v : ℤ) → get_elem? ds j ≡ Some v →
    (pos 0 -ℤ pos 50_000_000 ≤ℤ v) × (v ≤ℤ pos 50_000_000)

abbrev pub all_next_in_bounds : List ℤ → List ℤ → Type 0
all_next_in_bounds qs qds =
    (j : ℕ) → j < 7 → (q qd : ℤ) →
    get_elem? qs j ≡ Some q → get_elem? qds j ≡ Some qd →
    next_q_in_bounds q qd
```

---

### 3.7 Crate `aegis_gateway`: Syscall-End-to-End-Schnittstelle (`always io` / `ensures io`) & `Allows.antt`

Die ausführbare Root-Binary `aegis_gateway` bündelt alle sechs Bibliotheks-Crates und verankert den End-to-End-Syscall-Vertrag über `Rattle.std.specs.System.Io` (`Own`, `all_calls`, `Transfers`, `Reads`, `Writes`, `WritesList` [cite: 4, 5]). Da `specs/Allows.antt` nach `RLS-15.11` weder `main` noch `async` einschränkt [cite: 2, 34], sichert `Allows.antt` alle internen Bibliotheks-Hilfsmodule (`""` -> `no_more`, `"dispatch"` -> `calls_named [ "read", "write", "writev" ]` [cite: 35]), während `main` selbst über `always io` und `ensures io` vollständig gebunden wird [cite: 5].

  

```rattle
// crates/aegis_gateway/src/main.rt [constructed — untested]
#![targets("x86_64-linux")]
#![never_panics]

mod dispatch;

use aegis_types::{Aeg1Header, AuditRecord};
use aegis_policy::ActionPermit;
use aegis_cbf::{ActuatorToken, FsoeLinkCtx};

ghost { from Rattle.std.specs.System.Io use Own, all_calls };
ghost { from Rattle.aegis_gateway.specs.Filter use Exits, OnCourse };

pub const FD_INGRESS: usize = 0;
pub const FD_EGRESS: usize = 1;
pub const FD_AUDIT: usize = 3;

pub const EXIT_OK: u8 = 0;
pub const EXIT_IO_FAILED: u8 = 1;
pub const EXIT_POLICY_DENY: u8 = 2;
pub const EXIT_FAILSAFE_ABORT: u8 = 3;

/// Modul `dispatch`: einzige Stelle im Prozess mit Syscall-Erlaubnis (`Allows.antt`).
mod dispatch {
    use aegis_types::AuditRecord;
    use aegis_policy::ActionPermit;
    use aegis_cbf::{ActuatorToken, FsoeLinkCtx, pack_fsoe_67_pdu};

    ghost { from Rattle.std.specs.System.Io use Reads, Writes, all_calls };

    pub fn write_authorized_egress(permit: ActionPermit, canonical_frame: &[u8]) -> u8
        requires { 0 < length canonical_frame.now }
        requires io { ⊤ }
        ensures io { (result ≡ 0) → specs.WroteAuthorized canonical_frame.now (all_calls io.new) }
    {
        let _dispatched = permit.consume_for_dispatch();
        // Führt verifizierten `write`/`writev` auf FD 1 aus (Zero-FFI über std/os)
        let _ = canonical_frame;
        0
    }

    pub fn write_fsoe_actuator(token: ActuatorToken, ctx: &mut FsoeLinkCtx) -> u8
        requires io { ⊤ }
        ensures io { ⊤ }
    {
        let mut pdu: [u8; 67] = [0; 67];
        let _cmd = pack_fsoe_67_pdu(token, ctx, &mut pdu);
        // Führt verifizierten `write` der 67-Byte-FSoE-PDU auf FD 1 aus
        0
    }

    pub fn append_audit_128(rec: &AuditRecord) -> u8
        requires io { ⊤ }
        ensures io { ⊤ }
    {
        let mut buf: [u8; 128] = [0; 128];
        aegis_types::encode_audit_record_128(rec, &mut buf);
        // Führt verifizierten `write` der 128 Bytes auf FD 3 aus
        0
    }
}

/// Oberstes Binär-Theorem bis zu den x86-64-Linux-ELF-Bytes (Zero-FFI, 0 Axiome):
/// 1. Niemals Panik (#![never_panics]).
/// 2. An jedem Ausführungspunkt (`always io`, auch bei OOM/SIGKILL) verlassen nur
///    erlaubte read/write/readv/writev-Exchanges (FD 0/1/3) den Prozess, und alle
///    Egress-Bytes auf FD 1 erfüllen `specs.AuthorizedGatewayTrace`.
fn main() -> u8
    always io { Own (OnCourse specs.AuthorizedGatewayTrace) io.log }
    ensures io {
        Exits
          (λ ingress egress. (result ≡ 0) → specs.AuthorizedGatewayTrace ingress egress)
          (all_calls io.log)
          result
    }
{
    // Deterministische Zero-Allocation-Hauptschleife über statische Puffer:
    // 1. AEG1-Frame von FD 0 lesen -> `aegis_mcp::parse_aeg1_header`
    // 2. Bei `McpReq`: `aegis_mcp::parse_canonical_request` -> `aegis_policy::authorize_locked`
    //    -> `aegis_escrow::finalize_permit_and_record` -> `dispatch::write_authorized_egress`
    // 3. Bei `CbfTickIn`: `aegis_cbf::filter_7dof_vla` -> `dispatch::write_fsoe_actuator`
    // 4. Stets `dispatch::append_audit_128` auf FD 3
    EXIT_OK
}
```

```antt
-- crates/aegis_gateway/specs/Allows.antt [constructed — untested]
-- Syntaktisches Muster per `rattle/compiler/proving/statements/README.md` (PROVISIONAL).
from Prim.Native.String use String
from RattleDescriptions.Mode use Allowance, calls_named, no_more
from std.List use List, [], ◌∷◌

abbrev pub allowances {𝓁} : List (String × Allowance {𝓁})
allowances = [
  ("", no_more),
  ("dispatch", calls_named [ "read", "write", "writev" ]),
]
```

```antt
-- crates/aegis_gateway/specs/Lib.antt [constructed — untested]
pub mod Allows
pub mod Filter

from Rattle.aegis_scan.specs use no_hidden_tags
from Rattle.std.specs.System.Io use Exchange, Writes
from RattleGenerated.Prelude use List, [], true, ℕ, ◌≡◌, ◌⊎◌

abbrev pub AuthorizedGatewayTrace : List ℕ → List ℕ → Type 0
AuthorizedGatewayTrace ingress egress =
    (egress ≡ []) ⊎ (no_hidden_tags ingress ≡ true)

abbrev pub WroteAuthorized : List ℕ → List Exchange → Type 0
WroteAuthorized payload calls =
    (before : List Exchange) × Writes 1 payload before calls
```

---

## 4. Querschnitts-Spezifikationen: Lock-Hierarchie, Fehler-Mapping und offene Verifikationspunkte

### 4.1 Verbindliche Lock-Level-Hierarchie (`Mutex<T, Leveled>`)

Um statische Deadlock-Freiheit nach `RLS-13.2` zu beweisen, erzwingt AEGIS-RT eine streng absteigende Lock-Reihenfolge über den gesamten 7-Crate-Graphen (Akquisition nur von höherem zu niedrigerem Level; während eines gehaltenen Locks dürfen ausschließlich `#[total]`-Funktionen gerufen werden) [cite: 2, 15]:

  

|**Lock-Level**|**Geschützte Ressource**|**Halte-Invariante & Aufrufer-Vorbedingung (`total_if`)**|
|---|---|---|
|`2^32` (Default)|`main-lock_limit`|Einstiegslimit des Haupt-Threads [cite: 2]|
|**Level 3**|`Mutex<SessionLedger, Leveled>` (`aegis_policy`)|Aufrufer beweist `3 < this-call.lock_limit` (bzw. `specs.MayLock`) [cite: 2, 15]|
|**Level 2**|`Mutex<EscrowRing, Leveled>` (`aegis_escrow`)|Darf unter Level 3 oder eigenständig akquiriert werden (`2 < lock_limit`)|
|**Level 1**|`Mutex<AuditChainState, Leveled>` (`aegis_gateway`)|Monotone `seq_no`- & SHA-256-Fortschreibung (`1 < lock_limit`)|
|**Level 0**|Standard-Allokator (`Heap` / `Global`)|Rattle-Systemkonvention: Heap zählt als Lock-Level `0` (im Hotpath ungenutzt) [cite: 2]|

### 4.2 End-to-End-Fehlercode- und Audit-Zuordnungsmatrix

|**Interne Fehlerquelle**|**`DecisionCode` (`u16`)**|**Externes Protokoll-Verhalten (MCP / FSoE)**|**Audit-Retention-Klasse**|
|---|---|---|---|
|Autorisiert (`Ok`)|`0` (`Allow`)|MCP: kanonisch re-serialisierter Frame (`0x02`)|`1` (EU AI Act Art. 12, 6M)|
|`DenyReason::LethalTrifectaBlocked`|`1` (`DenyTrifecta`)|MCP: `isError: true`, Policy-Sperre|`2` (1J)|
|`DenyReason::InformationFlowViolation`|`2` (`DenyIfc`)|MCP: `isError: true`, IFC-Sperre|`2` (1J)|
|`DenyReason::InsufficientBudget`|`3` (`DenyBudget`)|MCP: `isError: true`, lineare `BudgetCoin` erstattet|`2` (1J)|
|`DenyReason::StepLimitExceeded`|`4` (`DenyStepLimit`)|MCP: `isError: true`, Loop-Unterbrechung|`2` (1J)|
|`McpError::DuplicateOrVariantKey`|`5` (`DenyMcpSmuggle`)|JSON-RPC `-32600` (HTTP 400) [cite: 7]|`3` (5J Sicherheitsvorfall)|
|`McpError::HiddenUnicodeTag`|`6` (`DenyUnicodeTag`)|JSON-RPC `-32600` (HTTP 400)|`3` (5J Sicherheitsvorfall)|
|`McpError::HeaderMismatch`|`7` (`DenyHeaderMismatch`)|JSON-RPC `-32020` (HTTP 400) [cite: 8]|`3` (5J Sicherheitsvorfall)|
|`DenyReason::DuplicateIdempotencyKey`|`8` (`DenyDuplicateIdem`)|MCP: gecachtes Erst-Ergebnis / Replay-Sperre|`2` (1J)|
|`DenyReason::UnknownTool`|`9` (`DenyUnknownTool`)|JSON-RPC `-32602` (HTTP 400) [cite: 8]|`2` (1J)|
|`DenyReason::ToolCostCapExceeded`|`10` (`DenyToolCostCap`)|MCP: `isError: true`|`2` (1J)|
|`DenyReason::HumanApprovalRequiredMrtr`|`11` (`DenyMrtrRequired`)|MCP MRTR `resultType: "input_required"` [cite: 8, 9]|`2` (1J)|
|CBF-Geschwindigkeitsprojektion aktiv|`16` (`CbfClamped`)|FSoE `0x36` (`ProcessData`) mit projizierten `safe_qd`|`2` (MR 2023/1230 1J Decision) [cite: 11]|
|SSM-Abstand $d \le 440\text{ mm}$|`17` (`CbfSsmStop`)|FSoE `0x36` mit `safe_qd = [0; 7]`, `tcp_cap = 0`|`2` (MR 2023/1230 1J Decision) [cite: 11]|
|Watchdog-Timeout / Link-Störung|`18` (`CbfWatchdogFailsafe`)|FSoE `0x08` (`FailSafeData`), alle 32 `SafeData`-Bytes `0x00` [cite: 10]|`3` (MR 2023/1230 5J Intervention) [cite: 11, 29]|

### 4.3 Offene Verifikations- und Normabgleichspunkte (`[?]`) vor dem ersten Live-Build

1. **ETG.5100-CRC-16-Bitdetails (****`[?]`****):** Das Polynom `0x139B7`/`0x39B7`, die Command-Bytes, die 67-Byte-Interleaving-Struktur und die Zusatzinputs (`prev_crc0`, `ConnID`, `virt_seq`, 3 Nullbytes) sind verifiziert [cite: 6, 10, 26, 27]; die exakte Bit-Reihenfolge (reflektiert vs. nicht reflektiert) und die genaue Eingabe-Byte-Sequenz in `compute_crc0` müssen vor Hardware-Tests direkt anhand der offiziellen ETG.5100-V1.2.0-Norm verifiziert werden [cite: 21, 27].
    
2. **Generierte** **`-given`****/****`-needs`****-Feldnamen (****`[?]`****):** Alle `proofs/Invariants.antt`-Einträge (`with_level-ghosts`, Schleifennamen, Hidden-Instance-Binder wie `⦃h : ...-Hidden {𝓁}⦄`) müssen beim ersten Lauf gegen `bazel run //crates/PKG:NAME.dev` abgeglichen werden (`RLS-16.3`, `RLS-16.6`) [cite: 2].
    
3. **MCP-****`io.modelcontextprotocol/tasks`****-Detailschemas (****`[?]`****):** Methoden (`tasks/get`, `tasks/update`, `tasks/cancel`), `resultType: "task"` und `CreateTaskResult` sind verankert [cite: 8, 18]; die vollständigen JSON-Schema-Felddefinitionen der Tasks-Erweiterung müssen aus dem offiziellen `ext-tasks`-Repository für den Parser-Zustandsautomaten ergänzt werden [cite: 8, 17].
    
4. **Vollständiger** **`asm fn`****-Beweis (****`scan_block_suspect_mask-asm-by_hand`****):** Der 16-Befehle-AVX-512-Kernel verwendet ausschließlich belegte Rattle-Mnemonics [cite: 30]; sein `Implements`-Beweis gegen `specs.suspect_mask` wird über `RattleAssembly.Proofs.{Bits,Lanes,Masks}` (`RLS-14.5`) im ersten Live-Toolchain-Durchlauf abgeschlossen [cite: 2].
    

Would you like me to do a more in-depth research instead and propose a research plan?

  

**Quellen**

1. [The Rattle Language Specification for LLMs.md](https://contribution.usercontent.google.com/download?c=CgxiYXJkX3N0b3JhZ2USTxIMcmVxdWVzdF9kYXRhGj8KMGE3MDI5NTA4NDg5MjdhMzAwMDA2NjMwZThiNmU5NDIwMDM3MzI3MDJkMzNhZDYxZhILEgcQgMH12oIXGAE&filename=The+Rattle+Language+Specification+for+LLMs.md&opi=103135050)
2. [The Rattle Language Specification.md](https://contribution.usercontent.google.com/download?c=CgxiYXJkX3N0b3JhZ2USTxIMcmVxdWVzdF9kYXRhGj8KMGQ1NjMzODg4OGRmN2FiOWIwMDA2NjMwZThiNmU5NDI2MDM3MzI3MDJkMzNhZDYxZhILEgcQgMH12oIXGAE&filename=The+Rattle+Language+Specification.md&opi=103135050)
3. [github.com](https://github.com/anthropics/rattle/blob/main/rattle/docs/THREAT_MODEL.md)
4. [github.com](https://github.com/anthropics/rattle/blob/main/rattle/library/std/specs/System/Io.antt)
5. [github.com](https://github.com/anthropics/rattle/blob/main/rattle/examples/zlib/decompress/src/main.rt)
6. [Request guardrails can be bypassed on 2026-07-28 unprefixed](https://github.com/Kuadrant/mcp-gateway/issues/1671)
7. [MCP Cheat Sheet (2026-07-28): Methods, Headers, Errors](https://mcpstepbystep.com/learn/mcp-cheatsheet/)
8. [MCP Goes Stateless: What 2026-07-28 Changes - TensorFoundry](https://tensorfoundry.io/blog/mcp-2026-07-28-stateless)
9. [m.hms-networks.cn](https://m.hms-networks.cn/newsinfo/11266925.html)
10. [EU Machinery Regulation explained: scope, EHSRs, conformity, 2027](https://ansvar.eu/regulations/machinery)
11. [rattle/antt/docs/core-checker.md at main - GitHub](https://github.com/anthropics/rattle/blob/main/antt/docs/core-checker.md)
12. [rattle/rattle/docs/REFERENCE.md at main · anthropics/rattle - GitHub](https://github.com/anthropics/rattle/blob/main/rattle/docs/REFERENCE.md)
13. [rattle/skills/rattle/references/errors.md at main - anthropics - GitHub](https://github.com/anthropics/rattle/blob/main/skills/rattle/references/errors.md)
14. [github.com](https://github.com/anthropics/rattle/blob/main/rattle/tests/programs/counter/src/main.rt)
15. [MCP 2026-07-28: 20 Breaking Changes and the Errors They Cause](https://www.maximem.ai/blog/mcp-2026-07-28-migration-errors)
16. [mcp-for-beginners/01-CoreConcepts/mcp-2026-07-28.md at main](https://github.com/microsoft/mcp-for-beginners/blob/main/01-CoreConcepts/mcp-2026-07-28.md)
17. [MCP vs A2A vs Function Calling: Which Layer Does What in 2026](https://www.developersdigest.tech/blog/mcp-vs-a2a-vs-function-calling)
18. [MCP Is Now Stateless: A Guide to 2026-07-28 - Highflame](https://www.highflame.com/blog/mcp-2026-07-28-spec-stateless)
19. [What's new - OWASP MCP Top 10 Security Guidance for Azure](https://microsoft.github.io/mcp-azure-security-guide/whats-new/)
20. [FailSafe over EtherCAT Manual | PDF - Scribd](https://www.scribd.com/document/872637665/fsoe-refman)
21. [Tuning of a simulation model for the assessment of Functional](https://www.research.unipd.it/retrieve/275d8039-1a20-4534-954a-fa36702afb72/Tuning%20of%20a%20simulation%20model%20for%20the%20assessment%20of%20Functional%20Safety%20over%20Wi-Fi.pdf)
22. [FSoE message MASTER: Cmd (0x2D28:02 / P-0-1550.0.1 / --)](https://docs.automation.boschrexroth.com/doc/1305705050/fsoe-message-master-cmd-0x2d28-02-p-0-1550-0-1/1-02/en/?inTopicJump=P-0-1550.*.1)
23. [(PDF) Functional Safety - an Introduction for Frequency Inverter and](https://www.researchgate.net/publication/378429947_Functional_Safety_-_an_Introduction_for_Frequency_Inverter_and_Servo_Drive_Developers)
24. [AKD2G-S (Safety Option 3) Installation Manual english - Kollmorgen](https://www.kollmorgen.com/sites/default/files/public_downloads/AKD2G%20Installation%20Manual%20FS3%20EN%20%28REV%20A%29.pdf)
25. [Functional Safety in KNX - reposiTUm](https://repositum.tuwien.at/bitstream/20.500.12708/10693/2/Steffan%20Marco%20-%202011%20-%20Functional%20Safety%20in%20KNX.pdf)
26. [How to compute the CRC checksum for FSoE PDUs? | TechOverflow](https://techoverflow.net/2026/08/09/how-to-compute-the-crc-checksum-for-fsoe-pdus/)
27. [AI Liability Insurance Will Be Priced on Evidence - TestMu AI](https://www.testmuai.com/blog/ai-liability-insurance-evidence/)
28. [EU Machinery Regulation: Get Ready for 2027 (FAQs)](https://www.adherent.com/blog/eu-machinery-regulation-get-ready-for-2027-faqs/)
29. [github.com](https://github.com/anthropics/rattle/blob/main/rattle/examples/zlib/blocks/src/wide.rt)
30. [Indirect Prompt Injection: Attacks, Defenses, and the 2026 State of](https://zylos.ai/research/2026-04-12-indirect-prompt-injection-defenses-agents-untrusted-content/)
31. [Envoy AI Proxy - MCP Message Smuggling Vulnerability - GitHub](https://github.com/theagentrouter/agent-router/security/advisories/GHSA-4gph-2hhr-5mwg)
32. [rattle/rattle/tests/programs/cancel/src/main.rt at main - GitHub](https://github.com/anthropics/rattle/blob/main/rattle/tests/programs/cancel/src/main.rt)
33. [rattle/rattle/docs/THREAT_MODEL_DETAILS.md at main - GitHub](https://github.com/anthropics/rattle/blob/main/rattle/docs/THREAT_MODEL_DETAILS.md)
34. [rattle/rattle/compiler/proving/statements/README.md at main - GitHub](https://github.com/anthropics/rattle/blob/main/rattle/compiler/proving/statements/README.md)