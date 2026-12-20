# DEVIATIONS (what, why, where, impact, status)

Source ranking used: toolchain output (none exists) > Rattle specs > ICD (draft) > prompt.
Two ICD versions exist in `docs/ICD/`: v1 (`AEGIS-RT___Mikrofeingranulare...md`) and the later attachment (`AEGIS-RT_ICD_v2_attachment.md`, called v2 here).
All crate code was taken from v2 (it is complete for all 7 crates); v1 was used for cross-checks.

## Known defects from the task (KD)

| ID | Handling | Status |
|---|---|---|
| KD-01 SSM brake-time term | v2 `specs.ssm_dist` already contains the human motion during braking (`ceil_div (v_h * v_r) a_brake`); v1 did not. v2 kept. Mutant M5 removes the term. Python model `tests/cbf/ssm_cbf_ref.py` checks the formula (rounding up, maximality, 22 iterations suffice). | Adopted, needs norm/expert review `[?]` |
| KD-02 `asm fn` scanner | Default target builds without `processor`, so the Rattle reference body runs; the asm is only used by `aegis_scan.avx512`. `proofs/ScanAsm.antt` unchecked. | Open (no proof run) |
| KD-03 claims | No integrity-level or certification claim in our files; linter rule L020. ICD copies in `docs/ICD/` are unchanged. Wording: "Entwurf einer Sicherheits-Hüllkurve, nicht normkonform geprüft". | Done |
| KD-04 FSoE CRC | Kept behind `FsoeCrcProfile`/`FsoeCrcBitOrder`. `specs.fsoe_crc_step` is an identity placeholder (D-03). No test vectors available. | Open `[?]` |
| KD-05 syscall contract | v1 uses FD 0/1/3; v2 uses FD 3 (IPC in), 4 (IPC out), 5 (audit), 6 (FSoE in), 7 (FSoE out) consistently in `main.rt` and `specs/Lib.antt`. v2 map adopted (D-05). Not toolchain-checked. | Consistent on paper only |
| KD-06 totality | Loop measures and clause shapes (`result.0.0`, models) not checked by a toolchain. | Open |
| KD-07 AVX-512 | Removed `processor` from `aegis_scan` default and both gateway targets; added variant `aegis_scan.avx512`. Linter L034 forbids AVX-512 outside `crates/aegis_scan`. `aegis_cbf` has none. | Done |
| KD-08 figures | No latency/market/ROI figures in code or our docs (linter L036). | Done |

## Further findings

| ID | What | Where | Impact | Status |
|---|---|---|---|---|
| D-01 | Two ICD versions; v2 chosen as code source. | docs/ICD | v1-only statements (frame size, FD map) no longer apply | Documented |
| D-02 | `canonicalize_jcs_strict` copied the raw bytes (`out.push(ch)`): a raw pass-through, no duplicate-key or case-decoy check, no key sorting. Changed to FAIL CLOSED (always `Err(JsonSyntaxError)`). | crates/aegis_mcp/src/lib.rt | The gateway rejects every MCP request until lexer/AST/emitter exist (they are only mentioned in a comment). Safe default, not functional | Open, NOT IMPLEMENTED |
| D-03 | Vacuous spec placeholders (`⊤`, `true`, `[]`, identity): `IsValidSep2243Decoded`, `MatchesMethodName`, `lists_equal`, `IsCanonicalJcs`, `HeadersAgreeWithBody` (mcp); `IsValidUtf8` (scan); `encode_audit_128` (types); `fsoe_crc_step` (cbf). Contracts using them prove nothing. Linter L040 lists them. | specs/Lib.antt files | Blocks R5 even if R3 is reached | Open |
| D-04 | `cast_signed()`/`cast_unsigned()` not confirmed to exist (Q-01). | cbf, types | Compile error possible | Open |
| D-05 | FD map v1 vs v2 (see KD-05). `Allows.antt` of gateway allows allocations only; syscalls are bounded by `always io` on each I/O function and on `main`. | gateway | `Allows.antt` does not cover `main`/`async` (RLS-15.11) | Documented |
| D-06 | v2 uses `Vec<u8>` (heap) in mcp and gateway; v1 promised zero allocation. Heap aborts are formally allowed (RLS-12.4). | mcp, gateway | Memory exhaustion can abort the process | Documented |
| D-07 | Frame limits differ: v1 body max 65 536 B; v2 uses up to 1 048 576 B and a 144-byte CBF frame. | mcp, gateway | Buffers not static | Documented |
| D-08 | Bazel labels `//aegis_x` changed to `//crates/aegis_x`; `MODULE.bazel` rewritten (no invented version, honest path note). | BUILD.bazel, MODULE.bazel | none | Done |
| D-09 | Files over 300 lines not split (types 482, gateway 492, mcp 403, cbf 392) because untested code should not be reshuffled blind. | crates | Review effort; AnTT per-declaration step limits `[?]` | Open |
| D-10 | Review depth: cbf, mcp (parser tail and specs), gateway specs/Allows and all BUILD files were read in detail. The other bodies were only pattern-checked by the linter. | all | Further defects are likely | Open |
