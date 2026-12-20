# STATUS (honest maturity per crate, 2026-12-20)

Mode D. No Rattle/AnTT/Bazel available, so no verdict, no compile, no proof check for anything.
R0 = draft, linter green (0 errors; warnings listed below). R1-R5 are OPEN for every crate.

| Crate | Maturity | Known blockers |
|---|---|---|
| aegis_types | R0 | `encode_audit_128` spec is `[]` (D-03); `cast_*` names (D-04); 482 lines |
| aegis_scan | R0 | `IsValidUtf8` spec is `⊤` (D-03); asm proof unchecked (KD-02) |
| aegis_mcp | R0, not functional | canonicalizer fails closed (D-02); five vacuous specs (D-03) |
| aegis_policy | R0 | only linter-checked; not read in detail (D-10) |
| aegis_escrow | R0 | only linter-checked; not read in detail (D-10) |
| aegis_cbf | R0 | CRC spec is an identity placeholder, CRC details open (KD-04); reach and SSM parameters are placeholders (Q-06, Q-07) |
| aegis_gateway | R0 | FD map v2 only (D-05); depends on mcp, so it rejects all MCP input today |

## Evidence actually produced
- [T] `python3 tools/lint/lint.py .`: 0 errors, 11 warnings (7 vacuous specs L040, 4 long files L027)
- [T] `lint.py --selftest`: 23/23 fixtures pass
- [T] `tests/cbf/ssm_cbf_ref.py`, `tests/wire/layout_ref.py`: pass (math of the draft only)
- [T] `mutate.py --dry`: all 6 mutants apply to the sources; `--run` was NOT possible (no toolchain)

## Spec (`specs/*.antt`) changes versus ICD v2
None. (Security-relevant changes in code: D-02 fail closed; KD-07 build targets.)

## Not claimed
No statement of correctness, integrity level or certification is made for any file in this ZIP.
