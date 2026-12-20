# SPEC_TRACE (rule IDs the drafts rely on; not a conformance proof)

| Topic | Rule (file: Rattle_Language_Specification.md) | Where applied |
|---|---|---|
| Crate root target line | RLS-5.6, Atlas 20 | all `lib.rt`/`main.rt`, linter L016 |
| Linear by default, no Drop/Copy | RLS-7.1, Atlas 1-14 | BudgetCoin, ActionPermit, ActuatorToken; linter L013 |
| Operators are proof obligations | RLS-10.x, Atlas 15-26 | arithmetic in cbf/scan/mcp (unchecked) |
| Parser bugs 1-3 | RLS-4.10, Atlas 35-37 | linter L002-L004 |
| `Mutex<_, Leveled>`, no `.unwrap()` | RLS-13.2, Atlas 69-72 | policy; linter L007 |
| `async` cancel, no linear across `.await` | RLS-13.5, Atlas 9, 73-74 | escrow (`canceled` clauses) |
| `i64` in clauses needs `ℤ`, bool needs `≡ true` | RLS-6.2/6.4, Atlas 40-42 | cbf; linter L011/L012 |
| Zero-FFI | RLS-14.6 | linter L008 |
| `Allows.antt` limits | RLS-15.11 | every crate, gateway |
| AnTT: LF only, explicit imports, `abbrev pub` | RLS-2.6, 17.3, 17.5; Atlas 75-77, 96 | linter L001, L005, L022 |
| Bazel variants, `processor`, reserved names | RLS-18.1/18.3, RLS-5.2 | BUILD files; linter L006, L021, L034 |
| Verdict only from `bazel build` | RLS-18.4, Atlas 98 | `tools/verify.sh` |
