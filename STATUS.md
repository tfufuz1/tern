# STATUS (honest maturity per crate, 2026-12-22)

Mode V-Kandidat (`mikamika06/rattleup` Commit `3237c1496bb7566637d2bacf51c67d8c984d4e56`, `checked=take`, `bazel 9.3.1`).
No `rattle_binary` `.verdict.axioms` or `antt-core` dual-kernel (R4) check exists yet, because only `rattle_library` targets have been built so far. Three library crates (`sha256`, `aegis_types`, `aegis_cbf`) now pass full `bazel build` (contracts + tests.theorem + theorem + typing) with **0 errors, 0 stubs, and 0 axioms**.

| Crate | Maturity | Verified status (2026-12-22) | Known blockers |
|---|---|---|---|
| third_party/rattle-sha256 | R3 lib (`bazel build` green) | `martinshane/rattle-sha256` @ `bd319e6` (Apache-2.0) + local `specs/Allows.antt` (`[("", no_more)]`); contracts, tests.theorem, theorem, typing **pass** | No R4 (`antt-core`) check yet |
| aegis_types | R3 lib (`bazel build` green) | Wired to `//third_party/rattle-sha256:sha256` (pure `no_more`); real 128B LE `encode_audit_128` + constructive `Elements.same_elements` independence proof; `lint.py`: 0 errors, 1 warning (`L027`) | No `rattle_binary` `.verdict.axioms` yet; no R4 (`antt-core`) check yet |
| aegis_cbf | R3 lib (`bazel build` green) | Real 8-bit `fsoe_crc_step` spec (`MsbNormal0x39B7` `0x39B7` & `LsbReflected0xED9C` `0xED9C`), 22-step SSM, 7-DoF CBF; `lint.py`: 0 errors, 1 warning (`L027`) | `Q-05`/`Q-06`/`Q-07` numeric/CRC profile parameters still provisional; no R4 check yet |
| aegis_policy | R1 (contracts green) | `Checking the contracts` passes | 4 theorem errors (`impl-PolicyEngine-new-given` level args, `Guard.len`, `clear_all`, `evaluate_and_mint` `lock_limit`) |
| aegis_scan | R1 (contracts green) | `Checking the contracts` passes | Pending decision to drop/defer `asm fn` (AVX-512) to pure Rattle + replace `IsValidUtf8` stub (D-03) |
| aegis_mcp | R1 (contracts green) | `Checking the contracts` passes | 4 `Invariants.antt` type/level errors + 3 theorem goals (D-02/D-03); evaluate `martinshane/rattle-json-library` / `iluebbe/coilson` |
| aegis_escrow | R0 | Depends on `aegis_policy` | Not yet reached in theorem step |
| aegis_gateway | R0 | Depends on `aegis_mcp` / `aegis_cbf` / `aegis_escrow` | Not yet reached in theorem step |

## Evidence actually produced
- [T] `bazel build //crates/aegis_types:aegis_types //crates/aegis_cbf:aegis_cbf`: **exit 0** (contracts + tests.theorem + theorem + typing for `sha256`, `aegis_types`, `aegis_cbf`; 6.1 s incremental)
- [T] `python3 tools/lint/lint.py crates/aegis_types` and `crates/aegis_cbf`: 0 errors, 1 warning each (`L027`)
- [T] `python3 tests/cbf/ssm_cbf_ref.py` and `python3 tests/wire/layout_ref.py`: pass
- [T] `rattle-run --proved ~/.rattle/examples/hello.rt`: pass (19 s)

## Not claimed
No R4 dual-kernel check, no `rattle_binary` `.verdict.axioms` check (note: `rattle_library` does not emit `.verdict.axioms`), no statement of security, safety integrity level, or certification is made.
