# TCB (trusted computing base), as stated by upstream plus this workspace

Upstream (rattle/README.md and docs/THREAT_MODEL.md, not audited by us): research preview, "not security audited";
the front end (source to MIR) is trusted; specs; the x86 model; the AnTT fast kernel and its cache; the `rattle`
binary links AnTT and musl and is itself not verified.

This workspace adds, for a human to review:
- every `specs/*.antt` definition (a wrong or vacuous spec makes a proof meaningless; see DEVIATIONS D-03);
- `specs/Allows.antt` (does not cover `main` or `async`, RLS-15.11);
- the choice of file descriptors in `aegis_gateway` (D-05);
- the Python linter and reference models in `tools/` and `tests/` (they only find mistakes, they prove nothing).
