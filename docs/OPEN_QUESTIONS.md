# OPEN_QUESTIONS

| ID | Question | Safest assumption used |
|---|---|---|
| Q-01 | Do `i64::cast_signed()` / `u32::cast_unsigned()` exist in Rattle's `core`? Only `cast_unsigned` appears in one spec example (LLM spec line 2061). | Kept as in ICD v2; if absent, replace by proof-carrying arithmetic helpers. |
| Q-02 | Exact generated `-given` / `-needs` names and loop names in every `proofs/Invariants.antt` (RLS-16.3/16.6). | Kept from ICD v2; first `bazel run ...dev` run will show them. |
| Q-03 | `Vec<u8>` in `#![total]` library crates: heap abort is allowed by RLS-12.4, but "zero-allocation" claims in ICD v1 no longer hold in v2. | Documented in D-06. |
| Q-04 | Exact command for `antt-core --kernel both` (R4) for a user crate. | Not guessed; see rattle/README + antt/README on a real checkout. |
| Q-05 | ETG.5100 CRC bit order, seed, `CRC_0` input order (KD-04 / GAP-FSOE-CRC). | Left behind `FsoeCrcProfile`; test only with user-supplied norm vectors. |
| Q-06 | Arm reach constant `ARM_REACH_SUM_UM = 5_985_000` (5.985 m) looks like a placeholder, not a physical value. | Kept; must be replaced by the robot's data sheet value. |
| Q-07 | Example SSM parameters (human speed, reaction time, brake deceleration, intrusion distance) are not norm values. | Taken from `SsmConfig` input, never hard-coded in the tests as facts. |
| Q-08 | Is `asm fn` (34 instructions) provable with the available mnemonics? | Default build uses the Rattle reference body; AVX-512 is an opt-in variant (KD-07). |
