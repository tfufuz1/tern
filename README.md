# AEGIS-RT foundation (Mode D: draft, no toolchain run)

Entwurf einer Sicherheits-Hüllkurve, nicht normkonform geprüft. Nothing here is verified: there was no Rattle
toolchain. Read `STATUS.md` first, then `docs/DEVIATIONS.md`.

- `crates/` seven crates (Rattle `.rt`, AnTT `.antt`, `BUILD.bazel`), taken from ICD v2 and corrected where noted
- `tools/lint/lint.py` static linter (`--selftest` runs 23 fixtures); `tools/verify.sh`, `tools/axiom_gate.sh`, `tools/mutate/mutate.py` need a toolchain
- `tests/` Python reference models for formulas and byte layouts (they do not test the Rattle code)
- `docs/` environment report, deviations, open questions, TCB, spec trace, both ICD versions unchanged

Run without toolchain: `python3 tools/lint/lint.py .`, `python3 tools/lint/lint.py --selftest`,
`python3 tests/cbf/ssm_cbf_ref.py`, `python3 tests/wire/layout_ref.py`, `python3 tools/mutate/mutate.py --dry`.

With toolchain: see `third_party/README.md`, then `tools/verify.sh aegis_types R3` crate by crate (types, scan, mcp, policy, escrow, cbf, gateway).
