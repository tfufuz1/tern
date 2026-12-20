# The Rattle Language Specification for LLMs

This normative specification defines the **Rattle** programming language (`.rt`), its Rust compatibility dialect (`.rs`), the subset of the **AnTT** proof assistant (`.antt`) embedded in Rattle specifications and proofs, and the Bazel verification workflow as published in `github.com/anthropics/rattle` at commit `3237c1496bb7566637d2bacf51c67d8c984d4e56` on 2026-12-17 [D] [E: github.com/anthropics/rattle, 2026-12-19]. It is engineered so a coding LLM reading only this specification can emit syntactically valid `.rt`, `.antt`, and `BUILD.bazel` files, predict compiler rejections and generated proof obligations, avoid incompatible Rust/Lean/Agda habits, and audit what a verified verdict does and does not guarantee [D].

  

Rattle is an unmaintained, unaudited research preview targeting exclusively x86-64 Linux without glibc; both Rattle and AnTT have known verification holes, and neither MUST be used for production deployment or for verifying untrusted or malicious code [D] [E: github.com/anthropics/rattle/blob/main/README.md, 2026-12-19]. Every rule carries a stable `RLS-<chapter>.<n>` identifier, RFC 2119 requirement level, and provenance tag (`[G]`, `[D]`, `[E]`, `[I]`, `[?]`), and no code sample is claimed to compile or verify [D].

  

|**Chapter / Appendix**|**Title**|**`[G]` %**|**`[D]` %**|**`[E]` %**|**`[I]` %**|**`[?]` %**|
|---|---|---|---|---|---|---|
|Ch. 0|Reader's Guide|0%|86%|0%|14%|0%|
|Ch. 1|Identity and Status|0%|35%|65%|0%|0%|
|Ch. 2|Three-Language Stack and File Types|33%|50%|17%|0%|0%|
|Ch. 3|Lexical Grammar|82%|6%|4%|0%|8%|
|Ch. 4|Syntactic Grammar|82%|8%|8%|0%|2%|
|Ch. 5|Name Resolution, Modules, Crates, Visibility, Targets|25%|55%|15%|0%|5%|
|Ch. 6|Types|25%|60%|12%|0%|3%|
|Ch. 7|Ownership and Linearity|10%|70%|20%|0%|0%|
|Ch. 8|Borrowing|20%|45%|25%|0%|10%|
|Ch. 9|Generics and Traits|30%|50%|15%|0%|5%|
|Ch. 10|Expressions and Operators with Proof Obligations|20%|60%|20%|0%|0%|
|Ch. 11|Control Flow and Statements|45%|32%|15%|0%|8%|
|Ch. 12|Panics, Abort, Termination, and Failure Modes|0%|50%|50%|0%|0%|
|Ch. 13|Concurrency|5%|65%|30%|0%|0%|
|Ch. 14|Unsafe Code, Raw Memory, asm fn, FFI, Allocators|10%|35%|45%|0%|10%|
|Ch. 15|The Contract Language|20%|58%|18%|0%|4%|
|Ch. 16|Proofs|0%|45%|50%|0%|5%|
|Ch. 17|AnTT as a Language|0%|35%|65%|0%|0%|
|Ch. 18|Build System|0%|42%|53%|0%|5%|
|Ch. 19|The Rust Dialect|10%|80%|10%|0%|0%|
|Ch. 20|Macros|15%|45%|40%|0%|0%|
|Ch. 21|Standard Library Map|0%|45%|35%|0%|20%|
|Ch. 22|Guarantees and Trust|0%|35%|65%|0%|0%|
|Ch. 23|Worked Programs|0%|35%|15%|50%|0%|
|Ch. 24|Unknowns and Open Questions Register|0%|10%|35%|15%|40%|
|Ch. 25|LLM Failure Atlas|18%|52%|30%|0%|0%|
|Ch. 26|Conformance Checklist|25%|50%|25%|0%|0%|
|App. A–E, S|Machine Tables, EBNF, Glossary, Cheat Sheet, Contrasts, Ledger|30%|33%|35%|0%|2%|

# 0. Reader's Guide

## 0.1 Provenance Tags and Conflict Resolution

**RLS-0.1.** Every normative and descriptive rule in this specification MUST carry at least one provenance tag from the closed five-tag set defined below [D].

  

|**Tag**|**Meaning**|**Trust Rank**|
|---|---|---|
|`[G]`|Stated by Rattle's formal lexical/syntactic grammar or AST specification (`compiler/syntax/specs/*.antt`) in the seed dossier [D]|1 (Highest)|
|`[D]`|Stated by primary repository documentation or agent skills in the seed dossier [D]|2|
|`[E]`|Verified in a primary repository file on GitHub or an external source, with URL and access date `2026-12-19` [D]|3 (2 when verbatim from `github.com/anthropics/rattle`)|
|`[I]`|Logical inference with explicit premises stated inline [D]|4|
|`[?]`|Unknown or unverified in available primary and external sources; never filled with guesses [D]|5 (Gap marker)|

**RLS-0.2.** Whenever two sources conflict, `[G]` MUST overrule all other sources, and `[D]` MUST overrule any secondary source that is not the repository itself; both statements MUST be preserved with provenance tags and an explanation of the resolution [D].

  

**RLS-0.3.** Any syntax or feature that repository documentation designates as provisional or still changing MUST be marked `PROVISIONAL` [D].

  

## 0.2 Normative Vocabulary, Rule IDs, and Grammar Notation

**RLS-0.4.** The keywords `MUST`, `MUST NOT`, `REQUIRED`, `SHALL`, `SHALL NOT`, `SHOULD`, `SHOULD NOT`, `RECOMMENDED`, `MAY`, and `OPTIONAL` carry their RFC 2119 meanings [D].

  

**RLS-0.5.** Every normative rule receives a unique identifier `RLS-<chapter>.<n>`, where `<chapter>` is the integer chapter number (`0`–`26`, or `A`–`S` in appendices) and `<n>` is a sequential index [D].

  

**RLS-0.6.** EBNF productions use `'literal'` for exact terminals, `UPPERCASE` for lexical token classes, `[ X ]` for optional (0 or 1), `{ X }` for repetition (0 or more), `{ X ',' }` for comma-separated repetition with optional trailing comma unless noted, `( A | B )` for alternation, and `ε` for the empty sequence [I: standard EBNF notation matching B5 conventions].

  

**RLS-0.7.** Because the Rattle compiler was not executed while preparing this specification, NO code example is claimed to compile or verify [D]. Every example MUST carry an explicit origin tag: `[from-seed]` (copied verbatim from the seed dossier), `[from-external]` (copied from a verified repository or external source), or `[constructed — untested]` (synthesized from normative rules) [D].

  

# 1. Identity and Status

## 1.1 Identity, Goals, and Project Status

**RLS-1.1.** Rattle is a Rust-like, dependently-typed systems programming language engineered for end-to-end formal verification of general-purpose programs down to x86-64 Linux executable bytes [D] [E: github.com/anthropics/rattle/blob/main/README.md, 2026-12-19].

  

**RLS-1.2.** As published on 2026-12-17, Rattle is a research preview that is NOT maintained, NOT accepting contributions, and NOT security audited [D] [E: github.com/anthropics/rattle/blob/main/README.md, 2026-12-19]. Both Rattle and AnTT have known verification holes and MUST NOT be used for production deployment or for verifying untrusted or malicious code [D] [E: github.com/anthropics/rattle/blob/main/rattle/docs/THREAT_MODEL.md, 2026-12-19].

  

**RLS-1.3.** Rattle states three engineering goals—which the repository explicitly frames as objectives rather than universally proven benchmark claims [D] [E: github.com/anthropics/rattle/blob/main/README.md, 2026-12-19]:

  

1. **Correctness:** End-to-end machine-checked verification down to executable bytes running on a formal x86-64/Linux model, with memory safety by default and explicit environment assumptions [D] [E: github.com/anthropics/rattle/blob/main/README.md, 2026-12-19].
    
2. **Fast compilation:** Targeting 10x faster debug builds than Rust and under 100 ms edit-to-binary in incremental mode [D] [E: github.com/anthropics/rattle/blob/main/README.md, 2026-12-19].
    
3. **Fast binaries:** Systems-programming expressiveness comparable to Rust, with a verified, self-hosted O3 backend aiming for LLVM-O3 competitiveness [D] [E: github.com/anthropics/rattle/blob/main/README.md, 2026-12-19].
    

**RLS-1.4.** Rattle supports ONLY x86-64 Linux without glibc [D] [E: github.com/anthropics/rattle/blob/main/rattle/README.md, 2026-12-19]. Using the pre-built or Bazel workflow requires x86-64 Linux with AVX2, 16 GiB RAM, ~10 GB disk, `gcc`, network access, and Bazelisk installed as `bazel`; bootstrapping the compiler from source additionally requires 32 GiB RAM, `rustup` with `x86_64-unknown-linux-musl`, Bash 4.4+, GNU coreutils 8.31+, and 4–6 hours on 12 cores [D] [E: github.com/anthropics/rattle/blob/main/rattle/README.md, 2026-12-19].

  

## 1.2 License and Third-Party Attributions

**RLS-1.5.** The repository is Copyright 2026 Anthropic PBC and licensed under Apache-2.0 except where a subfolder `NOTICE` or `third_party/` license file states otherwise [D] [E: github.com/anthropics/rattle/blob/main/NOTICE, 2026-12-19]. Third-party notices reside in `rattle/NOTICE`, `antt/NOTICE.md`, `antt/mathlib/NOTICE.md`, `x86-model/x86/NOTICE` (Intel XED, Lean 4, Cephes), `x86-model/x86-user/NOTICE` (Linux), and `x86-model/x86-run/NOTICE` (SplitMix64); ported code lies inside `third_party/` folders (including `lean-zip` Apache-2.0, `adler2`, `zstd`, and `nomicon`) [E: github.com/anthropics/rattle/blob/main/NOTICE, 2026-12-19].

  

## 1.3 Repository Layout and Architecture

**RLS-1.6.** The repository contains four major directories alongside top-level documentation (`README.md`, `AGENTS.md`, `CLAUDE.md`, `LICENSE`, `NOTICE`; 379 Markdown files total) [D] [E: github.com/anthropics/rattle/blob/main/README.md, 2026-12-19]:

  

|**Directory**|**Role**|**Key Subdirectories**|**Provenance**|
|---|---|---|---|
|`rattle/`|Rattle compiler, program logic, standard library, and verified examples|`compiler/` (25 Rattle crates), `library/` (9 crates), `logic/` (20+ AnTT libraries including `semantics`, `statements`, `typing`, `guarantees`, `futures`, `coroutines`, `routines`, `reordering`, `foreign`, `checker`, `assembly`, `generated`, `ownership`, `sep`, `floats`, `linux`, `contracts`, `glue`, `swapping`, `triples`, `types`), `bootstrap/`, `reference/`, `examples/`, `tests/`, `docs/`, `tools/`, `bazel/`, `antt/`, `third_party/`|[D] [E: github.com/anthropics/rattle/blob/main/rattle/README.md, 2026-12-19]|
|`antt/`|AnTT predicative Cartesian cubical proof assistant (built with Rust 1.99 nightly)|`docs/` (primer, kernel theory, soundness ledger/record, surface syntax), `lib/` (`std`, `native`, `solver`), `mathlib/`, `tools/`, `port/` (`seplogic`), `third_party/`|[D] [E: github.com/anthropics/rattle/blob/main/antt/README.md, 2026-12-19]|
|`x86-model/`|Formal x86-64 processor and Linux process models in Lean and AnTT|`x86/`, `x86-user/`, `x86-run/`, `x86-examples/`, `x86-demo/`|[D] [E: github.com/anthropics/rattle/blob/main/x86-model/README.md, 2026-12-19]|
|`skills/`|Agent Skills format instructions for LLMs|`rattle/` (`SKILL.md`, `references/{errors,lemmas,large}.md`), `antt/` (`SKILL.md`)|[D] [E: github.com/anthropics/rattle/blob/main/skills/rattle/SKILL.md, 2026-12-19]|

**RLS-1.7.** Rattle splits verification at MIR (its intermediate representation): the front end (lowering `.rt`/`.rs` source and contracts to MIR) is **trusted** because the surface language lacks formal semantics, whereas each backend is **verified** to preserve MIR semantics down to x86-64 Linux machine bytes against `x86-model` [D] [E: github.com/anthropics/rattle/blob/main/README.md, 2026-12-19].

  

## 1.4 Reference Demonstrations and Research Lineage

**RLS-1.8.** Published reference demonstrations in the repository (with author-reported preliminary benchmarks attributed as such) include [D] [E: github.com/anthropics/rattle/blob/main/README.md, 2026-12-19]:

  

1. **`examples/exprc`****:** A `#![total]` verified expression compiler to x86 ELF binaries whose single-line theorem (`Prints result (twin.interpret expr)`) proves that Linux running the emitted bytes writes what the reference interpreter computes [D] [E: github.com/anthropics/rattle/blob/main/rattle/examples/exprc/README.md, 2026-12-19].
    
2. **`examples/zlib`****:** Three DEFLATE/zlib implementations (`lean_zip`, `faster`, `assembly` with six proved inline AVX-512 `asm fn` kernels) satisfying one ~500-line specification; Anthropic's preliminary benchmark on AMD EPYC 9R45 (Zen 5) across 42 held-out public files reports whole-file decompression ~1.5x as fast as `libdeflate` [D] [E: github.com/anthropics/rattle/blob/main/rattle/examples/zlib/README.md, 2026-12-19].
    
3. **`examples/ray_tracer`****:** A path tracer verified from Kajiya's rendering equation over Dedekind reals (`ℝ`) down to `f32`/`f64`, AVX2/AVX-512 SIMD, and multi-threading (`SpecConverges` using `Lem {1}`); Anthropic's preliminary benchmark on 12 vCPUs of a 12-core Intel Ice Lake Xeon (1280×720, 256 spp) reports 0.9x–1.0x Intel Embree 4.4 render time on million-primitive scenes (`desk` 5.2M, `room` 5.9M, `hall` 11.4M), 1.2x–1.6x on small scenes (`stairs` 27, `town` 6,251), and 4x–5x slower BVH construction on large scenes [D] [E: github.com/anthropics/rattle/blob/main/rattle/examples/ray_tracer/README.md, 2026-12-19].
    
4. **AnTT mathematical scale:** Over 230,000 Lean Mathlib theorems translated and checked in AnTT (~6 minutes cold on 16 cores in Anthropic's preliminary measurement), plus an un-peer-reviewed Lean proof of the Generalized Riemann Hypothesis (based on Levent Alpöge's work with Claude) translated into 1.4 GB of AnTT proof terms and checked [D] [E: github.com/anthropics/rattle/blob/main/antt/README.md, 2026-12-19].
    
5. **`x86-model`** **executions:** The executable Lean x86 model boots Linux 7.0 on 4 processors (52 million steps; reported as 9 min on Intel Sapphire Rapids in `x86-examples/README.md` and 5 min for `linux/run.sh shell` in `x86-model/README.md`) and nested KVM Linux (48M steps, 15 min), plus user-space runs of Doom, GCC, OpenJDK JIT, nginx TLS 1.3, CPython/NumPy, and Lean checking a proof about the model itself (720M steps, 50 min) [D] [E: github.com/anthropics/rattle/blob/main/x86-model/x86-examples/README.md, 2026-12-19].
    

**RLS-1.9.** Rattle explicitly builds on four foundational research lineages while adapting them into a single stack [D] [E: github.com/anthropics/rattle/blob/main/rattle/RELATED_WORK.md, 2026-12-19]. From Rust, it inherits syntax, MIR places and non-zeroing dynamic drop flags (RFC 320, RFC 1211), two-phase borrows (RFC 2025), NLL/Polonius borrow checking (RFC 2094), and withoutboats' "Pinned Places" (2024) for first-class pinning [E: github.com/anthropics/rattle/blob/main/rattle/RELATED_WORK.md, 2026-12-19]. From separation logic, it combines Iris (JFP 2018), RustBelt (POPL 2018), RustBelt Meets Relaxed Memory (POPL 2020), RustHornBelt prophecies (PLDI 2022), RefinedRust ghost names (PLDI 2024, OOPSLA 2026), Nola later-free invariants (PLDI 2025), TaDA logical atomicity (ECOOP 2014), Leino et al. lock levels (ESOP 2010), Jacobs et al. modular termination (ECOOP 2015), and Ghost Signals (CAV 2021) [D] [E: github.com/anthropics/rattle/blob/main/rattle/RELATED_WORK.md, 2026-12-19]. From semantics and compilers, it integrates WebAssembly structured control flow (PLDI 2017), MiniRust bytes/provenance, Miri UB detection (POPL 2026), Interaction Trees (POPL 2020), Choice Trees (POPL 2023), VIP exposed provenance (POPL 2022), CompCert/Concurrent CompCert simulations, Cho et al. sequential reasoning under weak memory (PLDI 2022), Swift runtime witness-table generics (2017), Zig flat-array compiler tables, Mimalloc free-list sharding (APLAS 2019), x86-TSO (CACM 2010), and Stratified Synthesis (PLDI 2016) [D] [E: github.com/anthropics/rattle/blob/main/rattle/RELATED_WORK.md, 2026-12-19]. From type theory, AnTT implements predicative Cartesian cubical type theory (ABCFHL MSCS 2021, AFH CSL 2018), cubical HITs (Cavallo & Harper POPL 2019), controlled unfolding (Gratzer et al.), Cubical Agda case trees (ICFP 2019), Cockx & Devriese unification (2018), Slattery & Sterling bidirectional elaborators (2026), Gilbert et al. strict empty type (POPL 2019), cooltt/Kado, redtt, cctt, and smalltt [D] [E: github.com/anthropics/rattle/blob/main/antt/docs/sources.md, 2026-12-19].

  

# 2. The Three-Language Stack and File Types

## 2.1 File Types and Verification Boundaries

**RLS-2.1.** A verified Rattle crate spans three languages—Rattle (executable code and inline contracts), AnTT (specifications and proofs), and Bazel Starlark (crate graph and verification targets)—with strict file-role separation [D] [E: github.com/anthropics/rattle/blob/main/rattle/docs/GUIDE.md, 2026-12-19]:

  

|**File / Pattern**|**Language**|**Role**|**Verification Trust & Visibility**|**Provenance**|
|---|---|---|---|---|
|`src/*.rt`|Plain Rattle (or Rust dialect via `#![dialect(Rust)]`)|Executable code, `ghost` fields/members/imports, contract clauses, `prove!`|Lowered by trusted front end to MIR; contracts become AnTT proof goals|[D]|
|`src/*.rs`|Rust Dialect Rattle|Rust-compatible code without contracts, ghost code, or `#![dialect(..)]`|Desugared to plain Rattle before borrowck/MIR; memory-safe only|[D]|
|`specs/*.antt`|AnTT|Contract vocabulary (`specs/Lib.antt` exported as `specs.*`); reserved `specs/Allows.antt`, `specs/Impls.antt`|Trusted specification surface; MUST NOT depend on `proofs/`|[D] [E: github.com/anthropics/rattle/blob/main/rattle/docs/THREAT_MODEL.md, 2026-12-19]|
|`proofs/*.antt`|AnTT|`proofs/Lib.antt` (`mod proofs`), `proofs/Invariants.antt` (`mod invariants`), `proofs/Impls.antt` (`mod impl_proofs`)|Untrusted proof terms checked by AnTT; invisible to `specs/`|[D] [E: github.com/anthropics/rattle/blob/main/rattle/docs/THREAT_MODEL.md, 2026-12-19]|
|`lemmas/*.antt`|AnTT|Cross-crate proof lemmas exported below `specs/Lemmas.antt`|Checked by AnTT; MUST be reviewed if imported by `specs/`|[D] [E: github.com/anthropics/rattle/blob/main/rattle/docs/THREAT_MODEL.md, 2026-12-19]|
|`BUILD.bazel`|Bazel Starlark|`rattle_library`, `rattle_binary`, `rattle_logic`, `rattle_exports`, `rattle_join` rules|Part of trusted build configuration|[D] [E: uploaded:02_repo_bundle_all_markdown_documents.txt, 2026-12-19]|
|`antt-project.json`|JSON|Standalone AnTT project manifest (`name`, `src`, `edition`, `mounts`, `native-extensions`, `axioms`)|Trusted AnTT configuration|[D] [E: github.com/anthropics/rattle/blob/main/antt/docs/primer.md, 2026-12-19]|
|`*.rti`|Binary interface|Compiled crate interface consumed by `rattle build --unproved`|Unverified build artifact|[E: github.com/anthropics/rattle/blob/main/rattle/README.md, 2026-12-19]|
|`NAME.verdict`, `NAME.verdict.axioms`|Output / Text|Verified executable and complete list of assumed axioms and foreign contracts|Primary audit artifact|[D] [E: github.com/anthropics/rattle/blob/main/rattle/docs/THREAT_MODEL.md, 2026-12-19]|

## 2.2 Embedding AnTT Inside Rattle Source Files

**RLS-2.2.** Embedded AnTT text MAY occur inside a `.rt` file ONLY within `{ ... }` delimiters of six syntactic hosts: (1) contract clauses on functions, closures, and `async` blocks (`requires`, `ensures`, `always`, `canceled`, `panics_only_if`, `spec`, `total_if`, `ghost x: { ... }`, `for "target" { ... }`), (2) file/module-level ghost imports (`ghost { from M use ... };`), (3) trait/impl ghost members (`ghost ident [: { ... }] [= { ... }];`), (4) named-struct ghost invariant fields (`ghost ident: { ... }`), (5) in-body proof assertions (`prove! { ... }`), and (6) same-crate `macro_rules!` templates generating permitted contract constructs [G] [D].

  

**RLS-2.3.** AnTT text, ghost constructs, contract clauses, and contract marks (`#[total]`, `#[never_panics]`, `#[partial]`, `#[unconfined]`) MUST NOT appear in a `.rs` file [D].

  

**RLS-2.4.** At item level, the extent of braced AnTT text inside a clause or ghost block is determined by AnTT's own closing-brace rules: `{` and `}` characters inside AnTT comments (`-- ...`) and AnTT string literals do NOT affect brace matching [G].

  

**RLS-2.5.** Because function bodies are first skipped using Rattle's own lexer rules before lazy body parsing (`parse_body`), any AnTT text inside a function body (such as `prove! { ... }` or a closure clause) MUST NOT contain an unmatched `{`, `}`, `"`, or `/*` inside an AnTT `--` comment, or outer body scanning will mis-locate the closing brace [G].

  

**RLS-2.6.** A multi-line contract clause MUST begin its first AnTT token on a line below the opening `{` so AnTT's layout rules align consistently [D].

  

# 3. Lexical Grammar

## 3.1 Encoding, Limits, Whitespace, and Comments

**RLS-3.1.** Source files are lexed as UTF-8 byte streams where UTF-8 character byte length is derived strictly from the leading byte: `< 0x80` yields 1 byte, `< 0xE0` yields 2 bytes, `< 0xF0` yields 3 bytes, and `>= 0xF0` yields 4 bytes [G].

  

**RLS-3.2.** Files containing characters rejected by `has_forbidden` (`Characters.antt`) MUST be rejected; the exact forbidden-character predicate and `MAX_FILE_BYTES` ceiling are `[?]` (see Chapter 24, U-01) [G] [?].

  

**RLS-3.3.** ASCII whitespace is skipped between tokens [G].

  

**RLS-3.4.** Line comments start with `//` and extend up to, excluding, the newline byte [G].

  

**RLS-3.5.** Block comments `/* ... */` MUST nest to arbitrary depth; an unclosed block comment produces an error (`Unknown`) token [G].

  

**RLS-3.6.** Any contiguous run of non-ASCII bytes outside string literals, char literals, and comments is tokenized as a single `Unknown` token [G].

  

## 3.2 Identifiers, Keywords, Reserved Words, and Contextual Words

**RLS-3.7.** A word is a maximal contiguous run of ASCII alphanumerics (`A–Z`, `a–z`, `0–9`) and `_` beginning with an ASCII letter or `_` [G]. If a word matches a keyword in the active file mode, it receives that keyword's token kind; if it matches a reserved word, it receives kind `Reserved` and is rejected as an identifier; otherwise it receives kind `Identifier` [G].

  

**RLS-3.8.** A raw identifier `r#word` yields token kind `Identifier` ONLY if `word` is a keyword in EVERY file mode; therefore `r#` MUST be rejected for `_`, `crate`, `Self`, `self`, `super`, `ensures`, `ghost`, and `requires` [G]. In `.rs` files, `ensures`, `ghost`, `requires`, and `gen` are ordinary `Identifier` tokens [G]. `union` is NOT a keyword (unions are unsupported) [G] [D].

  

### 3.2.1 Complete Keyword Table (44 Keywords)

|**#**|**Spelling**|**Token Kind**|**Raw `r#` Permitted?**|**`.rs` Dialect Status**|**Provenance**|
|---|---|---|---|---|---|
|1|`_`|`_`|No|Keyword|[G]|
|2|`Self`|`Self`|No|Keyword|[G]|
|3|`as`|`as`|Yes|Keyword|[G]|
|4|`async`|`async`|Yes|Keyword|[G]|
|5|`await`|`await`|Yes|Keyword|[G]|
|6|`break`|`break`|Yes|Keyword|[G]|
|7|`const`|`const`|Yes|Keyword|[G]|
|8|`continue`|`continue`|Yes|Keyword|[G]|
|9|`crate`|`crate`|No|Keyword|[G]|
|10|`do`|`do`|Yes|Keyword|[G]|
|11|`dyn`|`dyn`|Yes|Keyword|[G]|
|12|`else`|`else`|Yes|Keyword|[G]|
|13|`ensures`|`ensures`|No|Ordinary `Identifier`|[G]|
|14|`enum`|`enum`|Yes|Keyword|[G]|
|15|`extern`|`extern`|Yes|Keyword|[G]|
|16|`false`|`false`|Yes|Keyword|[G]|
|17|`final`|`final`|Yes|Keyword|[G]|
|18|`fn`|`fn`|Yes|Keyword|[G]|
|19|`for`|`for`|Yes|Keyword|[G]|
|20|`ghost`|`ghost`|No|Ordinary `Identifier`|[G]|
|21|`if`|`if`|Yes|Keyword|[G]|
|22|`impl`|`impl`|Yes|Keyword|[G]|
|23|`in`|`in`|Yes|Keyword|[G]|
|24|`let`|`let`|Yes|Keyword|[G]|
|25|`loop`|`loop`|Yes|Keyword|[G]|
|26|`match`|`match`|Yes|Keyword|[G]|
|27|`mod`|`mod`|Yes|Keyword|[G]|
|28|`move`|`move`|Yes|Keyword|[G]|
|29|`mut`|`mut`|Yes|Keyword|[G]|
|30|`pub`|`pub`|Yes|Keyword|[G]|
|31|`ref`|`ref`|Yes|Keyword|[G]|
|32|`requires`|`requires`|No|Ordinary `Identifier`|[G]|
|33|`return`|`return`|Yes|Keyword|[G]|
|34|`self`|`self`|No|Keyword|[G]|
|35|`static`|`static`|Yes|Keyword|[G]|
|36|`struct`|`struct`|Yes|Keyword|[G]|
|37|`super`|`super`|No|Keyword|[G]|
|38|`trait`|`trait`|Yes|Keyword|[G]|
|39|`true`|`true`|Yes|Keyword|[G]|
|40|`type`|`type`|Yes|Keyword|[G]|
|41|`unsafe`|`unsafe`|Yes|Keyword|[G]|
|42|`use`|`use`|Yes|Keyword|[G]|
|43|`where`|`where`|Yes|Keyword|[G]|
|44|`while`|`while`|Yes|Keyword|[G]|

### 3.2.2 Complete Reserved Word Table (12 Words)

|**#**|**Spelling**|**Token Kind**|**`.rs` Dialect Status**|**Notes**|**Provenance**|
|---|---|---|---|---|---|
|1|`abstract`|`Reserved`|Reserved|Rejected as identifier|[G]|
|2|`become`|`Reserved`|Reserved|Rejected as identifier|[G]|
|3|`box`|`Reserved`|Reserved|Rejected as identifier|[G]|
|4|`gen`|`Reserved`|Ordinary `Identifier`|In `.rs`, `r#gen` matches `gen` in macro rules|[G] [D]|
|5|`macro`|`Reserved`|Reserved|Rejected as identifier|[G]|
|6|`override`|`Reserved`|Reserved|Rejected as identifier|[G]|
|7|`priv`|`Reserved`|Reserved|Rejected as identifier|[G]|
|8|`try`|`Reserved`|Reserved|Rejected as identifier|[G]|
|9|`typeof`|`Reserved`|Reserved|Rejected as identifier|[G]|
|10|`unsized`|`Reserved`|Reserved|Rejected as identifier|[G]|
|11|`virtual`|`Reserved`|Reserved|Rejected as identifier|[G]|
|12|`yield`|`Reserved`|Reserved|Rejected as identifier|[G]|

### 3.2.3 Complete Contextual Word Table (18 Entries)

|**#**|**Spelling**|**Lexed Kind**|**Syntactic Context Where Special**|**Provenance**|
|---|---|---|---|---|
|1|`pin`|`Identifier`|Pinned references (`&pin mut`, `&pin const`), bindings (`pin x`), fields (`pin f: T`), receivers (`pin self`, `&pin mut self`)|[G]|
|2|`raw`|`Identifier`|Raw borrows (`&raw const e`, `&raw mut e`)|[G]|
|3|`level`|`Identifier`|Generic level parameter (`<level l>`) before an identifier|[G]|
|4|`logic`|`Identifier`|Where-predicate (`where logic l`) before an identifier|[G]|
|5|`safe`|`Identifier`|Item modifier before `fn` or `static`|[G]|
|6|`asm`|`Identifier`|Item modifier before `fn` (`asm fn`)|[G]|
|7|`finally`|`Identifier`|Cleanup clause after `do { ... }`|[G]|
|8|`macro_rules`|`Identifier`|Before `!` for macro declaration|[G]|
|9|`prove`|`Identifier`|Before `!` for inline ghost proof macro (`prove! { ... }`)|[G]|
|10|`always`|`Identifier`|Contract clause keyword when followed by `{` or an identifier (also affected by parser Bug #2)|[G] [E: modulovalue.com/blog/bugs-in-a-verified-parser/, 2026-12-19]|
|11|`canceled`|`Identifier`|Contract clause keyword when followed by `{` or an identifier|[G] [E: modulovalue.com/blog/bugs-in-a-verified-parser/, 2026-12-19]|
|12|`panics_only_if`|`Identifier`|Contract clause keyword when followed by `{` or an identifier|[G] [E: modulovalue.com/blog/bugs-in-a-verified-parser/, 2026-12-19]|
|13|`spec`|`Identifier`|Contract clause keyword when followed by `{` or an identifier|[G] [E: modulovalue.com/blog/bugs-in-a-verified-parser/, 2026-12-19]|
|14|`total_if`|`Identifier`|Contract clause keyword when followed by `{` or an identifier|[G] [E: modulovalue.com/blog/bugs-in-a-verified-parser/, 2026-12-19]|
|15|`rows`|`Identifier`|Clause name in `spec rows { ... }`|[G] [D]|
|16|`defaults`|`Identifier`|Clause name in `spec defaults { ... }`|[G] [D]|
|17|`io`|`Identifier`|Clause name in `requires io`, `always io`, `ensures io`|[G] [D]|
|18|`unsafe`|`unsafe`|Permitted as attribute name in `#[unsafe(...)]`|[G]|

## 3.3 Punctuation and Complete Token-Kind Inventory

**RLS-3.9.** Punctuation MUST be lexed by longest-match first in the exact priority sequence below [G]:

  

|**Priority**|**Lexeme**|**Token Kind**|**Len**|**Priority**|**Lexeme**|**Token Kind**|**Len**|
|---|---|---|---|---|---|---|---|
|1|`<<=`|`ShlEq`|3|25|`-`|`Minus`|1|
|2|`>>=`|`ShrEq`|3|26|`*`|`Star`|1|
|3|`..=`|`DotDotEq`|3|27|`/`|`Slash`|1|
|4|`<<`|`Shl`|2|28|`%`|`Percent`|1|
|5|`>>`|`Shr`|2|29|`&`|`And`|1|
|6|`<=`|`Le`|2|30|`\|`|`Or`|1|
|7|`>=`|`Ge`|2|31|`^`|`Caret`|1|
|8|`==`|`EqEq`|2|32|`<`|`Lt`|1|
|9|`!=`|`Ne`|2|33|`>`|`Gt`|1|
|10|`&&`|`AndAnd`|2|34|`=`|`Eq`|1|
|11|`\|`|`OrOr`|2|35|`!`|`Bang`|1|
|12|`::`|`ColonColon`|2|36|`(`|`OpenParen`|1|
|13|`->`|`Arrow`|2|37|`)`|`CloseParen`|1|
|14|`=>`|`FatArrow`|2|38|`[`|`OpenBracket`|1|
|15|`..`|`DotDot`|2|39|`]`|`CloseBracket`|1|
|16|`+=`|`PlusEq`|2|40|`{`|`OpenBrace`|1|
|17|`-=`|`MinusEq`|2|41|`}`|`CloseBrace`|1|
|18|`*=`|`StarEq`|2|42|`,`|`Comma`|1|
|19|`/=`|`SlashEq`|2|43|`:`|`Colon`|1|
|20|`%=`|`PercentEq`|2|44|`;`|`Semicolon`|1|
|21|`&=`|`AndEq`|2|45|`.`|`Dot`|1|
|22|`\|=`|`OrEq`|2|46|`?`|`Question`|1|
|23|`^=`|`CaretEq`|2|47|`#`|`Pound`|1|
|24|`+`|`Plus`|1|48|`@`|`At`|1|

**RLS-3.10.** Complete token-kind classes comprise the 44 keyword token kinds (named after each keyword), the 48 punctuation token kinds above, `Identifier`, `Reserved`, `Lifetime`, numeric/string/char/byte/C/raw literal token classes (exact `Tokens.antt` constructor identifiers for literal variants are `[?]`), `Unknown` (invalid non-ASCII run, unclosed block comment, unterminated string, or malformed `'`), and seven macro-expansion-only delimiter tokens: `OpenBlock`, `OpenBlockLike`, `OpenExpression`, `OpenPath`, `OpenType`, `OpenPattern`, and `CloseFragment` [G] [?].

  

## 3.4 Numeric, String, Character, and Lifetime Literals

**RLS-3.11.** Numeric literals start with an ASCII digit (`0–9`), followed by digits and `_`, an OPTIONAL fraction (`.digits` when the byte after `.` is an ASCII digit, OR bare `.` ONLY when NOT followed by another `.` or a word byte), an OPTIONAL signed exponent (`e+`, `e-`, `E+`, `E-`; an unsigned exponent is consumed as part of the suffix), and the rest of the contiguous word (e.g., `u8` or hex digits after `0x`) [G]. Lexing is permissive; value and radix validity are checked later (`Literals.antt` rules are `[?]`, Chapter 24, U-11) [G] [?].

  

**RLS-3.12.** A `"` begins a string literal supporting backslash escapes; an unterminated string produces `Unknown` [G].

  

**RLS-3.13.** A `'` begins a char literal if the next byte is `\` OR if the byte after the next full UTF-8 character is `'`; otherwise, if followed by a word byte, it produces a `Lifetime` token (`'a`); otherwise it produces `Unknown` [G].

  

**RLS-3.14.** Prefix `b` immediately before `"` or `'` yields a byte string or byte char literal, EXCEPT where `b'a` is a name followed by a lifetime; prefix `c"` yields a C string literal [G].

  

**RLS-3.15.** Raw strings use `[b|c] r #* " ... " #*` with any matching count of `#` characters; an unclosed raw string consumes the remainder of the input [G].

  

## 3.5 Worked Tokenization of Tricky Inputs

**RLS-3.16.** Conforming tokenizers MUST produce the exact sequences below [G]:

  

|**Input**|**Exact Token Sequence**|**Governing Rule**|**Provenance**|
|---|---|---|---|
|`1..2`|`Number("1")`, `DotDot("..")`, `Number("2")`|`.` before `.` is NOT a decimal point; longest-match emits `DotDot`|[G]|
|`1.max(2)`|`Number("1")`, `Dot(".")`, `Identifier("max")`, `OpenParen`, `Number("2")`, `CloseParen`|`.` before word byte `m` is NOT part of numeric literal|[G]|
|`1e-3`|`Number("1e-3")`|Signed exponent `e-` followed by digits is consumed as one numeric token|[G]|
|`b'a`|`Identifier("b")`, `Lifetime("'a")`|`'` is neither `\` nor closed after `a`, so `b` is NOT a byte-char prefix|[G]|
|`'a'`|`Char("'a'")`|Byte after 1-byte UTF-8 `a` is `'`, yielding char literal|[G]|
|`r#type`|`Identifier("type")`|`type` is a keyword in every file and not excluded from `r#`|[G]|
|`br#"x"#`|`RawByteString("br#\"x\"#")`|Prefix `b` + raw string `r#...#`|[G]|
|`a < b < c`|`Identifier("a")`, `Lt`, `Identifier("b")`, `Lt`, `Identifier("c")`|Lexes validly into 5 tokens; rejected by parser non-chaining rule (`RLS-4.5`)|[G]|

# 4. Syntactic Grammar

## 4.1 Deterministic Non-Backtracking Parser and Lazy Bodies

**RLS-4.1.** The formal grammar (`Grammar/*.antt`) NEVER backtracks, guaranteeing every input has at most one parse tree; the parser executes non-recursively internally and imposes no nesting depth limit [G].

  

**RLS-4.2.** Files are parsed as sequences of items while function bodies `{ body }` are skipped and parsed lazily via `parse_body`; a file is valid ONLY if all items, all function bodies, and all items nested inside bodies parse validly [G].

  

**RLS-4.3.** Lazy body skipping uses Rattle's bracket, comment, and literal rules (`RLS-2.5`), isolating item outlines from body errors while requiring embedded AnTT comments inside bodies to avoid unmatched `{`, `}`, `"`, or `/*` [G] [E: github.com/anthropics/rattle/blob/main/rattle/RELATED_WORK.md, 2026-12-19].

  

## 4.2 Operator Precedence and Hard Rejection Rules

**RLS-4.4.** Expression operators are parsed by precedence climbing across 13 levels (1 = loosest, 13 = tightest) [G]:

  

|**Level**|**Category**|**Operators**|**Associativity**|**Right-Operand Min Level**|**Provenance**|
|---|---|---|---|---|---|
|1|Assignment|`=`, `+=`, `-=`, `*=`, `/=`, `%=`, `&=`, `\|=`, `^=`, `<<=`, `>>=`|Right-associative|1|[G]|
|2|Range|`..`, `..=`|Non-assignable|3|[G]|
|3|Logical OR|`\|`|Left-associative|4|[G]|
|4|Logical AND|`&&`|Left-associative|5|[G]|
|5|Comparison|`==`, `!=`, `<`, `<=`, `>`, `>=`|Non-chaining|6|[G]|
|6|Bitwise OR|`\|`|Left-associative|7|[G]|
|7|Bitwise XOR|`^`|Left-associative|8|[G]|
|8|Bitwise AND|`&`|Left-associative|9|[G]|
|9|Bit Shift|`<<`, `>>`|Left-associative|10|[G]|
|10|Additive|`+`, `-`|Left-associative|11|[G]|
|11|Multiplicative|`*`, `/`, `%`|Left-associative|12|[G]|
|12|Type Cast|`as`|Left-associative|Type (no direct suffix)|[G]|
|13|Prefix & Borrow|`-`, `!`, `*`, `&`, `&mut`, `&pin mut`, `&pin const`, `&raw const`, `&raw mut`|Prefix|13|[G]|

**RLS-4.5.** Four hard syntactic rejection rules apply to expressions: (1) comparisons MUST NOT chain (`a < b < c` is rejected); (2) a cast target type in `e as T` MUST NOT be directly followed by `(`, `[`, `?`, or `.`; (3) a range expression MUST NOT be followed by an assignment operator; and (4) struct literals `P { f: e }` are forbidden at top level inside `if`, `while`, `match`, and `for` conditions/scrutinees [G].

  

## 4.3 Verified Parser Specification Bugs (Commit `3237c14`)

**RLS-4.6.** Three specification bugs in Rattle's formally verified parser were reported on 2026-12-19 (GitHub Issue #53); because the parser matches its executable grammar spec, commit `3237c14` deterministically REJECTS all three patterns, and LLMs MUST avoid them [E: modulovalue.com/blog/bugs-in-a-verified-parser/, 2026-12-19]:

  

1. **Hint attribute before string/char/byte literal:** Placing a hint attribute (e.g., `#[allow(unreachable_patterns)]`) immediately before a char, string, or byte literal (e.g., `'a' => 1` in a `match`) fails because the hint stray-token checker inspects the token after `]` [E: modulovalue.com/blog/bugs-in-a-verified-parser/, 2026-12-19].
    
2. **Supertrait named like a clause keyword at end of bound list:** Ending a trait's supertrait list before `{` with `always`, `canceled`, `panics_only_if`, `spec`, or `total_if` (e.g., `trait Shown: spec {}`) fails because the bound parser stops at `<clause-word> {` even where no clause can stand (`trait Shown: spec + Sized {}` is accepted) [E: modulovalue.com/blog/bugs-in-a-verified-parser/, 2026-12-19].
    
3. **Target clause** **`for "..."`** **directly after** **`-> impl Trait`****:** Writing `fn f() -> impl Copy for "x86-64-v3" { .. } { 1 }` fails because the bound parser treats any `for` following bounds as starting a higher-ranked `for<'a>` bound without checking for `<` (`fn f() -> u8 for "x86-64-v3" { .. } { 1 }` is accepted) [E: modulovalue.com/blog/bugs-in-a-verified-parser/, 2026-12-19].
    

## 4.4 Item Declarations, Modifiers, Patterns, and Attributes

**RLS-4.7.** Core item, attribute, visibility, and modifier productions are [G]:

  

```ebnf
file       := { item } ;
item       := '#' '!' attribute | macro_invocation_item | attributes visibility modifiers declaration ;
attributes := { '#' '[' attr_name [ '=' expr | '(' [ expr { ',' expr } [ ',' ] ] ')' ] ']' } ;
attr_name  := Identifier | 'unsafe' | Identifier '::' Identifier ;
visibility := ε | 'pub' [ '(' ( 'crate' | 'self' | 'super' | 'in' path ) ')' ] ;
modifiers  := [ 'final' ] [ 'const' ] [ 'async' ] [ 'unsafe' ] [ 'safe' | 'asm' ] ;
```

### 4.4.1 Function Item (`fn`)

**ID:** `RLS-4.8`

**Construct:** Function Item (`fn`)

**Syntax:** `'fn' Identifier [ generics ] '(' [ hinted_param { ',' hinted_param } [ ',' ] ] ')' [ '->' type ] [ predicates ] { clause } ( ';' | '{' body '}' )` [G].

**Static rules:**

  

1. Parameter lists MAY have arbitrary length [D].
    
2. Legal modifier combinations (`final`, `const`, `async`, `unsafe`, `safe`, `asm`, `extern "abi"`) are validated post-parse [G].
    
3. Contract clauses MUST follow `where` predicates and precede `;` or `{ body }` [G] [D].
    
4. Bodyless `;` declarations are legal in traits, `extern` blocks, `fn drop(&mut self);`, and compiler intrinsics (`core/src/intrinsics.rt`, `operations.rt`) [G] [D]. **Dynamic rules:** Executes body statements; panics abort via `SIGILL`; stack overflow aborts via `SIGTRAP` [D]. **Obligations:** Generates `needs.<path>-needs {𝓁}` containing goals for callees, checked operators, loops, invariants, and `returns`/`returns-clause-NAME` [D] [E: github.com/anthropics/rattle/blob/main/skills/rattle/SKILL.md, 2026-12-19]. **Contract view:** Desugars to an AnTT MIR-run predicate in `Rattle.CRATE.contracts` (`RLS-15.13`) [D]. **Differences:** Adds `final`, `asm`, `safe`, `<level l>`, `where logic l`, and trailing AnTT contract clauses [G] [D]. **Errors:** Placing clauses before `where`, or `for "..."` after `-> impl Trait` (Bug #3), causes parse errors [G] [E: modulovalue.com/blog/bugs-in-a-verified-parser/, 2026-12-19]. **Pitfalls:** Wrapping `requires`/`ensures` in `#[...]` attributes instead of writing bare clauses after `where` [D]. **Provenance:** `[G]` (`B5.1`), `[D]` (`B6`, `B8`), `[E]`. **Examples:**
    

```rattle
// [from-seed] Positive
#[total]
pub fn max(x: u8, y: u8) -> u8
    ensures { result ≡ specs.larger x y }
{
    if x < y { y } else { x }
}

// [constructed — untested] Negative: clause placed before where
// fn bad<T>(x: T) requires { ⊤ } where T: Drop {}
```

### 4.4.2 Struct Item (`struct`)

**ID:** `RLS-4.9`

**Construct:** Struct Item (`struct`)

**Syntax:** `'struct' Identifier [ generics ] ( '(' tuple_fields ')' [ predicates ] ';' | [ predicates ] ( '{' named_fields '}' | ';' ) )` where `named_fields := { attributes visibility ( 'ghost' Identifier ':' '{' antt '}' | [ 'pin' ] Identifier ':' type ) ',' }` and `tuple_fields := { attributes visibility [ 'pin' ] type ',' }` [G].

**Static rules:**

  

1. Linear by default unless implementing `Drop` or `Copy` [D].
    
2. `ghost` invariant fields MAY appear ONLY inside named structs [G].
    
3. If `impl Model` is provided, all `pub` fields MUST precede private fields (MIR orders fields public-first) [D].
    
4. A struct with `unsafe impl Owns` MUST NOT declare `ghost` invariant fields [D]. **Dynamic rules:** Zero-cost inline record layout; `ghost` fields are erased [D]. **Obligations:** Constructors and mutable updates prove every `ghost` invariant (`invariant_of-*`) [D] [E: uploaded:03_repo_bundle_language_tests_programs_first_pr.txt, 2026-12-19]. **Contract view:** AnTT record in `Rattle.CRATE.types` (tuple fields `.field-0`, `.field-1`, ...), or `Model::Value`/`Owns::Value` [D] [E: uploaded:03_repo_bundle_language_tests_programs_first_pr.txt, 2026-12-19]. **Differences:** Linear by default; supports `pin` and `ghost` fields; no `#[repr(packed)]` [G] [D]. **Errors:** Dropping a struct without `Drop` emits `"a value that can't be dropped is lost here"` [E: github.com/anthropics/rattle/blob/main/skills/rattle/references/errors.md, 2026-12-19]. **Pitfalls:** Omitting `#[derive(Drop)]`; declaring private fields before `pub` fields on a `Model` struct [D]. **Provenance:** `[G]` (`B5.1`), `[D]` (`B6`, `B8`), `[E]`. **Examples:**
    

```rattle
// [from-seed] Positive
#[derive(Drop)]
pub struct Even {
    n: u8,
    ghost even: { n % 2 ≡ 0 },
}

// [constructed — untested] Negative: ghost field inside tuple struct
// struct Bad(u8, ghost ok: { ⊤ });
```

### 4.4.3 Enum Item (`enum`)

**ID:** `RLS-4.10`

**Construct:** Enum Item (`enum`)

**Syntax:** `'enum' Identifier [ generics ] [ predicates ] '{' { attributes Identifier fields [ '=' expr ] ',' } '}'` [G].

**Static rules:**

  

1. Linear by default unless implementing `Drop` or `Copy` [D].
    
2. `#[repr(C)]` and 128-bit `#[repr(...)]` on enums are unsupported [D].
    
3. Recursive enums form rings capped by `limits::MAX_RING_SIZE` (~70 enums of 6 variants) [D]. **Dynamic rules:** Tagged union layout using rustc tag/niche rules [E: github.com/anthropics/rattle/blob/main/rattle/RELATED_WORK.md, 2026-12-19]. **Obligations:** Total derived `Drop` on a recursive enum requires `NAME-impl-Drop-drop-size` in `proofs/Invariants.antt` [D]. **Contract view:** AnTT `data` type in `Rattle.CRATE.types` with constructors `types.Variant` / `types.m-E.Variant` [D] [E: github.com/anthropics/rattle/blob/main/skills/rattle/references/errors.md, 2026-12-19]. **Differences:** Linear by default; every `match` arm MUST consume linear payloads, including panicking arms (`Some(_rest) => unreachable!()`) [D]. **Errors:** `Some(_) => unreachable!()` on a linear enum emits `"a value that can't be dropped is lost here"` [E: github.com/anthropics/rattle/blob/main/skills/rattle/references/errors.md, 2026-12-19]. **Pitfalls:** Referencing bare `Variant` in a clause without `types.` [D]. **Provenance:** `[G]` (`B5.1`), `[D]` (`B6`, `B8`), `[E]`. **Examples:**
    

```rattle
// [from-external] Positive (rattle/library/std/tests/zeroed/src/main.rt)
#[derive(Clone, Copy)]
enum Link {
    End,
    Row(u32),
}

// [constructed — untested] Negative: unsupported repr(C) on enum
// #[repr(C)] enum Bad { A = 1, B = 2 }
```

### 4.4.4 Trait Item (`trait`)

**ID:** `RLS-4.11`

**Construct:** Trait Item (`trait`)

**Syntax:** `'trait' Identifier [ generics ] [ ':' bounds ] [ predicates ] '{' { item } '}'` [G].

**Static rules:**

  

1. MAY contain `fn`, `type`, `const`, and `ghost` members (`ghost name: { type };` or `ghost name = { value };`) [G] [D].
    
2. Method `ghost`, `requires`, and `ensures` clauses MUST be declared on the trait, NOT on `impl` methods [D] [E: github.com/anthropics/rattle/blob/main/skills/rattle/references/errors.md, 2026-12-19].
    
3. `final fn` methods cannot be overridden and are verified once [G] [D].
    
4. The final supertrait before `{` MUST NOT be named `always`, `canceled`, `panics_only_if`, `spec`, or `total_if` (Bug #2, `RLS-4.6`) [E: modulovalue.com/blog/bugs-in-a-verified-parser/, 2026-12-19]. **Dynamic rules:** Witness-table dispatch or specialization [D] [E: github.com/anthropics/rattle/blob/main/rattle/RELATED_WORK.md, 2026-12-19]. **Obligations:** Handwritten `PartialEq`/`Ord` impls prove algebraic laws via `specs/Impls.antt` and `proofs/Impls.antt` [D]. **Contract view:** Bound records named `T-Trait`, `Self-Trait`, `T-Trait-2`, `dyn-Trait`; associated constants as `T-Trait.CONST` [D]. **Differences:** Adds `ghost` members, `final` methods, `#[default_in_dyn]` (`PROVISIONAL`), and trait laws [G] [D]. **Errors:** `"an impl's method takes its ghost, requires and ensures clauses from its trait"` [E: github.com/anthropics/rattle/blob/main/skills/rattle/references/errors.md, 2026-12-19]. **Pitfalls:** Trying to write per-impl postconditions instead of abstracting over a trait `ghost` member [D]. **Provenance:** `[G]` (`B5.1`), `[D]` (`B6`, `B8`), `[E]`. **Examples:**
    

```rattle
// [from-seed] Positive
pub trait Score {
    ghost value: { Self → ℕ };

    fn score(&self) -> u8
        ensures { result ≡ value self.now };
}

// [from-external] Negative: Bug #2
// trait Shown: spec {}
```

### 4.4.5 Impl Item (`impl`)

**ID:** `RLS-4.12`

**Construct:** Impl Item (`impl`)

**Syntax:** `'impl' [ generics ] [ '!' | '?' ] [ path 'for' ] type [ 'as' Identifier ] [ predicates ] '{' { item } '}'` [G].

**Static rules:**

  

1. Optional `as Name` defines a **named impl** (`impl Ord for Point as ByX`) [G] [D].
    
2. Polarity tokens `!` and `?` are parsed [G]; exact semantic rules for `!`/`?` impls are `[?]`.
    
3. Trait impl methods MUST NOT add `ghost`, `requires`, or `ensures` clauses; they MAY tighten termination (`#[total]`, `total_if`) and mark `#[unconfined]` when required [D].
    
4. `unsafe impl Owns for T` defines separation-logic ownership (`RLS-15.21`) [E: uploaded:02_repo_bundle_all_markdown_documents.txt, 2026-12-19]. **Dynamic rules:** Populates inherent/trait method tables [D]. **Obligations:** Each method proves its trait/inherent contract; handwritten `PartialEq`/`Ord` owes laws [D]. **Contract view:** Method proof goals carry prefix `impl-TYPE-METHOD` or `impl-TRAIT-for-TYPE-METHOD` [E: uploaded:04_repo_bundle_verified_examples_exprc_zlib_ro.txt, 2026-12-19]. **Differences:** Adds named impls (`as Name`), `ghost` definitions, `Model`, and `Owns` [G] [D]. **Errors:** `"this impl owes PartialEq's laws"` when `specs/Impls.antt`/`proofs/Impls.antt` is missing [E: github.com/anthropics/rattle/blob/main/skills/rattle/references/errors.md, 2026-12-19]. **Pitfalls:** Adding `ensures` to a trait impl method [E: github.com/anthropics/rattle/blob/main/skills/rattle/references/errors.md, 2026-12-19]. **Provenance:** `[G]` (`B5.1`), `[D]` (`B6`, `B8`), `[E]`. **Examples:**
    

```rattle
// [from-seed] Positive
impl Score for Card {
    ghost value = { λ it. it.rank };

    fn score(&self) -> u8 {
        self.rank
    }
}
```

### 4.4.6 Type Alias (`type`), Const (`const`), Static (`static`), Extern (`extern`), and Ghost Items (`ghost`)

**ID:** `RLS-4.13`

**Construct:** Type Alias (`type`)

**Syntax:** `'type' Identifier [ generics ] [ ':' bounds ] [ predicates ] [ '=' type ] [ predicates ] ';'` [G].

**Static rules:** Supports generic parameters, associated-type bounds inside traits, and dual `where`-predicate slots before and after `=` [G].

**Dynamic rules:** Pure compile-time alias; zero runtime representation [I: standard type-alias semantics].

**Obligations:** None directly; associated type bounds must be satisfied by impls [I: standard trait-system check].

**Contract view:** Resolves transparently to its aliased model type (e.g., `Pin<&mut T>` = `&pin mut T`) [D].

**Differences:** In Rust dialect (`implicit_alias_bounds`), alias bounds follow Rust dialect settings [D].

**Errors:** Unsatisfied associated type bounds [I: trait solving].

**Pitfalls:** Writing `type Target = str;` in plain Rattle without Rust dialect `unsized_syntax` [D].

**Provenance:** `[G]` (`B5.1`), `[D]` (`B6`, `B7`), `[I]`.

**Examples:**

  

```rattle
// [constructed — untested] Positive: associated type in trait
pub trait Boxed {
    type Item: Drop;
}
```

**ID:** `RLS-4.14`

**Construct:** Constant Item (`const`)

**Syntax:** `'const' ( Identifier | '_' ) ':' type [ '=' expr ] ';'` [G].

**Static rules:**

  

1. Constants calling library code (`size_of`, cross-crate `const fn`) REQUIRE `const_eval = True` in `BUILD.bazel` [D].
    
2. In the Rust dialect (`constants_as_methods`), `const N: usize;` inside a trait desugars to `fn N() -> usize;` [D]. **Dynamic rules:** Scalar constants inline their values; non-scalar constants compile as total functions [D]. **Obligations:** Non-scalar constants prove totality and `result ≡ NAME-value`; arithmetic inside const expressions still obeys Rattle proof obligations [D]. **Contract view:** Scalar constants (`int`, `bool`, `char`) appear in `types` (`types.LIMIT`, `types.window-SIZE`, `types.impl-Window-ALL`); trait constants appear as `T-Bounded.MAX` [D]. **Differences:** Constants inside clauses MUST be qualified (`types.LIMIT`) and NEVER matched bare as patterns (`RLS-15.17`) [D]. **Errors:** Missing `const_eval = True` when calling library functions in `const` initializers [D]. **Pitfalls:** Writing `Some LIMIT ↦ ...` in a clause pattern (binds fresh variable `LIMIT`!) [D]. **Provenance:** `[G]` (`B5.1`), `[D]` (`B3`, `B7`, `B8`). **Examples:**
    

```rattle
// [from-external] Positive (rattle/library/core/src/str/chars.rt)
const BLOCK: usize = 32;
```

**ID:** `RLS-4.15`

**Construct:** Static Item (`static`)

**Syntax:** `'static' [ 'mut' ] ( Identifier | '_' ) ':' type [ '=' expr ] ';'` [G].

**Static rules:**

  

1. `static mut` is parsed by the grammar but REJECTED as unsupported [G] [D].
    
2. Statics inside `extern` blocks are unsupported [D].
    
3. Statics calling library constructors (e.g., `AtomicUsize::new(0)`) or `thread_local!` REQUIRE `const_eval = True` in `BUILD.bazel` [D]. **Dynamic rules:** Allocated in process static storage; thread locals live at fixed offsets from a master copy [E: github.com/anthropics/rattle/blob/main/rattle/RELATED_WORK.md, 2026-12-19]. **Obligations:** Must satisfy initializer contracts; statics may hold leaked memory safely [D]. **Contract view:** Statics expose identifiers `types.alloc-LEDGER-id`; thread locals expose stages `types.POOL-stage`, `AreAlive`, `MayLockAtExit`, `NAME-exit_level` [D]. **Differences:** No `static mut`, no `extern` statics [D]. **Errors:** Using `static mut` or omitting `const_eval = True` [D]. **Pitfalls:** Declaring `static mut` instead of `Mutex` or atomics [D]. **Provenance:** `[G]` (`B5.1`), `[D]` (`B3`, `B6`, `B8`), `[E]`. **Examples:**
    

```rattle
// [constructed — untested] Negative: static mut is unsupported
// static mut COUNT: usize = 0;
```

**ID:** `RLS-4.16`

**Construct:** Extern Crate and Extern ABI Items (`extern`)

**Syntax:** `'extern' 'crate' Identifier [ 'as' Identifier ] ';'` | `'extern' StringLiteral 'fn' ...` | `'extern' StringLiteral '{' { item } '}'` [G].

**Static rules:** `extern "system"`, `#[link]`, and statics inside `extern` blocks are unsupported; `extern "Rattle"` and `extern "C"` are accepted (exact `extern "Rattle"` verdict linkage rules are `[?]`, Chapter 24, U-09) [G] [D] [?].

**Dynamic rules:** Uses System V x86-64 psABI or Rattle ABI; joined via `rattle_exports`/`rattle_join` for C images (`RLS-14.6`) [E: uploaded:02_repo_bundle_all_markdown_documents.txt, 2026-12-19].

**Obligations:** Every foreign function's contract becomes an unproved AXIOM listed in `NAME.verdict.axioms`; programs with foreign code verify ONLY down to MIR [D] [E: github.com/anthropics/rattle/blob/main/rattle/docs/THREAT_MODEL.md, 2026-12-19].

**Contract view:** Raw-pointer foreign imports without `requires*`/`ensures*` assert the foreign code NEVER touches pointed-to memory (`RLS-14.4`) [E: uploaded:02_repo_bundle_all_markdown_documents.txt, 2026-12-19].

**Differences:** Foreign contracts act as explicit printed axioms; no `#[link]` [D].

**Errors:** Unverified foreign callbacks require `proved = False` [D].

**Pitfalls:** Omitting `requires*` on a foreign C function like `memset` [E: uploaded:02_repo_bundle_all_markdown_documents.txt, 2026-12-19].

**Provenance:** `[G]` (`B5.1`), `[D]` (`B6`, `B12`), `[E]`, `[?]`.

**Examples:**

  

```rattle
// [constructed — untested] Positive: extern crate declaration
extern crate core;
```

**ID:** `RLS-4.17`

**Construct:** Ghost Import Item (`ghost { ... };`)

**Syntax:** `'ghost' '{' antt '}' ';'` [G] [D].

**Static rules:**

  

1. MUST contain exactly one `from M use a, b as c, ◌+◌` or `use Path as alias` using whole module paths (no globs `*`, no nested groups) [D].
    
2. MUST NOT shadow any name already in scope (including `RattleGenerated.Prelude`) [D].
    
3. MUST NOT import library-like names (`text`, `native`, `std`) without renaming (`as`), and MUST NOT bind `result`, `self`, `Self`, `io`, or `tt` [D].
    
4. Imported names MUST be either a single word or purely symbolic [D].
    
5. Forbidden in `.rs` files [D]. **Dynamic rules:** Erased completely at runtime [D]. **Obligations:** None [D]. **Contract view:** Brings specified AnTT names into scope for clauses in that `.rt` file [D]. **Differences:** Rattle-specific bridge into AnTT modules [G] [D]. **Errors:** Shadowing a prelude name or importing `native` unrenamed is rejected [D]. **Pitfalls:** Writing two `from` statements inside one `ghost { ... };` block, or writing `from M use *` [D]. **Provenance:** `[G]` (`B5.1`), `[D]` (`B8`). **Examples:**
    

```rattle
// [from-seed] Positive
ghost { from native.List use get_elem? as item_at };

// [constructed — untested] Negative: glob import forbidden in ghost block
// ghost { from native.List use * };
```

**ID:** `RLS-4.18`

**Construct:** Ghost Member Item (`ghost ident ...;`)

**Syntax:** `'ghost' Identifier [ ':' '{' antt '}' ] [ '=' '{' antt '}' ] ';'` [G] [D].

**Static rules:**

  

1. In `trait` blocks, declares an abstract ghost type/value (`ghost value: { Self → ℕ };`) or default ghost value [G] [D].
    
2. In `impl` blocks (including `impl Model` and `unsafe impl Owns`), defines the ghost member (`ghost Value = { ℕ };`, `ghost value = { λ it. it.rank };`) [G] [D].
    
3. A `macro_rules!` macro MUST NOT add a ghost member to its caller's `impl` [D]. **Dynamic rules:** Completely erased at runtime [D]. **Obligations:** Typechecked in AnTT; `ghost facts` generates `X-facts-by_hand`; `ghost agrees` generates `X-agrees` [D] [E: github.com/anthropics/rattle/blob/main/rattle/docs/BY_HAND.md, 2026-12-19]. **Contract view:** Exposed via `T-Trait.member` or `Self-Trait.member` [D]. **Differences:** Rattle-specific specification abstraction mechanism [G] [D]. **Errors:** Missing semicolon `;` after `}` [G]. **Pitfalls:** Forgetting the trailing `;` on `ghost Value = { ℕ };` [G] [D]. **Provenance:** `[G]` (`B5.1`), `[D]` (`B8`), `[E]`. **Examples:**
    

```rattle
// [from-seed] Positive
impl Model for Even {
    ghost Value = { ℕ };
    ghost Even = { λ n. n };
}
```

### 4.4.7 Item Modifiers and Patterns

**ID:** `RLS-4.19`

**Construct:** Item Modifiers (`final`, `const`, `async`, `unsafe`, `safe`, `asm`)

**Syntax:** `modifiers := [ 'final' ] [ 'const' ] [ 'async' ] [ 'unsafe' ] [ 'safe' | 'asm' ]` (`const` parsed as modifier only before `async|unsafe|extern|fn`; `safe` only before `fn|static`; `asm` only before `fn`) [G].

**Static rules:**

  

1. Modifiers MUST appear in the exact grammar order above [G].
    
2. `final` applies to trait methods (prevents overriding and avoids per-impl re-verification) [D].
    
3. `asm` declares a verified inline-assembly function (`RLS-14.2`) [G] [D].
    
4. `safe` marks safe declarations inside `extern` blocks (consistent with Rust 2024 `unsafe extern`) `[I]` [G] [I]. **Dynamic rules:** `async` transforms body into a state-machine `Future`; `asm` emits proved machine code in proved builds and runs reference body in unproved builds (`RLS-14.2`) [D] [E: github.com/anthropics/rattle/blob/main/skills/rattle/references/large.md, 2026-12-19]. **Obligations:** `unsafe` shifts proof responsibility to `BY_HAND` separation logic; `asm` proves `IsAssembled` [D] [E: github.com/anthropics/rattle/blob/main/rattle/compiler/backend/refinement/DETAILS.md, 2026-12-19]. **Contract view:** `final` shares one verified contract across all impls [D]. **Differences:** Adds `final` and `asm` item modifiers [G] [D]. **Errors:** Out-of-order modifiers (e.g., `unsafe async fn`) are syntax errors [G]. **Pitfalls:** Writing `unsafe const fn` instead of `const unsafe fn` [G]. **Provenance:** `[G]` (`B5.1`), `[D]` (`B6`), `[E]`, `[I]`. **Examples:**
    

```rattle
// [constructed — untested] Positive: valid modifier ordering
pub const unsafe fn raw_id(x: u8) -> u8 { x }
```

**ID:** `RLS-4.20`

**Construct:** Patterns (`pat`)

**Syntax:** `_` | `..` | `[ 'ref' ] [ 'pin' ] [ 'mut' \| 'const' ] Identifier [ '@' pat ]` | `[ '-' ] Literal` | `a..b` / `a..=b` / `..b` / `a..` | `'&' [ 'mut' ] pat` | tuple `(...)` | slice `[...]` | or-pattern `[ '\|' ] p1 '\|' p2` | path | variant `P(...)` | struct `P { field: pat, field, ref x, .. }` (field names may be numbers) | macro pattern [G].

**Static rules:**

  

1. In executable Rattle code, a lone identifier binds a variable UNLESS it resolves to a unit struct/variant/constant item [G].
    
2. **CRITICAL:** Inside a contract clause (AnTT), an identifier in a pattern ALWAYS binds a fresh variable unless it is an imported AnTT constructor (`RLS-15.17`) [G] [D].
    
3. In a linear struct destructuring, naming every linear field consumes the value; `_` drops its field and therefore requires `Drop` [D].
    
4. In Rust dialect, `resetting_patterns` is enabled; in macros with `|` after `$p:pat`, patterns stop at `|` [D] [E: uploaded:02_repo_bundle_all_markdown_documents.txt, 2026-12-19]. **Dynamic rules:** Compiles to Maranget decision trees (`compiler/elaborate`) [E: github.com/anthropics/rattle/blob/main/rattle/RELATED_WORK.md, 2026-12-19]. **Obligations:** Exhaustiveness checked statically; each `match` arm introduces `in-<Variant>` facts [E: uploaded:01_repo_bundle_all_markdown_documents.txt, 2026-12-19]. **Contract view:** Destructured bindings link to field values in `known` [E: uploaded:01_repo_bundle_all_markdown_documents.txt, 2026-12-19]. **Differences:** Supports `pin` binding modifier (`let pin x`); linear fields cannot be discarded with `_` [G] [D]. **Errors:** Discarding linear payload via `_` triggers `"a value that can't be dropped is lost here"` [E: github.com/anthropics/rattle/blob/main/skills/rattle/references/errors.md, 2026-12-19]. **Pitfalls:** Using `_` on a linear enum field inside an `unreachable!()` arm [D]. **Provenance:** `[G]` (`B5.4`), `[D]` (`B6`, `B7`, `B8`), `[E]`. **Examples:**
    

```rattle
// [from-external] Positive: slice/array rest pattern (rattle/tests/language/proved/src/main.rt)
let [first, .., last] = all;
```

### 4.4.8 Built-In Attributes Summary Catalogue

**RLS-4.21.** Confirmed built-in attributes are catalogued below (the exhaustive internal table from `Names/Attributes.antt` is `[?]`, Chapter 24, U-05) [G] [D] [E] [?]:

  

|**Attribute**|**Target(s)**|**Status / Semantics**|**Provenance**|
|---|---|---|---|
|`#[total]`, `#![total]`, `#![total(derives)]`|fn, crate|No panic + terminates on fair run; `derives` exempts author/macro bodies|[D]|
|`#[never_panics]`, `#![never_panics]`|fn, crate|Never panics (modulo generic bounds unless `panics_only_if { ⊥ }`)|[D]|
|`#[partial]`|fn, `main`, `#[test]`, type|Opts out of crate-wide `#![total]`|[D] [E: github.com/anthropics/rattle/blob/main/skills/rattle/references/errors.md, 2026-12-19]|
|`#[unconfined]`|fn, impl method, `main`|Permits exit and arbitrary IO; prevents `ensures`/`#[total]` on `main`|[D]|
|`#![targets("x86_64-linux")]`|crate root|Fixes 64-bit `usize` in proofs (`RLS-5.7`)|[D]|
|`#![dialect(Rust)]`, `#![dialect(Rattle)]`|`.rt` module|Toggles Rust compatibility dialect (`RLS-19.1`)|[D]|
|`#[derive(...)]`, `#[derive_where(Drop)]`|struct, enum|Confirmed derives: `Drop`, `Clone`, `Copy`, `Default`, `Debug`, `PartialEq`, `Eq`, `PartialOrd`, `Ord`, `Hash`|[D] [E: uploaded:06_repo_bundle_standard_library_sources_and_contr.txt, 2026-12-19]|
|`#[str_form]`, `#[slice_form]`, `#[dyn_form]`, `#[tail_ref_form]`, `#[tail_form]`, `#[sized_form]`, `#[ref_form]`, `#[form_in]`|type|Sized-struct desugaring for `str`, `[T]`, `dyn Trait` (`RLS-6.11`)|[D]|
|`#[keyed_by(...)]`|struct/type|Ties invariant to bound members (e.g., `Ord`, `Hash`) (`RLS-15.22`)|[D]|
|`#[default_in_dyn]` (`PROVISIONAL`)|trait|Provides default members in every `dyn` (`RLS-9.10`)|[D]|
|`#[may_dangle]`|generic param|Dropck dangle permission (`RLS-8.5`)|[D]|
|`#[track_caller]`|fn|Adds hidden trailing caller-location parameter (`_` in raw `spec` lambdas)|[D]|
|`#[macro_derive(attributes(...))]`|macro|Registers helper attributes for macro derives (`RLS-20.1`)|[D] [E: uploaded:02_repo_bundle_all_markdown_documents.txt, 2026-12-19]|
|`#[test]`|fn|Test function verified by `bazel build` and executed by `bazel test` / `NAME.tests.dev`|[D]|
|`#[cfg(...)]`, `#[cfg_attr(...)]`|items/stmts|Full `cfg` in `.rs`; ONLY `#[cfg(test)]` in `.rt`|[D]|
|`#[global_allocator]`|static|Declares program/library allocator (`Global`); required for FFI libraries using `std`|[D] [E: uploaded:02_repo_bundle_all_markdown_documents.txt, 2026-12-19]|
|`#[inline]`, `#[inline(always)]`, `#[inline(never)]`|fn|Inlining control (`#[inline(always)]` removes call overhead for small helpers)|[E: uploaded:05_repo_bundle_standard_library_sources_and_contr.txt, 2026-12-19]|
|`#[lang = "..."]`|library items|Compiler lang items (e.g., `"prelude"`, `"model"`)|[E: uploaded:09_repo_bundle_other_tests_prover_library_runn.txt, 2026-12-19]|
|`#[repr(...)]`|struct, enum|`repr(packed)`, `repr(C)` on enums, and 128-bit enum `repr` are UNSUPPORTED|[D]|
|`#[allow(...)]` (hints)|items, stmts, params, arms|Dropped semantically; triggers parser Bug #1 before char/string/byte literal (`RLS-4.6`)|[D] [E: modulovalue.com/blog/bugs-in-a-verified-parser/, 2026-12-19]|
|`#[macro_use]`, `#[path = "..."]`, `#[doc = "..."]`|mod, items|Macro import scoping, module file path in `.rs`, doc attributes|[E: uploaded:02_repo_bundle_all_markdown_documents.txt, 2026-12-19]|

## 4.5 Abstract Syntax Tree Sorts and Constructors (`Ast.antt`)

**RLS-4.22.** `compiler/syntax/specs/Ast.antt` defines 24 sorts plus `many` and `maybe` wrappers. Every constructor and every field list explicitly documented in `[G]` is reproduced verbatim below (constructors whose field lists are omitted in `[G]` carry `[?]`) [G] [?]:

  

|**Sort**|**Constructors and Documented Fields (Exact Order)**|**Provenance**|
|---|---|---|
|`path`|`plain_path(segments)`, `qualified_path(ty, trait?, segments)`|[G]|
|`segment`|`plain_segment(name, arguments)`, `fn_segment(name, inputs, output?)`, `level_fn_segment(name, levels, inputs, output?)`|[G]|
|`argument`|`type_argument` `[?]`, `lifetime_argument` `[?]`, `literal_argument` `[?]`, `const_argument(expr)`, `associated_type(name, ty)`, `generic_associated_type(left, ty)`, `associated_bound(left, bounds)`|[G] [?]|
|`type`|`named_type` `[?]`, `never_type` `[?]`, `inferred_type` `[?]`, `reference_type(lifetime?, access{is_pinned,is_mutable}, target)`, `pointer_type(is_mutable, target)`, `slice_type` `[?]`, `array_type(element, count)`, `tuple_type` `[?]`, `fn_type(lifetimes, is_unsafe, abi?, levels, inputs, output?)`, `dyn_type(bounds)`, `impl_type(bounds)`, `macro_type` `[?]`|[G] [?]|
|`bound`|`lifetime_bound` `[?]`, `use_bound(captures)`, `trait_bound(is_optional, lifetimes, name)`|[G] [?]|
|`pat`|`wildcard` `[?]`, `rest_pattern` `[?]`, `path_pattern` `[?]`, `binding(by_reference, access, name)`, `at_pattern` `[?]`, `literal_pattern(is_negative, token)`, `range_pattern` `[?]`, `reference_pattern` `[?]`, `tuple_pattern` `[?]`, `slice_pattern` `[?]`, `or_pattern` `[?]`, `variant_pattern` `[?]`, `struct_pattern(name, fields, has_rest)`, `macro_pattern` `[?]`|[G] [?]|
|`field_pat`|`field_pattern(name, value)`|[G]|
|`expr`|`literal` `[?]`, `named` `[?]`, `unary(operator, operand)`, `borrow(access, place)`, `raw_borrow` `[?]`, `binary(left, operator, right)`, `range` `[?]`, `cast` `[?]`, `call` `[?]`, `method_call` `[?]`, `field` `[?]`, `index` `[?]`, `try` `[?]`, `await` `[?]`, `struct` `[?]`, `tuple` `[?]`, `array` `[?]`, `repeat` `[?]`, `closure(is_move, parameters, result?, clauses, body)`, `macro` `[?]`, `ghost_macro(name, text)`, `let_test` `[?]`, `return` `[?]`, `break` `[?]`, `continue` `[?]`, `block` `[?]`, `labeled` `[?]`, `unsafe` `[?]`, `const_block` `[?]`, `async(is_move, clauses, body)`, `async_closure` `[?]`, `do_finally(body, cleanup)`, `if_else` `[?]`, `match` `[?]`, `loop` `[?]`, `while` `[?]`, `for` `[?]`|[G] [?]|
|`field_expr`|`field_value` `[?]`|[G] [?]|
|`arm`|`match_arm(left, guard?, body)`|[G]|
|`parameter`|`pattern_parameter(left, ty?)`, `receiver(lifetime?, access, name)`|[G]|
|`clause`|`contract_clause(keyword, has_star, name?, text)`|[G]|
|`statement`|`evaluate(expr, has_semicolon)`, `let_statement(left, ty?, value?, otherwise?)`, `item_statement` `[?]`|[G] [?]|
|`generic`|`lifetime_parameter` `[?]`, `type_parameter(.., default?)`, `const_parameter(.., default?)`, `level_parameter` `[?]`|[G] [?]|
|`predicate`|`level_bound(name, least)`, `logic_level(name)`, `bounded(lifetimes, subject, bounds)`|[G]|
|`declaration`|`impl_item(generics, polarity?, trait?, self_type, name?, predicates, members)`, `inner_attribute` `[?]`, `function_item(abi?, name, generics, parameters, result?, predicates, clauses, body?)`, `struct_item` `[?]`, `enum_item` `[?]`, `trait_item(name, generics, supertraits, predicates, members)`, `type_alias` `[?]`, `const_item` `[?]`, `static_item` `[?]`, `module_item` `[?]`, `extern_crate` `[?]`, `extern_block` `[?]`, `ghost_item(name, ty?, value?)`, `ghost_use(text)`, `use_item` `[?]`, `macro_rules` `[?]`, `macro_item` `[?]`|[G] [?]|
|`fields`|`no_fields` `[?]`, `tuple_fields` `[?]`, `named_fields` `[?]`|[G] [?]|
|`field_def`|`real_field(attributes, visibility, is_pinned, name?, ty)`, `ghost_field(attributes, visibility, name, ty-text)`|[G]|
|`variant`|`variant_named(attributes, name, parts, discriminant?)`|[G]|
|`import`|`import_all` `[?]`, `import_name(name, alias?)`, `import_within` `[?]`, `import_group` `[?]`|[G] [?]|
|`item`|`declared(attributes, visibility, modifiers{is_final,is_const,is_async,is_unsafe,word?}, declaration)`, `malformed` `[?]`|[G] [?]|
|`qualifier`, `attribute`, `visibility`|Sorts exist in `Ast.antt`; constructor names `[?]`|[G] [?]|

# 5. Name Resolution, Modules, Crates, Visibility, and Targets

## 5.1 Crate Roots and Naming Rules

**RLS-5.1.** Every crate root MUST be `src/main.rt` (`rattle_binary`) or `src/lib.rt` (`rattle_library`), or `src/main.rs` / `src/lib.rs` for Rust-dialect crates [D].

  

**RLS-5.2.** The crate name is the Bazel target name up to the first `.` character (e.g., `app.o3` has crate name `app`); it MUST be an ASCII identifier and MUST NOT be a keyword [D].

  

**RLS-5.3.** Two crates in the same program MUST NOT share the same crate name (`rules.bzl` `TODO(crate-ids)`) [E: uploaded:09_repo_bundle_other_tests_prover_library_runn.txt, 2026-12-19]. User crates MUST NOT be named `alloc`, `os`, `access`, `heap`, or `global` [D].

  

**RLS-5.4.** When the crate root ends in `.rs`, `core` and `alloc` resolve to `std`, and the crate defaults to unconfined (`unconfined_by_default`) [D].

  

## 5.2 Module Declarations (`mod`) and File Lookup

**ID:** `RLS-5.5`

**Construct:** Module Declaration (`mod`)

**Syntax:** `'mod' Identifier ( ';' | '{' { item } '}' )` [G].

**Static rules:**

  

1. Out-of-line `mod name;` looks up `name.rt`, `name.rs`, or `name/mod.rs` (whether `name/mod.rt` is also checked is `[?]`); if two matching files exist simultaneously, the compiler MUST reject the crate [D] [?].
    
2. Submodules inherit the parent module's dialect unless overridden by `#![dialect(Rattle)]` / `#![dialect(Rust)]` or by a `.rs` filename [D].
    
3. A macro MAY expand to `mod name;` ONLY from a `.rs` call site, and `name` and any `#[path]` MUST come verbatim from the call arguments and remain inside the crate root directory [D] [E: uploaded:02_repo_bundle_all_markdown_documents.txt, 2026-12-19]. **Dynamic rules:** Compile-time namespacing only [I: module resolution]. **Obligations:** Items in module `m` appear in `Rattle.CRATE.types` as `m-T` and prefix goal names with `m-` [D] [E: github.com/anthropics/rattle/blob/main/skills/rattle/references/errors.md, 2026-12-19]. **Contract view:** `types.m-E` in clauses; `specs/Allows.antt` paths use `::` with `""` for crate root [D] [E: github.com/anthropics/rattle/blob/main/skills/rattle/references/errors.md, 2026-12-19]. **Differences:** Dual `.rt`/`.rs` lookup with collision error; macro `mod name;` restricted to `.rs` [D]. **Errors:** Colliding `foo.rt` and `foo.rs` files trigger a compile error [D]. **Pitfalls:** Creating `specs/Sub/A.antt` without a sibling `specs/Sub.antt` containing `pub mod A` (note: `proofs/Invariants.antt` needs no `pub mod` line) [D]. **Provenance:** `[G]` (`B5.1`), `[D]` (`B3`, `B7`, `B8`), `[E]`, `[?]`, `[I]`. **Examples:**
    

```rattle
// [from-external] Positive (rattle/tests/programs/by_hand/scan/src/lib.rt)
#[cfg(test)]
mod tests;
```

## 5.3 Visibility, `use` Trees, and Preludes

**ID:** `RLS-5.6`

**Construct:** Visibility and `use` Imports

**Syntax:**

  

- `visibility := ε | 'pub' | 'pub' '(' ( 'crate' | 'self' | 'super' | 'in' path ) ')'` [G].
    
- `'use' import ';'` where `import := '*' | '{' import { ',' import } [ ',' ] '}' | [ '::' ] Identifier '::' import | Identifier [ 'as' ( Identifier | '_' ) ]` [G]. **Static rules:**
    

1. Declarations are module-private by default; plain Rattle disables `private_in_interfaces` [D] [I: Rust visibility model in B5.1 and B7].
    
2. Private fields hide struct invariants and internal representation from external crates, generating hidden-part instances (`string-String-read-Hidden`) [D] [E: github.com/anthropics/rattle/blob/main/skills/rattle/references/errors.md, 2026-12-19].
    
3. Executable code uses `#[lang = "prelude"]` modules (`core::prelude`); contract clauses automatically open `RattleGenerated.Prelude` [D] [E: uploaded:09_repo_bundle_other_tests_prover_library_runn.txt, 2026-12-19]. **Dynamic rules:** Compile-time resolution only [I: static name binding]. **Obligations:** None directly [I: static resolution]. **Contract view:** `use` imports Rattle items only; contract AnTT names MUST be imported via `ghost { ... };` (`RLS-4.17`) [D]. **Differences:** Strictly separated Rattle (`use`) and AnTT (`ghost { from ... }`) import namespaces [D]. **Errors:** Importing `pub mod Sizes` in `specs/Lib.antt` does NOT export `Sizes` to clauses—export via `pub from Sizes use *` or `pub use Rattle.CRATE.specs.Sizes as sizes` [E: github.com/anthropics/rattle/blob/main/skills/rattle/references/errors.md, 2026-12-19]. **Pitfalls:** Naming a parameter `specs`, `types`, or `contracts`, which hides those contract modules inside clauses [D]. **Provenance:** `[G]` (`B5.1`), `[D]` (`B7`, `B8`), `[E]`, `[I]`. **Examples:**
    

```rattle
// [from-seed] Positive
use std::marker::Model;
```

## 5.4 Target Declaration (`#![targets(...)]`)

**ID:** `RLS-5.7`

**Construct:** Crate Target Attribute (`#![targets(...)]`)

**Syntax:** `'#' '!' '[' 'targets' '(' StringLiteral { ',' StringLiteral } ')' ']'` [D] [I: B5.1 attribute syntax + B13 example].

**Static rules:**

  

1. MUST appear as an inner attribute at the crate root (`src/lib.rt` or `src/main.rt`) [D].
    
2. Without `#![targets("x86_64-linux")]`, every proof goal MUST hold for a 32-bit `usize` as well as 64-bit (`2^32 ≤ address_space t`) [D] [E: uploaded:04_repo_bundle_verified_examples_exprc_zlib_ro.txt, 2026-12-19]. **Dynamic rules:** Does not alter the compiled target (always x86-64 Linux) [D]. **Obligations:** Fixes `ThisTarget` / `usize_bits` to 64 bits so `usize` arithmetic and `u64 as usize` casts become provable [D] [E: github.com/anthropics/rattle/blob/main/skills/rattle/SKILL.md, 2026-12-19]. **Contract view:** Instantiates `⦃this_target : ThisTarget⦄` [D]. **Differences:** Replaces Rust's `#[cfg(target_pointer_width = "64")]` for proof-level pointer width [D]. **Errors:** Unprovable `usize` overflow/cast goals when omitted [D]. **Pitfalls:** Forgetting `#![targets("x86_64-linux")]` on crates doing `usize` indexing or `u64 as usize` [D]. **Provenance:** `[D]` (`B6`, `B13`, `B14`), `[E]`, `[I]`. **Examples:**
    

```rattle
// [from-seed] Positive
#![targets("x86_64-linux")]
```

# 6. Types

## 6.1 Primitive Scalar Types

### 6.1.1 Unsigned Integers (`u8`, `u16`, `u32`, `u64`, `u128`, `usize`)

**ID:** `RLS-6.1`

**Construct:** Unsigned Integer Types

**Syntax:** `u8 | u16 | u32 | u64 | u128 | usize` [G] [D].

**Static rules:** Implement `Copy` and `Drop`; `usize` width in proofs defaults to 32-bit-safe unless `#![targets("x86_64-linux")]` is declared (`RLS-5.7`) [D].

**Dynamic rules:** Standard unsigned machine integers; operators are unchecked at runtime in plain Rattle [D].

**Obligations:** Arithmetic, division, shifts, and narrowing casts emit proof goals (`RLS-10.1`) [D].

**Contract view:** Modeled as native `ℕ` (`Prim.Native.Nat.ℕ`); subtraction truncates at 0 (`a - b = 0` when `a ≤ b`) and `n / 0 ≡ 0` [D] [E: github.com/anthropics/rattle/blob/main/skills/rattle/SKILL.md, 2026-12-19].

**Differences:** No runtime overflow checks in plain Rattle [D].

**Errors:** Untyped `let mut i = 0;` may infer `i32` (`ℤ`), failing clauses expecting `ℕ` [E: github.com/anthropics/rattle/blob/main/skills/rattle/references/errors.md, 2026-12-19].

**Pitfalls:** Writing `a - b < c` in a clause without ensuring `b ≤ a` [E: github.com/anthropics/rattle/blob/main/skills/rattle/references/errors.md, 2026-12-19].

**Provenance:** `[G]` (`B5.3`), `[D]` (`B6`, `B8`), `[E]`.

**Examples:**

  

```rattle
// [from-seed] Positive
pub fn max(x: u8, y: u8) -> u8 ensures { result ≡ specs.larger x y } { if x < y { y } else { x } }
```

### 6.1.2 Signed Integers (`i8`, `i16`, `i32`, `i64`, `i128`, `isize`)

**ID:** `RLS-6.2`

**Construct:** Signed Integer Types

**Syntax:** `i8 | i16 | i32 | i64 | i128 | isize` [G] [D].

**Static rules:** Implement `Copy` and `Drop`; clauses MUST use signed `ℤ` operators [D].

**Dynamic rules:** Two's-complement machine integers; unchecked in plain Rattle [D].

**Obligations:** Overflow on `+`, `-`, `*`, unary `-` (`MIN` overflows), `/`, `%` (`MIN / -1` overflows and divisor `!= 0`), shifts [D].

**Contract view:** Modeled as `ℤ` (`RattleIntegers.Integer` with constructors `pos n`, `negsuc n`); use `◌+ℤ◌`, `◌-ℤ◌`, `◌*ℤ◌`, `◌<ℤ◌`, `◌≤ℤ◌` (e.g., `-5` is `pos 0 -ℤ pos 5` or `negsuc 4`) [D] [E: uploaded:03_repo_bundle_language_tests_programs_first_pr.txt, 2026-12-19].

**Differences:** Separate `ℤ` operators required in AnTT clauses [D].

**Errors:** `"expected type ℕ, but this has type ℤ"` when using `<` or `+` on `i32` in clauses [E: github.com/anthropics/rattle/blob/main/skills/rattle/references/errors.md, 2026-12-19].

**Pitfalls:** Writing `x < 100` instead of `x <ℤ pos 100` for `x: i32` [D].

**Provenance:** `[G]` (`B5.3`), `[D]` (`B8`), `[E]`.

**Examples:**

  

```rattle
// [constructed — untested] Positive
#[total]
pub fn inc_i32(x: i32) -> i32
    requires { x <ℤ pos 100 }
    ensures { result ≡ x +ℤ pos 1 }
{
    x + 1
}

// [constructed — untested] Negative: ℕ operator on i32
// pub fn bad_i32(x: i32) -> i32 requires { x < 100 } { x + 1 }
```

### 6.1.3 Floating-Point Types (`f32`, `f64`) and `MaybeNan`

**ID:** `RLS-6.3`

**Construct:** `f32`, `f64`, and `std::num::MaybeNan<T>`

**Syntax:** `f32` | `f64` | `std::num::MaybeNan<f64>` | `std::num::MaybeNan<f32>` [D].

**Static rules:**

  

1. `f32` and `f64` are `Copy` and `Drop` [I: scalar primitive copyability].
    
2. `MaybeNan::new` constructs `MaybeNan<f64>`; `MaybeNan::<f32>::new` constructs `MaybeNan<f32>` [D].
    
3. Unsuffixed float literals adapt to `MaybeNan` on the RHS (`m * 2.0` works; `2.0 * m` does NOT) [D]. **Dynamic rules:** IEEE 754-2019 semantics (Rust RFC 3514: NaN payload bits modeled as nondeterministic choice) [E: github.com/anthropics/rattle/blob/main/rattle/RELATED_WORK.md, 2026-12-19]. **Obligations:** Arithmetic operators on `f32`/`f64` and `f64::sqrt` require proving the result is NOT NaN (`not_nan_*`); `MaybeNan`, `Simd`, `mul_add`, `hypot`, iterator `sum`, and generic `Add` MAY produce NaN without goals [D] [E: github.com/anthropics/rattle/blob/main/skills/rattle/references/errors.md, 2026-12-19]. **Contract view:** Modeled as `Float`; `auto` does NOT prove even `a * 2.0`, so float proofs use `RattleFloats` (`Solve.Real`/`Solve.Rat`) [D] [E: uploaded:07_repo_bundle_logic_mir_semantics_program_logi.txt, 2026-12-19]. **Differences:** Plain `f32`/`f64` forbids NaN results statically; saturating float→int cast uses `num::casts::FloatCast` [D]. **Errors:** Open `not_nan_mul-result` when multiplying unconstrained `f64` parameters [E: github.com/anthropics/rattle/blob/main/skills/rattle/references/errors.md, 2026-12-19]. **Pitfalls:** Writing `2.0 * m` with `MaybeNan`, or expecting `auto` to discharge float goals [D]. **Provenance:** `[D]` (`B6`, `B8`), `[E]`, `[I]`. **Examples:**
    

```rattle
// [constructed — untested] Positive
use std::num::MaybeNan;
pub fn scale_any(x: f64) -> MaybeNan<f64> {
    MaybeNan::new(x) * 2.0
}

// [constructed — untested] Negative: literal on left does not coerce to MaybeNan
// pub fn bad_scale(m: MaybeNan<f64>) -> MaybeNan<f64> { 2.0 * m }
```

### 6.1.4 Boolean (`bool`) and Character (`char`)

**ID:** `RLS-6.4`

**Construct:** `bool` and `char`

**Syntax:** `bool` | `char` [G] [D].

**Static rules:** Implement `Copy` and `Drop` [I: scalar primitives].

**Dynamic rules:** `bool` is 0 or 1; `char` is a Unicode scalar value [E: uploaded:09_repo_bundle_other_tests_prover_library_runn.txt, 2026-12-19].

**Obligations:** Slicing `&str` requires UTF-8 char boundaries [D].

**Contract view:** `bool` maps to AnTT data type `Bool` (`true`/`false`), NOT a proposition (`Type 0`)—clauses MUST write `b ≡ true` or `result ≡ ltb a 3`; `char` maps to `ℕ` [D] [E: github.com/anthropics/rattle/blob/main/skills/rattle/references/errors.md, 2026-12-19].

**Differences:** `bool` cannot stand bare as a logical proposition in clauses [D].

**Errors:** `"expected type Type ?ℓ0, but this has type Bool"` [E: github.com/anthropics/rattle/blob/main/skills/rattle/references/errors.md, 2026-12-19].

**Pitfalls:** Writing `requires { flag }` instead of `requires { flag ≡ true }` [D].

**Provenance:** `[G]`, `[D]` (`B8`), `[E]`, `[I]`.

**Examples:**

  

```rattle
// [constructed — untested] Positive
#[total]
pub fn is_small(a: u8) -> bool ensures { result ≡ ltb a 3 } { a < 3 }
```

## 6.2 Reference, Pointer, Compound, and Callable Types

### 6.2.1 References (`&`, `&mut`, `&pin mut`, `&pin const`)

**ID:** `RLS-6.5`

**Construct:** Reference Types

**Syntax:** `'&' [ LIFETIME ] ( 'pin' ( 'mut' | 'const' ) | [ 'mut' | 'const' ] ) type` [G].

**Static rules:**

  

1. Every reference implements `Drop` (`&T` is `Copy`; `&mut T` and `&pin mut T` are affine) [D].
    
2. After `&`, `pin` MUST be followed immediately by `const` or `mut` [G].
    
3. `Pin<&mut T>` aliases `&pin mut T`; `Pin<Box<T>>` aliases `PinBox<T>` [D]. **Dynamic rules:** One-word machine pointer (two-word library struct for `&[T]`, `&str`, `&dyn Trait`) [D]. **Obligations:** Verified via Polonius-generated proofs for safe code; raw-pointer conversions require `BY_HAND` separation logic [D] [E: github.com/anthropics/rattle/blob/main/rattle/docs/BY_HAND.md, 2026-12-19]. **Contract view:** `x: &T` is `x.now` (`RefValue T`) in clauses/invariants and bare `now.x` in measures; `x: &mut T` is `x.old` (entry / current in invariant) and `x.new` (prophecy when borrow ends); `&mut [T]` guarantees `length x.old ≡ length x.new` [D] [E: github.com/anthropics/rattle/blob/main/skills/rattle/SKILL.md, 2026-12-19]. **Differences:** First-class `&pin mut`/`&pin const`; `&[T]` and `&str` are library structs [G] [D]. **Errors:** Omitting `.now` yields `"RefValue (...) (found)"` [E: github.com/anthropics/rattle/blob/main/skills/rattle/references/errors.md, 2026-12-19]. **Pitfalls:** Writing `now.v.new` for current value in a loop invariant instead of `now.v.old`, or adding `.now` inside a loop measure [E: github.com/anthropics/rattle/blob/main/skills/rattle/references/errors.md, 2026-12-19]. **Provenance:** `[G]` (`B5.3`), `[D]` (`B6`, `B8`), `[E]`. **Examples:**
    

```rattle
// [from-seed] Positive
pub fn push(&mut self, value: T)
    ensures { self.new ≡ self.old ++ [ value ] }
```

### 6.2.2 Raw Pointers (`*const T`, `*mut T`)

**ID:** `RLS-6.6`

**Construct:** Raw Pointer Types

**Syntax:** `'*' ( 'const' | 'mut' ) type` [G].

**Static rules:** Creating raw pointers (`&raw const e`, `&raw mut e`, `as *const T`) is safe; dereferencing requires `unsafe` [G] [D].

**Dynamic rules:** Address + MIR provenance (MiniRust/VIP exposed provenance) [E: github.com/anthropics/rattle/blob/main/rattle/RELATED_WORK.md, 2026-12-19].

**Obligations:** Dereferencing requires handwritten separation-logic proofs (`BY_HAND.md`) [D] [E: github.com/anthropics/rattle/blob/main/rattle/docs/BY_HAND.md, 2026-12-19].

**Contract view:** Opaque unless coupled with `requires*`/`ensures*` or `unsafe impl Owns` [E: github.com/anthropics/rattle/blob/main/rattle/docs/BY_HAND.md, 2026-12-19].

**Differences:** Raw pointer dereferences are machine-checked, never blindly trusted [D].

**Errors:** Dereferencing without `f-by_hand` fails proof generation [E: github.com/anthropics/rattle/blob/main/rattle/docs/BY_HAND.md, 2026-12-19].

**Pitfalls:** Passing raw pointers to FFI without `requires*` (`RLS-14.4`) [E: uploaded:02_repo_bundle_all_markdown_documents.txt, 2026-12-19].

**Provenance:** `[G]` (`B5.3`), `[D]` (`B6`, `B9`), `[E]`.

**Examples:**

  

```rattle
// [from-external] Positive (rattle/docs/BY_HAND.md)
pub fn clear(target: &mut u8)
    ensures { target.new ≡ 0 }
{
    unsafe { *(target as *mut u8) = 0 }
}
```

### 6.2.3 Arrays (`[T; N]`), Tuples, Never (`!`), and Inferred (`_`)

**ID:** `RLS-6.7`

**Construct:** Array Type (`[T; N]`)

**Syntax:** `'[' type ';' expr ']'` [G].

**Static rules:** Element type `T` determines linearity (linear if `T` is linear); `N` is a const `usize` expression [G] [I: linear composition from B6].

**Dynamic rules:** Contiguous inline storage of `N` elements [I: standard MIR array layout].

**Obligations:** Indexing `a[i]` requires `i < N` [D].

**Contract view:** Modeled as `List T` of length `N`; element access `get_elem? xs i ≡ Some v`, update `set xs i v` [D].

**Differences:** Modeled identically to `Vec<T>` as `List T` in clauses [D].

**Errors:** Out-of-bounds index leaves `index-requires` open [D].

**Pitfalls:** Expecting fixed-length vector types (`Vec n T`) instead of `List T` in clauses [D].

**Provenance:** `[G]` (`B5.3`), `[D]` (`B6`, `B8`), `[I]`.

**Examples:**

  

```rattle
// [from-external] Positive (rattle/tests/language/proved/src/main.rt)
fn ends(all: [u8; 3]) -> u8 {
    let [first, .., last] = all;
    first & last
}
```

**ID:** `RLS-6.8`

**Construct:** Tuple Types, Unit `()`, Never `!`, and Inferred `_`

**Syntax:** `'(' [ type { ',' type } [ ',' ] ] ')'` | `'!'` | `'_'` [G].

**Static rules:**

  

1. Tuples MAY have ANY arity; every 16 tuple fields count as 1 level toward `max_type_depth` (default 128) [D].
    
2. Tuple field projection `.N` in AnTT clauses works directly for arity 2 to 12 [D]. **Dynamic rules:** Inline product layout; `!` is uninhabited [I: standard layout]. **Obligations:** Linear if any element is linear [I: linear composition]. **Contract view:** Flat AnTT product `A × B × C` with 0-indexed `.0`, `.1`, `.2`; `()` is `Unit {0}` with element `tt` [D] [E: github.com/anthropics/rattle/blob/main/skills/rattle/SKILL.md, 2026-12-19]. **Differences:** Unlimited tuple arity; 0-indexed flat projections in clauses [D]. **Errors:** Generic tuple depth exceeding `max_type_depth` aborts at runtime [D]. **Pitfalls:** Using `.1` for the first field of a pair in AnTT [D]. **Provenance:** `[G]` (`B5.3`), `[D]` (`B6`, `B8`), `[E]`, `[I]`. **Examples:**
    

```rattle
// [constructed — untested] Positive: tuple return projected with .0 and .1
#[total]
pub fn swap_u8(a: u8, b: u8) -> (u8, u8)
    ensures { (result.0 ≡ b) × (result.1 ≡ a) }
{
    (b, a)
}
```

### 6.2.4 Function Pointers (`fn`), Closures, `impl Trait`, and `dyn Trait`

**ID:** `RLS-6.9`

**Construct:** Function Pointer Type (`fn`)

**Syntax:** `[ 'for' '<' lifetimes '>' ] [ 'unsafe' ] [ 'extern' StringLiteral ] 'fn' [ '<' levels '>' ] '(' [ [ Identifier ':' ] type { ',' [ Identifier ':' ] type } [ ',' ] ] ')' [ '->' type ]` [G].

**Static rules:** Supports optional universe-level parameters `<levels>` (`Fn<m>(u8)`) and optional parameter names [G] [D].

**Dynamic rules:** Code pointer [I: standard fn-pointer ABI].

**Obligations:** Total function pointers rely on `step-fn-is_total` / `the-fn-is_total`; plain `fn` pointers carry `Unconditional` implicitly ONLY in the Rust dialect [D].

**Contract view:** Callable contract record; level parameters written all or none [D].

**Differences:** Adds `<levels>` universe parameters on `fn` types [G] [D].

**Errors:** Partial level instantiation in path/type [D].

**Pitfalls:** Assuming an arbitrary `fn` pointer is `#[total]` without totality proof [D].

**Provenance:** `[G]` (`B5.3`), `[D]` (`B7`, `B8`), `[I]`.

**Examples:**

  

```rattle
// [constructed — untested] Positive
pub type Unary = fn(u8) -> u8;
```

**ID:** `RLS-6.10`

**Construct:** Closures, `impl Trait`, and `dyn Trait` Types

**Syntax:** `'impl' bounds` | `'dyn' bounds` [G].

**Static rules:**

  

1. Closures and `dyn Trait` are LINEAR by default—write `impl Fn(...) + Drop` or `Box<dyn Trait + Drop>` when droppable [D] [E: github.com/anthropics/rattle/blob/main/skills/rattle/references/errors.md, 2026-12-19].
    
2. A `dyn` MAY list at most 16 traits including `Drop` [D].
    
3. `dyn Trait` is NOT a standalone type; it MUST sit inside a `#[dyn_form(...)]` wrapper (`Box<dyn Trait>`, `&dyn Trait`) [D].
    
4. `impl Trait` returns on functions with `pin` parameters REQUIRE `use<>` capture bounds [D]. **Dynamic rules:** `Box<dyn Trait>` is a two-word library struct (data + witness table) [D]. **Obligations:** Calling `F: Fn(...)` requires proving `F`'s `requires` unless `F: Unconditional`; `dyn` loses totality unless `CallsEnd`/`CallsNeverPanic`/`DropEnds`/`DropNeverPanics` hold [D] [E: github.com/anthropics/rattle/blob/main/skills/rattle/references/errors.md, 2026-12-19]. **Contract view:** `dyn` bounds are named `dyn-Trait`; `dyn` in a struct field loses its trait's ghost members [D] [E: github.com/anthropics/rattle/blob/main/skills/rattle/references/errors.md, 2026-12-19]. **Differences:** `dyn` is not a DST; `+ Drop` and `+ Unconditional` are explicit in plain Rattle [D]. **Errors:** `"no proof can be generated yet for a dyn whose ghost members nothing gives"` [E: github.com/anthropics/rattle/blob/main/skills/rattle/references/errors.md, 2026-12-19]. **Pitfalls:** Using `dyn Trait` where a generic `<T: Trait>` or enum of impls avoids totality/ghost loss [E: github.com/anthropics/rattle/blob/main/skills/rattle/references/errors.md, 2026-12-19]. **Provenance:** `[G]` (`B5.3`), `[D]` (`B6`, `B8`), `[E]`. **Examples:**
    

```rattle
// [constructed — untested] Positive: droppable unconditional closure parameter
use std::marker::Unconditional;
pub fn apply_zero(f: impl Fn(u8) -> u8 + Drop + Unconditional) -> u8 { f(0) }
```

## 6.3 Sized-Only Type System, `*_form` Attributes, Depth Limits, Rings, and `Unseen`

**RLS-6.11.** Every Rattle type has a known size; `str`, `[T]`, and `dyn Trait` are NOT types [D]. Surface syntax such as `&[T]`, `&str`, and `Box<dyn Trait>` maps to two-word library structs via the `*_form` attributes [D]:

  

|**Attribute**|**Role**|**Permitted in User Crates?**|**Provenance**|
|---|---|---|---|
|`#[str_form(X)]`|Desugars `G<str>` to `X`|Library only|[D]|
|`#[slice_form(X)]`|Desugars `G<[T]>` to `X`|Library only|[D]|
|`#[dyn_form(X)]`|Desugars `G<dyn Trait>` to `X`|Yes|[D]|
|`#[tail_ref_form(X, O)]`|Desugars dynamically-tailed reference form to `X`|Yes|[D]|
|`#[tail_form(X)]`|Desugars dynamically-tailed owned form to `X`|Yes|[D]|
|`#[sized_form(X)]`|Desugars sized form to `X`|Library only|[D]|
|`#[ref_form(X)]`|Desugars reference form to `X`|Library only|[D]|
|`#[form_in(G, X)]`|Declares form `X` within generic `G`|Library only|[D]|

**RLS-6.12.** Type nesting depth defaults to `128` (`--//bazel:max_type_depth` / `--max-type-depth`) [D]. Each `impl` behind a bound counts as 1 level, and each 16 tuple fields count as 1 level [D]. Generic code constructing a type that is too large, self-containing, or deeper than `max_type_depth` aborts at runtime with NO compile-time check [D].

  

**RLS-6.13.** Self- and mutually-recursive algebraic types (through `Box`, `Vec`, `Option`, pairs) lower to AnTT mutual data blocks called **rings** (struct constructor `make`, generated types `Node-list`, `Node-option`, `Json-Object-pair`, views `Node-list-view`/`-back`), bounded by `limits::MAX_RING_SIZE` (~70 enums of 6 variants) [D].

  

**RLS-6.14.** Types recursing outside supported ring shapes (e.g., through a reference `&'static T`) cannot implement `Model` and become `Unseen`: equal values imply equal fields, but equal fields do NOT imply equal values [D] [E: uploaded:09_repo_bundle_other_tests_prover_library_runn.txt, 2026-12-19].

  

# 7. Ownership and Linearity

## 7.1 Linear-by-Default Semantics

**RLS-7.1.** Every value has a single owner, and every user-defined type and unconstrained generic parameter `T` is **linear by default**: a value MUST be consumed (moved, returned, or destructured) exactly once; letting it go out of scope is a compile-time error [D] [E: github.com/anthropics/rattle/blob/main/rattle/docs/GUIDE.md, 2026-12-19].

  

**RLS-7.2.** Types implementing `Drop` are **affine**: they MAY go out of scope, invoking field drops and any user-defined `fn drop(&mut self)` destructor [D].

  

**RLS-7.3.** Types implementing `Copy` MAY be duplicated by bitwise `memcpy`, MAY go out of scope freely, and MUST NOT define a destructor [D].

  

**RLS-7.4.** Generic code that drops a value of type `T` MUST declare `T: Drop` (in plain Rattle; implicit in Rust dialect) [D].

  

## 7.2 Deriving and Implementing `Drop` and `Copy`

**ID:** `RLS-7.5`

**Construct:** `#[derive(Drop)]`, `#[derive_where(Drop)]`, `#[derive(Copy)]`, and `impl Drop`

**Syntax:** `#[derive(Drop)]` | `#[derive_where(Drop)]` | `#[derive(Clone, Copy)]` | `impl Drop for T { fn drop(&mut self) { ... } }` | `impl Drop for T { fn drop(&mut self); }` [G] [D] [E: uploaded:06_repo_bundle_standard_library_sources_and_contr.txt, 2026-12-19].

**Static rules:**

  

1. `#[derive(Drop)]` requires `T: Drop` on EVERY type parameter `T`, even inside `PhantomData<T>`; use `#[derive_where(Drop)]` to omit unneeded parameter bounds [D].
    
2. A type containing any linear field MUST NOT implement `Drop` [D].
    
3. `fn drop(&mut self);` without a body drops only fields and makes the type non-`Copy` [D].
    
4. Nothing MAY move a field out of a type with a custom destructor (use `mem::take`, `Option::take`, or `ManuallyDrop`) [D].
    
5. `#[derive(Clone, Copy)]` IS supported (verified verbatim in `rattle/library/std/tests/zeroed/src/main.rt` and `rattle/RELATED_WORK.md`, overruling a rejected unattributed summary that claimed `derive(Copy)` was unsupported) [E: uploaded:06_repo_bundle_standard_library_sources_and_contr.txt, 2026-12-19] [E: github.com/anthropics/rattle/blob/main/rattle/RELATED_WORK.md, 2026-12-19]. **Dynamic rules:** Compiler inserts MIR drop statements and non-zeroing dynamic drop flags (RFC 320) [E: github.com/anthropics/rattle/blob/main/rattle/RELATED_WORK.md, 2026-12-19]. **Obligations:** Derived `Drop` is `#[total]` iff every field drop is total, non-recursive, has no `dyn`, and is not `#[partial]` [D]. A `Box`-recursive type's derived drop is total ONLY if marked/in a `#[total]` crate AND `proofs/Invariants.antt` supplies `NAME-impl-Drop-drop-size`; `Vec<Self>` recursive types do NOT get automatic total derived drop from the tactic—mark them `#[derive(Drop)] #[partial] #[never_panics]` [D] [E: github.com/anthropics/rattle/blob/main/skills/rattle/references/errors.md, 2026-12-19]. **Contract view:** Destructors prove memory safety and termination (when total) [D]. **Differences:** `Drop` is explicit and derivable, unlike Rust where all types are affine [D]. **Errors:** `"a value that can't be dropped is lost here"` [E: github.com/anthropics/rattle/blob/main/skills/rattle/references/errors.md, 2026-12-19]. **Pitfalls:** Using `#[derive(Drop)]` instead of `#[derive_where(Drop)]` on `PhantomData<T>` structs [D]. **Provenance:** `[G]`, `[D]` (`B6`, `B8`), `[E]`. **Examples:**
    

```rattle
// [from-seed] Positive
#[derive(Drop)]
pub struct Countdown {
    start: Seen<u32>,
    left: u32,
    ghost within: { left ≤ start.1 },
}

// [constructed — untested] Negative: linear struct dropped implicitly
// struct Token(u8);
// fn bad() { let t = Token(1); }
```

## 7.3 Consumption Rules, Leaks, Loops, and `await`

**RLS-7.6.** Destructuring a linear struct via a pattern naming all linear fields consumes the struct; `_` drops its field (valid only on `Drop` fields) [D].

  

**RLS-7.7.** A `match` consumes a linear enum ONLY if EVERY arm consumes its linear fields, including panicking arms (`Some(_rest) => unreachable!()`, NEVER `Some(_) => unreachable!()`) [D] [E: github.com/anthropics/rattle/blob/main/skills/rattle/references/errors.md, 2026-12-19].

  

**RLS-7.8.** A `for` loop drops its iterator; iterate over linear items using `while let` [D].

  

**RLS-7.9.** A linear value MUST NOT be held live across `.await` [D].

  

**RLS-7.10.** Containers of linear values can be consumed via `unsafe` `mem::forget_linear` [D]. Safe leaks remain possible via statics, `Rc` cycles, and `Slot<T>` [D]. `ManuallyDrop::take` and `ManuallyDrop::drop` reside in `mem/unproved.rt` and currently yield no verdict if reached [D].

  

# 8. Borrowing

## 8.1 Polonius Path-Sensitive Borrow Checking

**RLS-8.1.** Rattle's borrow checker follows Rust NLL (RFC 2094) and Polonius, tracking loans separately along each control-flow path: returning a borrow in one branch of an `if`/`match` does NOT block other branches from using the borrowed place [D] [E: github.com/anthropics/rattle/blob/main/rattle/RELATED_WORK.md, 2026-12-19].

  

**RLS-8.2.** Two-phase borrows (RFC 2025, e.g., `vec.push(vec.len())`), place-conflict rules, drop liveness, reborrows, lifetime placeholders, and closure-propagated bounds follow `rustc`'s borrow-checker lineage [E: github.com/anthropics/rattle/blob/main/rattle/RELATED_WORK.md, 2026-12-19]. Exact corner cases listed in `compiler/borrowck/README.md` are `[?]` (Chapter 24, U-14) [?].

  

**RLS-8.3.** The borrow checker is NOT trusted: its output proof derivations are independently verified by AnTT against the MIR separation-logic lifetime model (`RustBelt`, `RustHornBelt`, `Nola`) [D] [E: github.com/anthropics/rattle/blob/main/rattle/docs/THREAT_MODEL.md, 2026-12-19].

  

## 8.2 First-Class Pinning (`&pin`, `pin` Fields, `Unpin`)

**ID:** `RLS-8.4`

**Construct:** Pinned References, `pin` Fields, and `pin` Bindings

**Syntax:** `&['a] pin ( mut | const ) type`, `&pin ( mut | const ) expr`, `[attrs] [vis] pin ident: type`, `pin self`, `&pin mut self`, `&pin const self` [G] [D].

**Static rules:**

  

1. Inspired by withoutboats' "Pinned Places" (2024), `&pin mut T` and `&pin const T` are native reference kinds [E: github.com/anthropics/rattle/blob/main/rattle/RELATED_WORK.md, 2026-12-19].
    
2. Struct fields marked `pin` are structurally pinned whenever the enclosing value is pinned [D].
    
3. A struct implements `Unpin` ONLY if all of its `pin`-marked fields implement `Unpin` [D].
    
4. Standard aliases `Pin<&mut T>` = `&pin mut T` and `Pin<Box<T>>` = `PinBox<T>`, plus `Box::pin`, `as_mut`, `set`, and `pin!`, are provided [D].
    
5. Functions with `pin` parameters returning `impl Trait` REQUIRE `use<>` capture bounds [D]. **Dynamic rules:** Same machine pointer layout as `&mut`/`&` [I: reference layout]. **Obligations:** Pinned invariants use `pinned` in `impl Owns` (`none` defaults to owned invariant) [E: github.com/anthropics/rattle/blob/main/rattle/docs/BY_HAND.md, 2026-12-19]. **Contract view:** Tracked by pinned place assertions (`pinned_at p`, `HasStates`) [E: uploaded:08_repo_bundle_logic_mir_semantics_program_logi.txt, 2026-12-19]. **Differences:** Built directly into surface syntax and type system, unlike Rust's `Pin<P>` wrapper [G] [D]. **Errors:** Omitting `mut`/`const` after `&pin` is a parse error; missing `use<>` on `impl Trait` return with `pin` parameter is rejected [G] [D]. **Pitfalls:** Writing `&pin T` instead of `&pin const T` [G]. **Provenance:** `[G]` (`B5.1`, `B5.3`, `B5.4`, `B5.5`), `[D]` (`B6`), `[E]`, `[I]`. **Examples:**
    

```rattle
// [constructed — untested] Positive
#[derive(Drop)]
pub struct PinnedBuf {
    pin data: [u8; 16],
    len: usize,
}
```

## 8.3 Higher-Ranked Lifetimes, `#[may_dangle]`, and `use<..>`

**RLS-8.5.** Higher-ranked bounds `for<'a> Trait<'a>`, capture bounds `use<'a, T>`, and `#[may_dangle]` are supported [G] [D].

  

# 9. Generics and Traits

## 9.1 Optional Monomorphization and Runtime Tables

**RLS-9.1.** Every generic function is verified ONCE polymorphically for all types meeting its bounds; at codegen time, the compiler MAY compile generics once using Swift-style runtime metadata/witness tables OR specialize hot instances [D] [E: github.com/anthropics/rattle/blob/main/rattle/RELATED_WORK.md, 2026-12-19].

  

**RLS-9.2.** Runtime generic tables occupy 256 MiB of virtual address space by default (`table_space` in `BUILD.bazel`); exhausting it aborts even verified programs, and an overly low `ulimit -v` kills the program with `SIGSEGV` [D].

  

## 9.2 Generic Parameter Kinds and Bounds

**ID:** `RLS-9.3`

**Construct:** Lifetime Generic Parameter (`'a`)

**Syntax:** `attributes LIFETIME [ ':' bounds ]` inside `<...>` [G].

**Static rules:** Binds a lifetime parameter; supports outlives bounds `'a: 'b` [G].

**Dynamic rules:** Completely erased at runtime [I: lifetime erasure].

**Obligations:** Checked by Polonius borrow checker and verified via lifetime tokens (`alive τ`) in MIR logic [E: github.com/anthropics/rattle/blob/main/rattle/docs/BY_HAND.md, 2026-12-19].

**Contract view:** Passed via generic record `g`; lifetime handles appear as `lifetime-a` in library contracts [D].

**Differences:** Identical surface syntax to Rust [G].

**Errors:** Lifetime outlives violations [I: borrowck].

**Pitfalls:** Ignoring lifetimes in method lookup in the Rust dialect (`RLS-19.5`) [D].

**Provenance:** `[G]` (`B5.2`), `[D]` (`B7`, `B11`), `[E]`, `[I]`.

**Examples:**

  

```rattle
// [from-external] Positive (rattle/library/core/src/str/chars.rt)
impl<'a> RefStr<'a> { /* ... */ }
```

**ID:** `RLS-9.4`

**Construct:** Type Generic Parameter (`T`)

**Syntax:** `attributes Identifier [ ':' bounds ] [ '=' type ]` inside `<...>` [G].

**Static rules:**

  

1. LINEAR by default in plain Rattle (`T: Drop` MUST be written if `T` is dropped) [D].
    
2. Outside the standard library, the compiler adds `Clone` to a `T: Copy` bound (while the bootstrap reference front end copies directly) [E: uploaded:02_repo_bundle_all_markdown_documents.txt, 2026-12-19]. **Dynamic rules:** Passed via runtime type-metadata/witness tables or specialized [D]. **Obligations:** Generic functions' `needs` and `given` proof definitions MUST bind `(g : _)` first (`pub f {𝓁} : (g : _) → needs.f-needs {𝓁} g`), whereas single-goal answers `f-GOAL generics known = ...` take `generics` without an outer binder in the type [D] [E: github.com/anthropics/rattle/blob/main/skills/rattle/references/errors.md, 2026-12-19]. **Contract view:** Bounds appear as `T-Trait` records (`T-Shape`, `T-Shape-2`, `T-Bounded.MAX`) [D]. **Differences:** No implicit `Drop` or `Unconditional` in plain Rattle [D]. **Errors:** `"expected a type, but f-given {𝓁, ?ℓ0} has type (f-contract {𝓁}).Generics → Type"` if `(g : _)` is omitted [E: github.com/anthropics/rattle/blob/main/skills/rattle/references/errors.md, 2026-12-19]. **Pitfalls:** Forgetting `T: Drop` [D]. **Provenance:** `[G]` (`B5.2`), `[D]` (`B6`, `B8`, `B9`), `[E]`. **Examples:**
    

```rattle
// [constructed — untested] Positive
pub fn id_drop<T: Drop>(x: T, _y: T) -> T { x }
```

**ID:** `RLS-9.5`

**Construct:** Const Generic Parameter (`const N: T`)

**Syntax:** `attributes 'const' Identifier ':' type [ '=' generic_arg ]` inside `<...>` [G].

**Static rules:** Supports default const arguments and const arguments `{ expr }` or literals in paths [G].

**Dynamic rules:** Passed as compile-time or metadata value [I: Swift-style witness/monomorphization].

**Obligations:** Exposed in proof goals and invariants under the written parameter name [D].

**Contract view:** Appears directly by source name with AnTT type `ℕ`, `ℤ`, or `Bool` [D].

**Differences:** Automatically lifted to `ℕ`/`ℤ`/`Bool` in AnTT clauses [D].

**Errors:** Unbounded const expressions causing overflow [I: operator obligation rules].

**Pitfalls:** Assuming `LaneCount<N>: SupportedLaneCount` exposes `1 ≤ N ≤ 64` to AnTT tactics [D].

**Provenance:** `[G]` (`B5.2`), `[D]` (`B6`, `B8`), `[I]`.

**Examples:**

  

```rattle
// [constructed — untested] Positive
#[total]
pub fn first_of<const N: usize>(xs: [u8; N]) -> u8
    requires { 0 < N }
    ensures { get_elem? xs 0 ≡ Some result }
{
    xs[0]
}
```

**ID:** `RLS-9.6`

**Construct:** Universe Level Parameter (`level l`) and Logic Predicates (`where l >= 1, logic l`)

**Syntax:** `attributes 'level' Identifier` in `<...>`; `'logic' Identifier` and `Identifier '>=' expr` in `where` [G] [D].

**Static rules:**

  

1. Program logic operates at one universe level `𝓁` (`logic l`); additional levels `m` MAY be bound (`<level m>`) [D].
    
2. Paths MUST supply either ALL of an item's levels or NONE (`Fn<m>(u8)`, `x.g::<m, _>()`) [G] [D].
    
3. A function MUST NOT call itself recursively at strictly higher universe levels on each recursion [D]. **Dynamic rules:** Completely erased at runtime [I: proof-only universe polymorphism]. **Obligations:** Verified once polymorphically over all admissible level instantiations; proofs MUST bind levels in exact source name and order (`pub f {m 𝓁} : needs.f-needs {m, 𝓁}`) [D]. **Contract view:** Specs pass levels explicitly in braces (`specs.heap.taken {l} ...`, `Unit {0}`) [D]. **Differences:** Unique to Rattle (absent in Rust) [G] [D]. **Errors:** Reversed or missing level binders in `proofs/Lib.antt` [D]. **Pitfalls:** Writing only one level argument on a two-level item path [D]. **Provenance:** `[G]` (`B5.2`, `B5.3`), `[D]` (`B8`), `[I]`. **Examples:**
    

```rattle
// [from-seed] Positive
fn f<level l>() where l >= 1, logic l {}
```

**ID:** `RLS-9.7`

**Construct:** Bounds (`bounds`, `trait_bound`, `use<..>`, `lifetime_bound`)

**Syntax:** `bounds := bound { '+' bound }` where `bound := LIFETIME | 'use' '<' captures '>' | '(' trait_bound ')' | trait_bound` and `trait_bound := [ '?' ] [ 'for' '<' lifetimes '>' ] path` [G].

**Static rules:**

  

1. Supports optional bounds (`?Sized` in Rust dialect `unsized_syntax`), higher-ranked bounds (`for<'a>`), parenthesized bounds, and `use<..>` capture bounds [G] [D].
    
2. `Fn`/`FnMut`/`FnOnce` bounds carry arbitrary `requires` unless `+ Unconditional` is added [D].
    
3. Do NOT end a trait supertrait list before `{` with `spec`/`always`/`canceled`/`panics_only_if`/`total_if` (Bug #2, `RLS-4.6`) [E: modulovalue.com/blog/bugs-in-a-verified-parser/, 2026-12-19]. **Dynamic rules:** Witness-table arguments or specialization [D]. **Obligations:** Bound records are shared when identical constraints repeat (`sharing_stored` in `logic/checker`); each impl behind a bound adds 1 to type depth [D] [E: uploaded:06_repo_bundle_standard_library_sources_and_contr.txt, 2026-12-19]. **Contract view:** Named `T-Trait`, `Self-Trait`, `T-Trait-2`, `dyn-Trait` [D]. **Differences:** Explicit `+ Drop` and `+ Unconditional` required in plain Rattle [D]. **Errors:** Calling `Fn` bound without `Unconditional` leaves `g-requires : pre self.now arguments` open [E: github.com/anthropics/rattle/blob/main/skills/rattle/references/errors.md, 2026-12-19]. **Pitfalls:** Forgetting `+ Drop` or `+ Unconditional` [D]. **Provenance:** `[G]` (`B5.2`), `[D]` (`B6`, `B7`, `B8`), `[E]`. **Examples:**
    

```rattle
// [constructed — untested] Positive
use std::marker::Unconditional;
pub fn run<F: Fn(u8) -> u8 + Drop + Unconditional>(f: F) -> u8 { f(1) }
```

## 9.3 Associated Types, GATs, Trait Laws, Named Impls, `#[default_in_dyn]`, and Iterators

**RLS-9.8.** Associated types (`Item = u8`), generic associated types (GATs: `type = type` equality, `type : bounds`), and named impls (`impl Ord for Point as ByX`) are supported [G] [D].

  

**RLS-9.9.** Handwritten `PartialEq` and `Ord` impls MUST define their logical predicate in `specs/Impls.antt` (`abbrev pub impl-PartialEq-for-A-eq : A → A → Bool`) and prove algebraic laws in `proofs/Impls.antt` (`pub impl-PartialEq-for-A-laws : cmp.IsPartialEquivalence impl-PartialEq-for-A-eq`) [D] [E: github.com/anthropics/rattle/blob/main/skills/rattle/references/errors.md, 2026-12-19].

  

**RLS-9.10.** (`PROVISIONAL`) `#[default_in_dyn]` supplies default members in every `dyn` of a trait [D].

  

**RLS-9.11.** Custom `Iterator` impls MAY override ONLY `size_hint`, `nth`, `nth_back`, `count`, and `last` (overriding `count`/`last`/`nth`/`nth_back` requires proof even in the Rust dialect) [D].

  

# 10. Expressions and Operators with Proof Obligations

## 10.1 Master Operator Proof-Obligation Table

**RLS-10.1.** In plain Rattle (`.rt`), NONE of the checked-by-proof operators below executes a runtime check; every occurrence generates a compile-time proof obligation [D] [E: github.com/anthropics/rattle/blob/main/rattle/docs/GUIDE.md, 2026-12-19]:

  

|**Operator / Form**|**Operand Types**|**Proof Obligation (Plain Rattle)**|**Runtime Behavior (Plain Rattle)**|**Unchecked / Alternative Form**|**Provenance**|
|---|---|---|---|---|---|
|`a + b`, `a - b`, `a * b`, `-a`|Integer types|Result fits in type width (no overflow/underflow)|Unchecked machine instruction|`wrapping_add`/`sub`/`mul`, `checked_*`, `overflowing_*`|[D] [E: github.com/anthropics/rattle/blob/main/rattle/docs/GUIDE.md, 2026-12-19]|
|`a / b`, `a % b`|Integer types|`b != 0` AND (signed) `!(a == MIN && b == -1)`|Unchecked machine division|`checked_div`, `checked_rem`|[D]|
|`a << n`, `a >> n`|Integer types|`0 <= n` AND `n < bits(a)`|Unchecked machine shift|`wrapping_shl`, `wrapping_shr`|[D]|
|`a[i]`|Slice, array, `Vec`|`i < length a`|Unchecked pointer load/store|`a.get(i)`|[D]|
|`&a[i..j]`, `&mut a[i..j]`|Slice, array, `Vec`, `str`|`i <= j <= length a` AND (for `str`) UTF-8 char boundaries|Unchecked slice creation|`a.get(i..j)`|[D] [E: uploaded:03_repo_bundle_language_tests_programs_first_pr.txt, 2026-12-19]|
|`n as T`|Integer → Integer|Value fits in target range (`usize` 32-bit-safe unless `#![targets("x86_64-linux")]`)|Direct machine conversion|Rust dialect `lossy_casts`; masking `(n & 0xff) as u8`|[D]|
|`x as T`|Float → Integer|Non-NaN and value fits target integer `[I]`|Unchecked conversion|`num::casts::FloatCast` (saturating)|[D] [I]|
|`+`, `-`, `*`, `/`, `f64::sqrt`|`f32`, `f64`|Result is NOT NaN|IEEE 754 instruction|`std::num::MaybeNan<T>`, `mul_add`, `hypot`, `Simd`|[D]|
|`&`, `\|`, `^`, `!`, `&&`, `\|`, `==`, `!=`, `<`, `<=`, `>`, `>=`|Integer / `bool`|None (total on domain)|Direct machine op / short-circuit|N/A|[D]|

## 10.2 Per-Operator Entries

### 10.2.1 Additive, Multiplicative, and Unary Negation (`+`, `-`, `*`, `-a`)

**ID:** `RLS-10.2`

**Construct:** Integer `+`, `-`, `*`, Unary `-` (and `+=`, `-=`, `*=`)

**Syntax:** Binary levels 10–11, unary level 13, compound assignment level 1 (`RLS-4.4`) [G].

**Static rules:** Operands MUST share the same integer type [I: Rust-compatible typing].

**Dynamic rules:** Raw x86 arithmetic with ZERO runtime overflow check in plain Rattle; checks and aborts (`SIGILL`) in Rust dialect [D].

**Obligations:** Generates `overflow_add-*`, `overflow_sub-*`, `overflow_mul-*`, `overflow_neg-*` [E: uploaded:04_repo_bundle_verified_examples_exprc_zlib_ro.txt, 2026-12-19].

**Contract view:** `ℕ` arithmetic (`+`, `-`, `*`) for unsigned, `ℤ` (`+ℤ`, `-ℤ`, `*ℤ`) for signed; step exposes `known.<var>.result` and `known.<var>.is` [D] [E: uploaded:01_repo_bundle_all_markdown_documents.txt, 2026-12-19].

**Differences:** Static proof replaces Rust's debug-panic / release-wrap split [D].

**Errors:** Open `overflow_*` goal when operands lack bounds [E: github.com/anthropics/rattle/blob/main/skills/rattle/references/errors.md, 2026-12-19].

**Pitfalls:** Adding `a.len() + b.len()` on generic `&[T]` where zero-sized `T` can allow lengths exceeding `2^32` (require `length a.now + length b.now < 2 ^ 32`) [E: github.com/anthropics/rattle/blob/main/skills/rattle/references/errors.md, 2026-12-19].

**Provenance:** `[G]` (`B4.7`), `[D]` (`B6`), `[E]`, `[I]`.

**Examples:**

  

```rattle
// [from-seed] Positive
let (left, right) = (a / 2, b / 2);
prove! { left + right < 256 };
left + right
```

### 10.2.2 Division and Remainder (`/`, `%`, `/=`, `%=`)

**ID:** `RLS-10.3`

**Construct:** Integer Division and Remainder (`/`, `%`)

**Syntax:** Binary level 11, compound assignment level 1 (`RLS-4.4`) [G].

**Static rules:** Matching integer operand types [I: Rust typing].

**Dynamic rules:** Unchecked division (constant divisors may optimize via Granlund-Montgomery / Möller-Granlund / Lemire sequences) [D] [E: github.com/anthropics/rattle/blob/main/rattle/RELATED_WORK.md, 2026-12-19].

**Obligations:** Proves divisor `!= 0` AND (for signed types) `!(dividend == MIN && divisor == -1)`; signed division proofs use ruleset `signed` (`Rattle.core.specs.Lemmas.Numbers.Integers.Signed`) [D] [E: github.com/anthropics/rattle/blob/main/skills/rattle/SKILL.md, 2026-12-19].

**Contract view:** Unsigned uses `◌/◌` and `◌%◌` on `ℕ` [D].

**Differences:** Never traps at runtime in plain Rattle; statically discharged [D].

**Errors:** Open divisor-nonzero or quotient-overflow goal [D].

**Pitfalls:** Forgetting the signed `MIN / -1` overflow case [D].

**Provenance:** `[G]` (`B4.7`), `[D]` (`B6`), `[E]`, `[I]`.

**Examples:**

  

```rattle
// [constructed — untested] Positive
#[total]
pub fn half(x: u32) -> u32 ensures { result ≡ x / 2 } { x / 2 }
```

### 10.2.3 Bit Shifts (`<<`, `>>`, `<<=`, `>>=`)

**ID:** `RLS-10.4`

**Construct:** Bit Shift Operators (`<<`, `>>`)

**Syntax:** Binary level 9, compound assignment level 1 (`RLS-4.4`) [G].

**Static rules:** Integer LHS and integer RHS [I: Rust typing].

**Dynamic rules:** Unchecked x86 shift instruction in plain Rattle [D].

**Obligations:** Proves `0 <= rhs` AND `rhs < bit_width(lhs)` (`overflow_shl-*`, `overflow_shr-*`); add `with_powers` (`Rattle.core.specs.Lemmas.Auto`) for `1 << k ≡ 2 ^ k` [D] [E: uploaded:04_repo_bundle_verified_examples_exprc_zlib_ro.txt, 2026-12-19].

**Contract view:** On `u32`, `x << k` models as `x * 2 ^ k % 2 ^ 32` and `x >> k` as `x / 2 ^ k` [D].

**Differences:** Statically checked shift amount rather than masking or debug-panicking [D].

**Errors:** Open `overflow_shr-*` goal [E: uploaded:04_repo_bundle_verified_examples_exprc_zlib_ro.txt, 2026-12-19].

**Pitfalls:** Shifting a `u32` by `32` [D].

**Provenance:** `[G]` (`B4.7`), `[D]` (`B6`, `B8`), `[E]`, `[I]`.

**Examples:**

  

```rattle
// [constructed — untested] Positive
#[total]
pub fn bit(k: u32) -> u32 requires { k < 32 } ensures { result ≡ 2 ^ k } { 1u32 << k }
```

### 10.2.4 Bitwise, Logical, Comparison, Range, and Assignment Operators

**ID:** `RLS-10.5`

**Construct:** Total Binary/Unary Operators (`&`, `|`, `^`, `!`, `&&`, `||`, `==`, `!=`, `<`, `<=`, `>`, `>=`, `..`, `..=`, `=`)

**Syntax:** Precedence levels 1–8 and 13 (`RLS-4.4`) [G].

**Static rules:** Comparisons MUST NOT chain; ranges MUST NOT be followed by assignment (`RLS-4.5`) [G].

**Dynamic rules:** Short-circuiting `&&`/`||`; total bitwise/comparison instructions; range structs; move/copy assignment [G] [D].

**Obligations:** None for primitive bitwise/comparison operators; slice/`str` `==` proofs benefit from `with_lists` (`Rattle.core.specs.Lemmas.Auto`) [D] [E: github.com/anthropics/rattle/blob/main/skills/rattle/references/errors.md, 2026-12-19].

**Contract view:** `a & b` → `bit_and a b`; `!x` on `u32` → `2 ^ 32 - 1 - x`; bit lemmas in `native.Bits` (`digit_laws`, `bit_laws`) [D] [E: github.com/anthropics/rattle/blob/main/skills/rattle/SKILL.md, 2026-12-19].

**Differences:** Assignment over a live unconsumed linear variable is rejected (must consume first) [E: uploaded:02_repo_bundle_all_markdown_documents.txt, 2026-12-19].

**Errors:** Chained `a < b < c` fails parsing [G].

**Pitfalls:** Expecting `auto` alone to prove slice `==` without `with_lists` [E: github.com/anthropics/rattle/blob/main/skills/rattle/references/errors.md, 2026-12-19].

**Provenance:** `[G]` (`B4.7`), `[D]` (`B8`, `B9`), `[E]`.

**Examples:**

  

```rattle
// [from-external] Positive (rattle/tests/language/proved/src/main.rt)
first & last
```

### 10.2.5 Indexing (`a[i]`) and Slicing (`&a[i..j]`)

**ID:** `RLS-10.6`

**Construct:** Indexing (`a[i]`) and Slicing (`&a[i..j]`, `&mut a[i..j]`)

**Syntax:** `expr '[' expr ']'`, `'&' [ 'mut' ] expr '[' range_expr ']'` [G].

**Static rules:** Index is `usize`; slice index is a `usize` range [D].

**Dynamic rules:** Zero runtime bounds checking in plain Rattle; Rust dialect desugars `&s[i..j]` to `s.get(i..j).unwrap()` (note: GitHub Issue #69 reports OOB panic currently omits index and length) [D] [E: github.com/anthropics/rattle/issues, 2026-12-19].

**Obligations:** `index-requires` proves `i < length a` (indexing) or `start ≤ end × end ≤ length a` (slicing) plus UTF-8 `IsBoundary` for `str` [D] [E: uploaded:03_repo_bundle_language_tests_programs_first_pr.txt, 2026-12-19].

**Contract view:** `xs[i]` records `known.element-xs.is : get_elem? xs i ≡ Some v`; `&all[start..end]` equals `drop start (take end all.now)`; write `xs[i] = v` models as `set xs i v`; add `with_elements` (`Rattle.core.specs.Lemmas.Auto`) to bridge `get_elem?` and `get_or` [D] [E: uploaded:03_repo_bundle_language_tests_programs_first_pr.txt, 2026-12-19].

**Differences:** Completely eliminates runtime bounds checks in verified plain Rattle [D].

**Errors:** Open `index-requires` [E: uploaded:03_repo_bundle_language_tests_programs_first_pr.txt, 2026-12-19].

**Pitfalls:** Forgetting `start ≤ end` when slicing [E: uploaded:03_repo_bundle_language_tests_programs_first_pr.txt, 2026-12-19].

**Provenance:** `[G]` (`B5.5`), `[D]` (`B6`, `B7`, `B8`), `[E]`.

**Examples:**

  

```rattle
// [from-external] Positive (rattle/tests/language/proved/src/main.rt)
fn middle(all: &[u8], start: usize, end: usize) -> &[u8]
    requires ordered { start ≤ end }
    requires within { end ≤ length all.now }
    ensures { result.now ≡ drop start (take end all.now) }
{
    &all[start..end]
}
```

### 10.2.6 Type Casts (`e as T`) and Floating-Point Operators

**ID:** `RLS-10.7`

**Construct:** Type Cast (`e as T`)

**Syntax:** `expr 'as' type` (precedence 12; target `type` MUST NOT be directly followed by `(`, `[`, `?`, or `.`) [G].

**Static rules:** Plain Rattle requires proving value preservation; Rust dialect enables `lossy_casts` [D].

**Dynamic rules:** Direct conversion without runtime check [D].

**Obligations:** Value fits target type range (`u64 as usize` needs `#![targets("x86_64-linux")]` or `< 2^32`) [D].

**Contract view:** Preserves mathematical value; enum discriminant cast generates `known.match-<e>.value`, `.range`, `.branch` [D] [E: uploaded:01_repo_bundle_all_markdown_documents.txt, 2026-12-19].

**Differences:** Value-preserving rather than truncating in plain Rattle; no direct suffix after `T` [G] [D].

**Errors:** Parse error on `x as u32.to_be()` [G].

**Pitfalls:** Expecting `n as u8` to compute `n % 256` [D].

**Provenance:** `[G]` (`B4.7`), `[D]` (`B6`, `B7`), `[E]`.

**Examples:**

  

```rattle
// [constructed — untested] Positive
#[total]
pub fn narrow(n: u32) -> u8 requires { n < 256 } ensures { result ≡ n } { n as u8 }
```

**ID:** `RLS-10.8`

**Construct:** Floating-Point Operators (`+`, `-`, `*`, `/`, `sqrt`)

**Syntax:** Standard binary arithmetic on `f32`/`f64` and `f64::sqrt` [D].

**Static rules:** NaN-free obligation applies ONLY to operators and `f64::sqrt` (NOT `MaybeNan`, `Simd`, `mul_add`, `hypot`, iterator `sum`, or generic `Add`) [D].

**Dynamic rules:** IEEE 754-2019 hardware operations (GCC/LLVM sequences for `u64`↔float and ties-away-from-zero) [E: github.com/anthropics/rattle/blob/main/rattle/RELATED_WORK.md, 2026-12-19].

**Obligations:** Proves result is non-NaN (`not_nan_*`); `auto` cannot prove even `a * 2.0`—prove error bounds per operation against `ℝ` via `RattleFloats` and overlap branch margins [D] [E: github.com/anthropics/rattle/blob/main/skills/rattle/references/large.md, 2026-12-19].

**Contract view:** `Float` [D].

**Differences:** Plain `f32`/`f64` operators forbid NaN outputs [D].

**Errors:** Open `not_nan_mul-result` [E: github.com/anthropics/rattle/blob/main/skills/rattle/references/errors.md, 2026-12-19].

**Pitfalls:** Using bare `f64` where `MaybeNan<f64>` is intended [D].

**Provenance:** `[D]` (`B6`), `[E]`.

**Examples:**

  

```rattle
// [from-external] Positive: NaN-tolerant SIMD sqrt (rattle/examples/ray_tracer/fast/src/balls.rt)
// Where a ray misses, this is a NaN.
let half = square.sqrt();
```

### 10.2.7 SIMD Operators (`Simd<T, N>`)

**ID:** `RLS-10.9`

**Construct:** Portable SIMD Operators (`Simd<T, N>`, `Mask`)

**Syntax:** `+`, `-`, `*`, `/`, `%`, `<<`, `>>`, `&`, `|`, `^` on `Simd<T, N>`, plus `swizzle`, `shuffle`, `swizzle_dyn`, `swizzle_dyn_within`, `simd_swizzle!`, `strict_add`, `strict_sub`, `unchecked_*` [D].

**Static rules:** `N` MUST be a power of 2 up to `64`; generic SIMD requires `LaneCount<N>: SupportedLaneCount` and `T: Lanes<N>`; `usize` lanes lack casts and arithmetic [D].

**Dynamic rules:** Standard SIMD operators need NO overflow/NaN proofs: integers wrap, shifts wrap modulo lane width, floats may be NaN, integer `/` and `%` panic on zero divisor; `strict_add`/`strict_sub` panic on overflow; float casts, integer division, and non-literal swizzles execute a lane at a time [D] [E: github.com/anthropics/rattle/blob/main/skills/rattle/references/large.md, 2026-12-19].

**Obligations:** `unchecked_*` forms require no-overflow proofs; proofs CANNOT learn `1 ≤ N ≤ 64` from `SupportedLaneCount` [D].

**Contract view:** Seen as a `List` of `N` lanes; import ruleset `lanes` from `Rattle.core.specs.Lemmas.Numbers.Simd` [D] [E: github.com/anthropics/rattle/blob/main/skills/rattle/SKILL.md, 2026-12-19].

**Differences:** Wrapping/NaN-permitting by default, opposite to scalar plain Rattle operators [D].

**Errors:** Missing `lanes` ruleset leaves lane proofs open [E: github.com/anthropics/rattle/blob/main/skills/rattle/SKILL.md, 2026-12-19].

**Pitfalls:** Attempting `Simd<usize, 4>` arithmetic [D].

**Provenance:** `[D]` (`B6`, `B9`), `[E]`.

**Examples:**

  

```rattle
// [constructed — untested] Positive
use std::simd::Simd;
#[total]
pub fn add4(a: Simd<u32, 4>, b: Simd<u32, 4>) -> Simd<u32, 4> { a + b }
```

# 11. Control Flow and Statements

## 11.1 Statements (`let`, `let ... else`, Expression, and Item Statements)

**ID:** `RLS-11.1`

**Construct:** `let` and `let ... else` Statements

**Syntax:** `attributes 'let' pat [ ':' type ] [ '=' expr ] [ 'else' '{' body '}' ] ';'` [G].

**Static rules:**

  

1. The `else` block MUST diverge (`!`) [I: standard `let ... else` typing matching `let_statement(..., otherwise?)`].
    
2. To expose a `Model` struct's invariant inside a private method, read a field via `let _ = &self.n;` or `let _n = self.n;` (`let _ = self.n;` does NOT count) [E: github.com/anthropics/rattle/blob/main/skills/rattle/references/errors.md, 2026-12-19]. **Dynamic rules:** Evaluates RHS, binds pattern, or executes diverging `else` block [G]. **Obligations:** Linear bindings MUST be consumed before scope exit (`RLS-7.1`) [D]. **Contract view:** Introduces local step `known.<var>.is` [D] [E: github.com/anthropics/rattle/blob/main/skills/rattle/SKILL.md, 2026-12-19]. **Differences:** Linear bindings cannot be ignored at block end [D]. **Errors:** Unconsumed linear variable at scope end [D]. **Pitfalls:** Writing `let _ = self.n;` expecting the prover to learn the struct invariant [E: github.com/anthropics/rattle/blob/main/skills/rattle/references/errors.md, 2026-12-19]. **Provenance:** `[G]` (`B5.5`, `B5.6`), `[D]` (`B6`, `B9`), `[E]`, `[I]`. **Examples:**
    

```rattle
// [from-external] Positive (rattle/library/core/src/str/chars.rt)
let _bytes = self.bytes;
```

**ID:** `RLS-11.2`

**Construct:** Expression, Empty, and Item Statements

**Syntax:** `';'` | `item` | `attributes expr [ ';' ]` [G].

**Static rules:** A statement ends at the closing `}` of a block-like expression unless immediately followed by `.` or `?`; nested items inside bodies are parsed identically to top-level items [G].

**Dynamic rules:** Evaluates expression (discarding value if `;`, which requires `Drop` on the expression's type!) [G] [D].

**Obligations:** Semi-terminated expression MUST produce a `Drop` (or `Copy`) type [D].

**Contract view:** Each statement step adds to `known` [E: uploaded:01_repo_bundle_all_markdown_documents.txt, 2026-12-19].

**Differences:** Discarding a linear expression value with `;` is a compile error [D].

**Errors:** `"a value that can't be dropped is lost here"` on semicolon-discarded linear return values [E: github.com/anthropics/rattle/blob/main/skills/rattle/references/errors.md, 2026-12-19].

**Pitfalls:** Ignoring a linear result with `make_linear();` [D].

**Provenance:** `[G]` (`B5`, `B5.5`), `[D]` (`B6`), `[E]`.

**Examples:**

  

```rattle
// [from-seed] Positive
self.len -= 1;
self.slots[self.len].take()
```

## 11.2 Branching (`if` / `if let` and `match`)

**ID:** `RLS-11.3`

**Construct:** `if` and `if let` Expressions

**Syntax:** `'if' cond '{' body '}' [ 'else' ( if_expr | '{' body '}' ) ]` where `cond` MAY contain `let pat = expr` tests (`let_test`) [G].

**Static rules:** Struct literals are forbidden unparenthesized in `cond` (`RLS-4.5`); both arms MUST produce compatible types and consume identical linear variables [G] [D].

**Dynamic rules:** Evaluates `cond` and executes taken branch (MIR `cond`) [E: github.com/anthropics/rattle/blob/main/rattle/docs/BY_HAND.md, 2026-12-19].

**Obligations:** After branches join, split via `elim known.if-<cond>.branch [ inl way ↦ .. | inr way ↦ .. ]` (test names embed constants, e.g., `if-offset-lt1024`) [D] [E: uploaded:01_repo_bundle_all_markdown_documents.txt, 2026-12-19].

**Contract view:** Post-join `known.if-<cond>` records changed places, `.io`, and `.branch` [E: uploaded:01_repo_bundle_all_markdown_documents.txt, 2026-12-19].

**Differences:** Polonius allows returning a borrow in one branch without blocking the other [D].

**Errors:** Wrong arm projection name [E: github.com/anthropics/rattle/blob/main/skills/rattle/references/errors.md, 2026-12-19].

**Pitfalls:** Forgetting `way.` prefix inside `inl way ↦ ...` arms [D].

**Provenance:** `[G]` (`B5.5`), `[D]` (`B6`, `B9`), `[E]`.

**Examples:**

  

```rattle
// [from-external] Positive (rattle/tests/language/proved/src/main.rt)
let chosen = if is_first { first } else { second };
```

**ID:** `RLS-11.4`

**Construct:** `match` Expression

**Syntax:** `'match' expr_no_struct '{' { attributes pat [ 'if' expr ] '=>' expr [ ',' ] } '}'` [G].

**Static rules:**

  

1. Must be exhaustive (Maranget decision trees) [E: github.com/anthropics/rattle/blob/main/rattle/RELATED_WORK.md, 2026-12-19].
    
2. Every arm MUST consume linear payloads (`RLS-7.7`) [D].
    
3. Avoid hint attributes immediately before char/string/byte literal arms (Bug #1, `RLS-4.6`) [E: modulovalue.com/blog/bugs-in-a-verified-parser/, 2026-12-19]. **Dynamic rules:** Compiles to nested switches (`switch` in MIR) [E: github.com/anthropics/rattle/blob/main/rattle/RELATED_WORK.md, 2026-12-19]. **Obligations:** Split joined `match` via `known.match-e.branch`; large joining `match`es (~200 arms) can exceed AnTT's step limit—use `=> return x` inside each arm [D] [E: github.com/anthropics/rattle/blob/main/skills/rattle/references/errors.md, 2026-12-19]. **Contract view:** Arm step `in-Variant` exposes variant fields and `.is`; match guards are hard to prove about (prefer plain arms) [D] [E: uploaded:01_repo_bundle_all_markdown_documents.txt, 2026-12-19]. **Differences:** Linear arms cannot discard payloads with `_` even before `unreachable!()` [D]. **Errors:** `"no proof can be generated yet for a function whose proof exceeds antt's step or memory limit"` on huge joining matches [E: github.com/anthropics/rattle/blob/main/skills/rattle/references/errors.md, 2026-12-19]. **Pitfalls:** Writing complex match guards or huge non-returning `match` blocks [D] [E: github.com/anthropics/rattle/blob/main/skills/rattle/references/errors.md, 2026-12-19]. **Provenance:** `[G]` (`B5.5`), `[D]` (`B6`, `B14`), `[E]`. **Examples:**
    

```rattle
// [from-external] Positive (rattle/examples/exprc/README.md)
match self {
    Expr::Const(n) => n.cast_unsigned(),
    Expr::Un(op, operand) => op.eval(operand.eval()),
    Expr::Bin(op, left, right) => op.eval(left.eval(), right.eval()),
}
```

## 11.3 Loops, Labels, Jumps, and Special Blocks

**ID:** `RLS-11.5`

**Construct:** Loops (`loop`, `while`, `for`) and Labeled Blocks

**Syntax:** `[ LIFETIME ':' ] ( 'loop' '{' body '}' | 'while' cond '{' body '}' | 'for' pat 'in' expr_no_struct '{' body '}' | '{' body '}' )` [G].

**Static rules:**

  

1. `for` drops its iterator on exit (`RLS-7.8`); use `while let` for linear items [D].
    
2. Labeling a loop (`'scan: while ...`) fixes its field name in `proofs/Invariants.antt` to `scan` (unlabeled loops take `for` variable, first variable in condition, or first variable used, e.g., `n > i` makes `loop-n`) [D] [E: github.com/anthropics/rattle/blob/main/skills/rattle/references/errors.md, 2026-12-19]. **Dynamic rules:** Lowered to WebAssembly-style structured MIR blocks and loops [E: github.com/anthropics/rattle/blob/main/rattle/RELATED_WORK.md, 2026-12-19]. **Obligations:** Every loop needs an invariant in `proofs/Invariants.antt` (`loop-X-init`, `loop-X-preserved`), and in `#[total]` code every `while` and `loop` ALSO needs a strictly decreasing `ℕ` `-measure` (`for` usually does not); a loop keeps ONLY facts stated in its invariant [D] [E: github.com/anthropics/rattle/blob/main/skills/rattle/SKILL.md, 2026-12-19]. **Contract view:** `for &x in slice` exposes `now.x-iterator`; `for i in a..b` exposes `now.i`, `now.i-end`, and next counter `(i + 1) % address_space target` (prove with `grind_qf`, not `omega`) [D] [E: github.com/anthropics/rattle/blob/main/skills/rattle/references/errors.md, 2026-12-19]. **Differences:** Invariants/measures live in `proofs/Invariants.antt`, never inline in `.rt` [D]. **Errors:** `"loop-i is not a field of record ..."` when loop name differs from expected variable [E: github.com/anthropics/rattle/blob/main/skills/rattle/references/errors.md, 2026-12-19]. **Pitfalls:** Omitting struct invariants or slice bounds from the loop invariant [E: github.com/anthropics/rattle/blob/main/skills/rattle/references/errors.md, 2026-12-19]. **Provenance:** `[G]` (`B5.5`), `[D]` (`B6`, `B9`), `[E]`. **Examples:**
    

```rattle
// [from-seed] Positive
for &x in readings {
    if x > limit {
        count += 1;
    }
}
```

**ID:** `RLS-11.6`

**Construct:** Control Transfers (`return`, `break`, `continue`) and Try (`?`)

**Syntax:** `'return' [ expr ]` | `'break' [ LIFETIME ] [ expr ]` | `'continue' [ LIFETIME ]` | `expr '?'` [G].

**Static rules:** All live linear variables MUST be consumed before transferring control out of their scope [I: linearity invariant from B6].

**Dynamic rules:** Structured MIR depth-indexed exits; `?` short-circuits on `Err`/`None` [E: github.com/anthropics/rattle/blob/main/rattle/RELATED_WORK.md, 2026-12-19].

**Obligations:** `return` generates `returns` / `returns-clause-NAME`; `?` generates `in_ok-<x>` and `in_err-<x>` arm steps (even on `Option`) and `returns-in_err-*` goals on early return [E: uploaded:04_repo_bundle_verified_examples_exprc_zlib_ro.txt, 2026-12-19].

**Contract view:** `in_ok-x`/`in_err-x` expose variant fields and `.is` [E: uploaded:01_repo_bundle_all_markdown_documents.txt, 2026-12-19].

**Differences:** `return` inside large `match` arms avoids proof-join blowup [E: github.com/anthropics/rattle/blob/main/skills/rattle/references/errors.md, 2026-12-19].

**Errors:** Unconsumed linear variable on early `return` or `?` [I: linearity rule].

**Pitfalls:** Forgetting to prove postconditions on early-return `?` paths [E: uploaded:04_repo_bundle_verified_examples_exprc_zlib_ro.txt, 2026-12-19].

**Provenance:** `[G]` (`B5.5`), `[E]`, `[I]`.

**Examples:**

  

```rattle
// [from-seed] Positive
if items[i] == key {
    return Some(i);
}
```

**ID:** `RLS-11.7`

**Construct:** `unsafe { }`, `const { }`, `async`, `.await`, and `prove! { }`

**Syntax:** `'unsafe' '{' body '}'` | `'const' '{' body '}'` | `'async' [ 'move' ] { clause } '{' body '}'` | `'async' [ 'move' ] closure` | `expr '.' 'await'` | `'prove' '!' '{' antt '}'` [G].

**Static rules:**

  

1. `async` blocks accept the same contract clauses as `async fn`; `async` closures CANNOT have clauses and CANNOT lend captures yet [G] [D].
    
2. Linear values MUST NOT be live across `.await` (`RLS-7.9`) [D].
    
3. `prove! { P };` MUST NOT appear in `.rs` files or be emitted by a macro, and prevents replacing the function with `f-by_hand` [G] [D] [E: github.com/anthropics/rattle/blob/main/rattle/docs/BY_HAND.md, 2026-12-19]. **Dynamic rules:** `prove!` never executes; `unsafe` executes unchecked machine ops proved in logic; `.await` polls a pinned future [D]. **Obligations:** `prove! { P };` creates goal `prove` and fact `known.prove`; `.await` exposes postcondition as `ensures.lower`; single unsafe blocks MAY be proved by labeling (`'blk: { ... }`) and supplying `f-blk` in `Invariants.antt` [D] [E: github.com/anthropics/rattle/blob/main/skills/rattle/SKILL.md, 2026-12-19]. **Contract view:** `prove!` is invisible to callers [D]. **Differences:** `unsafe` is verified rather than trusted; `async` blocks take contract clauses; `prove!` is Rattle-specific [G] [D]. **Errors:** `async` closure with clauses or borrowing captures is rejected [D]. **Pitfalls:** Combining `prove!` with `f-by_hand` [E: github.com/anthropics/rattle/blob/main/rattle/docs/BY_HAND.md, 2026-12-19]. **Provenance:** `[G]` (`B5.5`), `[D]` (`B6`, `B8`, `B9`), `[E]`. **Examples:**
    

```rattle
// [from-seed] Positive
let (left, right) = (a / 2, b / 2);
prove! { left + right < 256 };
left + right
```

**ID:** `RLS-11.8`

**Construct:** `do { } finally { }` Expression

**Syntax:** `'do' '{' body '}' 'finally' '{' cleanup '}'` (AST node `do_finally(body, cleanup)`) [G].

**Static rules:** Exact typing, jump-interception, linearity, and drop rules are `[?]` (Chapter 24, U-03) [G] [?].

**Dynamic rules:** Exact semantics `[?]`; an elaboration test `rattle/reference/tests/programs/elaboration/finally.rt` exists in the repository [E: uploaded:09_repo_bundle_other_tests_prover_library_runn.txt, 2026-12-19] [?].

**Obligations:** `[?]`.

**Contract view:** `[?]`.

**Differences:** Absent in Rust [I: Rust has no `do ... finally` expression].

**Errors:** Writing `try { ... } finally { ... }` fails because `try` is `Reserved` [G].

**Pitfalls:** Confusing `do` with `try` [G].

**Provenance:** `[G]` (`B4.1`, `B5.5`, `B5.6`), `[E]` (file existence), `[?]`, `[I]`.

**Examples:**

  

```rattle
// [constructed — untested] Syntax per [G] only; semantics [?]
// do { step(); } finally { cleanup(); }
```

# 12. Panics, Abort, Termination, and Failure Modes

**RLS-12.1.** Panics ALWAYS abort immediately with `SIGILL`; there is NO unwinding, NO `catch_unwind`, and NO destructors run on panic [D].

  

**RLS-12.2.** Standard library panics usually write diagnostics to stderr (via `pwritev2` on descriptor 2 at offset `-1`); user `panic!` and `assert!` macros print ONLY in unconfined crates [D] [E: github.com/anthropics/rattle/blob/main/rattle/compiler/backend/refinement/DETAILS.md, 2026-12-19].

  

**RLS-12.3.** Stack overflow silently kills the process with `SIGTRAP` and prints nothing (confirmed behavior despite Issue #68) [D] [E: github.com/anthropics/rattle/issues, 2026-12-19].

  

**RLS-12.4.** The backend refinement theorem (`IsCompiledFrom`) explicitly allows a stack overflow at ANY function call [D] [E: github.com/anthropics/rattle/blob/main/rattle/docs/THREAT_MODEL.md, 2026-12-19]. Consequently, a program that immediately overflows its stack vacuously satisfies ANY contract—including `#[total]` and `ensures`—so running the binary remains necessary to confirm progress [D] [E: github.com/anthropics/rattle/blob/main/rattle/docs/THREAT_MODEL.md, 2026-12-19].

  

**RLS-12.5.** Even a verified `#[total]` executable can still fail at runtime via: (1) stack exhaustion (`ulimit -s`, capped at ~21 TiB if unlimited; thread stack + `thread_overhead` capped at `2^47 - 8192`), (2) heap exhaustion (use `try_*` allocation methods to receive `Err` instead of aborting), (3) thread-creation refusal by Linux, (4) generic `table_space` exhaustion (default 256 MiB) or low `ulimit -v` (`SIGSEGV`), (5) generic type-depth/size/self-containment abort (`max_type_depth`, default 128), or (6) external fatal signals (`SIGKILL`, unblocked `SIGTERM`/`SIGINT`/`SIGQUIT`), `SIGILL` on missing AVX-512 when `uses_avx512`, or `SIGSEGV` if `RDTSC` is disabled via `PR_SET_TSC` [D] [E: github.com/anthropics/rattle/blob/main/rattle/compiler/backend/refinement/DETAILS.md, 2026-12-19].

  

**RLS-12.6.** Calling `.unwrap()` on `Option`/`Result` panics (`SIGILL`) on `None`/`Err` and therefore requires proving `Some`/`Ok` in `#[never_panics]`/`#[total]` code [I: follows `panics_only_if` and abort semantics in B6/B8].

  

# 13. Concurrency

## 13.1 Threads, Scoped Threads, and `JoinHandle`

**RLS-13.1.** Rattle provides `std::thread::spawn`, `std::thread::scope`, `std::thread::Scope`, `std::thread::join`, and `JoinHandle` [D] [E: uploaded:06_repo_bundle_standard_library_sources_and_contr.txt, 2026-12-19].

  

**RLS-13.2.** Neither `JoinHandle::join()` nor `Mutex::lock()` returns a `Result` (there is no unwinding or lock poisoning); callers MUST NOT write `.unwrap()` on `join()` or `lock()` [D] [E: github.com/anthropics/rattle/blob/main/rattle/docs/GUIDE.md, 2026-12-19].

  

**RLS-13.3.** Dropping a `JoinHandle` detaches the thread; joining a `JoinHandle` counts as acquiring a lock at that handle's lock level [D]. Under `std::thread::scope`, spawned closures MAY carry `ensures` clauses whose postconditions flow directly to whoever calls `.join()` [E: uploaded:06_repo_bundle_standard_library_sources_and_contr.txt, 2026-12-19].

  

## 13.2 Mutexes, Lock Levels, and Deadlock Freedom

**ID:** `RLS-13.4`

**Construct:** `Mutex<T>` vs `Mutex<T, Leveled>`

**Syntax:** `Mutex::new(v)` | `Mutex::with_level(v)` (ghost level given in `Invariants.antt`, e.g., `with_level-locked-ghosts = record { level = some 0 }`) [D].

**Static rules:**

  

1. Plain `Mutex<T>` requires no ordering proof and MAY deadlock [D].
    
2. `Mutex<T, Leveled>` requires acquiring locks strictly from highest level to lowest level and releasing every guard [D].
    
3. While any leveled lock is held, EVERY function call MUST be `#[total]` [D].
    
4. `this-call.lock_limit` sets the caller's maximum acquirable level: heap counts as `0`, mutex at level `k` requires `k + 1`, `JoinHandle` counts as its level, and `main-lock_limit` defaults to `2^32` [D].
    
5. Only a program whose `main` is `#[total]` (hence doing no blocking IO) is proved deadlock-free [D] [E: github.com/anthropics/rattle/blob/main/rattle/examples/ray_tracer/README.md, 2026-12-19]. **Dynamic rules:** Futex-based mutex (`library/os`, Drepper 2011) [E: github.com/anthropics/rattle/blob/main/rattle/RELATED_WORK.md, 2026-12-19]. **Obligations:** Proves lock-level ordering (e.g., `total_if { 100 < this-call.lock_limit }`) [D] [E: github.com/anthropics/rattle/blob/main/rattle/examples/ray_tracer/README.md, 2026-12-19]. **Contract view:** `Mutex` is opaque in plain clauses (any two mutexes appear equal) [D]. **Differences:** Returns guard directly (no poisoning `Result`) and supports static deadlock-freedom proofs [D]. **Errors:** Calling `.unwrap()` on `lock()`; acquiring locks out of level order [D]. **Pitfalls:** Expecting deadlock freedom when `main` is `#[unconfined]` [D]. **Provenance:** `[D]` (`B6`, `B8`), `[E]`. **Examples:**
    

```rattle
// [from-external] Positive (rattle/library/std/tests/threads/scoped/src/lib.rt)
use std::thread::Scope;

#[partial]
pub fn seven(scope: &Scope<'_>) -> u32
    ensures { result ≡ 7 }
{
    let worker = scope.spawn(|| ensures { result ≡ 7 } { 7u32 });
    worker.join()
}
```

## 13.3 Atomics, Memory Ordering, and Async Cancellation

**RLS-13.5.** Rattle's weak-memory logic follows RustBelt Meets Relaxed Memory (POPL 2020) and x86-TSO [E: github.com/anthropics/rattle/blob/main/rattle/RELATED_WORK.md, 2026-12-19]. `Ordering::Relaxed` behaves as acquire/release ordering [D] [E: github.com/anthropics/rattle/blob/main/rattle/docs/GUIDE.md, 2026-12-19].

  

**RLS-13.6.** On x86-64, MIR atomic read-modify-write operations (`fetch_or`, etc.) lower to compare-exchange loops that may spin under contention [E: github.com/anthropics/rattle/blob/main/rattle/compiler/backend/refinement/DETAILS.md, 2026-12-19]. In single-threaded whole-program O3 builds where foreign code `IsTame`, the verified `atomics` pass (`make_plain`) MAY rewrite integer `swap`, `fetch`, and `compare_exchange` to plain loads, arithmetic, and stores [E: uploaded:02_repo_bundle_all_markdown_documents.txt, 2026-12-19].

  

**RLS-13.7.** Plain clauses see atomics as opaque; atomic invariants are written via `on_word` and `AtomicInvariant {𝓁}` (`record { each = ...; latest = none }`) in `BY_HAND` proofs [D] [E: github.com/anthropics/rattle/blob/main/rattle/docs/BY_HAND.md, 2026-12-19].

  

**RLS-13.8.** Futures implement `Send`/`Sync` iff their arguments and all values held across `.await` are `Send`/`Sync`; any variable ever borrowed counts as held until the end of its block [D]. Polling a ready future panics; `#[total]` on `async fn` proves only that each `poll` terminates; `canceled { C }` specifies postconditions if dropped before ready [D]. In the Rust dialect, `impl Future` omitting `finish` gets `fn finish(pin self) {}` [D]. Neither `AsyncFn` nor generators exist [D].

  

# 14. Unsafe Code, Raw Memory, `asm fn`, FFI, `Slot`, `Seen`, `MaybeUninit`, and Allocators

## 14.1 `unsafe` Verification Model

**RLS-14.1.** `unsafe` does NOT bypass verification or enter the trusted base: it marks code where the borrow checker cannot synthesize proofs automatically, delegating proof discharge to handwritten separation-logic proofs (`f-by_hand`) verified by AnTT [D] [E: github.com/anthropics/rattle/blob/main/rattle/docs/BY_HAND.md, 2026-12-19].

  

## 14.2 Inline Assembly (`asm fn`)

**ID:** `RLS-14.2`

**Construct:** Verified Inline Assembly Function (`asm fn`)

**Syntax:** `[ attributes ] [ visibility ] [ modifiers ] 'asm' 'fn' Identifier [ generics ] '(' params ')' [ '->' type ] [ predicates ] { clause } '{' body '}'` (exact internal syntax pairing assembly text with the Rattle reference body is `[?]`, Chapter 24, U-09) [G] [E: github.com/anthropics/rattle/blob/main/rattle/examples/zlib/README.md, 2026-12-19] [?].

**Static rules:**

  

1. Requires the `processor` attribute in `BUILD.bazel` / `--processor` for ISA extensions (e.g., `x86-64-v4+vbmi2+vnni+vpopcntdq` for AVX-512) [D] [E: github.com/anthropics/rattle/blob/main/rattle/examples/zlib/README.md, 2026-12-19].
    
2. `asm!` and `core::arch` are NOT supported; use `asm fn` for whole loops [D] [E: github.com/anthropics/rattle/blob/main/skills/rattle/references/large.md, 2026-12-19]. **Dynamic rules:**
    
3. NEVER inlined [E: github.com/anthropics/rattle/blob/main/skills/rattle/references/large.md, 2026-12-19].
    
4. An UNPROVED build executes the `asm fn`'s reference Rattle body instead of its machine code, so performance MUST be timed on a proved build [E: github.com/anthropics/rattle/blob/main/skills/rattle/references/large.md, 2026-12-19].
    
5. Running `uses_avx512` binaries on a host without AVX-512 kills the process with `SIGILL` [E: github.com/anthropics/rattle/blob/main/rattle/compiler/backend/refinement/DETAILS.md, 2026-12-19]. **Obligations:** Both the x86 machine code and the reference Rattle body are proved against the AnTT specification (`IsAssembled`, `IsBuiltWithRoutines`) using `RattleAssembly` proofs [E: github.com/anthropics/rattle/blob/main/rattle/compiler/backend/refinement/DETAILS.md, 2026-12-19]. **Contract view:** Exposed to callers via ordinary `requires`/`ensures` clauses [E: github.com/anthropics/rattle/blob/main/rattle/examples/zlib/README.md, 2026-12-19]. **Differences:** Machine-checked against the formal x86 model, unlike Rust's trusted `asm!` [D] [E: github.com/anthropics/rattle/blob/main/rattle/examples/zlib/README.md, 2026-12-19]. **Errors:** Missing `processor` target for AVX-512 kernels [D]. **Pitfalls:** Benchmarking an `asm fn` under `proved = False` [E: github.com/anthropics/rattle/blob/main/skills/rattle/references/large.md, 2026-12-19]. **Provenance:** `[G]` (`B4.1`, `B5.1`), `[D]` (`B3`, `B6`), `[E]`, `[?]`. **Examples:** Exact body syntax `[?]`; verified AVX-512 kernels live in `rattle/examples/zlib/deflate/src/passes.rt` (`hash_pass` using `vpermb`, `vpmullq`, `vpaddq`, `vmovdqu64`, `vzeroupper`) [E: github.com/anthropics/rattle/blob/main/rattle/examples/zlib/README.md, 2026-12-19].
    

## 14.3 FFI, `extern "Rattle"`, and Foreign Libraries

**RLS-14.3.** Every foreign function's declared contract becomes an unproved AXIOM; a single false foreign contract voids EVERY guarantee including memory safety [D] [E: github.com/anthropics/rattle/blob/main/rattle/docs/THREAT_MODEL.md, 2026-12-19]. Programs with foreign code verify ONLY down to MIR (trusting backend FFI handling, linker, and libc), and every foreign axiom is printed and saved to `NAME.verdict.axioms` [D] [E: github.com/anthropics/rattle/blob/main/rattle/docs/THREAT_MODEL.md, 2026-12-19].

  

**RLS-14.4.** A foreign import taking a raw pointer (`*mut T` / `*const T`) with NO `requires*`/`ensures*` clause asserts that the foreign code DOES NOT TOUCH pointed-to memory; buffer-writing functions like `memset` MUST take `&mut` or declare raw ownership via `requires*`/`ensures*` [E: uploaded:02_repo_bundle_all_markdown_documents.txt, 2026-12-19].

  

**RLS-14.5.** A foreign function returning `&mut` derived from a `&mut` argument `p` initialized to `c` MUST state BOTH `result.old` and the prophecy tie to `p.new`: `ensures { (result.old ≡ c) × (p.new ≡ result.new) };` [E: uploaded:02_repo_bundle_all_markdown_documents.txt, 2026-12-19].

  

**RLS-14.6.** Exporting a Rattle library into a C executable or shared object uses `rattle_exports` + `cc_binary` + `rattle_join` (a program called by foreign code currently requires `proved = False`) and obeys seven mandatory runtime rules [D] [E: uploaded:02_repo_bundle_all_markdown_documents.txt, 2026-12-19]:

  

1. Run or load ONLY the joined file (`rattle_join`), NEVER the raw image (an unjoined image dies before `main`) [E: uploaded:02_repo_bundle_all_markdown_documents.txt, 2026-12-19].
    
2. One image holds at most ONE Rattle library (exporting all its crates' functions) [E: uploaded:02_repo_bundle_all_markdown_documents.txt, 2026-12-19].
    
3. Because only a crate with `main` receives the default allocator, a library using `std` MUST declare a `#[global_allocator]` [E: uploaded:02_repo_bundle_all_markdown_documents.txt, 2026-12-19].
    
4. Each shared object has its own heap; free memory ONLY through the shared object that allocated it [E: uploaded:02_repo_bundle_all_markdown_documents.txt, 2026-12-19].
    
5. Shared objects MUST remain loaded (link with `-z nodelete`) [E: uploaded:02_repo_bundle_all_markdown_documents.txt, 2026-12-19].
    
6. Library init runs first in `.init_array`; calling Rattle earlier (from `.preinit_array`, `.init`, or a dependency `.so` constructor) PANICS [E: uploaded:02_repo_bundle_all_markdown_documents.txt, 2026-12-19].
    
7. Foreign callers may call Rattle from any thread (receiving thread locals on first call, dropped at thread exit unless process exits first), borrowing a default-sized Rattle stack if needed; foreign coroutine stacks MUST NOT reside inside a Rattle stack, and every call MUST return on the calling thread with NO unwinding or `longjmp` across it [E: uploaded:02_repo_bundle_all_markdown_documents.txt, 2026-12-19].
    

**RLS-14.7.** `#[link]`, `extern "system"`, and statics in `extern` blocks are unsupported [D]. `extern "Rattle"` links Rattle-ABI functions (the reference front end does not check that every `extern "Rattle"` has a definition; complete surface rules are `[?]`, Chapter 24, U-09) [E: uploaded:02_repo_bundle_all_markdown_documents.txt, 2026-12-19] [?].

  

## 14.4 `Slot<T>`, `Seen<T>`, `MaybeUninit<T>`, and Allocators

**RLS-14.8.** `std::slot::Slot<T>` (and heap `Slots`) provides flagless room for `T` modeled as `Option T`; `put`, `get`, `get_mut`, `take`, and `clear` are SAFE (all except `put` require proving `Some`); `Slot<T>` NEVER drops its value (`slot::empty_array()`, `slot::values`) [D] [E: github.com/anthropics/rattle/blob/main/skills/rattle/SKILL.md, 2026-12-19].

  

**RLS-14.9.** `std::cell::Seen<T>` is a zero-sized snapshot created via `Seen::of(&x)` whose `.1` projection exposes the snapshotted value in clauses (`ghost within: { left ≤ start.1 }`) [D].

  

**RLS-14.10.** `MaybeUninit::zeroed`, `MaybeUninit::assume_init_read`, `ManuallyDrop::take`/`drop`, `align_to`, `offset_of!`, and parts of `Box::new_uninit`/`spare_capacity_mut` reside in `mem/unproved.rt` and yield NO verdict if reached (require `proved = False`) [D].

  

**RLS-14.11.** Rattle omits `GlobalAlloc` in favor of a verified `Allocator` trait (`allocate`, `allocate_zeroed`, `reallocate`, deallocation) lending each block with one linear right to free; allocation/freeing are total on a fair run (`try_*` returns `Err`, others abort) [D]. Standard allocators are `Heap` (Mimalloc-inspired), `Global` (`#[global_allocator]` or `Heap`), `arena`, and `bump` (`String`, maps, `VecDeque`, `Rc`, `Arc` do NOT accept custom allocators) [D] [E: github.com/anthropics/rattle/blob/main/rattle/RELATED_WORK.md, 2026-12-19].

  

# 15. The Contract Language

> **PROVISIONAL NOTICE (****`RLS-15.0`****):** Repository documentation explicitly marks the contract clause syntax in this chapter as **PROVISIONAL** ("The syntax in this section is still changing") [D] [E: uploaded:02_repo_bundle_all_markdown_documents.txt, 2026-12-19].
> 
>   

## 15.1 Clause Placement and Per-Construct Clause Specifications

**RLS-15.1.** (`PROVISIONAL`) Contract clauses stand after the signature and `where` predicates, in ANY order, before `;` or `{ body }`; braced text is AnTT, never runs, sees mathematical value models, and multi-line clauses MUST begin on a line below `{` [G] [D].

  

### 15.1.1 `requires` Clause

**ID:** `RLS-15.2` (`PROVISIONAL`)

**Construct:** Precondition Clause (`requires`)

**Syntax:** `'requires' [ Identifier ] '{' antt '}'` [G] [D].

**Static rules:** MAY appear multiple times; MAY name parameters, ghost parameters, `specs`, `types`, `contracts`, prelude, and `ghost` imports; MUST NOT reference `result` or `.new` [D] [I: exit values not yet produced at entry].

**Dynamic rules:** Erased; NEVER checked at runtime [D].

**Obligations:** Every verified caller proves `<callee>-requires` (or `<callee>-requires-clause-NAME`) [D] [E: uploaded:04_repo_bundle_verified_examples_exprc_zlib_ro.txt, 2026-12-19].

**Contract view:** Lone unnamed `requires` is `known.requires`; multiple `requires` become `known.requires.NAME` or `known.requires.unnamed-2` [D] [E: github.com/anthropics/rattle/blob/main/skills/rattle/SKILL.md, 2026-12-19].

**Differences:** AnTT `Type 0` proposition, never Rust `bool` [D].

**Errors:** Unsatisfiable `requires { ⊥ }` proves any body vacuously [E: github.com/anthropics/rattle/blob/main/skills/rattle/references/errors.md, 2026-12-19].

**Pitfalls:** Naming parameters `specs`/`types`/`contracts` (shadows modules) or forgetting `.now` on `&T` [D].

**Provenance:** `[G]` (`B5.5`), `[D]` (`B8`), `[E]`, `[I]`.

**Examples:**

  

```rattle
// [from-external] Positive (rattle/tests/language/proved/src/main.rt)
requires ordered { start ≤ end }
requires within { end ≤ length all.now }
```

### 15.1.2 `ensures` Clause

**ID:** `RLS-15.3` (`PROVISIONAL`)

**Construct:** Postcondition Clause (`ensures`)

**Syntax:** `'ensures' [ Identifier ] '{' antt '}'` [G] [D].

**Static rules:** MAY appear multiple times; MAY reference `result` and `.new` on `&mut` parameters in addition to everything visible in `requires` [D].

**Dynamic rules:** Erased; NEVER checked at runtime [D].

**Obligations:** Callee proves `returns` (single unnamed) or `returns-clause-NAME` (named) on every normal return [D].

**Contract view:** Callers read callee postconditions via `known.<call>.ensures.value` (unnamed) or `known.<call>.ensures.NAME` (named) [D] [E: github.com/anthropics/rattle/blob/main/skills/rattle/references/errors.md, 2026-12-19].

**Differences:** `result` is always bound without needing a name in the signature [D].

**Errors:** Treating unnamed `known.g.ensures` as a bare proof instead of `.ensures.value` [E: github.com/anthropics/rattle/blob/main/skills/rattle/references/errors.md, 2026-12-19].

**Pitfalls:** Writing incomplete `ensures` that pass on buggy code (always mutate the body to confirm proof failure) [E: github.com/anthropics/rattle/blob/main/skills/rattle/references/errors.md, 2026-12-19].

**Provenance:** `[G]` (`B5.5`), `[D]` (`B8`), `[E]`.

**Examples:**

  

```rattle
// [from-seed] Positive
ensures hit { (i : ℕ) → result ≡ Some i → item_at items.now i ≡ Some key }
ensures miss { result ≡ None → (i : ℕ) → item_at items.now i ≢ Some key }
```

### 15.1.3 `ghost` Parameter Clause

**ID:** `RLS-15.4` (`PROVISIONAL`)

**Construct:** Ghost Function Parameter (`ghost x: { X }`)

**Syntax:** `'ghost' Identifier ':' '{' antt '}'` [G] [D].

**Static rules:** Visible ONLY to clauses and proofs; callers supply values in `proofs/Invariants.antt` (`below-ghosts = record { limit = 5 }`), where `-ghosts` sees ONLY caller parameters `args.*` (never local variables—wrap in a helper if a local is needed) [D] [E: github.com/anthropics/rattle/blob/main/skills/rattle/references/errors.md, 2026-12-19].

**Dynamic rules:** Erased at runtime [D].

**Obligations:** Desugars to outer dependent quantifier `(x : X) → ...` around the spec [D].

**Contract view:** Bound as `x : X` across sibling clauses [D].

**Differences:** Passed out-of-band in `Invariants.antt`, unlike Verus/Dafny inline ghost args [D].

**Errors:** `"record ...f-plain_parameters has no field b"` when citing a local in `-ghosts` [E: github.com/anthropics/rattle/blob/main/skills/rattle/references/errors.md, 2026-12-19].

**Pitfalls:** Trying to pass ghost values inside Rattle call parentheses [D].

**Provenance:** `[G]` (`B5.5`), `[D]` (`B8`), `[E]`.

**Examples:**

  

```rattle
// [constructed — untested] Positive
pub fn step(x: u8) -> u8 ghost cap: { ℕ } requires { (x < cap) × (cap < 256) } { x + 1 }
```

### 15.1.4 `total_if`, `panics_only_if`, `canceled`, and `for "target"`

**ID:** `RLS-15.5` (`PROVISIONAL`)

**Construct:** `total_if` Clause

**Syntax:** `'total_if' '{' antt '}'` [G] [D].

**Static rules:** States condition `T` under which the function MUST terminate (e.g., `total_if { 100 < this-call.lock_limit }`) [D] [E: github.com/anthropics/rattle/blob/main/rattle/examples/ray_tracer/README.md, 2026-12-19].

**Dynamic rules:** Erased [D].

**Obligations:** A `#[total]` caller gets goal `<callee>-ends` requiring proof of `T` [D].

**Contract view:** Desugars to `total_if T (panics_only_if K) P run Q` [D].

**Differences:** Conditional termination clause absent from Rust [D].

**Errors:** Unproved `-ends` goal in total caller [D].

**Pitfalls:** Forgetting loop measures when `total_if` holds [D].

**Provenance:** `[G]` (`B5.5`), `[D]` (`B8`), `[E]`.

**Examples:**

  

```rattle
// [from-external] Positive (rattle/examples/ray_tracer/README.md)
total_if { 100 < this-call.lock_limit }
```

**ID:** `RLS-15.6` (`PROVISIONAL`)

**Construct:** `panics_only_if` Clause

**Syntax:** `'panics_only_if' '{' antt '}'` [G] [D].

**Static rules:** States condition `K` necessary for a panic; `panics_only_if { ⊥ }` proves absolute panic freedom even on generic functions (whereas `#[never_panics]` allows generic bound panics) [D] [E: github.com/anthropics/rattle/blob/main/skills/rattle/references/errors.md, 2026-12-19].

**Dynamic rules:** Erased [D].

**Obligations:** Callee proves panic sites imply `K`; `#[never_panics]` callers get `<callee>-allowed` [D] [E: github.com/anthropics/rattle/blob/main/skills/rattle/references/errors.md, 2026-12-19].

**Contract view:** `partial (panics_only_if K) P run Q` [D].

**Differences:** Granular panic condition predicate [D].

**Errors:** Open `keep-allowed` under `#[never_panics]` on generic fn fixed by `panics_only_if { ⊥ }` [E: github.com/anthropics/rattle/blob/main/skills/rattle/references/errors.md, 2026-12-19].

**Pitfalls:** Using `#[never_panics]` on a generic function that calls no bound methods [E: github.com/anthropics/rattle/blob/main/skills/rattle/references/errors.md, 2026-12-19].

**Provenance:** `[G]` (`B5.5`), `[D]` (`B8`), `[E]`.

**Examples:**

  

```rattle
// [from-external] Positive (rattle/library/std/tests/threads/scoped/src/lib.rt)
#[partial]
pub fn never_panics() -> u32
    panics_only_if { ⊥ }
{
    std::thread::scope(|_| panics_only_if { ⊥ } { 1u32 })
}
```

**ID:** `RLS-15.7` (`PROVISIONAL`)

**Construct:** `canceled` Clause

**Syntax:** `'canceled' '{' antt '}'` [G] [D].

**Static rules:** Valid on `async fn` and `async` blocks; states postcondition `C` holding when the future is dropped before completing (`Ready`) [D].

**Dynamic rules:** Erased [D].

**Obligations:** Verified across every `.await` suspension point (`by_cancel` in `logic/futures`) [E: uploaded:07_repo_bundle_logic_mir_semantics_program_logi.txt, 2026-12-19].

**Contract view:** `IsUnfinished self → Canceled π` [E: uploaded:07_repo_bundle_logic_mir_semantics_program_logi.txt, 2026-12-19].

**Differences:** Formal async cancellation safety contract [D].

**Errors:** Failing cancellation invariant at a yield point [E: uploaded:07_repo_bundle_logic_mir_semantics_program_logi.txt, 2026-12-19].

**Pitfalls:** Assuming `ensures` covers canceled futures (`ensures` holds only on `Ready` return) [D].

**Provenance:** `[G]` (`B5.5`), `[D]` (`B8`), `[E]`.

**Examples:**

  

```rattle
// [constructed — untested] Positive
pub async fn step() canceled { ⊤ } {}
```

**ID:** `RLS-15.8` (`PROVISIONAL`)

**Construct:** System-Call IO Clauses (`requires io`, `always io`, `ensures io`)

**Syntax:** `( 'requires' | 'always' | 'ensures' ) 'io' '{' antt '}'` [G] [D].

**Static rules:** Expresses contracts over the thread's Linux syscall trace via `io.old`, `io.new`, and `io.log` (`List Exchange`, where `Exchange` has `request.{name, arguments, sent}`, `received`, `result : ℤ`) [D] [E: uploaded:03_repo_bundle_language_tests_programs_first_pr.txt, 2026-12-19]. `always io` MUST hold at EVERY step including abort/OOM (`OnCourse` in `zlib`) [E: github.com/anthropics/rattle/blob/main/rattle/examples/zlib/README.md, 2026-12-19].

**Dynamic rules:** Erased [D].

**Obligations:** Desugars via `owning A B run`; branch/loop steps record `.io`, calls expose `ensures.io` [D] [E: uploaded:01_repo_bundle_all_markdown_documents.txt, 2026-12-19].

**Contract view:** Uses `Rattle.std.specs.System.Io` (`Exchange`, `Own`, `Kept`, `fs::logged::{Logged,Stream,Accessor}`) [D] [E: uploaded:03_repo_bundle_language_tests_programs_first_pr.txt, 2026-12-19].

**Differences:** Native syscall-trace specification [D].

**Errors:** Doing IO without `io` clauses or `#[unconfined]` [D].

**Pitfalls:** Thinking `ensures io` proves what physically persists on disk (it specifies syscalls only) [D] [E: github.com/anthropics/rattle/blob/main/rattle/docs/THREAT_MODEL.md, 2026-12-19].

**Provenance:** `[G]` (`B5.5`), `[D]` (`B8`, `B11`), `[E]`.

**Examples:**

  

```rattle
// [constructed — untested] Positive
#[partial]
pub fn silent() ensures io { io.new ≡ io.old } {}
```

**ID:** `RLS-15.9` (`PROVISIONAL`)

**Construct:** Starred Ownership Clauses (`requires*`, `ensures*`)

**Syntax:** `( 'requires' | 'ensures' ) '*' [ Identifier ] '{' antt '}'` [G] [D].

**Static rules:** Specifies raw separation-logic `Formula` ownership taken or returned (e.g., `requires* { specs.bytes_at target (specs.size_of T-name) }`); functions using them are proved via `BY_HAND` [D] [E: github.com/anthropics/rattle/blob/main/rattle/docs/BY_HAND.md, 2026-12-19].

**Dynamic rules:** Erased [D].

**Obligations:** Desugars via `owning A B run`; discharged via `by_contract`, `only_starred`, `without_starred`, `starred_part`, `starred_size`, `starred_fact` [D] [E: github.com/anthropics/rattle/blob/main/rattle/docs/BY_HAND.md, 2026-12-19].

**Contract view:** `mean` translates `Formula` (`⋆`) to separation-logic `Assertion` (`∗`) [E: github.com/anthropics/rattle/blob/main/rattle/docs/BY_HAND.md, 2026-12-19].

**Differences:** Raw heap ownership transfer in unsafe/FFI signatures [D].

**Errors:** Omitting `requires*` on pointer-writing FFI functions produces an unsound axiom [E: uploaded:02_repo_bundle_all_markdown_documents.txt, 2026-12-19].

**Pitfalls:** Writing ordinary propositions inside `requires*` instead of separation-logic `Formula` values [E: github.com/anthropics/rattle/blob/main/rattle/docs/BY_HAND.md, 2026-12-19].

**Provenance:** `[G]` (`B5.5`), `[D]` (`B8`), `[E]`.

**Examples:**

  

```rattle
// [from-external] Positive (rattle/docs/BY_HAND.md)
requires* { specs.bytes_at target (specs.size_of T-name) }
```

**ID:** `RLS-15.10` (`PROVISIONAL`)

**Construct:** Raw Specification Clause (`spec`, `spec rows`, `spec defaults`)

**Syntax:** `'spec' [ 'rows' | 'defaults' ] '{' antt '}'` [G] [D].

**Static rules:** `spec { λ run. ... }` writes an arbitrary predicate over the MIR run directly; `spec rows` gives hand-written triples; `spec defaults` proves other clauses imply `#[total]` defaults [D]. A `spec` citing sibling `requires`/`ensures` MUST match exact form `λ run. total_if (λ call _. bounds-end call) (λ call _. panics_only_if (bounds-panic call)) requires run ensures` [D]. Conditions MUST be one `λ` binding `this-call`, every parameter (and `result` for `post`), plus one trailing `_` under `#[track_caller]` [D].

**Dynamic rules:** Erased [D].

**Obligations:** Proved directly against MIR semantics (`goals.f`) [D].

**Contract view:** Underlying primitive for which all other clauses are sugar [D].

**Differences:** Direct escape hatch to full program-logic predicates [D].

**Errors:** Wrong `λ` arity (especially forgetting `_` on `#[track_caller]`) [D].

**Pitfalls:** Deviating from the canonical `spec` shape when combining with sibling `requires`/`ensures` [D].

**Provenance:** `[G]` (`B5.5`), `[D]` (`B8`).

**Examples:**

  

```rattle
// [constructed — untested] Positive: canonical spec shape from B8
// spec { λ run. total_if (λ call _. bounds-end call) (λ call _. panics_only_if (bounds-panic call)) requires run ensures }
```

**ID:** `RLS-15.11` (`PROVISIONAL`)

**Construct:** Per-Target Contract Clause (`for "target"`)

**Syntax:** `'for' StringLiteral '{' antt '}'` [G] [E: modulovalue.com/blog/bugs-in-a-verified-parser/, 2026-12-19].

**Static rules:** Specifies a contract scoped to a concrete target (e.g., `for "x86-64-v3" { .. }`); MUST NOT directly follow `-> impl Trait` due to parser Bug #3 (`RLS-4.6`); exact target-string set and composition semantics with sibling clauses remain `[?]` (Chapter 24, U-04) [G] [E: modulovalue.com/blog/bugs-in-a-verified-parser/, 2026-12-19] [?].

**Dynamic rules:** Erased [I: contract clause erasure].

**Obligations:** Target-conditional obligations `[?]`.

**Contract view:** `[?]`.

**Differences:** Absent from Rust [G].

**Errors:** `fn f() -> impl Copy for "x86-64-v3" { .. } { 1 }` is rejected by parser Bug #3 [E: modulovalue.com/blog/bugs-in-a-verified-parser/, 2026-12-19].

**Pitfalls:** Combining `for "..."` immediately after an `impl Trait` return type [E: modulovalue.com/blog/bugs-in-a-verified-parser/, 2026-12-19].

**Provenance:** `[G]` (`B5.5`), `[E]`, `[?]`, `[I]`.

**Examples:**

  

```rattle
// [from-external] Positive vs Negative (modulovalue.com/blog/bugs-in-a-verified-parser/)
// fn f() -> u8 for "x86-64-v3" { .. } { 1 }         // accepted
// fn f() -> impl Copy for "x86-64-v3" { .. } { 1 }  // rejected (Bug #3)
```

### 15.1.5 Function and Crate Marks (`#[total]`, `#[never_panics]`, `#[partial]`, `#[unconfined]`)

**ID:** `RLS-15.12`

**Construct:** Contract Effect Marks

**Syntax:** `#[total]`, `#[never_panics]`, `#[partial]`, `#[unconfined]`, `#![total]`, `#![never_panics]`, `#![total(derives)]` [G] [D].

**Static rules:**

  

1. `#[total]` proves no panic, termination on a fair schedule, and no blocking IO (except via foreign functions whose axiom states return) [D].
    
2. `#[never_panics]` proves no panic (modulo generic bound panics unless `panics_only_if { ⊥ }`) [D].
    
3. `#[partial]` cancels `#![total]` on a function, `main`, `#[test]`, or type (for derived `Drop`) [D] [E: github.com/anthropics/rattle/blob/main/skills/rattle/references/errors.md, 2026-12-19].
    
4. `#[unconfined]` permits exit and arbitrary IO (`println!`); on `main`, forbids `#[total]` and `ensures` (while still permitting `limited_to`); on trait impls, MUST sit on the specific impl method doing IO [D].
    
5. `#![total(derives)]` marks derived functions total while exempting author-written (or author-macro-written) bodies [D].
    
6. `#[test]` functions inherit crate `#![total]`; mark panicking `assert!`/`assert_eq!` tests `#[partial]` [E: github.com/anthropics/rattle/blob/main/skills/rattle/references/errors.md, 2026-12-19]. **Dynamic rules:** Compile-time effect constraints only [D]. **Obligations:** See desugaring table `RLS-15.13` [D]. **Contract view:** Desugars via `bounds-end` and `bounds-panic` [D]. **Differences:** Rattle-specific effect marks [D]. **Errors:** Open `assert_eq!abort-...-allowed` during `bazel build` when a `#[test]` lacks `#[partial]` in a `#![total]` crate [E: github.com/anthropics/rattle/blob/main/skills/rattle/references/errors.md, 2026-12-19]. **Pitfalls:** Combining `println!` with `ensures` on `main` [E: github.com/anthropics/rattle/blob/main/skills/rattle/references/errors.md, 2026-12-19]. **Provenance:** `[G]` (`B5.1`), `[D]` (`B8`), `[E]`. **Examples:**
    

```rattle
// [constructed — untested] Positive
#![total]
#[test]
#[partial]
fn check() { assert_eq!(2u8 + 2, 4); }
```

## 15.2 Desugaring Table from Marks and Clauses to AnTT Triples

**RLS-15.13.** Every clause/mark combination desugars to MIR-run triples as tabulated below [D]:

  

|**Written Form**|**Desugared AnTT Triple**|**Semantics**|**Provenance**|
|---|---|---|---|
|(no clauses/marks)|`partial any_effects ⊤ run ⊤`|Safe; no IO except via args/statics; may panic or diverge|[D]|
|`requires { P } ensures { Q }`|`partial any_effects P run Q`|Partial functional correctness|[D]|
|`... panics_only_if { K }`|`partial (panics_only_if K) P run Q`|Panics only if `K` (`⊥` = never)|[D]|
|`... total_if { T } panics_only_if { K }`|`total_if T (panics_only_if K) P run Q`|Terminates when `T` holds|[D]|
|`#[never_panics]`|`partial (panics_only_if (bounds-panic call)) P run Q`|`bounds-panic call` = `⊥` when no generic bounds|[D]|
|`#[total]`|`total_if (bounds-end call) (panics_only_if (bounds-panic call)) P run Q`|`bounds-end call` = `⊤` and `bounds-panic call` = `⊥` when no bounds (`total`)|[D]|
|`ghost x: { X }` + spec `S`|`(x : X) → S`|Outer dependent quantifier|[D]|
|`requires* { A } ensures* { B }` or `io`|`owning A B run`|Separation-logic / IO ownership frame|[D]|
|Effect wrapper|`limited_to ALLOWS this-clauses run`|`ALLOWS` ∈ `{all_but system_calls, no_effects, any_effects, panics_only_if K}`|[D]|
|Thread-account triples|`partial_triple`, `total_triple`, `acquiring A debt T run Q`, `releasing A debt run`|Lock/thread-account triples in stdlib|[D]|

## 15.3 Allowances (`specs/Allows.antt`), Value-Model Table, Scope, and Escaping

**RLS-15.14.** Reserved file `specs/Allows.antt` constrains effects across module paths using `(path, Allowance)` pairs (`::` separator; `""` = crate root) with six allowances: `no_more`, `heap_aborts`, `fallible_allocations`, `allocations`, `calls_named [ "openat", "close" ]`, and `unrestricted` [D].

  

**RLS-15.15.** Clauses see Rattle values strictly through the mathematical model mapping below [D] [E: github.com/anthropics/rattle/blob/main/skills/rattle/SKILL.md, 2026-12-19]:

  

|**Rattle Type / Code**|**AnTT Type / Expression in Clauses**|**Critical Rules**|**Provenance**|
|---|---|---|---|
|`u8`..`u128`, `usize`|`ℕ` (`Prim.Native.Nat`)|Subtraction saturates at `0`; `usize` width via `ThisTarget`/`usize_bits`|[D]|
|`i8`..`i128`, `isize`|`ℤ` (`RattleIntegers.Integer`)|Use `pos n`, `negsuc n`, `+ℤ`, `-ℤ`, `*ℤ`, `<ℤ`, `≤ℤ`; `-5` = `pos 0 -ℤ pos 5`|[D] [E: uploaded:03_repo_bundle_language_tests_programs_first_pr.txt, 2026-12-19]|
|`bool`|`Bool`|Data value (`true`/`false`), NOT a proposition (`b ≡ true`, `ltb a 3`)|[D]|
|`f32`, `f64`|`Float`|Unsupported by `auto`; use `RattleFloats`|[D]|
|`char`|`ℕ`|Code point|[D]|
|`&str`, `String`|`List ℕ`|UTF-8 bytes; string literals need `bytes "ab"` (`text.TextBytes`)|[D] [E: github.com/anthropics/rattle/blob/main/skills/rattle/references/errors.md, 2026-12-19]|
|`Vec<T>`, `[T; N]`, `&[T]`|`List T`|`xs[i]` → `get_elem? xs i ≡ Some v`; writes → `set xs i v`|[D]|
|`Box<T>`|`T`|Transparent|[D]|
|`x: &T`|`RefValue T`|`x.now` in clauses/invariants; bare `now.x` in measures|[D] [E: github.com/anthropics/rattle/blob/main/skills/rattle/SKILL.md, 2026-12-19]|
|`x: &mut T`|Mutable pair|`x.old` (entry / current in invariant) and `x.new` (borrow end); `&mut [T]` keeps length|[D] [E: github.com/anthropics/rattle/blob/main/skills/rattle/SKILL.md, 2026-12-19]|
|`(A, B, C)`|`A × B × C`|Flat 0-indexed `.0`, `.1`, `.2` (arity 2..12)|[D]|
|`Option<T>`, `Result<T, E>`|`Option T`, `Result T E`|`Some`/`None`, `Ok`/`Err`|[D]|
|`enum E`, `struct S`, `const K`|`types.Variant`, `types.K`, `types.m-E`|Tuple fields `.field-0`; specs import `from Rattle.CRATE.types use E, Variant`|[D] [E: github.com/anthropics/rattle/blob/main/skills/rattle/references/errors.md, 2026-12-19]|
|`HashMap`/`HashSet`, `BTreeMap`/`BTreeSet`|`List (K × V)` / `List K`|Unordered for Hash; ordered for BTree|[D]|
|`Slot<T>`, `Seen<T>`|`Option T`, snapshot `.1`|`Slot` never drops; `Seen::of(&x)` captures `.1`|[D]|
|`Cell`, `RefCell`, `OnceCell`, `Mutex`, atomics, `Weak`|Opaque|Any two values are equal in plain clauses|[D]|
|Closure captures|`s-part`, `w`|`s.part` → `s-part`; `&`-captured `w` omits `.now`|[D]|

**RLS-15.16.** Clauses automatically have in scope: parameters, `result`, `specs`, `types`, `contracts`, `RattleGenerated.Prelude` (`Bool Err List None Ok Option Result Some [] ThisTarget bit_and bit_or bit_xor cond drop eqb false inl inr leb length ltb max min not pos refl take true ℕ ℤ ⊤` and operators `◌%◌ ◌&&◌ ◌*◌ ◌*ℤ◌ ◌++◌ ◌+◌ ◌+ℤ◌ ◌-◌ ◌-ℤ◌ ◌/◌ ◌<◌ ◌<ℤ◌ ◌>◌ ◌^◌ ◌||◌ ◌↔◌ ◌∷◌ ◌≡◌ ◌≢◌ ◌≤◌ ◌≤ℤ◌ ◌≥◌ ◌⊎◌`), AnTT built-ins (`× → ⊥ ¬ tt absurd`), and file-level `ghost { ... };` imports [D] [E: github.com/anthropics/rattle/blob/main/skills/rattle/SKILL.md, 2026-12-19]. Clauses CANNOT call Rattle functions or reference unimported module paths like `std.List.map` [D] [E: uploaded:02_repo_bundle_all_markdown_documents.txt, 2026-12-19].

  

**RLS-15.17.** Inside a clause pattern, ANY unimported or constant name binds a fresh variable (`Some LIMIT ↦ ...` matches ANY `Some`!): ALWAYS write `result ≡ Some types.LIMIT` [D] [E: github.com/anthropics/rattle/blob/main/rattle/docs/THREAT_MODEL.md, 2026-12-19].

  

**RLS-15.18.** Rattle parameters or functions matching AnTT reserved words (`data`, `record`, `module`, `package`, `open`, `elim`, `axiom`, `abbrev`, `unfold`, `unfolding`, `unfoldable`, `ruleset`, `mutual`, `infix`, `infixl`, `infixr`, `Type`, `coe`, `fcoe`, `tcoe`, `com`, `hcom`) MUST be escaped with guillemets (`«data»`, `abbrev pub «open» {𝓁} : open-given {𝓁, _}`) [D]. A parameter MUST NOT be named `deriving`, nothing bound in a clause MAY be named `tt`, and bindings named `specs`/`types`/`contracts` hide those modules [D].

  

## 15.4 Invariants, `Model`, `Owns`, `#[keyed_by]`, Derived Contracts, `main`, and Closures

**RLS-15.19.** `ghost` struct fields (`ghost even: { n % 2 ≡ 0 }`) state type invariants proved on construction and mutation and assumed on use; generic ghost fields referencing type-parameter values require `X-is_parametric` in `Invariants.antt` [D].

  

**RLS-15.20.** `impl Model for T` (`use std::marker::Model;`) defines `ghost Value = { ... };` and per-constructor field lambdas (`ghost Even = { λ n. n };`; prefix `make_Value`/`make_any`/`make_given` if the struct is named `Value`/`any`/`given`) [D]. All `pub` fields MUST precede private fields; recursive models where every variant recurs need `ghost any = { ... };`; private methods expose a modeled invariant only after reading a field (`let _ = &self.n;`), and external callers see it only if repeated in `ensures` [D] [E: github.com/anthropics/rattle/blob/main/skills/rattle/references/errors.md, 2026-12-19].

  

**RLS-15.21.** `unsafe impl Owns for T` defines separation-logic ownership via `Value`, `decode`, `definition` (`record { owned = ...; lent = ...; pinned = ... }`), plus optional `facts` (`X-facts-by_hand`), `keeps_invariants`, `reads_ends`, `agrees` (`X-agrees`), `is_elastic`, `given`, and `allows` [D] [E: github.com/anthropics/rattle/blob/main/rattle/docs/BY_HAND.md, 2026-12-19].

  

**RLS-15.22.** `#[keyed_by(Ord)]` (or `Hash`/`BuildHasher`) ties a generic wrapper's invariant to bound members (`T-Ord.cmp`) [D].

  

**RLS-15.23.** Derived impls carry standard contracts: `Clone` ensures `is_clone` (for handwritten `Clone`, add `ghost is_clone = { λ a b. b ≡ a };` and `IsEquality T-Clone.is_clone`; `ExactClone` adds `K-Clone-exact`); `Default`, `Debug` (`shows`), comparisons, and `Hash` propagate field facts; derived `Drop` is `#[total]` if all fields are total, non-recursive, no `dyn`, and not `#[partial]` [D] [E: github.com/anthropics/rattle/blob/main/skills/rattle/references/errors.md, 2026-12-19].

  

**RLS-15.24.** `main` sits at crate root with zero parameters and returns `()` or `u8` (`result` = exit status); only `main`'s verdict covers system calls, panics, and heap aborts end-to-end; other functions read arguments via `env.arguments this-call.ends` [D].

  

**RLS-15.25.** Closure contracts follow the return type and REQUIRE a braced body: `|n: u8| -> u8 requires { n < 9 } ensures { result ≡ n + 1 } { n + 1 }` [G] [D]. Passing a function by name produces a closure inheriting its contract; `FnMut` with written `ensures` automatically ensures `after.x ≡ x` for read-only captures; hash claims MUST name collisions explicitly (`result ≡ file ⊎ Collide result file`) [D].

  

# 16. Proofs

## 16.1 Generated Virtual Modules and File Boilerplate

**RLS-16.1.** The compiler synthesizes five virtual AnTT modules per crate (no `.antt` files exist for them on disk; do NOT search the filesystem for them): `Rattle.CRATE.crate.needs` (`NAME-needs {𝓁}`, `NAME-GOAL-goal {𝓁}`, `NAME-at-GOAL {𝓁}`), `Rattle.CRATE.crate.given` (`NAME-given {𝓁, _}`), `Rattle.CRATE.crate.goals` (`goals.f {𝓁}` for `BY_HAND` and `goals.X-facts {𝓁}`), `Rattle.CRATE.contracts`, and `Rattle.CRATE.types` [D] [E: github.com/anthropics/rattle/blob/main/skills/rattle/SKILL.md, 2026-12-19].

  

**RLS-16.2.** Every proof/invariant file citing Rattle goals MUST open with `from RattleGenerated.Prelude use ThisTarget` followed by `mod <name> ⦃this_target : ThisTarget⦄ where` (with `mod proofs` in `proofs/Lib.antt`, `mod invariants` in `proofs/Invariants.antt`, `mod impls` in `specs/Impls.antt`, `mod impl_proofs` in `proofs/Impls.antt`, or `mod proofs {𝓁} ⦃this_target : ThisTarget⦄ where` in `BY_HAND` files) [D] [E: github.com/anthropics/rattle/blob/main/rattle/docs/BY_HAND.md, 2026-12-19].

  

## 16.2 Goal Naming and `known` Record Structure

**RLS-16.3.** Every generated goal receives `known` (type `needs.f-at-GOAL`) with one field per execution step (writing `known.zzz` prints all valid fields; `f = record { zzz = tt }` prints all goals of `f`) [D] [E: github.com/anthropics/rattle/blob/main/skills/rattle/references/errors.md, 2026-12-19]:

  

|**Construct / Step**|**`known` Step Pattern**|**Fields on Step**|**Goal Name Pattern**|**Provenance**|
|---|---|---|---|---|
|Function start|`args`, `requires`, `target`|Parameters; `.NAME` / `.unnamed-2` (multi-requires) or bare `known.requires`|—|[E: uploaded:01_repo_bundle_all_markdown_documents.txt, 2026-12-19]|
|Call `let y = g(x)`|`g` or `g-y` (`-2` or arm name on repeats)|`.result`, `.ensures.value` / `.ensures.NAME`, `.ensures.plain`, `.ensures.io`, `.ensures.lower` (post-`await`)|`g-requires`, `g-requires-clause-NAME`, `g-ends`, `g-allowed`|[E: uploaded:01_repo_bundle_all_markdown_documents.txt, 2026-12-19]|
|Operator|Result variable name (e.g., `sum`)|`.result`, `.is`|`overflow_add-*`, `overflow_shr-*`, `not_nan_mul-*`|[E: uploaded:04_repo_bundle_verified_examples_exprc_zlib_ro.txt, 2026-12-19]|
|Index / slice|`element-a`|`.value`, `.is` (`get_elem? a i ≡ Some v`)|`index-requires`|[E: uploaded:03_repo_bundle_language_tests_programs_first_pr.txt, 2026-12-19]|
|`&mut` borrow|`borrow-p`, later `end-p`|`.new`, slice `.length`; `end-p` equation|—|[E: uploaded:01_repo_bundle_all_markdown_documents.txt, 2026-12-19]|
|Test / branch join|`if-<cond>` (embeds constants, e.g., `if-offset-lt1024`), `loop-i-test`|`.is` (in arm); `.branch`, changed places, `.io` (post-join)|—|[E: uploaded:01_repo_bundle_all_markdown_documents.txt, 2026-12-19]|
|`match` / enum cast / `?`|`in-Variant`, `match-e`, `in_ok-x`, `in_err-x`|Variant fields, `.is`; cast adds `.value`, `.range`, `.branch`|`returns-in_err-*-clause-*`|[E: uploaded:04_repo_bundle_verified_examples_exprc_zlib_ro.txt, 2026-12-19]|
|Loop|Label (`scan`), `loop-given`, `loop-<var>`|Changed places, `.io`, `.invariant`|`loop-X-init`, `loop-X-preserved`, `loop-X-measure`|[D] [E: uploaded:01_repo_bundle_all_markdown_documents.txt, 2026-12-19]|
|`prove!` / struct invariant|`prove`, `fields_of-self`|`known.prove`, struct fields|`prove`, `invariant_of-self`|[D] [E: uploaded:03_repo_bundle_language_tests_programs_first_pr.txt, 2026-12-19]|
|Return / earlier goal|`at-<GOAL>`|Record of facts at earlier goal (`needs.f-at-GOAL`)|`returns`, `returns-clause-NAME`|[D] [E: uploaded:04_repo_bundle_verified_examples_exprc_zlib_ro.txt, 2026-12-19]|

## 16.3 `Invariants.antt`, `default_tactic`, Rulesets, Axioms, and `BY_HAND`

**RLS-16.4.** Every entry in `proofs/Invariants.antt` MUST use `abbrev pub` (plain `pub` causes level-blank inference failure on `f-given {𝓁, _}`): `abbrev pub f {𝓁} : f-given {𝓁, _}` (generic: `(g : _) → f-given {𝓁, _} g`), plus `abbrev pub f-size` (total recursion), `abbrev pub T-impl-Drop-drop-size` (recursive `Drop`), `X-is_parametric` (generic ghost fields), and `g-ghosts` (callee ghost arguments) [D] [E: github.com/anthropics/rattle/blob/main/skills/rattle/references/errors.md, 2026-12-19].

  

**RLS-16.5.** Exporting `default_tactic` in `proofs/Lib.antt` tries every unanswered goal automatically (`pub from Rattle.core.specs.Lemmas.Auto use auto as default_tactic` or `pub ruleset default_tactic = (auto, my_lemma)`); answer individual remaining goals via `pub f-GOAL : needs.f-GOAL-goal` rather than fragile numbered `f-known-0` names, and NEVER name a helper `pub` lemma identically to a Rattle function [D] [E: github.com/anthropics/rattle/blob/main/skills/rattle/SKILL.md, 2026-12-19].

  

**RLS-16.6.** Proofs citing a goal involving a hidden type (`String`, `HashMap`, etc.) MUST bind the exact printed hidden instance BEFORE any generic argument: `pub f {𝓁} : ⦃h : string-String-read-Hidden {𝓁}⦄ → (g : _) → needs.f-needs {𝓁} g` (omit from `Invariants.antt` unless requested) [E: github.com/anthropics/rattle/blob/main/skills/rattle/references/errors.md, 2026-12-19].

  

**RLS-16.7.** Standard library tactic rulesets for `default_tactic` are [D] [E: github.com/anthropics/rattle/blob/main/skills/rattle/SKILL.md, 2026-12-19]:

  

|**Ruleset / Lemmas**|**Module Path**|**Domain**|**Provenance**|
|---|---|---|---|
|`auto`|`Rattle.core.specs.Lemmas.Auto`|Lengths, integers, bit bounds|[D] [E: github.com/anthropics/rattle/blob/main/skills/rattle/SKILL.md, 2026-12-19]|
|`with_elements`, `with_lists`, `with_powers`|`Rattle.core.specs.Lemmas.Auto`|`get_or`, `push`/`pop`, slice/`str` `==`, `1 << k ≡ 2 ^ k`|[D] [E: github.com/anthropics/rattle/blob/main/skills/rattle/references/errors.md, 2026-12-19]|
|`at_front`, `at_back`, `at_take`, `at_set_same`, `at_set_other`, `take_next`, `drop_next`, `swap_permutes`|`Rattle.core.specs.Lemmas.Unsafe.Elements`|Index loops, `get_elem?`, `take`/`drop`/`set`, swaps|[D] [E: github.com/anthropics/rattle/blob/main/skills/rattle/SKILL.md, 2026-12-19]|
|`elements`, `lengths`, `drop_of_length-le`|`native.List`|`get_or` with `++`, `take`, `drop`, `set`|[D] [E: github.com/anthropics/rattle/blob/main/skills/rattle/references/errors.md, 2026-12-19]|
|`digit_laws`, `bit_laws`|`native.Bits`|`test_bit`, bit masks|[D] [E: github.com/anthropics/rattle/blob/main/skills/rattle/SKILL.md, 2026-12-19]|
|`with_iterators`|`Rattle.alloc.specs.Lemmas.Collecting`|Iterators and `collect`|[D] [E: github.com/anthropics/rattle/blob/main/skills/rattle/SKILL.md, 2026-12-19]|
|`with_maps`|`Rattle.std.specs.Lemmas.Lookups`|`HashMap`/`BTreeMap` lookups|[D] [E: github.com/anthropics/rattle/blob/main/skills/rattle/SKILL.md, 2026-12-19]|
|`lanes`|`Rattle.core.specs.Lemmas.Numbers.Simd`|`Simd` lane equations|[D] [E: github.com/anthropics/rattle/blob/main/skills/rattle/SKILL.md, 2026-12-19]|
|`signed`|`Rattle.core.specs.Lemmas.Numbers.Integers.Signed`|Signed division/remainder|[D] [E: github.com/anthropics/rattle/blob/main/skills/rattle/SKILL.md, 2026-12-19]|
|`with_exact_clones`|`[?]` (module path unstated)|`ExactClone` laws|[D] [?]|

**RLS-16.8.** Crates default to zero axioms; `axioms = ["Prim.Axiom.lem", "Prim.Axiom.ac"]` opts into propositional excluded middle and set choice (every crate above MUST list the same axioms; crates cannot declare custom axioms) [D].

  

**RLS-16.9.** Handwritten separation-logic proofs (`f-by_hand : goals.f {𝓁}`) step through MIR using assertions (`room c p`, `points c q p v`, `raw_bytes p n`, `own T m v`, `place T m p`, `shared T κ m p`, `alive τ`, `observed λ π. P`; combinators `∗`, `⊢`, `itself`, `⨾`, `mono`, `mean`, `⋆`) and script commands (`reserving`, `storing`, `addressing`, `addressing_part`, `assigning`, `loading`, `releasing`, `returning`, `leaving`, `learn`, `past_copies`, `computing`, `branching`/`deciding`, `taking_each_arm`/`switching`, `joining`/`arriving`, `looping`/`repeating`, `calling_at`/`invoking`, `performing`/`receiving`, `on_word`, `finding_static`, `finding_thread_local`, `copying_bytes`, `have`, `update`, `obtain`, `naming_pointer`, `naming_latest_pointer`, `naming_size`, `choosing`, `with_clause`, `with_plain`, `pair_in`, `by_contract`, `owned_out`/`owned_in`, `implementing_plain`/`implementing_listed`) [E: github.com/anthropics/rattle/blob/main/rattle/docs/BY_HAND.md, 2026-12-19].

  

**RLS-16.10.** Proof generation is unsupported for some safe constructs (`"no proof can be generated yet..."`) and occasionally emits an unchecked proof (`"compiler bug: the proof generated .. doesn't check"`) [D]. Because `rattle` cannot raise AnTT's 50,000,000-step declaration ceiling (~3,000 generated functions consume >50% of budget), split crates around ~1,000 lines, factor long answers into lemmas over `needs.f-at-GOAL`, and make large specs `unfoldable` rather than `abbrev` [D] [E: github.com/anthropics/rattle/blob/main/skills/rattle/references/large.md, 2026-12-19].

  

# 17. AnTT as a Language

## 17.1 Core Theory, Project Layout, and CLI

**RLS-17.1.** AnTT (pronounced "ant") implements predicative Cartesian cubical type theory with higher inductive types, computational univalence, controlled unfolding (Gratzer et al.), and bidirectional term-level tactics (no mutable goal state) [D] [E: github.com/anthropics/rattle/blob/main/antt/README.md, 2026-12-19].

  

**RLS-17.2.** A standalone AnTT project places `antt-project.json` beside `src/` (root `src/Lib.antt`) specifying `"name"`, `"src"`, `"edition"` (`"1"`), `"mounts"` (`{"std": "ANTT/lib", "native": "ANTT/lib/native"}`), `"native-extensions"` (`["nat"]` required for `omega`/`grind`), and optional `"axioms"` [D] [E: github.com/anthropics/rattle/blob/main/antt/docs/primer.md, 2026-12-19].

  

**RLS-17.3.** AnTT CLI exit codes are `0` (accepted), `1` (refused), `2` (wrong call), and `3` (step limit met; default 50,000,000 steps per declaration) [D] [E: github.com/anthropics/rattle/blob/main/skills/antt/SKILL.md, 2026-12-19]. Commands: `antt check [--allow-holes] [--no-cache] [--step-limit N] [--timings] FILE|DIR`, `antt info FILE:LINE:COL`, `antt type FILE NAME`, `antt nf FILE NAME`, `antt fmt FILE`, `antt report FILE` (JSON step counts), `antt print --standalone FILE THEOREM`, `antt lsp`, and independent slow-kernel verification `antt-core --show NAME $ANTT_CACHE_DIR [--allow-native-ext] [--allow-axioms]` [D] [E: github.com/anthropics/rattle/blob/main/antt/README.md, 2026-12-19].

  

## 17.2 Lexical Spacing, Imports, Declarations, Universes, and Controlled Unfolding

**RLS-17.4.** Spaces MUST surround every infix operator and bracketed list item (`a + b`, `[ 1, 2 ]`): `a+b` parses as one identifier and `[1, 2]` triggers a `Parse` error; any `Parse` or `Layout` error voids the whole file and hides all other errors [D] [E: github.com/anthropics/rattle/blob/main/skills/antt/SKILL.md, 2026-12-19].

  

**RLS-17.5.** AnTT imports NOTHING implicitly (only `×`, `→`, `⊥`, `¬`, `tt`, `absurd` are built in); every symbol and operator (`◌+◌`, `◌≡◌`, `◌++◌`, `◌∷◌`, `◌∙◌`, `refl`, `ℕ`) MUST be imported explicitly via `from M use a, ◌+◌` or `use M as m`, and every child file MUST be declared `pub mod Child` in its parent [D] [E: github.com/anthropics/rattle/blob/main/skills/antt/SKILL.md, 2026-12-19].

  

**RLS-17.6.** Declaration modifiers MUST appear in exact order `[instance] [pattern] [unfoldable] [abbrev] [pub]` or `[axiom] [pub]`; names are visible ONLY below their declaration unless grouped in `mutual` [E: github.com/anthropics/rattle/blob/main/antt/docs/primer.md, 2026-12-19].

  

**RLS-17.7.** Universes `Type 0`, `Type ℓ`, `Type (ℓ ⊔ κ)`, `Type (ℓ + 1)` have NO cumulativity (`Lift` raises levels); universe levels follow the declaration name ONLY in signatures (`size {ℓ} : {A : Type ℓ} → Tree A → ℕ`), and call sites either pass ALL levels (`f {0, 0}`) or infer ALL [D] [E: github.com/anthropics/rattle/blob/main/antt/docs/primer.md, 2026-12-19]. Implicit non-level arguments MUST be passed by name (`f {x = e}`), NEVER bare `f {e}` [E: github.com/anthropics/rattle/blob/main/skills/antt/SKILL.md, 2026-12-19].

  

**RLS-17.8.** Key surface constructs are: `pub data` (capitalized constructors; optional HIT path constructors), `pub record` / `record { f = e }` / `record r { f = e }`, flat Σ `(x : A) × P x` with `.0 .1 .2`, pattern clauses or single-scrutinee `elim e [ p ↦ a | q ↦ b ]` (`elim [ ... ]`, `elim e as (λ x. M x) [ ... ]`, `(r → ih)` valid ONLY in `elim` not clauses), `λ x. e`, `let x : T = e in ...` (NO `(e : T)` ascription), `where` helpers (MUST have signatures, forbid `unfolding`/`abbrev`, CANNOT call the enclosing recursive function), `do` blocks with `x ← e` (not `<-`), sections `mod _ {A : Type 0} where`, instances `⦃m : Monoid A⦄` / `instance abbrev`, holes `?name`, probes `{! e !}`, and strictly structural recursion (no `termination_by`, no numeral/as/dot/`refl` patterns) [D] [E: github.com/anthropics/rattle/blob/main/antt/docs/primer.md, 2026-12-19].

  

**RLS-17.9.** **Definitions Are Shut by Default:** A plain definition NEVER unfolds—even in its own file—unless declared `abbrev` (unfolds everywhere), declared `unfoldable pub` and opened via an `unfolding f g` line aligned at the signature's column directly below the signature (NOT in the signature), or opened locally via `unfold f in e` (allowed in signatures) [D] [E: github.com/anthropics/rattle/blob/main/skills/antt/SKILL.md, 2026-12-19]. `unfolding f` FAILS if `f` was imported via `pub from A use *`; import `f` directly from its defining file [E: github.com/anthropics/rattle/blob/main/skills/rattle/references/errors.md, 2026-12-19].

  

## 17.3 Two Kinds of `ℕ`, Tactics, Habits to Drop, and Soundness Caveats

**RLS-17.10.** NEVER mix native `Prim.Native.Nat.ℕ` (used by Rattle clauses, `native.List`, `omega`/`grind`; closed terms compute, open `n + 0`/`n + 1` stuck) with unary `std.Nat.ℕ` (unsupported by `omega`/`grind`) [D] [E: github.com/anthropics/rattle/blob/main/skills/antt/SKILL.md, 2026-12-19]. Both match on `zero`/`suc n`; write indices as `suc n` (never `n + 1`); `n < m` is `suc n ≤ m`; subtraction stops at `0`; `n / 0 ≡ 0`; decide via `dec_le`, `dec_lt`, `ℕ_discrete` (`native.Decide`) or `leb`, `ltb`, `eqb` (`native.Bool`) [D] [E: github.com/anthropics/rattle/blob/main/skills/antt/SKILL.md, 2026-12-19].

  

**RLS-17.11.** Term-level tactics operate as follows [D] [E: github.com/anthropics/rattle/blob/main/skills/antt/SKILL.md, 2026-12-19]:

  

|**Tactic**|**Function & Context Scope**|**Provenance**|
|---|---|---|
|`omega` / `absurd omega`|Linear native-`ℕ` arithmetic & products; reads scope (`only (...)`); treats `f (i + 1)` and `f (suc i)` as distinct|[D] [E: github.com/anthropics/rattle/blob/main/skills/antt/SKILL.md, 2026-12-19]|
|`grind`|Arithmetic + equations + case splits + `%` + boolean tests; lemmas listed bare; supports `only (...)`; MAY invent data|[D] [E: github.com/anthropics/rattle/blob/main/skills/antt/SKILL.md, 2026-12-19]|
|`grind_qf`|`Bool`/enum/`Option` branching under `unfolding`; lemmas passed WITH arguments; supports `only (...)`|[D] [E: github.com/anthropics/rattle/blob/main/skills/antt/SKILL.md, 2026-12-19]|
|`cc`|Congruence closure, constructor injectivity & distinctness; supports `only (...)`|[D] [E: github.com/anthropics/rattle/blob/main/skills/antt/SKILL.md, 2026-12-19]|
|`rw L t`, `simp L t`, `grw L t`|Rewrite once (`rw L` ends in `refl`; `rw L at h`), normalize (`simp`), or rewrite under `≤` (`grw`); explicit list ONLY (NO `only`)|[D] [E: github.com/anthropics/rattle/blob/main/skills/antt/SKILL.md, 2026-12-19]|
|`search L`, `hlevel`|Backward chaining (MAY invent data) and `IsProp`/`IsSet`/`Discrete` (`hlevel le_prop`); support `only (...)`|[D] [E: github.com/anthropics/rattle/blob/main/skills/antt/SKILL.md, 2026-12-19]|
|`assumption`, `reify`, `first_of (a, b)`, `steps n`|Local hypothesis, solver reflection, ordered fallback, tactic step budget|[D] [E: github.com/anthropics/rattle/blob/main/antt/docs/primer.md, 2026-12-19]|

**RLS-17.12.** Drop all Lean/Agda syntax habits in AnTT: `by omega` → `omega`; `rw [a, ← b]; t` → `rw (a, ← b) t`; `sorry` → `?name`; `a+b`/`[1,2]` → `a + b`/`[ 1, 2 ]`; `->`/`∀ x`/`fun x => e` → `→`/`(x : A) → P`/`λ x. e`; `_+_`/`open import` → `◌+◌`/`from M use`; `Prop`/`Set` → `Type 0`; `=`/`rfl`/`symm`/`trans`/`cong`/`≠` → `≡`/`refl`/`sym`/`p ∙ q`/`ap`/`≢`; `∧`/`∃`/`∨`/`True` → `×`/`∥ ((x : A) × P x) ∥₁`/`⊎` or `∨₁`/`Unit {0}`; `p.1`/`⟨a, b⟩` → `p.0`/`(a, b)`; `f {ℕ}` → `f {A = ℕ}`; `(e : T)` → `let x : T = e in ...`; `if c then a else b` → `cond c a b`; `0`/`n + 1` in patterns → `zero`/`suc n`; `()` absurd pattern → `elim i [ ]`; `termination_by` → structural recursion; `postulate` → `axiom` [D] [E: github.com/anthropics/rattle/blob/main/skills/antt/SKILL.md, 2026-12-19].

  

**RLS-17.13.** Soundness caveats: hosts embedding AnTT MUST build with `overflow-checks = true` (preventing wrapping Rust arithmetic from proving `⊥`); `antt check` uses the fast kernel, whereas `antt-core --show NAME $ANTT_CACHE_DIR` rechecks using the Aeneas-verified slow kernel (run with a fresh `ANTT_CACHE_DIR` and without `--interfaces` or `--recheck-links`) [E: github.com/anthropics/rattle/blob/main/antt/README.md, 2026-12-19].

  

# 18. Build System

## 18.1 Crate Layout, Bazel Rules, and Attributes

**RLS-18.1.** Every crate has `BUILD.bazel`, `src/` (`main.rt` or `lib.rt`), and optional `specs/`, `proofs/`, and `lemmas/`; every subfolder `NAME/` in `specs/`, `proofs/`, or `lemmas/` MUST have a sibling `NAME.antt` with `pub mod` lines for its files (`proofs/Invariants.antt` takes no `pub mod` line) [D].

  

**RLS-18.2.** Bazel rules in `@rattle//bazel:rules.bzl` are `rattle_binary`, `rattle_library`, `rattle_logic`, `rattle_exports`, and `rattle_join` (plus `program_test` in `//tests:defs.bzl`) [D] [E: uploaded:02_repo_bundle_all_markdown_documents.txt, 2026-12-19]. Every rule in a package consumes that package's `src/`, `specs/`, and `proofs/` by default; a second variant target MUST use a dotted name like `NAME.o3` [D].

  

**RLS-18.3.** Complete documented Bazel rule attributes (exact defaults for unmentioned Starlark parameters are `[?]`, Chapter 24, U-06) [D] [E: uploaded:02_repo_bundle_all_markdown_documents.txt, 2026-12-19] [?]:

  

|**Attribute**|**Rule(s)**|**Semantics & Notes**|**Provenance**|
|---|---|---|---|
|`name`|All|Prefix before first `.` is the crate name (ASCII identifier, non-keyword)|[D]|
|`deps`, `test_deps`|`rattle_binary`, `rattle_library`, `program_test`|Crate dependencies and test-only dependencies|[D]|
|`o3`, `whole_program`, `profile`|`rattle_binary`, `rattle_library`|Verified O3 release build; whole-program O3 (`o3` required); PGO profile (`o3` required)|[D]|
|`fuel`|`rattle_binary`, `rattle_library`|Dev-build optimization budget (`0` = no inlining; default `-1` leaves to compiler)|[D] [E: uploaded:09_repo_bundle_other_tests_prover_library_runn.txt, 2026-12-19]|
|`stack_size`, `table_space`|`rattle_binary`|Default thread stack size; generic runtime table space (default 256 MiB)|[D]|
|`processor`|`rattle_binary`, `rattle_library`|Target CPU extensions for `asm fn`|[D]|
|`const_eval`|`rattle_binary`, `rattle_library`|Boolean; required for `thread_local!`, statics/consts calling library code (`AtomicUsize::new(0)`, `size_of`), or cross-crate `const fn`|[D]|
|`crate_edition`, `crate_features`, `crate_env`, `debug_assertions`|`rattle_binary`, `rattle_library`|Rust dialect settings for `.rs` files (`2015`/`2018`/`2021`/`2024`, `cfg`, `env!`)|[D]|
|`proved`, `unproved`, `unproved_tests`|`rattle_binary`, `rattle_library`, `program_test`|`proved = False` skips proofs (verified crates cannot depend on it); `unproved` omits listed modules; `unproved_tests` skips test proofs|[D]|
|`axioms`, `logic`|`rattle_binary`, `rattle_library`|Allowed AnTT axioms (must match in all dependent crates); `rattle_logic` target for extra AnTT libraries|[D]|
|`sliced`, `large`, `proof_megabytes`, `threads`|`rattle_binary`, `rattle_library`|Verify only reachable items; extra proof memory reservation; worker thread count (library O3 default: 8)|[D] [E: uploaded:09_repo_bundle_other_tests_prover_library_runn.txt, 2026-12-19]|
|`needs_type_depth`, `visibility`|`rattle_binary`, `rattle_library`, `rattle_logic`|Higher generic type-depth request; Bazel visibility (needed on `rattle_logic`)|[D]|
|`crate`, `image`, `status`|`rattle_exports`, `rattle_join`, `program_test`|FFI export crate and host C image; expected exit code in tests|[E: uploaded:02_repo_bundle_all_markdown_documents.txt, 2026-12-19]|

**RLS-18.4.** `CrateInfo` exposes 12 fields: `interface`, `codegen_interface`, `mir`, `objects`, `unoptimized_objects`, `bodies`, `named_interfaces`, `exports`, `dev_objects`, `o3_objects`, `whole_program_object`, and `test_list` [E: uploaded:09_repo_bundle_other_tests_prover_library_runn.txt, 2026-12-19].

  

## 18.2 Commands, CLI Flags, Verdicts, and Bootstrap Stages

**RLS-18.5.** Primary build, verification, and CLI invocations are [D] [E: github.com/anthropics/rattle/blob/main/rattle/README.md, 2026-12-19]:

  

|**Command / Flag**|**Function & Guarantees**|**Provenance**|
|---|---|---|
|`bazel build //PKG:NAME`|Verifies entire crate including `#[test]`; exit 0 is the verdict (`NAME.verdict`, `NAME.verdict.axioms`)|[D]|
|`bazel run //PKG:NAME.dev [-- --only PREFIX]`|Incremental recheck (`antt check --allow-holes`); **NO verdict**; skips tests (`NAME.tests.dev` for tests)|[D]|
|`bazel build --output_groups=code ...`|Builds code without verification verdict|[E: uploaded:09_repo_bundle_other_tests_prover_library_runn.txt, 2026-12-19]|
|`bazel test --define checked=off //...` & `bazel test //compiler:proved //compiler:verdicts`|Repository and compiler self-verification test suites|[D] [E: github.com/anthropics/rattle/blob/main/rattle/README.md, 2026-12-19]|
|`rattle build --unproved [--incremental] [--watch] [--fuel N] [--edition E] --crate-name NAME --output FILE --library-crates LIST <crate>=<path>[,<deps>]...`|Unproved direct CLI build; **ZERO safety guarantees** (safe code can corrupt memory)|[D] [E: github.com/anthropics/rattle/blob/main/rattle/README.md, 2026-12-19]|
|`rattle expand ROOT --crate-name NAME --output FILE`|Displays macro expansions and substituted `$name` values|[D] [E: uploaded:02_repo_bundle_all_markdown_documents.txt, 2026-12-19]|
|`rattle bodies`|Summarizes function MIR sizes for optimization|[E: uploaded:02_repo_bundle_all_markdown_documents.txt, 2026-12-19]|
|`--//bazel:max_type_depth` (`--max-type-depth`), `--//bazel:max_macro_depth` (`--max-macro-depth`), `--max-implied-bounds`, `--processor`, `-O3`, `--profile`|Compiler depth/bound/codegen limits (`rattle --help` lists all limits)|[D] [E: github.com/anthropics/rattle/blob/main/rattle/bootstrap.sh, 2026-12-19]|

**RLS-18.6.** Self-hosting bootstrap (`./bootstrap.sh`) executes six deterministic stages [D] [E: github.com/anthropics/rattle/blob/main/rattle/bootstrap.sh, 2026-12-19]:

  

1. **Stage 0:** Cargo builds `antt` (Rust 1.99 nightly), generates sources and mounts (`ANTT_CACHE_DIR=$PWD/build/stage1/antt-cache`) [E: github.com/anthropics/rattle/blob/main/rattle/bootstrap.sh, 2026-12-19].
    
2. **Stage 1:** AnTT runs the reference front end and simple verified backend (`reference/` + `bootstrap/`) to build `build/stage1/bootstrap` (or `./bootstrap.sh build/rattle` uses an existing compiler directly in ~45 min, trusting it) [E: github.com/anthropics/rattle/blob/main/rattle/bootstrap.sh, 2026-12-19].
    
3. **Stage 2:** Stage 1 builds the complete compiler (`build/stage2/rattle`) linked against the AnTT/musl image [E: github.com/anthropics/rattle/blob/main/rattle/bootstrap.sh, 2026-12-19].
    
4. **Stage 3:** Stage 2 builds a dev-optimized `build/stage3/rattle` fast enough to run `-O3` [E: github.com/anthropics/rattle/blob/main/rattle/bootstrap.sh, 2026-12-19].
    
5. **Stage 4:** Stage 3 builds `build/stage4/rattle` at `-O3 --profile compiler/cli/rattle/profile.txt` [E: github.com/anthropics/rattle/blob/main/rattle/bootstrap.sh, 2026-12-19].
    
6. **Stage 5:** Stage 4 rebuilds `build/stage5/rattle` at `-O3`; `diff --recursive --brief build/stage4 build/stage5` MUST match byte-for-byte before installing `build/rattle` (no theorem covers `build/rattle` itself because it statically links unverified AnTT and musl; `bootstrap/recheck` rechecks backend proofs with AnTT alone) [D] [E: github.com/anthropics/rattle/blob/main/rattle/bootstrap.sh, 2026-12-19].
    

# 19. The Rust Dialect

**RLS-19.1.** Any `.rs` file or any `.rt` module marked `#![dialect(Rust)]` uses the **Rust dialect** (inherited by submodules unless `#![dialect(Rattle)]`) [D]. The dialect is trusted desugaring applied before borrow checking, MIR, and logic; it proves memory safety without requiring contracts, but carries NO functional spec [D].

  

**RLS-19.2.** In `.rs` files: contracts, ghost code, marks (`#[total]`, `#[never_panics]`, `#[partial]`, `#[unconfined]`), and `#![dialect(..)]` are FORBIDDEN; `ensures`, `ghost`, `requires`, and `gen` are ordinary identifiers; full `cfg`/`cfg_attr`/`cfg!` work (`.rt` supports only `cfg(test)`), false `cfg` items and lints (`allow`, `deny`, ...) are erased early, and `env!` reads only `crate_env` [D].

  

**RLS-19.3.** Rust 2024 rules apply in `.rs` unless `crate_edition`/`--edition` specifies `2015`, `2018`, or `2021` (name older editions or temporary lock guards release earlier); plain Rattle (edition `2026`) turns ALL 12 dialect settings OFF [D]:

  

|**Dialect Setting**|**Plain Rattle (Ed. 2026)**|**Rust Dialect (`.rs` / `#![dialect(Rust)]`)**|**Provenance**|
|---|---|---|---|
|`implicit_drop`|Off|Types and generic bounds implicitly implement `Drop`|[D]|
|`implicit_unconditional`|Off|`Fn` bounds and fn pointers implicitly add `Unconditional`|[D]|
|`implicit_alias_bounds`|Off|Enabled|[D]|
|`implicit_twins`|Off|`dyn A` implements `DynDebug` when `trait A: Debug`|[D]|
|`checked_operations`|Off|`a+b`, `a[i]` check and abort (`SIGILL`); `&s[i..j]` → `s.get(i..j).unwrap()`; precondition-free `sqrt`/`split_at`|[D]|
|`lossy_casts`|Off|Integer casts truncate; float→int saturates; floats may be NaN|[D]|
|`constants_as_methods`|Off|`const N: usize;` in a trait becomes `fn N() -> usize;`|[D]|
|`unsized_syntax`|Off|`?Sized`, `impl A for str`, `type Target = str` desugar via `*_form` structs|[D]|
|`loose_comparisons`|Off|`Ord`/`PartialEq`/`Hash`/maps use lawless `std::lang::rust::LooseOrd` & separate loose collections (`from_native`/`into_native`); import `std::lang::rust::native` for lawful traits|[D]|
|`private_in_interfaces`|Off|Enabled|[D]|
|`resetting_patterns`|Off|Enabled|[D]|
|`unconfined_by_default`|Off|Crate root `.rs` makes non-IO functions `#[unconfined]` and maps `core`/`alloc` to `std`|[D]|

**RLS-19.4.** `HashMap::new()` uses a fixed seed in BOTH plain Rattle and the Rust dialect [D].

  

**RLS-19.5.** Dialect method lookup has documented gotchas (library inherent methods beat user traits, `Pin` methods win first, lifetimes are ignored in lookup); call explicitly via `Trait::name(&v)` whenever a verdict depends on a specific trait method [D].

  

**RLS-19.6.** Even inside the Rust dialect, proofs are STILL required for: (1) calls to functions declaring `requires`, (2) `Iterator` overrides of `count`/`last`/`nth`/`nth_back`, and (3) explicit termination or no-panic claims [D].

  

# 20. Macros

> **PROVISIONAL NOTICE (****`RLS-20.0`****):** Generating contract clauses, ghost members, ghost fields, and contract marks via `macro_rules!` is explicitly marked **PROVISIONAL** [D].
> 
>   

**ID:** `RLS-20.1` (`PROVISIONAL`)

**Construct:** Declarative Macros (`macro_rules!`) and Macro Derives (`#[macro_derive]`)

**Syntax:** `'macro_rules' '!' Identifier token_group` [G].

**Static rules:**

  

1. Macros inherit the dialect settings and edition of their CALLING module (a macro needing Rust dialect may wrap code in `mod m { #![dialect(Rust)] ... }`; a macro with `|` after `$p:pat` treats patterns as stopping at `|`) [D] [E: uploaded:02_repo_bundle_all_markdown_documents.txt, 2026-12-19].
    
2. Procedural macros and `include_bytes!` are NOT supported [D].
    
3. (`PROVISIONAL`) `macro_rules!` rules MAY write clauses, ghost members/fields, and marks (`#[total]`) in their own crate's `.rt` files, substituting `$name` into AnTT as `let`-bound variables (arguments restricted to numeric literals, `true`/`false`, or `specs::...` paths) [D].
    
4. **Prohibited macro contract patterns (conflict resolution):** Per authoritative seed `[D]` (`B8`, overruling a secondary summary of `MACROS.md` that inverted the "can't" heading while preserving verbatim refusal diagnostics), a macro MUST NOT: write a contract into another crate; write a contract into a `.rs` file; write a contract when passed an item argument (derives MAY unless a macro wrote the type); accept a contract, ghost code, `#[total]`, or `#[never_panics]` from caller arguments; assemble a mark from pieces (must spell `#[name]`, except leading `#[partial]`); let its caller choose a clause kind; add a ghost member to its caller's `impl`; write a contract inside a body (closure or `prove!`); or let its caller name a parameter of a function with clauses (refused on proved builds with `"beside a clause, each parameter must be a name or _"`). [D] [E: uploaded:02_repo_bundle_all_markdown_documents.txt, 2026-12-19].
    
5. `#[macro_derive(attributes(error))]` declares helper attributes on macro derives whose arguments MUST parse as expressions; derives see variant/field docs as `#[doc = ".."]` unless the type has a ghost field [D] [E: uploaded:02_repo_bundle_all_markdown_documents.txt, 2026-12-19].
    
6. `$s:stmt` MUST NOT be empty, carry attributes, begin with `$p:path` + `{`, or begin with empty `$v:vis` before an expression; `$s;` does not yield `()`; an operator cannot follow a block starting a statement; `#[derive(Debug)]` is rejected beside a constant or unit struct named `__formatter` or `__field_0` [E: uploaded:02_repo_bundle_all_markdown_documents.txt, 2026-12-19]. **Dynamic rules:** Expanded before typechecking; inspect via `rattle expand ROOT --crate-name NAME --output FILE` [D]. **Obligations:** Parameters named by a macro appear to proofs as `args.<name>!` [E: uploaded:02_repo_bundle_all_markdown_documents.txt, 2026-12-19]. **Contract view:** Substituted `$name` values appear as `let`-bound variables in generated AnTT text [D]. **Differences:** Supports AnTT contract substitution; no proc-macros; strict cross-crate contract prohibition [D]. **Errors:** `"beside a clause, each parameter must be a name or _"` [E: uploaded:02_repo_bundle_all_markdown_documents.txt, 2026-12-19]. **Pitfalls:** Passing parameter identifiers via `$p:ident` into a contract-generating macro [E: uploaded:02_repo_bundle_all_markdown_documents.txt, 2026-12-19]. **Provenance:** `[G]` (`B5.1`), `[D]` (`B8`), `[E]`. **Examples:**
    

```rattle
// [from-seed] Positive
macro_rules! counters {
    ($($name:ident: $integer:ty, $limit:literal;)*) => {$(
        pub fn $name(count: $integer) -> $integer
            requires { count < $limit }
            ensures { result ≡ count + 1 }
        {
            count + 1
        }
    )*};
}

counters! { next_small: u8, 255; next_large: u16, 65535; }
```

# 21. Standard Library Map

## 21.1 Nine-Crate Layering and Inventory

**RLS-21.1.** The standard library comprises nine layered crates (bottom to top); crates using `std` depend on `@rattle//library/std`, and user crates MUST NOT be named `alloc`, `os`, `access`, `heap`, or `global` [D]:

  

|**Layer**|**Crate**|**Role**|**Confirmed Modules & Spec Families**|**Provenance**|
|---|---|---|---|---|
|1|`core`|No heap/OS; ordinary Rattle except bodyless `src/intrinsics.rt` and `src/operations.rt` (1:1 MIR ops)|`num/{signed,unsigned,wide,wrappers}`, `object/*`, `operations`, `ops/*`, `option/*`, `panicking`, `patterns`, `prelude`, `process`, `ptr/*`, `result`, `simd/*`, `slice/*`, `str/*`, `iter`, `marker`, `mem`, `cell`, `slot`|[D] [E: uploaded:05_repo_bundle_standard_library_sources_and_contr.txt, 2026-12-19]|
|2|`alloc`|Heap-allocated containers|`Box`, `Vec`, `specs/Lemmas/Collecting` (full file inventory `[?]`)|[D] [?]|
|3|`os`|Thin Linux syscall wrappers, `ThreadLocal`, futex locks|`src/intrinsics.rt`, `src/lib.rt`, `specs/Allows.antt`, `specs/Guarded.antt`|[D] [E: uploaded:05_repo_bundle_standard_library_sources_and_contr.txt, 2026-12-19]|
|4|`access`|Access-control layer|Module inventory `[?]`|[D] [?]|
|5|`heap`|Default Mimalloc-inspired sharded free-list allocator (`Heap`)|`src/alloc.rt`, `src/lib.rt`|[D] [E: uploaded:05_repo_bundle_standard_library_sources_and_contr.txt, 2026-12-19]|
|6|`global`|Global allocator (`Global` = `#[global_allocator]` or `Heap`)|Module inventory `[?]`|[D] [?]|
|7|`arena`|Arena allocator|Module inventory `[?]`|[D] [?]|
|8|`bump`|Bump allocator|Module inventory `[?]`|[D] [?]|
|9|`std`|Full stdlib above lower layers|`Arc`, `Rc`, `String`, `fmt`, `fs` (`fs::logged::{Logged,Stream,Accessor}`), `io`, `net`, `env`, `thread` (`Scope`, `JoinHandle`), `sync` (`Mutex`, `RwLock`, `Latch`, `Notice`), `collections` (`HashMap`, `HashSet`, `BTreeMap`, `BTreeSet`, `VecDeque`, `LinkedList`), `lang::rust` (loose dialect types), `slot`, `vec::Zeroable`, `specs/Lemmas/*`|[D] [E: uploaded:05_repo_bundle_standard_library_sources_and_contr.txt, 2026-12-19]|

## 21.2 Contract Coverage Status, Notation, and Absences

**RLS-21.2.** Most standard library functions are **proved memory-safe** but lack functional contracts [D]. Specifically:

  

1. **Has functional contracts:** Core slice/vector/array operations (`push`, `pop`, `len`, indexing, slicing, sorting), `str::chars`/`bytes`/`split_at`, `Slot`, `Seen`, `HashMap`/`HashSet` (unordered entry list), `BTreeMap`/`BTreeSet` (ordered entry list), `Vec`/`VecDeque` (lists), `Mutex<T, Leveled>`, `std::thread::Scope`, `fs::logged` and `System.Io` (`Exchange`, `Own`, `Kept`, `File` log ownership), `Simd`, `Vec::zeroed` [D] [E: uploaded:05_repo_bundle_standard_library_sources_and_contr.txt, 2026-12-19].
    
2. **Proved safe only / partial contracts:** Many iterator adapters (`.filter(..).count()`), formatting with options, `extend` on several collections, partial UTF-8/number parsing, Unicode case mapping, `Arc`/`Rc` reference counts [D] [E: github.com/anthropics/rattle/blob/main/skills/rattle/references/errors.md, 2026-12-19].
    
3. **Unproved (NO verdict if reached; require** **`proved = False`****):** `mem/unproved.rt` (`MaybeUninit::zeroed`, `assume_init_read`, `ManuallyDrop::take`/`drop`), `align_to`, `offset_of!`, parts of `Box::new_uninit`/`spare_capacity_mut` [D].
    
4. **Notable absences:** `os::linux` lacks `mmap`, `mprotect`, `sigaltstack`, `io_uring`; no process spawning; no `GlobalAlloc`, `read_volatile`, `core::arch`, `asm!`, `include_bytes!`; `String`, maps, `VecDeque`, `Rc`, `Arc` do not accept custom allocators [D].
    

**RLS-21.3.** Library contract notations include `x-model`, `x-mir`, `T-name`, `T-decode ends`, `lifetime-a`, `D-is_total` (internal MIR/model handles), `this-call.lock_limit` and `AreAlive stages this-call` (concurrency/thread-local state), `Own`/`Kept`/`Logged`/`Stream`/`Accessor` (syscall-log ownership), and `partial_triple`/`total_triple`/`acquiring`/`releasing`/`spec rows`/`spec defaults` [D].

  

# 22. Guarantees and Trust

## 22.1 What a Verified Build Guarantees

**RLS-22.1.** Given a correct trusted base and satisfied runtime environment assumptions, a passing proved build (`bazel build` exit 0, `NAME.verdict`) guarantees that EVERY execution of the executable: (1) exhibits ZERO undefined behavior for any input and thread schedule (`IsCompiledFrom`/`IsBuiltFrom`), (2) meets `main`'s contract (including never panicking if stated), (3) terminates and is deadlock-free if `main` is `#[total]`, scheduling is fair, and Linux answers runtime calls, and (4) matches a fair MIR execution unless killed by an external fatal signal (`SIGKILL`, unblocked `SIGTERM`/`SIGINT`/`SIGQUIT`) or aborted by resource exhaustion (stack/heap/threads/`table_space`) [D] [E: github.com/anthropics/rattle/blob/main/rattle/docs/THREAT_MODEL.md, 2026-12-19].

  

## 22.2 Trusted Computing Base (TCB) vs Untrusted Components

**RLS-22.2.** Every pipeline component's trust classification is fixed below [D] [E: github.com/anthropics/rattle/blob/main/rattle/docs/THREAT_MODEL.md, 2026-12-19]:

  

|**Component**|**Trust Status**|**Rationale & Caveats**|**Provenance**|
|---|---|---|---|
|AnTT fast kernel, elaborator, cache, serializer, Rust host crates (`libc`, `num-bigint`, `mimalloc`), Rust 1.99 nightly|**TRUSTED**|Kernel/elaborator are new and not read line by line; `antt-core` offers an Aeneas-verified slow kernel for rechecks|[D] [E: github.com/anthropics/rattle/blob/main/antt/README.md, 2026-12-19]|
|Rattle front end (source→MIR, contract reading, Rust-dialect desugaring)|**TRUSTED**|Surface language lacks formal semantics; silent front-end miscompilations still verify against the produced MIR|[D] [E: github.com/anthropics/rattle/blob/main/rattle/docs/THREAT_MODEL.md, 2026-12-19]|
|Formal definitions (MIR semantics, program logic, backend theorem statements, stdlib memory contracts)|**TRUSTED**|Humans MUST review contracts, `specs/`, and any `lemmas/` imported by specs|[D] [E: github.com/anthropics/rattle/blob/main/rattle/docs/THREAT_MODEL.md, 2026-12-19]|
|`x86-model` (x86-64-v3 + Linux 6.18 models)|**TRUSTED**|Lean copy is fuzz-tested (often emulated; skips ~50% of threaded runs; refused a few traces for unknown cause); AnTT copy assumed equal; one-sided model|[D] [E: github.com/anthropics/rattle/blob/main/x86-model/x86/docs/CLAIM.md, 2026-12-19]|
|`rattle` executable, driver, bootstrap (`bootstrap.sh`), linked AnTT & musl|**TRUSTED**|Backend source is verified, NOT the compiled `rattle` binary; `bootstrap/recheck` rechecks backend proofs via AnTT alone|[D] [E: github.com/anthropics/rattle/blob/main/rattle/docs/THREAT_MODEL.md, 2026-12-19]|
|Bazel, build rules, build caches, SHA-256, host OS/hardware|**TRUSTED**|Does NOT defend against hostile build files or forged/shared caches|[D] [E: github.com/anthropics/rattle/blob/main/rattle/docs/THREAT_MODEL.md, 2026-12-19]|
|Foreign C code, linker, libc (when FFI used)|**TRUSTED (AXIOM)**|Foreign contracts become axioms; verification stops at MIR|[D] [E: github.com/anthropics/rattle/blob/main/rattle/docs/THREAT_MODEL.md, 2026-12-19]|
|Borrow checker, proof generator, `proofs/*.antt`, verified backends (source)|**UNTRUSTED**|Fully checked by AnTT; proofs cannot contain holes or declare axioms|[D] [E: github.com/anthropics/rattle/blob/main/rattle/docs/THREAT_MODEL.md, 2026-12-19]|

## 22.3 Machine Assumptions, Known Holes, and Testing History

**RLS-22.3.** Unchecked runtime assumptions include: an x86-64-v3 CPU (or AVX-512 when `uses_avx512`) with AVX enabled on Linux 6.18 (note: `x86-user` models Linux 6.18/6.18.66, whereas `x86-examples` boots Linux 7.0 on the full machine model and runs user-space examples on host Linux 6.7+); hardware assumptions A1–A49 (no machine checks, SMM, or hardware defects); no debugger or external memory/register tampering; never opening `/proc/self/mem` (even via symlink), `/proc`, `/sys`, raw disks, or unapproved FUSE/network filesystems; fds 0, 1, 2 open at startup; `SIGPIPE` ignored and unblocked; `RDTSC` enabled; `__vdso_clock_gettime` matching syscall and using ≤ 4088 stack bytes; no seccomp filter blocking runtime syscalls (`restart_syscall`, `sysinfo`, `getrlimit`, `rt_sigprocmask`, `rt_sigaction`, `exit_group`); `execve` fitting `ulimit -d`/`-v` (PIE ≤ 5.3 TiB, fixed ≤ 106 TiB) [D] [E: github.com/anthropics/rattle/blob/main/rattle/compiler/backend/refinement/DETAILS.md, 2026-12-19].

  

**RLS-22.4.** Documented known holes and audit history: stale AnTT caches previously accepted false statements after axiom/library changes (clear `.cache` and rebuild after library moves; none known under Bazel); custom AnTT axioms containing inferred tactics/implicits/instances can change meaning with library ordering (exploited under Bazel to prove a false contract); saving files mid-build can verify stale text; misleading contracts (`Some LIMIT`, truncating `ℕ` subtraction, vacuous `requires`) and unlinked library modules can hide weak/false claims [D] [E: github.com/anthropics/rattle/blob/main/rattle/docs/THREAT_MODEL.md, 2026-12-19]. Backend fuzzing against the MIR interpreter found zero defined-behavior discrepancies; AI agent audits (~190 contract cases, ~230 prover attacks, >1,000 false claims) found zero miscompilations in the verified backend without FFI, but uncovered dozens of front-end, FFI, and contract bugs, some still open and unlisted [D] [E: uploaded:02_repo_bundle_all_markdown_documents.txt, 2026-12-19].

  

## 22.4 Audit Decision Table ("If You See X, It Does NOT Mean Y")

**RLS-22.5.** Reviewers and LLMs MUST enforce the negative-guarantee boundaries below [D] [E: github.com/anthropics/rattle/blob/main/rattle/docs/THREAT_MODEL.md, 2026-12-19]:

  

|**If You See `X`**|**It Does **NOT** Guarantee `Y`**|**Governing Rule**|
|---|---|---|
|`bazel run //pkg:name.dev` exits 0|A verified verdict (`.dev` allows holes, skips tests, gives NO verdict)|`RLS-18.5` [D]|
|`#[total] fn main()` passes `bazel build`|Progress or crash-freedom (stack overflow at entry, heap/table exhaustion, or `SIGKILL` satisfies every contract)|`RLS-12.4`, `RLS-12.5` [D]|
|`bazel build //lib:mylib` passes on a library|That `mylib` has no unproved modules or whole-program failures (rely on library contracts ONLY from a verified binary)|`RLS-22.4` [D]|
|`ensures { elim result [ Some LIMIT ↦ ⊤ \| None ↦ ⊥ ] }`|That `result ≡ Some types.LIMIT` (`LIMIT` binds a fresh variable matching ANY `Some`!)|`RLS-15.17` [D]|
|`ensures io { ... }` proves written bytes|What physically lands on disk, or timing/power/cache side-channel freedom|`RLS-22.1`, `RLS-22.3` [D]|
|`extern "C"` function with contracts passes build|That the C code matches its contract or is safe (foreign contracts are axioms; verification stops at MIR)|`RLS-14.3` [D]|
|`#[total] async fn` passes build|That the future resolves in finite polls (proves only each individual `poll` ends)|`RLS-13.8` [D]|
|Plain `Mutex<T>` passes build|Deadlock freedom (requires `Mutex<T, Leveled>` AND `#[total] main`)|`RLS-13.4` [D]|
|`rattle build --unproved` compiles cleanly|Memory safety (even 100% safe Rattle code can corrupt memory with no runtime operator checks)|`RLS-10.1`, `RLS-18.5` [D]|
|Rust-dialect `.rs` crate passes `bazel build`|Absence of panics, infinite loops, IO, or lawful `Ord`/`Eq` (proves memory safety only)|`RLS-19.1`, `RLS-19.3` [D]|

# 23. Worked Programs

> **HONESTY NOTICE (****`RLS-23.0`****):** No example below was compiled or verified by a live Rattle toolchain. Section 23.1 analyzes `[from-seed]` and `[from-external]` repository code; all 10 complete crates in Section 23.2 are `[constructed — untested]` [D].
> 
>   

## 23.1 Line-by-Line Walkthrough of Seed and Repository Examples

1. **Unchecked slice/vector access** **`at`** **(****`[from-seed]`****)** [D]:
    

```rattle
#[total]                                              // 1. Proves no panic, termination, no IO
pub fn at(&self, index: usize) -> &T                  // 2. &self is self.now; index is ℕ
    requires { index < length self.now }              // 3. Caller proves bounds; unchecked at runtime
    ensures { specs.IsAt self.now index result.now }  // 4. Ties returned &T (result.now) to self.now
{
    unsafe { &*self.buffer.as_ptr().add(index) }      // 5. Verified by hand in separation logic (BY_HAND)
}
```

2. **Pure** **`max`** **+** **`specs/Lib.antt`** **+** **`proofs/Lib.antt`** **(****`[from-seed]`****)** [D]: `specs/Lib.antt` uses `abbrev pub larger : ℕ → ℕ → ℕ` (`larger x y = cond (ltb x y) y x`) so clauses and tactics unfold it (`RLS-17.9`); `src/lib.rt` attaches `#[total]` and `ensures { result ≡ specs.larger x y }`; `proofs/Lib.antt` binds `mod proofs ⦃this_target : ThisTarget⦄ where`, imports `Rattle.a.crate.needs as needs`, and splits `if` via `elim known.if-x-y.branch [ inl way ↦ grind_qf | inr way ↦ grind_qf ]` [D].
    
3. **Mutable borrow** **`push`** **(****`[from-seed]`****)** [D]: `pub fn push(&mut self, value: T) ensures { self.new ≡ self.old ++ [ value ] }` relates pre-call `self.old` to borrow-end prophecy `self.new` with spaces inside `[ value ]` (`RLS-17.4`) [D].
    
4. **Type invariant +** **`Model`** **`Even`** **(****`[from-seed]`****)** [D]: `#[derive(Drop)]` opts into affine ownership; `ghost even: { n % 2 ≡ 0 }` creates an invariant goal at `Even { n: 0 }`; `impl Model for Even` sets `ghost Value = { ℕ };` and `ghost Even = { λ n. n };`, allowing `ensures { result ≡ 0 }` directly on `Even` [D].
    
5. **Inline assertion** **`prove!`** **(****`[from-seed]`****)** [D]: `let (left, right) = (a / 2, b / 2); prove! { left + right < 256 }; left + right` generates goal `prove` and passes `known.prove` to discharge `overflow_add` on `left + right` [D].
    
6. **Trait ghost member** **`Score`** **/** **`Card`** **(****`[from-seed]`****)** [D]: `trait Score` declares `ghost value: { Self → ℕ };` and `ensures { result ≡ value self.now };`; `impl Score for Card` supplies `ghost value = { λ it. it.rank };` and the body without adding impl clauses (`RLS-4.12`) [D].
    
7. **`Slot<T>`** **stack** **`Stack::pop`** **(****`[from-seed]`****)** [D]: `slots: [Slot<T>; 8]` models as `List (Option T)`; `ghost packed` maintains `len ≤ 8 × specs.AreFullIn slots 0 len`; `Model` projects `specs.contents (specs.take len slots)`; `pop` decrements `self.len` (safe via `0 < length self.old`) and safely calls `self.slots[self.len].take()` [D].
    
8. **Target-pinned crate** **`sift`** **(****`small`** **&** **`find`****,** **`[from-seed]`****)** [D]: `#![targets("x86_64-linux")]` fixes 64-bit `usize`; `ghost { from native.List use get_elem? as item_at };` imports `get_elem?` into clauses; `find` uses named `ensures hit` and `ensures miss` for stable goals `returns-clause-hit` and `returns-clause-miss` [D].
    
9. **Contract macro** **`counters!`** **(****`[from-seed]`****)** [D]: Substitutes literal `$limit` into `requires { count < $limit }` while keeping parameter name `count` fixed inside the macro (`RLS-20.1`) [D].
    
10. **Snapshot** **`Countdown`** **(****`[from-seed]`****)** [D]: `start: Seen<u32>` captures a zero-size snapshot whose `.1` projection bounds `left ≤ start.1` [D].
    
11. **Rust dialect** **`normalize`** **(****`[from-seed]`****)** [D]: Under `#![dialect(Rust)]`, iterator chains and `String` methods prove memory-safe with zero contracts and no `proofs/` directory [D].
    
12. **Verified loop** **`count_above`** **(****`[from-seed]`****)** [D]: `specs/Lib.antt` exports `abbrev pub above`; `src/lib.rt` loops `for &x in readings`; `proofs/Invariants.antt` defines `abbrev pub count_above {𝓁} : count_above-given {𝓁, _}` with `loop-x = λ now. (now.count + above now.limit now.x-iterator ≡ above now.limit now.readings.now) × (now.count + length now.x-iterator ≤ length now.readings.now);` [D].
    
13. **Verified compiler** **`exprc::compile`** **(****`[from-external]`****)** [E: github.com/anthropics/rattle/blob/main/rattle/examples/exprc/README.md, 2026-12-19]: `pub fn compile(expr: Expr) -> Vec<u8> ensures { Prints result (twin.interpret expr) } { link(&evaluate(expr)) }` composes `Computes` and `Prints` under `#![total]` [E: github.com/anthropics/rattle/blob/main/rattle/examples/exprc/README.md, 2026-12-19].
    

## 23.2 Ten Complete Constructed Crates (`[constructed — untested]`)

> Every crate below is **`[constructed — untested]`**. Exact generated `-given`/`-needs` names MUST be verified against `bazel run //PKG:NAME.dev` output before finalizing proofs [D].
> 
>   

### Crate 1: Labeled `while` Loop with Measure (`[constructed — untested]`)

```bazel
# BUILD.bazel [constructed — untested]
load("@rattle//bazel:rules.bzl", "rattle_library")
rattle_library(name = "sum_slice", deps = ["@rattle//library/std"])
```

```rattle
// src/lib.rt [constructed — untested]
#![targets("x86_64-linux")]

#[total]
pub fn sum_u8(xs: &[u8]) -> usize
    requires { length xs.now * 255 < 2 ^ 64 }
    ensures { result ≡ specs.sum_list xs.now }
{
    let mut acc: usize = 0;
    let mut i: usize = 0;
    'walk: while i < xs.len() {
        acc += xs[i] as usize;
        i += 1;
    }
    acc
}
```

```antt
-- specs/Lib.antt [constructed — untested]
from RattleGenerated.Prelude use List, [], ℕ, ◌+◌, ◌∷◌

abbrev pub sum_list : List ℕ → ℕ
sum_list [] = 0
sum_list (x ∷ rest) = x + sum_list rest
```

```antt
-- proofs/Invariants.antt [constructed — untested]
from RattleGenerated.Prelude use ThisTarget
mod invariants ⦃this_target : ThisTarget⦄ where

from Rattle.sum_slice.crate.given use sum_u8-given
from Rattle.sum_slice.specs use sum_list
from RattleGenerated.Prelude use length, take, ℕ, ◌*◌, ◌+◌, ◌-◌, ◌≡◌, ◌≤◌

abbrev pub sum_u8 {𝓁} : sum_u8-given {𝓁, _}
sum_u8 = record {
  walk = λ now.
      (now.i ≤ length now.xs.now)
      × (now.acc ≡ sum_list (take now.i now.xs.now))
      × (now.acc ≤ now.i * 255);
  walk-measure = λ now. length now.xs - now.i;
}
```

```antt
-- proofs/Lib.antt [constructed — untested]
from RattleGenerated.Prelude use ThisTarget
mod proofs ⦃this_target : ThisTarget⦄ where

from Rattle.core.specs.Lemmas.Auto use with_elements
from Rattle.core.specs.Lemmas.Unsafe.Elements use take_next
from Rattle.sum_slice.specs use sum_list
from RattleGenerated.Prelude use List, [], ℕ, ◌+◌, ◌++◌, ◌∷◌, ◌≡◌, refl

pub sum_append : (a b : List ℕ) → sum_list (a ++ b) ≡ sum_list a + sum_list b
sum_append [] _ = refl
sum_append (x ∷ xs) b = grind (sum_append xs b)

pub ruleset default_tactic = (with_elements, take_next, sum_append)
```

### Crate 2: Total Recursion with `f-size` Measure (`[constructed — untested]`)

```bazel
# BUILD.bazel [constructed — untested]
load("@rattle//bazel:rules.bzl", "rattle_library")
rattle_library(name = "tri_rec", deps = ["@rattle//library/std"])
```

```rattle
// src/lib.rt [constructed — untested]
#![targets("x86_64-linux")]

#[total]
pub fn tri(n: u32) -> u64
    requires { n ≤ 1000 }
    ensures { result ≡ specs.tri_spec n }
{
    if n == 0 {
        0
    } else {
        (n as u64) + tri(n - 1)
    }
}
```

```antt
-- specs/Lib.antt [constructed — untested]
from Prim.Native.Nat use suc, zero
from RattleGenerated.Prelude use ℕ, ◌+◌

abbrev pub tri_spec : ℕ → ℕ
tri_spec zero = 0
tri_spec (suc k) = suc k + tri_spec k
```

```antt
-- proofs/Invariants.antt [constructed — untested]
-- NOTE: B9/SKILL.md require `abbrev pub tri-size` in Invariants.antt for total recursion;
-- copy its exact generated type signature from `bazel run //tri_rec:tri_rec.dev` (marked [?]).
from RattleGenerated.Prelude use ThisTarget
mod invariants ⦃this_target : ThisTarget⦄ where
from RattleGenerated.Prelude use ℕ

abbrev pub tri-size : ℕ → ℕ
tri-size n = n
```

```antt
-- proofs/Lib.antt [constructed — untested]
from RattleGenerated.Prelude use ThisTarget
mod proofs ⦃this_target : ThisTarget⦄ where

pub from Rattle.core.specs.Lemmas.Auto use auto as default_tactic
```

### Crate 3: Linear Enum Consumption and `match` (`[constructed — untested]`)

```bazel
# BUILD.bazel [constructed — untested]
load("@rattle//bazel:rules.bzl", "rattle_library")
rattle_library(name = "lin_enum", deps = ["@rattle//library/std"])
```

```rattle
// src/lib.rt [constructed — untested]
pub struct Ticket {
    code: u8,
}

pub enum Job {
    Done(Ticket),
    Retry(Ticket, u8),
}

#[total]
pub fn finish(job: Job) -> u8
    ensures { result ≡ specs.job_code job }
{
    match job {
        Job::Done(Ticket { code }) => code,
        Job::Retry(Ticket { code }, _) => code,
    }
}
```

```antt
-- specs/Lib.antt [constructed — untested]
from Rattle.lin_enum.types use Done, Job, Retry
from RattleGenerated.Prelude use ℕ

abbrev pub job_code : Job → ℕ
job_code (Done t) = t.code
job_code (Retry t _) = t.code
```

```antt
-- proofs/Lib.antt [constructed — untested]
from RattleGenerated.Prelude use ThisTarget
mod proofs ⦃this_target : ThisTarget⦄ where

pub from Rattle.core.specs.Lemmas.Auto use auto as default_tactic
```

### Crate 4: Struct `Model` and `ghost` Invariant (`[constructed — untested]`)

```bazel
# BUILD.bazel [constructed — untested]
load("@rattle//bazel:rules.bzl", "rattle_library")
rattle_library(name = "bounded_pct", deps = ["@rattle//library/std"])
```

```rattle
// src/lib.rt [constructed — untested]
use std::marker::Model;

#[derive(Drop)]
pub struct Percent {
    raw: u8,
    ghost valid: { raw ≤ 100 },
}

impl Model for Percent {
    ghost Value = { ℕ };
    ghost Percent = { λ raw. raw };
}

impl Percent {
    #[total]
    pub fn clamp(v: u8) -> Percent
        ensures { result ≡ specs.cap100 v }
    {
        if v <= 100 { Percent { raw: v } } else { Percent { raw: 100 } }
    }

    #[total]
    pub fn get(&self) -> u8
        ensures val { result ≡ self.now }
        ensures bound { result ≤ 100 }
    {
        let r = self.raw;
        r
    }
}
```

```antt
-- specs/Lib.antt [constructed — untested]
from RattleGenerated.Prelude use cond, leb, ℕ

abbrev pub cap100 : ℕ → ℕ
cap100 v = cond (leb v 100) v 100
```

```antt
-- proofs/Lib.antt [constructed — untested]
from RattleGenerated.Prelude use ThisTarget
mod proofs ⦃this_target : ThisTarget⦄ where

pub from Rattle.core.specs.Lemmas.Auto use auto as default_tactic
```

### Crate 5: Trait with `ghost` Member (`[constructed — untested]`)

```bazel
# BUILD.bazel [constructed — untested]
load("@rattle//bazel:rules.bzl", "rattle_library")
rattle_library(name = "weigh", deps = ["@rattle//library/std"])
```

```rattle
// src/lib.rt [constructed — untested]
pub trait Weight {
    ghost grams: { Self → ℕ };

    #[total]
    fn weight(&self) -> u16
        ensures { result ≡ grams self.now };
}

#[derive(Drop)]
pub struct Parcel {
    pub g: u16,
}

impl Weight for Parcel {
    ghost grams = { λ p. p.g };

    #[total]
    fn weight(&self) -> u16 {
        self.g
    }
}

#[total]
pub fn combined<A: Weight, B: Weight>(a: &A, b: &B) -> u32
    ensures { result ≡ A-Weight.grams a.now + B-Weight.grams b.now }
{
    (a.weight() as u32) + (b.weight() as u32)
}
```

```antt
-- specs/Lib.antt [constructed — untested]
-- Trait ghost members provide the vocabulary directly.
```

```antt
-- proofs/Lib.antt [constructed — untested]
from RattleGenerated.Prelude use ThisTarget
mod proofs ⦃this_target : ThisTarget⦄ where

pub from Rattle.core.specs.Lemmas.Auto use auto as default_tactic
```

### Crate 6: Closures with Contracts and `Unconditional` (`[constructed — untested]`)

```bazel
# BUILD.bazel [constructed — untested]
load("@rattle//bazel:rules.bzl", "rattle_library")
rattle_library(name = "clos_demo", deps = ["@rattle//library/std"])
```

```rattle
// src/lib.rt [constructed — untested]
use std::marker::Unconditional;

#[total]
pub fn run_inc(x: u8) -> u8
    requires { x < 9 }
    ensures { result ≡ x + 1 }
{
    let inc = |n: u8| -> u8
        requires { n < 9 }
        ensures { result ≡ n + 1 }
    {
        n + 1
    };
    inc(x)
}

#[total]
pub fn call_any(f: impl Fn(u8) -> u8 + Drop + Unconditional) -> u8 {
    f(42)
}
```

```antt
-- specs/Lib.antt [constructed — untested]
-- No extra vocabulary needed.
```

```antt
-- proofs/Lib.antt [constructed — untested]
from RattleGenerated.Prelude use ThisTarget
mod proofs ⦃this_target : ThisTarget⦄ where

pub from Rattle.core.specs.Lemmas.Auto use auto as default_tactic
```

### Crate 7: Threads and `Mutex<T, Leveled>` (`[constructed — untested]`)

```bazel
# BUILD.bazel [constructed — untested]
load("@rattle//bazel:rules.bzl", "rattle_library")
rattle_library(name = "leveled_demo", deps = ["@rattle//library/std"])
```

```rattle
// src/lib.rt [constructed — untested]
use std::sync::{Leveled, Mutex};
use std::thread::Scope;

#[total]
pub fn make_and_read() -> u32
    total_if { 10 < this-call.lock_limit }
{
    let locked = Mutex::<u32, Leveled>::with_level(42);
    let guard = locked.lock();
    *guard
}

#[partial]
pub fn spawn_pair(scope: &Scope<'_>) -> u32
    ensures { result ≡ 12 }
{
    let a = scope.spawn(|| ensures { result ≡ 5 } { 5u32 });
    let b = scope.spawn(|| ensures { result ≡ 7 } { 7u32 });
    a.join() + b.join()
}
```

```antt
-- specs/Lib.antt [constructed — untested]
-- Uses std concurrency specifications.
```

```antt
-- proofs/Invariants.antt [constructed — untested]
from RattleGenerated.Prelude use ThisTarget
mod invariants ⦃this_target : ThisTarget⦄ where

from Rattle.leveled_demo.crate.given use make_and_read-given
from std.Option use some

abbrev pub make_and_read {𝓁} : make_and_read-given {𝓁, _}
make_and_read = record {
  with_level-locked-ghosts = record { level = some 0 };
}
```

```antt
-- proofs/Lib.antt [constructed — untested]
from RattleGenerated.Prelude use ThisTarget
mod proofs ⦃this_target : ThisTarget⦄ where

pub from Rattle.core.specs.Lemmas.Auto use auto as default_tactic
```

### Crate 8: `async fn` with `canceled` and `pin` Field (`[constructed — untested]`)

```bazel
# BUILD.bazel [constructed — untested]
load("@rattle//bazel:rules.bzl", "rattle_library")
rattle_library(name = "async_demo", deps = ["@rattle//library/std"])
```

```rattle
// src/lib.rt [constructed — untested]
#[derive(Drop)]
pub struct State {
    pin counter: u32,
}

#[total]
pub async fn compute(x: u8) -> u8
    requires { x < 200 }
    ensures { result ≡ x + 1 }
    canceled { ⊤ }
{
    x + 1
}

pub fn touch_pinned(s: &pin mut State) {
    let _ = s;
}
```

```antt
-- specs/Lib.antt [constructed — untested]
-- Pure arithmetic async spec.
```

```antt
-- proofs/Lib.antt [constructed — untested]
from RattleGenerated.Prelude use ThisTarget
mod proofs ⦃this_target : ThisTarget⦄ where

pub from Rattle.core.specs.Lemmas.Auto use auto as default_tactic
```

### Crate 9: SIMD Lane Contract (`[constructed — untested]`)

```bazel
# BUILD.bazel [constructed — untested]
load("@rattle//bazel:rules.bzl", "rattle_library")
rattle_library(name = "simd_demo", deps = ["@rattle//library/std"])
```

```rattle
// src/lib.rt [constructed — untested]
use std::simd::Simd;

#[total]
pub fn add_lanes(a: Simd<u32, 4>, b: Simd<u32, 4>) -> Simd<u32, 4>
    ensures { specs.LanesWrapAdd a b result }
{
    a + b
}
```

```antt
-- specs/Lib.antt [constructed — untested]
from RattleGenerated.Prelude use List, ℕ, ◌%◌, ◌+◌, ◌<◌, ◌^◌, ◌≡◌
from native.List use get_or

abbrev pub LanesWrapAdd : List ℕ → List ℕ → List ℕ → Type 0
LanesWrapAdd a b out =
    (i : ℕ) → i < 4 → get_or out i 0 ≡ (get_or a i 0 + get_or b i 0) % 2 ^ 32
```

```antt
-- proofs/Lib.antt [constructed — untested]
from RattleGenerated.Prelude use ThisTarget
mod proofs ⦃this_target : ThisTarget⦄ where

from Rattle.core.specs.Lemmas.Auto use with_elements
from Rattle.core.specs.Lemmas.Numbers.Simd use lanes

pub ruleset default_tactic = (with_elements, lanes)
```

### Crate 10: System-Call IO Contract over `Exchange` Trace (`[constructed — untested]`)

```bazel
# BUILD.bazel [constructed — untested]
load("@rattle//bazel:rules.bzl", "rattle_binary")
rattle_binary(name = "io_demo", deps = ["@rattle//library/std"])
```

```rattle
// src/main.rt [constructed — untested]
#[partial]
fn main() -> u8
    always io { specs.NoSyscalls io.log }
    ensures { result ≡ 0 }
{
    0
}
```

```antt
-- specs/Lib.antt [constructed — untested]
from Rattle.std.specs.System.Io use Exchange
from RattleGenerated.Prelude use List, [], ◌≡◌

abbrev pub NoSyscalls : List Exchange → Type 0
NoSyscalls log = log ≡ []
```

```antt
-- proofs/Lib.antt [constructed — untested]
from RattleGenerated.Prelude use ThisTarget
mod proofs ⦃this_target : ThisTarget⦄ where

pub from Rattle.core.specs.Lemmas.Auto use auto as default_tactic
```

# 24. Unknowns and Open Questions Register

**RLS-24.1.** Every hole in B15, every research question in B16, and every remaining specification gap is tracked below with status, inspected sources, exact remaining question, and best `[I]` hypothesis [D] [E] [?].

  

|**ID**|**Topic (Seed Ref)**|**Status**|**Sources Checked & Findings**|**Exact Remaining Question**|**Best Hypothesis `[I]`**|
|---|---|---|---|---|---|
|U-01|Forbidden chars (`Characters.antt`, `has_forbidden`) & `MAX_FILE_BYTES` (B15, B16.1)|**Unresolved** **`[?]`**|Checked seed dossier, repo bundles, GitHub searches|Exact predicate of `has_forbidden` and byte ceiling `MAX_FILE_BYTES`|`[I]` Rejects NUL/BiDi control characters and files exceeding a fixed 32-bit span limit|
|U-02|Hint attributes (`Hints.antt`, `at_hinted_call`, `at_tool`) (B15, B16.2)|**Partially Resolved** **`[E]`**|Resolved via Modestas Valauskas: hints (`#[allow(...)]`) before arms/params/stmts are semantically ignored and dropped; Bug #1 rejects hint before string/char/byte literal|Exact token predicates of `at_hinted_call` and `at_tool` in `Hints.antt`|`[I]` `at_tool` checks `tool::name` syntax; `at_hinted_call` guards macro/call syntax|
|U-03|`do { } finally { }` semantics (B15, B16.3)|**Unresolved** **`[?]`**|Confirmed AST `do_finally(body, cleanup)` (`[G]`) and test file `finally.rt`; overruled unattributed summary claiming `try`/`jump` syntax|Exact behavior on `return`/`break`/`continue`/`?`/panic and linearity rules across `do`/`finally`|`[I]` Runs `cleanup` on normal completion and non-panicking jumps, NOT on `SIGILL` panics|
|U-04|`for "name" { ... }` contract clause (B15, B16.3)|**Resolved** **`[E]`**|Resolved via Modestas Valauskas: per-target contract clause (e.g., `for "x86-64-v3" { .. }`); Bug #3 breaks it after `-> impl Trait`|Complete target-string vocabulary and composition with sibling clauses `[?]`|`[I]` Accepts target-feature strings aligned with `--processor` / `ThisTarget`|
|U-05|Exhaustive built-in attributes & derives list (B15, B16.4)|**Partially Resolved** **`[E]`**|Confirmed `derive(Clone, Copy)`, `inline`/`inline(always)`/`inline(never)`, `cfg`, `lang`, `macro_use`, `path`, `doc`, `allow`, plus all B16.4 names|Exhaustive attribute table from `Names/Attributes.antt` and argument schemas|`[I]` Covers Rust core derives plus Rattle's `Drop`, `derive_where`, `*_form`, `keyed_by`, `default_in_dyn`, and contract marks|
|U-06|Complete `rattle --help` CLI options & Bazel `.bzl` defaults (B15, B16.5)|**Partially Resolved** **`[E]`**|Confirmed `build --unproved`, `expand`, `bodies`, `rattle_exports`, `rattle_join`, `program_test`, `CrateInfo`, `_DEFAULT_FUEL = -1`, `_LIBRARY_THREADS = 8`|Full `rattle --help` option list and exact defaults in `proofs.bzl`, `limits.bzl`, `foreign.bzl`|`[I]` Subcommands correspond to Bazel/bootstrap actions (`compile`, `link`, `optimize`, `contracts`, `theorem`)|
|U-07|Full stdlib module inventory & per-function contracts (B15, B16.6)|**Partially Resolved** **`[E]`**|Extracted inventories for `core`, `os`, `heap`, `std` (`src/` and `specs/`)|Full module inventories for `alloc`, `access`, `global`, `arena`, `bump` and per-function contract coverage|`[I]` Most functions outside core slices/vecs/maps/slots/IO remain proved-safe-only|
|U-08|Exact MIR `Syntax.antt` constructors & lifting rules (B15, B16.7)|**Partially Resolved** **`[E]`**|Confirmed WebAssembly-style structured blocks/loops/exits, MiniRust bytes/provenance, ITrees/CTrees, VIP, `Arithmetic.antt`, `BY_HAND.md` steps; rejected unattributed rustc-CFG summary|Verbatim inductive constructors in `rattle/logic/semantics/language/src/{Syntax,Types,Value}.antt`|`[I]` Structured statement AST with `assign`, `cond`, `switch`, `loop`, `exit`, `call`, `reserve`, `release`, `atomic_*`|
|U-09|Exact `asm fn` body syntax & `extern "Rattle"` rules (B16.9)|**Partially Resolved** **`[E]`**|Confirmed `asm fn` contains contracts + x86 machine code + reference Rattle body, never inlined, unproved runs reference body; FFI `rattle_exports`/`rattle_join` rules|Verbatim grammar inside `asm fn { ... }` and cross-crate `extern "Rattle"` linkage rules|`[I]` `asm fn` pairs assembly instruction block with fallback Rattle body|
|U-10|Complete `RattleGenerated.Prelude` exports (B15)|**Partially Resolved** **`[E]`**|Confirmed 60+ exports via `SKILL.md` and `Prelude/*.antt` submodules (`Acquiring`, `Allowed`, `CallNames`, `Locks`, `Raising`, `Runs`, `TotalIf`, `Triples`)|Verbatim `rattle/logic/generated/src/Prelude.antt` export list|`[I]` Re-exports skill prelude plus triple/lock/allowance combinators from `Prelude/*.antt`|
|U-11|`Literals.antt`, `Notation.antt`, `ItemText.antt` & unspecified `Ast.antt` constructor fields (B15)|**Unresolved** **`[?]`**|Checked seed `[G]` and repo bundles|Exact radix/suffix validation in `Literals.antt` and omitted field lists in `Ast.antt` (incl. `qualifier`/`attribute`/`visibility`)|`[I]` Follows Rust literal validation rules (`0x`/`0o`/`0b`, numeric type suffixes)|
|U-12|Provisional features catalogue (B16.10)|**Resolved** **`[D]/[E]`**|Verified `GUIDE.md`, `MACROS.md`, `README.md`|Whether any additional construct beyond contract clauses, `#[default_in_dyn]`, and macro contracts is explicitly marked provisional|`[I]` Entire release is research preview; those three are the explicitly flagged provisional constructs|
|U-13|Post-2026-12-17 bugs and issues (B16.11)|**Resolved** **`[E]`**|Verified GitHub issues `#8`, `#20`, `#42`, `#53` (Valauskas 3 parser bugs), `#68`, `#69`|Any issues filed after 2026-12-19 06:38 CET `[?]`|N/A (as-of cutoff 2026-12-19)|
|U-14|Borrow-checker corner cases (`borrowck/README.md`) & `x86-user` U1–U13 (B15)|**Partially Resolved** **`[E]`**|Confirmed Polonius lineage and `x86` A1–A49; overruled unattributed `borrowck` summary|Verbatim corner-case list in `compiler/borrowck/README.md` and verbatim U1–U13 in `x86-user/docs/CLAIM.md`|`[I]` U1–U13 formalize special-file/seccomp/signal/FUSE/NFS restrictions cited in `DETAILS.md`|
|U-15|Toolchain pins & `third_party` licenses (B16.12)|**Substantially Resolved** **`[E]`**|Confirmed Rust `1.99` nightly (`rust-toolchain.toml`), Linux `6.18`/`6.18.66` modeled, Linux `7.0` booted, host Linux `6.7+`, Ubuntu `26.04`, Lean via `elan`, `NOTICE` map|Exact Lean 4 pin in `lean-toolchain` and Bazelisk version pin|`[I]` Late-2026 Lean 4 toolchain and Bazel bzlmod (`MODULE.bazel`)|
|U-16|Negative/optional impl polarity (`impl !Trait`, `impl ?Trait`), `f-size` type signature, & `with_exact_clones` module path|**Unresolved** **`[?]`**|Grammar `[G]` includes `['!' \| '?']` on `impl_item`; B9 names `f-size` and `with_exact_clones`|Semantics of `!`/`?` impls, exact `f-size` signature in `Invariants.antt`, module path of `with_exact_clones`|`[I]` `!Trait` opts out of auto traits (`!Send`, `!Unpin`) as in Rust|

# 25. LLM Failure Atlas

**RLS-25.1.** These 105 failure modes capture the most frequent mistakes LLMs commit when translating Rust, Lean, Agda, Verus, or Dafny habits into Rattle and AnTT [D] [E]. Every sample is `[constructed — untested]` unless taken from `[from-seed]` / `[from-external]`.

  

|**#**|**Category**|**Wrong Code (Fails or Misleads)**|**Right Code**|**Rule ID**|
|---|---|---|---|---|
|1|Linearity|`struct S { x: u8 } fn f() { let s = S { x: 1 }; }`|`#[derive(Drop)] struct S { x: u8 } fn f() { let s = S { x: 1 }; }`|`RLS-7.1`|
|2|Linearity|`fn drop_it<T>(x: T) {}`|`fn drop_it<T: Drop>(x: T) {}`|`RLS-7.4`|
|3|Linearity|`#[derive(Drop)] struct Tag<T>(PhantomData<T>);`|`#[derive_where(Drop)] struct Tag<T>(PhantomData<T>);`|`RLS-7.5`|
|4|Linearity|`fn take_cb(f: impl Fn(u8) -> u8) {}`|`fn take_cb(f: impl Fn(u8) -> u8 + Drop + Unconditional) {}`|`RLS-6.10`|
|5|Linearity|`let b: Box<dyn Trait> = ...;`|`let b: Box<dyn Trait + Drop> = ...;`|`RLS-6.10`|
|6|Linearity|`match opt_linear { Some(_) => unreachable!(), None => () }`|`match opt_linear { Some(_v) => unreachable!(), None => () }`|`RLS-7.7`|
|7|Linearity|`for item in linear_vec { consume(item); }`|`while let Some(item) = iter.next() { consume(item); }`|`RLS-7.8`|
|8|Linearity|Holding linear `tok` across `fut.await`|Consume `tok` before `.await` or implement `Drop`|`RLS-7.9`|
|9|Linearity|`impl Drop for OuterWithLinearField { fn drop(&mut self) {} }`|Linear types cannot impl `Drop`; consume linear fields explicitly|`RLS-7.5`|
|10|Linearity|Moving field out of struct with custom `impl Drop`|Use `mem::take`, `Option::take`, or `ManuallyDrop`|`RLS-7.5`|
|11|Linearity|`#[derive(Drop)]` on `Vec<Self>` recursive type in `#![total]` crate|`#[derive(Drop)] #[partial] #[never_panics]`|`RLS-7.5`|
|12|Linearity|`let S { a, b: _ } = linear_s;` where `b` is linear|`let S { a, b } = linear_s;` and consume `b`|`RLS-7.6`|
|13|Operators|`fn add(a: u8, b: u8) -> u8 { a + b }`|`requires { a + b < 256 }` or `a.wrapping_add(b)`|`RLS-10.2`|
|14|Operators|`fn div(a: u32, b: u32) -> u32 { a / b }`|`requires { 0 < b }`|`RLS-10.3`|
|15|Operators|`fn sdiv(a: i32, b: i32) -> i32 requires { b ≢ pos 0 } { a / b }`|Also exclude `a == i32::MIN && b == -1`|`RLS-10.3`|
|16|Operators|`fn sh(a: u32, n: u32) -> u32 { a << n }`|`requires { n < 32 }`|`RLS-10.4`|
|17|Operators|`fn at(xs: &[u8], i: usize) -> u8 { xs[i] }`|`requires { i < length xs.now }`|`RLS-10.6`|
|18|Operators|`&all[start..end]` with only `requires { end ≤ length all.now }`|Add `requires ordered { start ≤ end }`|`RLS-10.6`|
|19|Operators|`&text[i..j]` proving only `i ≤ j ≤ length text.now`|Also prove `IsBoundary` on UTF-8 char boundaries|`RLS-10.6`|
|20|Operators|`x as u8` assuming Rust truncation|Prove `x < 256` or write `(x & 0xff) as u8`|`RLS-10.7`|
|21|Operators|`x as usize` for `x: u64` without crate target attribute|Add `#![targets("x86_64-linux")]` at crate root|`RLS-5.7`|
|22|Operators|`x as u32.wrapping_add(1)`|`(x as u32).wrapping_add(1)`|`RLS-4.5`|
|23|Operators|`a < b < c`|`a < b && b < c`|`RLS-4.5`|
|24|Operators|`if S { a: 1 }.a == 1 {}`|`if (S { a: 1 }).a == 1 {}`|`RLS-4.5`|
|25|Operators|`let y = a * 2.0;` on `f64` expecting `auto` to prove non-NaN|Use `MaybeNan<f64>` or `RattleFloats` proof|`RLS-10.8`|
|26|Operators|`2.0 * m` where `m: MaybeNan<f64>`|`m * 2.0`|`RLS-6.3`|
|27|Operators|`a.len() + b.len()` on generic `&[T]` without bound|`requires { length a.now + length b.now < 2 ^ 32 }`|`RLS-10.2`|
|28|Operators|`Simd<usize, 4>` arithmetic or casts|Use `Simd<u64, 4>`|`RLS-10.9`|
|29|Operators|Assuming `SupportedLaneCount` gives `N ≤ 64` in AnTT|Add explicit precondition or concrete lane count|`RLS-10.9`|
|30|Operators|`x as i32` on `f64` expecting saturation|Use `num::casts::FloatCast`|`RLS-6.3`|
|31|Syntax|`r#requires`, `r#ensures`, `r#ghost`|Rename identifier (`ensures`/`ghost`/`requires` forbidden in `r#`)|`RLS-3.8`|
|32|Syntax|`let try = 1;`|`try` is `Reserved`; pick another name|`RLS-3.7`|
|33|Syntax|`#[allow(unreachable_patterns)] 'a' => 1,`|Remove hint before char/string/byte literal (Bug #1)|`RLS-4.6`|
|34|Syntax|`trait Shown: spec {}`|Rename supertrait or put another bound last (Bug #2)|`RLS-4.6`|
|35|Syntax|`fn f() -> impl Copy for "x86-64-v3" { .. } { 1 }`|Avoid `for "..."` directly after `-> impl Trait` (Bug #3)|`RLS-4.6`|
|36|Syntax|`fn f(x: &pin u8)`|`fn f(x: &pin const u8)` or `&pin mut u8`|`RLS-8.4`|
|37|Syntax|`try { a(); } finally { b(); }`|`do { a(); } finally { b(); }`|`RLS-11.8`|
|38|Syntax|`static mut G: u32 = 0;`|Use `Mutex` or atomics|`RLS-4.15`|
|39|Syntax|`union U { a: u32, b: f32 }`|Use `enum` or byte arrays|`RLS-3.8`|
|40|Syntax|`#[repr(C)] enum E { A, B }`|Remove `#[repr(C)]` on enum|`RLS-4.10`|
|41|Syntax|`#[requires(x < 10)] fn f(x: u8)`|`fn f(x: u8) requires { x < 10 }`|`RLS-15.2`|
|42|Syntax|`fn f<T>(x: T) requires { ⊤ } where T: Drop`|Place `where` BEFORE clauses|`RLS-4.8`|
|43|Syntax|`\|x: u8\| -> u8 ensures { result ≡ x } x`|Closure with return type or clauses MUST have `{ x }` block|`RLS-15.25`|
|44|Syntax|`-- unmatched {` inside `prove!` in body|Avoid unmatched `{`, `}`, `"`, `/*` in AnTT comments inside bodies|`RLS-2.5`|
|45|Syntax|Multi-line `ensures { a + b` starting on `{` line|Start multi-line clause content on line below `{`|`RLS-2.6`|
|46|Contracts|`ensures { elim result [ Some LIMIT ↦ ⊤ \| None ↦ ⊥ ] }`|`ensures { result ≡ Some types.LIMIT }`|`RLS-15.17`|
|47|Contracts|`ensures { length xs }` for `xs: &[u8]`|`ensures { length xs.now }`|`RLS-6.5`|
|48|Contracts|`ensures { xs.len() ≡ 3 }`|`ensures { length xs.now ≡ 3 }`|`RLS-15.15`|
|49|Contracts|`ensures { max(a, b) ≡ result }`|`ensures { specs.larger a b ≡ result }`|`RLS-15.15`|
|50|Contracts|`requires { x < 100 }` for `x: i32`|`requires { x <ℤ pos 100 }`|`RLS-6.2`|
|51|Contracts|`ensures { result ≡ -5 }` for `i32`|`ensures { result ≡ pos 0 -ℤ pos 5 }`|`RLS-6.2`|
|52|Contracts|`ensures { flag }` for `flag: bool`|`ensures { flag ≡ true }`|`RLS-6.4`|
|53|Contracts|`ensures { result ≡ "ab" }` for `&str`|`ghost { from text.TextBytes use bytes };` + `result.now ≡ bytes "ab"`|`RLS-15.15`|
|54|Contracts|`ensures { result ≡ std.List.map f xs.now }`|Add `ghost { from std.List use map };`|`RLS-15.16`|
|55|Contracts|`fn f(data: u8) ensures { data ≡ 0 }`|Escape parameter `«data»` or rename|`RLS-15.18`|
|56|Contracts|`fn f(deriving: u8)` or `fn f(tt: u8)`|Rename (`deriving` and `tt` forbidden in clauses)|`RLS-15.18`|
|57|Contracts|`fn f(length: usize, xs: &[u8]) requires { length < length xs.now }`|Rename `length` (shadows prelude `length`)|`RLS-15.16`|
|58|Contracts|`impl Trait for T { fn m(&self) ensures { ... } {} }`|Put `ensures` on `trait Trait` over a `ghost` member|`RLS-4.12`|
|59|Contracts|`#[unconfined] #[total] fn main() ensures { result ≡ 0 }`|`#[unconfined] #[partial] fn main()` (no `ensures`)|`RLS-15.12`|
|60|Contracts|`struct M { priv_a: u8, pub pub_b: u8 }` with `impl Model`|Declare ALL `pub` fields before private fields|`RLS-15.20`|
|61|Contracts|`let _ = self.n;` to expose `Model` invariant|`let _ = &self.n;` or `let _n = self.n;`|`RLS-11.1`|
|62|Contracts|`pub fn f(x: u8) -> u8 requires { ⊥ }`|Write satisfiable `requires` and test with intentional bug|`RLS-15.2`|
|63|Contracts|`ensures { p.new ≡ c }` on FFI returning `&mut` from `p`|`ensures { (result.old ≡ c) × (p.new ≡ result.new) }`|`RLS-14.5`|
|64|Contracts|`extern "C" { fn memset(p: *mut u8, ...); }` without `requires*`|Use `&mut` or `requires*`|`RLS-14.4`|
|65|Contracts|`#[never_panics]` on generic fn calling no bound methods|Write `panics_only_if { ⊥ }`|`RLS-15.6`|
|66|Proofs|`pub count {𝓁} : count-given {𝓁, _}` in `Invariants.antt`|`abbrev pub count {𝓁} : count-given {𝓁, _}`|`RLS-16.4`|
|67|Proofs|`now.v.new` for current `&mut` value in loop invariant|`now.v.old` (current) and `now.args.v.old` (entry)|`RLS-6.5`|
|68|Proofs|`length now.xs.now` in `loop-i-measure`|`length now.xs` (measures omit `.now`)|`RLS-6.5`|
|69|Proofs|Omitting struct invariants / bounds from loop invariant|Restate bounds, lengths, and struct invariants|`RLS-11.5`|
|70|Proofs|Assuming unlabelled `while n > i` creates `loop-i`|Label loops `'scan: while ...` (`n > i` creates `loop-n`)|`RLS-11.5`|
|71|Proofs|Expecting `auto`/`grind` to perform induction|Prove `pub` recursive helper lemma and add to `default_tactic`|`RLS-16.5`|
|72|Proofs|Naming helper `pub` lemma identically to a Rattle function|Give helper lemmas distinct names|`RLS-16.5`|
|73|Proofs|`pub f {𝓁} : needs.f-needs {𝓁}` on generic `f<T>`|`pub f {𝓁} : (g : _) → needs.f-needs {𝓁} g`|`RLS-9.4`|
|74|Proofs|Placing hidden-type binder AFTER `(g : _)`|Put `⦃h : string-String-read-Hidden {𝓁}⦄` BEFORE `(g : _)`|`RLS-16.6`|
|75|Proofs|`known.g.ensures` instead of `known.g.ensures.value`|`known.g.ensures.value` (unnamed) or `.ensures.NAME`|`RLS-15.3`|
|76|Proofs|Using `omega` on `for i in a..b` counter step|Use `grind_qf` or default tactic (`% address_space`)|`RLS-11.5`|
|77|Proofs|Citing local variable in `g-ghosts` in `Invariants.antt`|Wrap call in helper taking local as parameter (`args.b`)|`RLS-15.4`|
|78|Proofs|Writing `#[tactic]` in `.rt` source|Set `default_tactic` in `proofs/Lib.antt`|`RLS-16.5`|
|79|Proofs|Writing `f-by_hand` for a function containing `prove!`|Remove `prove!` or answer generated goals|`RLS-11.7`|
|80|Proofs|Writing `#[test] fn t() { assert_eq!(...); }` in `#![total]` crate|Add `#[partial]` on the `#[test]`|`RLS-15.12`|
|81|AnTT|Forgetting explicit imports (`ℕ`, `≡`, `refl`, `◌+◌`)|Import every symbol explicitly|`RLS-17.5`|
|82|AnTT|`pub f : ℕ → ℕ` in `specs/Lib.antt` (shut)|`abbrev pub f : ℕ → ℕ`|`RLS-17.9`|
|83|AnTT|`unfolding f` where `f` came from `pub from A use *`|Import `f` from defining file `from Rattle.CRATE.specs.A use f`|`RLS-17.9`|
|84|AnTT|Mixing `std.Nat.ℕ` with `Prim.Native.Nat.ℕ`|Always use `RattleGenerated.Prelude.ℕ`|`RLS-17.10`|
|85|AnTT|`a+b` or `[1, 2]` in AnTT|`a + b` and `[ 1, 2 ]`|`RLS-17.4`|
|86|AnTT|`by omega`, `by simp [a]`|`omega`, `simp (a)`|`RLS-17.12`|
|87|AnTT|`sorry` or `_` as proof hole|`?name`|`RLS-17.12`|
|88|AnTT|`fun x => e`, `λ x → e`, `∀ x, P`|`λ x. e` and `(x : A) → P`|`RLS-17.12`|
|89|AnTT|`f 0 = ...` or `f (n + 1) = ...` in pattern|`f zero = ...` and `f (suc n) = ...`|`RLS-17.10`|
|90|AnTT|`p.1` for first field of pair `p : A × B`|`p.0` (0-indexed flat tuples)|`RLS-17.12`|
|91|AnTT|`f {ℕ}` for implicit type argument|`f {A = ℕ}` (bare braces are universe levels only)|`RLS-17.7`|
|92|AnTT|`(e : T)` type ascription|`let x : T = e in ...`|`RLS-17.8`|
|93|AnTT|`if c then a else b` in AnTT|`cond c a b` or `ite d a b`|`RLS-17.12`|
|94|AnTT|`elim t [ ... ]` expecting goal refinement on `t`|Use clauses, `elim [ ... ]`, or `elim t as (λ x. M x) [ ... ]`|`RLS-17.8`|
|95|AnTT|Calling enclosing recursive fn inside `where` helper|Pass recursive result as parameter or lift helper|`RLS-17.8`|
|96|AnTT|Naming AnTT pattern variable `yes` or `no`|Rename (`yes`/`no` are constructors)|`RLS-17.12`|
|97|Concurrency|`mutex.lock().unwrap()` or `handle.join().unwrap()`|`mutex.lock()` and `handle.join()`|`RLS-13.2`|
|98|Concurrency|`catch_unwind(\| ...)`|Unsupported; panics always abort (`SIGILL`)|`RLS-12.1`|
|99|Build/Dialect|Writing `#[total]` or `requires` inside `.rs`|Rename to `.rt` (add `#![dialect(Rust)]` if desired)|`RLS-19.2`|
|100|Build/Dialect|Using `thread_local!` or `AtomicUsize::new(0)` without `const_eval`|Add `const_eval = True` in `BUILD.bazel`|`RLS-18.3`|
|101|Build/Dialect|Naming user crate `heap`, `os`, `alloc`, `access`, or `global`|Choose a non-reserved crate name|`RLS-5.3`|
|102|Build/Dialect|Putting `specs/Sub/A.antt` without `specs/Sub.antt` `pub mod A`|Add sibling `specs/Sub.antt` with `pub mod A`|`RLS-18.1`|
|103|Build/Dialect|Writing `pub mod Sizes` in `specs/Lib.antt` expecting `specs.x`|Add `pub from Sizes use *` or `pub use ... as s`|`RLS-5.6`|
|104|Build/Dialect|Stopping after `bazel run //pkg:name.dev` succeeds|MUST pass `bazel build //pkg:name` for verdict|`RLS-18.5`|
|105|Build/Dialect|Timing `asm fn` under `proved = False`|Time on proved build (`proved = False` runs fallback body)|`RLS-14.2`|

# 26. Conformance Checklist

**RLS-26.1.** Before emitting Rattle/AnTT code, an LLM SHOULD verify every one of these 155 yes/no checks [D] [E].

  

### A. Project Layout and Bazel (1–20)

1. Is the crate root `src/main.rt` (binary) or `src/lib.rt` (library) (or `.rs` for contract-free dialect)?
    
2. Is the Bazel target name prefix before the first `.` an ASCII identifier and NOT a keyword?
    
3. Does the crate name avoid `alloc`, `os`, `access`, `heap`, `global` and avoid colliding with dependency crate names?
    
4. Does `BUILD.bazel` load rules from `@rattle//bazel:rules.bzl`?
    
5. Are `deps = ["@rattle//library/std"]` (or needed stdlib crates) listed?
    
6. Is `const_eval = True` set if using `thread_local!`, `Atomic*::new`, `size_of`, or cross-crate `const fn` in statics/consts?
    
7. Are `axioms = ["Prim.Axiom.lem", "Prim.Axiom.ac"]` propagated to every crate above if used?
    
8. Were `proved = False`, `unproved`, and `axioms` omitted unless explicitly requested?
    
9. Does every subfolder `NAME/` in `specs/`, `proofs/`, or `lemmas/` have a sibling `NAME.antt` with `pub mod` lines?
    
10. Does `proofs/Invariants.antt` omit any `pub mod` line for itself?
    
11. Does `specs/Lib.antt` re-export submodule definitions via `pub from Sub use *` or `pub use ... as alias`?
    
12. Are `specs/` completely independent of `proofs/`?
    
13. Is `processor` set in `BUILD.bazel` if using AVX-512 `asm fn` kernels?
    
14. For FFI libraries, are `rattle_exports` and `rattle_join` used, `-z nodelete` linked for `.so`, and `#[global_allocator]` declared if using `std`?
    
15. Do secondary build variants of the same crate use dotted names (`NAME.o3`)?
    
16. Is `#![targets("x86_64-linux")]` placed at crate root whenever 64-bit `usize` proofs are needed?
    
17. Does no `mod name;` collide across `name.rt`, `name.rs`, and `name/mod.rs`?
    
18. Are `cfg(...)` attributes in `.rt` files restricted solely to `#[cfg(test)]`?
    
19. Are `.rs` files completely free of contracts, ghost blocks, marks (`#[total]`, etc.), and `#![dialect(..)]`?
    
20. Is final verification defined as `bazel build` passing with exit 0 (never `.dev`)?
    

### B. Lexical and Syntactic Conformance (21–45)

21. Are all identifiers free of the 44 keywords and 12 reserved words (`abstract`, `become`, `box`, `gen`, `macro`, `override`, `priv`, `try`, `typeof`, `unsized`, `virtual`, `yield`)?
    
22. Does no raw identifier `r#word` use `_`, `crate`, `Self`, `self`, `super`, `ensures`, `ghost`, or `requires`?
    
23. Are all non-ASCII bytes confined to literals, comments, and embedded AnTT `{ ... }` blocks?
    
24. Are all nested `/* ... */` comments balanced?
    
25. Are AnTT comments inside function bodies free of unmatched `{`, `}`, `"`, or `/*`?
    
26. Are all comparison expressions free of chaining (`a < b < c`)?
    
27. Is every cast target `e as T` free of directly trailing `(`, `[`, `?`, or `.`?
    
28. Are range expressions free of trailing assignment operators?
    
29. Are struct literals absent (or parenthesized) inside `if`, `while`, `match`, and `for` conditions?
    
30. Are all `where` predicates placed BEFORE all contract clauses?
    
31. Does every closure with a return type or contract clause have a braced `{ ... }` body?
    
32. Does every `&pin` reference specify `const` or `mut` immediately after `pin`?
    
33. Are hint attributes (`#[allow(...)]`, etc.) absent immediately before char, string, or byte literals (Bug #1)?
    
34. Does NO trait end its supertrait list before `{` with `always`, `canceled`, `panics_only_if`, `spec`, or `total_if` (Bug #2)?
    
35. Does NO function place `for "target" { ... }` immediately after `-> impl Trait` (Bug #3)?
    
36. Do all multi-line contract clauses start on a line below their opening `{`?
    
37. Is `static mut` completely absent?
    
38. Is `union` completely absent?
    
39. Are `#[repr(packed)]`, `#[repr(C)]` on enums, and 128-bit enum `repr` absent?
    
40. Are `asm!`, `core::arch`, `include_bytes!`, `#[link]`, `extern "system"`, `GlobalAlloc`, and `read_volatile` absent?
    
41. Are `ghost` invariant fields placed ONLY in named structs?
    
42. Are AnTT imports written with `ghost { from ... };` rather than Rattle `use`?
    
43. Does each `ghost { ... };` block contain only ONE whole-path `from M use ...` or `use Path as alias` (no globs/groups)?
    
44. Do `ghost` imports avoid shadowing prelude names, importing `text`/`native`/`std` unrenamed, or binding `result`/`self`/`Self`/`io`/`tt`?
    
45. Is `#[tactic]` absent from `.rt` source files?
    

### C. Ownership, Linearity, Borrowing, and Generics (46–70)

46. Does every droppable struct/enum have `#[derive(Drop)]`, `#[derive_where(Drop)]`, `impl Drop`, or `Copy`?
    
47. Do structs with phantom/unused type parameters use `#[derive_where(Drop)]`?
    
48. Does every generic function dropping `T` declare `T: Drop`?
    
49. Does every droppable `Box<dyn Trait>` include `+ Drop`?
    
50. Does every droppable `impl Fn(...)` parameter include `+ Drop`?
    
51. Does every `impl Fn(...)` called without proving its `requires` include `+ Unconditional`?
    
52. Does every `match` on a linear enum consume all linear fields in EVERY arm, including diverging arms (`Some(_x) => unreachable!()`)?
    
53. Are linear collections iterated with `while let` instead of `for`?
    
54. Are linear values consumed BEFORE every `.await`?
    
55. Does NO struct/enum containing a linear field implement `Drop`?
    
56. Does NO code move a field out of a type with a custom destructor?
    
57. Do `Vec<Self>` recursive types use `#[partial] #[never_panics]` instead of total derived `Drop`?
    
58. Do `Box<Self>` recursive types with total `Drop` provide `T-impl-Drop-drop-size` in `Invariants.antt`?
    
59. Does every `dyn` list at most 16 traits including `Drop`?
    
60. Do functions with `pin` parameters returning `impl Trait` specify `use<>`?
    
61. Do paths to level-generic items supply either ALL levels or NONE?
    
62. Does no level-generic function call itself recursively at higher levels?
    
63. Do handwritten `PartialEq`/`Ord` impls define functions in `specs/Impls.antt` and prove laws in `proofs/Impls.antt`?
    
64. Do custom `Iterator` impls override ONLY `size_hint`, `nth`, `nth_back`, `count`, or `last`?
    
65. Do generic wrappers over `HashMap`/`BTreeMap` use `#[keyed_by(...)]` when invariants depend on key traits?
    
66. Do structs with `impl Model` declare ALL `pub` fields before private fields?
    
67. Do structs with `unsafe impl Owns` omit `ghost` invariant fields?
    
68. Do structs whose `ghost` fields reference generic type values provide `X-is_parametric` in `Invariants.antt`?
    
69. Do private methods needing a `Model` struct's invariant read a field via `let _ = &self.f;` or `let _f = self.f;`?
    
70. Does `derive(Debug)` avoid sibling constants/unit structs named `__formatter` or `__field_0`?
    

### D. Operators, Floats, SIMD, Concurrency, and Unsafe (71–95)

71. Does every `+`, `-`, `*`, unary `-` in plain Rattle have provable no-overflow bounds (or use `wrapping_*`/`checked_*`)?
    
72. Does every `/` and `%` prove divisor `!= 0` and (for signed) `!(MIN / -1)`?
    
73. Does every `<<` and `>>` prove `0 <= shift < bits`?
    
74. Does every `a[i]` prove `i < length a`?
    
75. Does every `&a[i..j]` prove `i <= j <= length a` (plus UTF-8 char boundaries for `str`)?
    
76. Does every `n as T` prove `n` fits in `T`?
    
77. Does adding lengths of generic `&[T]` slices guard against zero-sized `T` (`length a.now + length b.now < 2 ^ 32`)?
    
78. Do NaN-tolerant floats use `MaybeNan<f64>`/`MaybeNan::<f32>` with `m * 2.0` (never `2.0 * m`)?
    
79. Do saturating float→int casts use `num::casts::FloatCast`?
    
80. Are `Simd<T, N>` lane counts powers of 2 `≤ 64`, with `LaneCount<N>: SupportedLaneCount` and `T: Lanes<N>` when generic?
    
81. Are `Simd<usize, N>` casts and arithmetic avoided?
    
82. Are `mutex.lock()` and `handle.join()` called WITHOUT `.unwrap()`?
    
83. Are `Mutex<T, Leveled>` locks given levels in `Invariants.antt` and taken highest→lowest with only `#[total]` calls while held?
    
84. Is `main` `#[total]` if deadlock freedom is required?
    
85. Are `#[unconfined]` and `println!` absent from any `main` declaring `#[total]` or `ensures`?
    
86. Are `#[test]` functions inside `#![total]` crates marked `#[partial]` when calling `assert!`/`assert_eq!`?
    
87. Are `async` closures free of contract clauses and borrowed captures?
    
88. Are raw pointers avoided in favor of indices, `split_at_mut`, `Simd`, or `Slot<T>` where feasible?
    
89. Do pointer-writing foreign functions use `&mut` or `requires*`/`ensures*`?
    
90. Do foreign functions returning `&mut` derived from `&mut p` tie BOTH `result.old` and `p.new ≡ result.new`?
    
91. Are unproved stdlib items (`MaybeUninit::zeroed`, `assume_init_read`, `ManuallyDrop::take`/`drop`, `align_to`, `offset_of!`) avoided in verified crates?
    
92. Are trait `impl` methods free of added `requires`/`ensures`/`ghost` clauses?
    
93. Is `#[unconfined]` placed on the specific impl method doing IO rather than on the trait?
    
94. Do `macro_rules!` contract templates stay within the same crate's `.rt` files, outside bodies, without caller-supplied parameter names or clause kinds?
    
95. Do hash-based claims explicitly allow collisions (`⊎ Collide ...`)?
    

### E. Contract Clauses and AnTT Proofs (96–155)

96. Are all `&T` values projected with `.now` in clauses and loop invariants?
    
97. Are all `&T` values written WITHOUT `.now` in loop measures (`length now.xs`)?
    
98. Are all `&mut T` values referenced as `.old`/`.new` in `ensures`, and `now.v.old` (current) vs `now.args.v.old` (entry) in loop invariants?
    
99. Do all signed integer clauses use `+ℤ`, `-ℤ`, `*ℤ`, `<ℤ`, `≤ℤ`, `pos`, `negsuc`?
    
100. Are all `bool` values compared via `b ≡ true`/`false`/`ltb` rather than used bare as `Type 0` propositions?
    
101. Are all function calls in clauses written without parentheses (`f a b`, `length xs.now`)?
    
102. Are spaces placed around EVERY AnTT infix operator (`a + b`) and inside list brackets (`[ 1, 2 ]`)?
    
103. Are all constants tested via `≡ types.K` (never bare pattern names like `Some K`)?
    
104. Are all crate enums/variants prefixed with `types.` (`types.Variant`, `types.m-E.Variant`)?
    
105. Are all AnTT-reserved Rattle parameter/function names escaped with guillemets (`«data»`, `«open»`)?
    
106. Do NO parameters or fields shadow `specs`, `types`, or `contracts` where needed?
    
107. Are `specs/Lib.antt` helpers marked `abbrev pub`?
    
108. Do predicates in `specs/` end in `Type 0`?
    
109. Does every `.antt` file explicitly import every name and operator (`ℕ`, `≡`, `refl`, `◌+◌`, `◌∷◌`)?
    
110. Does every `.antt` file use `Prim.Native.Nat.ℕ` (`RattleGenerated.Prelude.ℕ`), never `std.Nat.ℕ`?
    
111. Does `proofs/Lib.antt` open with `from RattleGenerated.Prelude use ThisTarget` and `mod proofs ⦃this_target : ThisTarget⦄ where`?
    
112. Does `proofs/Invariants.antt` open with `mod invariants ⦃this_target : ThisTarget⦄ where`?
    
113. Does every definition in `proofs/Invariants.antt` use `abbrev pub`?
    
114. Does every loop in `src/` carry a label (`'name:`) matching its `Invariants.antt` field?
    
115. Does every `while` and `loop` in `#[total]` code have a decreasing `ℕ` `-measure`?
    
116. Does every loop invariant restate bounds, unchanged lengths, and struct invariants?
    
117. Does every `for &x in slice` invariant reference `now.x-iterator`?
    
118. Does every `Model` struct invariant in `Invariants.antt` access fields via `now.fields_of-self.<field>`?
    
119. Does every total recursive function provide `abbrev pub f-size` in `Invariants.antt`?
    
120. Does every generic proof bind `(g : _)` first (`pub f {𝓁} : (g : _) → needs.f-needs {𝓁} g`)?
    
121. Does every proof mentioning hidden types bind `⦃h : ...-Hidden {𝓁}⦄` BEFORE `(g : _)`?
    
122. Does every multi-level proof bind universe levels in exact Rattle source order (`{m 𝓁}`)?
    
123. Does `proofs/Lib.antt` export `default_tactic` (`auto` or `pub ruleset default_tactic = (...)`)?
    
124. Are inductive helper lemmas `pub`, placed ABOVE `default_tactic`, and named differently from Rattle functions?
    
125. Are single-goal answers typed via `pub f-GOAL : needs.f-GOAL-goal` (not numbered `f-known-0`)?
    
126. Are helper lemmas over goal contexts typed via `needs.f-at-GOAL`?
    
127. Are `if`/`match` join splits written via `elim known.if-<cond>.branch [ inl way ↦ ... | inr way ↦ ... ]`?
    
128. Are single unnamed callee postconditions accessed via `known.<call>.ensures.value`?
    
129. Are multi-requires preconditions accessed via `known.requires.NAME` or `.unnamed-2`?
    
130. Are domain rulesets imported (`with_elements`, `with_lists`, `with_powers`, `with_iterators`, `with_maps`, `lanes`, `signed`, `drop_next`, `append_assoc`)?
    
131. Is AnTT code free of `by`, `sorry`, `->`, `∀`, `fun =>`, `rfl`, `≠`, `⟨⟩`, `if ... then`, `match`, and `termination_by`?
    
132. Are AnTT tuple projections 0-indexed (`.0`, `.1`, `.2`)?
    
133. Are AnTT numeric patterns written `zero` and `suc n` (never `0` or `n + 1`)?
    
134. Are AnTT implicit non-level arguments passed by name (`f {A = ℕ}`)?
    
135. Are AnTT type ascriptions written `let x : T = e in ...`?
    
136. Are `unfolding` lines placed directly below the signature at the signature's column?
    
137. Are `unfolding` targets imported directly from their defining module (not via `pub from A use *`)?
    
138. Do `where` helpers have explicit signatures, no `unfolding`/`abbrev`, and no direct calls to the parent recursive function?
    
139. Are `elim` expressions single-scrutinee, using `as (λ x. M x)` when goal refinement is needed?
    
140. Are AnTT pattern variables never named `yes` or `no`?
    
141. Are `rw` and `simp` called without `only` and with parenthesized lemma lists `(a, ← b)`?
    
142. Are `grind_qf` lemmas supplied WITH arguments while `grind` lemmas are bare?
    
143. Are `grind` and `search` avoided where constructive data witnesses are required?
    
144. Is `grind_qf` (not `omega`) used on `for i in a..b` modulo counter goals?
    
145. Are `A × B × C` projected as one flat triple?
    
146. Do huge `match` blocks (>50–200 arms) use `=> return ...` per arm?
    
147. Are large crates split around ~1,000 lines to stay under AnTT's 50,000,000-step ceiling?
    
148. Are very large spec definitions marked `unfoldable pub` rather than `abbrev pub`?
    
149. Do `BY_HAND` files bind `{𝓁}` on `mod proofs {𝓁} ⦃this_target : ThisTarget⦄ where` and omit `prove!`?
    
150. Do `BY_HAND` proofs for `specs/Allows.antt`-limited functions use `implementing_listed`/`asking_listed`?
    
151. Do `ensures` clauses cover all result variants (`Some`/`None`, `Ok`/`Err`) and `.new` fields?
    
152. Does every `ℕ` subtraction `a - b` guard `b ≤ a` where non-truncating subtraction is intended?
    
153. Are `requires` clauses checked for satisfiability (not vacuous `⊥`)?
    
154. Are negative mutation tests planned ("plant a bug and verify `bazel build` rejects it")?
    
155. Are all code outputs honestly marked untested until `bazel build` exits 0?
    

# Appendix A. Machine-Readable Tables (JSON)

> Extracted strictly from `[G]` (`B4`, `B5`), `[D]` (`B3`, `B6`, `B8`, `B13`), and `[E]` (`SKILL.md`, `errors.md`, `rules.bzl`). In A.4, any AST constructor whose exact field names are omitted by `[G]` carries `"[?]"` rather than fabricated field names.
> 
>   

### A.1 Keywords, Reserved Words, and Contextual Words

```json
{
  "keywords_44": [
    "_", "Self", "as", "async", "await", "break", "const", "continue",
    "crate", "do", "dyn", "else", "ensures", "enum", "extern", "false",
    "final", "fn", "for", "ghost", "if", "impl", "in", "let", "loop",
    "match", "mod", "move", "mut", "pub", "ref", "requires", "return",
    "self", "static", "struct", "super", "trait", "true", "type",
    "unsafe", "use", "where", "while"
  ],
  "raw_ident_forbidden": ["_", "crate", "Self", "self", "super", "ensures", "ghost", "requires"],
  "rs_ordinary_identifiers": ["ensures", "ghost", "requires", "gen"],
  "reserved_words_12": [
    "abstract", "become", "box", "gen", "macro", "override",
    "priv", "try", "typeof", "unsized", "virtual", "yield"
  ],
  "contextual_words_18": [
    "pin", "raw", "level", "logic", "safe", "asm", "finally",
    "macro_rules", "prove", "always", "canceled", "panics_only_if",
    "spec", "total_if", "rows", "defaults", "io", "unsafe"
  ]
}
```

### A.2 Punctuation Tokens (Longest-Match Order) and Synthetic Tokens

```json
{
  "punctuation_48": [
    {"lexeme": "<<=", "kind": "ShlEq"}, {"lexeme": ">>=", "kind": "ShrEq"},
    {"lexeme": "..=", "kind": "DotDotEq"}, {"lexeme": "<<", "kind": "Shl"},
    {"lexeme": ">>", "kind": "Shr"}, {"lexeme": "<=", "kind": "Le"},
    {"lexeme": ">=", "kind": "Ge"}, {"lexeme": "==", "kind": "EqEq"},
    {"lexeme": "!=", "kind": "Ne"}, {"lexeme": "&&", "kind": "AndAnd"},
    {"lexeme": "||", "kind": "OrOr"}, {"lexeme": "::", "kind": "ColonColon"},
    {"lexeme": "->", "kind": "Arrow"}, {"lexeme": "=>", "kind": "FatArrow"},
    {"lexeme": "..", "kind": "DotDot"}, {"lexeme": "+=", "kind": "PlusEq"},
    {"lexeme": "-=", "kind": "MinusEq"}, {"lexeme": "*=", "kind": "StarEq"},
    {"lexeme": "/=", "kind": "SlashEq"}, {"lexeme": "%=", "kind": "PercentEq"},
    {"lexeme": "&=", "kind": "AndEq"}, {"lexeme": "|=", "kind": "OrEq"},
    {"lexeme": "^=", "kind": "CaretEq"}, {"lexeme": "+", "kind": "Plus"},
    {"lexeme": "-", "kind": "Minus"}, {"lexeme": "*", "kind": "Star"},
    {"lexeme": "/", "kind": "Slash"}, {"lexeme": "%", "kind": "Percent"},
    {"lexeme": "&", "kind": "And"}, {"lexeme": "|", "kind": "Or"},
    {"lexeme": "^", "kind": "Caret"}, {"lexeme": "<", "kind": "Lt"},
    {"lexeme": ">", "kind": "Gt"}, {"lexeme": "=", "kind": "Eq"},
    {"lexeme": "!", "kind": "Bang"}, {"lexeme": "(", "kind": "OpenParen"},
    {"lexeme": ")", "kind": "CloseParen"}, {"lexeme": "[", "kind": "OpenBracket"},
    {"lexeme": "]", "kind": "CloseBracket"}, {"lexeme": "{", "kind": "OpenBrace"},
    {"lexeme": "}", "kind": "CloseBrace"}, {"lexeme": ",", "kind": "Comma"},
    {"lexeme": ":", "kind": "Colon"}, {"lexeme": ";", "kind": "Semicolon"},
    {"lexeme": ".", "kind": "Dot"}, {"lexeme": "?", "kind": "Question"},
    {"lexeme": "#", "kind": "Pound"}, {"lexeme": "@", "kind": "At"}
  ],
  "macro_fragment_tokens_7": [
    "OpenBlock", "OpenBlockLike", "OpenExpression", "OpenPath",
    "OpenType", "OpenPattern", "CloseFragment"
  ]
}
```

### A.3 Operator Precedence Table

```json
[
  {"level": 1, "assoc": "right", "rhs_min": 1, "ops": ["=", "+=", "-=", "*=", "/=", "%=", "&=", "|=", "^=", "<<=", ">>="]},
  {"level": 2, "assoc": "non-assignable", "rhs_min": 3, "ops": ["..", "..="]},
  {"level": 3, "assoc": "left", "rhs_min": 4, "ops": ["||"]},
  {"level": 4, "assoc": "left", "rhs_min": 5, "ops": ["&&"]},
  {"level": 5, "assoc": "non-chaining", "rhs_min": 6, "ops": ["==", "!=", "<", "<=", ">", ">="]},
  {"level": 6, "assoc": "left", "rhs_min": 7, "ops": ["|"]},
  {"level": 7, "assoc": "left", "rhs_min": 8, "ops": ["^"]},
  {"level": 8, "assoc": "left", "rhs_min": 9, "ops": ["&"]},
  {"level": 9, "assoc": "left", "rhs_min": 10, "ops": ["<<", ">>"]},
  {"level": 10, "assoc": "left", "rhs_min": 11, "ops": ["+", "-"]},
  {"level": 11, "assoc": "left", "rhs_min": 12, "ops": ["*", "/", "%"]},
  {"level": 12, "assoc": "left", "rhs_min": "type_no_suffix", "ops": ["as"]},
  {"level": 13, "assoc": "prefix", "rhs_min": 13, "ops": ["-", "!", "*", "&", "&mut", "&pin mut", "&pin const", "&raw const", "&raw mut"]}
]
```

### A.4 AST Sorts and Node Constructors (`Ast.antt`)

```json
{
  "sorts": [
    "path", "segment", "argument", "type", "bound", "pat", "field_pat",
    "expr", "field_expr", "arm", "parameter", "clause", "statement",
    "qualifier", "attribute", "generic", "predicate", "visibility",
    "field_def", "fields", "variant", "import", "declaration", "item"
  ],
  "wrappers": ["many", "maybe"],
  "constructors": {
    "path": {
      "plain_path": ["segments"],
      "qualified_path": ["ty", "trait?", "segments"]
    },
    "segment": {
      "plain_segment": ["name", "arguments"],
      "fn_segment": ["name", "inputs", "output?"],
      "level_fn_segment": ["name", "levels", "inputs", "output?"]
    },
    "argument": {
      "type_argument": "[?]",
      "lifetime_argument": "[?]",
      "literal_argument": "[?]",
      "const_argument": ["expr"],
      "associated_type": ["name", "ty"],
      "generic_associated_type": ["left", "ty"],
      "associated_bound": ["left", "bounds"]
    },
    "type": {
      "named_type": "[?]",
      "never_type": "[?]",
      "inferred_type": "[?]",
      "reference_type": ["lifetime?", "access{is_pinned,is_mutable}", "target"],
      "pointer_type": ["is_mutable", "target"],
      "slice_type": "[?]",
      "array_type": ["element", "count"],
      "tuple_type": "[?]",
      "fn_type": ["lifetimes", "is_unsafe", "abi?", "levels", "inputs", "output?"],
      "dyn_type": ["bounds"],
      "impl_type": ["bounds"],
      "macro_type": "[?]"
    },
    "bound": {
      "lifetime_bound": "[?]",
      "use_bound": ["captures"],
      "trait_bound": ["is_optional", "lifetimes", "name"]
    },
    "pat": {
      "wildcard": "[?]",
      "rest_pattern": "[?]",
      "path_pattern": "[?]",
      "binding": ["by_reference", "access", "name"],
      "at_pattern": "[?]",
      "literal_pattern": ["is_negative", "token"],
      "range_pattern": "[?]",
      "reference_pattern": "[?]",
      "tuple_pattern": "[?]",
      "slice_pattern": "[?]",
      "or_pattern": "[?]",
      "variant_pattern": "[?]",
      "struct_pattern": ["name", "fields", "has_rest"],
      "macro_pattern": "[?]"
    },
    "field_pat": {
      "field_pattern": ["name", "value"]
    },
    "expr": {
      "literal": "[?]", "named": "[?]",
      "unary": ["operator", "operand"],
      "borrow": ["access", "place"],
      "raw_borrow": "[?]",
      "binary": ["left", "operator", "right"],
      "range": "[?]", "cast": "[?]", "call": "[?]", "method_call": "[?]",
      "field": "[?]", "index": "[?]", "try": "[?]", "await": "[?]",
      "struct": "[?]", "tuple": "[?]", "array": "[?]", "repeat": "[?]",
      "closure": ["is_move", "parameters", "result?", "clauses", "body"],
      "macro": "[?]",
      "ghost_macro": ["name", "text"],
      "let_test": "[?]", "return": "[?]", "break": "[?]", "continue": "[?]",
      "block": "[?]", "labeled": "[?]", "unsafe": "[?]", "const_block": "[?]",
      "async": ["is_move", "clauses", "body"],
      "async_closure": "[?]",
      "do_finally": ["body", "cleanup"],
      "if_else": "[?]", "match": "[?]", "loop": "[?]", "while": "[?]", "for": "[?]"
    },
    "field_expr": {
      "field_value": "[?]"
    },
    "arm": {
      "match_arm": ["left", "guard?", "body"]
    },
    "parameter": {
      "pattern_parameter": ["left", "ty?"],
      "receiver": ["lifetime?", "access", "name"]
    },
    "clause": {
      "contract_clause": ["keyword", "has_star", "name?", "text"]
    },
    "statement": {
      "evaluate": ["expr", "has_semicolon"],
      "let_statement": ["left", "ty?", "value?", "otherwise?"],
      "item_statement": "[?]"
    },
    "generic": {
      "lifetime_parameter": "[?]",
      "type_parameter": ["[?]", "default?"],
      "const_parameter": ["[?]", "default?"],
      "level_parameter": "[?]"
    },
    "predicate": {
      "level_bound": ["name", "least"],
      "logic_level": ["name"],
      "bounded": ["lifetimes", "subject", "bounds"]
    },
    "declaration": {
      "impl_item": ["generics", "polarity?", "trait?", "self_type", "name?", "predicates", "members"],
      "inner_attribute": "[?]",
      "function_item": ["abi?", "name", "generics", "parameters", "result?", "predicates", "clauses", "body?"],
      "struct_item": "[?]", "enum_item": "[?]",
      "trait_item": ["name", "generics", "supertraits", "predicates", "members"],
      "type_alias": "[?]", "const_item": "[?]", "static_item": "[?]",
      "module_item": "[?]", "extern_crate": "[?]", "extern_block": "[?]",
      "ghost_item": ["name", "ty?", "value?"],
      "ghost_use": ["text"],
      "use_item": "[?]", "macro_rules": "[?]", "macro_item": "[?]"
    },
    "fields": {
      "no_fields": "[?]", "tuple_fields": "[?]", "named_fields": "[?]"
    },
    "field_def": {
      "real_field": ["attributes", "visibility", "is_pinned", "name?", "ty"],
      "ghost_field": ["attributes", "visibility", "name", "ty-text"]
    },
    "variant": {
      "variant_named": ["attributes", "name", "parts", "discriminant?"]
    },
    "import": {
      "import_all": "[?]",
      "import_name": ["name", "alias?"],
      "import_within": "[?]",
      "import_group": "[?]"
    },
    "item": {
      "declared": ["attributes", "visibility", "modifiers{is_final,is_const,is_async,is_unsafe,word?}", "declaration"],
      "malformed": "[?]"
    },
    "qualifier": "[?]",
    "attribute": "[?]",
    "visibility": "[?]"
  }
}
```

### A.5 Attributes, Contract Clauses, Bazel Attributes, and Prelude Names

```json
{
  "attributes_confirmed": [
    "total", "never_panics", "partial", "unconfined", "total(derives)",
    "targets", "dialect", "derive", "derive_where", "may_dangle",
    "keyed_by", "default_in_dyn", "str_form", "slice_form", "dyn_form",
    "tail_ref_form", "tail_form", "sized_form", "ref_form", "form_in",
    "macro_derive", "track_caller", "test", "cfg", "cfg_attr",
    "global_allocator", "inline", "lang", "repr", "macro_use", "path",
    "doc", "allow", "deny", "warn", "forbid"
  ],
  "contract_clauses": [
    "requires", "ensures", "requires*", "ensures*",
    "requires io", "always io", "ensures io",
    "ghost", "total_if", "panics_only_if", "canceled",
    "spec", "spec rows", "spec defaults", "for \"target\""
  ],
  "bazel_rule_attributes": [
    "name", "deps", "test_deps", "o3", "whole_program", "profile",
    "fuel", "stack_size", "processor", "const_eval", "crate_edition",
    "crate_features", "crate_env", "debug_assertions", "proved",
    "unproved", "axioms", "logic", "sliced", "large", "proof_megabytes",
    "threads", "table_space", "unproved_tests", "needs_type_depth",
    "visibility", "crate", "image", "status"
  ],
  "prelude_names_confirmed": [
    "Bool", "Err", "List", "None", "Ok", "Option", "Result", "Some", "[]",
    "ThisTarget", "bit_and", "bit_or", "bit_xor", "cond", "drop", "eqb",
    "false", "inl", "inr", "leb", "length", "ltb", "max", "min", "not",
    "pos", "refl", "take", "true", "ℕ", "ℤ", "⊤",
    "◌%◌", "◌&&◌", "◌*◌", "◌*ℤ◌", "◌++◌", "◌+◌", "◌+ℤ◌", "◌-◌", "◌-ℤ◌",
    "◌/◌", "◌<◌", "◌<ℤ◌", "◌>◌", "◌^◌", "◌||◌", "◌↔◌", "◌∷◌", "◌≡◌",
    "◌≢◌", "◌≤◌", "◌≤ℤ◌", "◌≥◌", "◌⊎◌"
  ]
}
```

# Appendix B. Complete EBNF

> Deterministic, non-backtracking grammar reconstructed from `[G]` (`B4`, `B5`).
> 
>   

```ebnf
file             := { item } ;
item             := '#' '!' attribute
                  | macro_invocation_item
                  | attributes visibility modifiers declaration ;

attributes       := { '#' attribute } ;
attribute        := '[' attr_name [ '=' expr | '(' [ expr { ',' expr } [ ',' ] ] ')' ] ']' ;
attr_name        := Identifier | 'unsafe' | Identifier '::' Identifier ;

visibility       := ε
                  | 'pub' [ '(' ( 'crate' | 'self' | 'super' | 'in' path ) ')' ] ;

modifiers        := [ 'final' ]
                    [ 'const' ]           (* only when followed by async|unsafe|extern|fn *)
                    [ 'async' ]
                    [ 'unsafe' ]
                    [ 'safe' | 'asm' ] ;  (* safe before fn|static; asm before fn *)

declaration      := 'fn' Identifier [ generics ] '(' [ param_list ] ')' [ '->' type ] [ predicates ] { clause } ( ';' | '{' body '}' )
                  | 'struct' Identifier [ generics ] ( '(' tuple_fields ')' [ predicates ] ';' | [ predicates ] ( '{' named_fields '}' | ';' ) )
                  | 'enum' Identifier [ generics ] [ predicates ] '{' [ variant { ',' variant } [ ',' ] ] '}'
                  | 'trait' Identifier [ generics ] [ ':' bounds ] [ predicates ] '{' { item } '}'
                  | 'impl' [ generics ] [ '!' | '?' ] [ path 'for' ] type [ 'as' Identifier ] [ predicates ] '{' { item } '}'
                  | 'type' Identifier [ generics ] [ ':' bounds ] [ predicates ] [ '=' type ] [ predicates ] ';'
                  | 'const' ( Identifier | '_' ) ':' type [ '=' expr ] ';'
                  | 'static' [ 'mut' ] ( Identifier | '_' ) ':' type [ '=' expr ] ';'
                  | 'mod' Identifier ( ';' | '{' { item } '}' )
                  | 'use' import ';'
                  | 'extern' 'crate' Identifier [ 'as' Identifier ] ';'
                  | 'extern' StringLiteral ( 'fn' fn_tail | '{' { item } '}' )
                  | 'ghost' '{' antt '}' ';'
                  | 'ghost' Identifier [ ':' '{' antt '}' ] [ '=' '{' antt '}' ] ';'
                  | 'macro_rules' '!' Identifier token_group ;

named_fields     := [ named_field { ',' named_field } [ ',' ] ] ;
named_field      := attributes visibility ( 'ghost' Identifier ':' '{' antt '}' | [ 'pin' ] Identifier ':' type ) ;
tuple_fields     := [ tuple_field { ',' tuple_field } [ ',' ] ] ;
tuple_field      := attributes visibility [ 'pin' ] type ;
variant          := attributes Identifier ( '{' named_fields '}' | '(' tuple_fields ')' | ε ) [ '=' expr ] ;

import           := '*'
                  | '{' [ import { ',' import } [ ',' ] ] '}'
                  | [ '::' ] Identifier '::' import
                  | Identifier [ 'as' ( Identifier | '_' ) ] ;

generics         := '<' [ generic { ',' generic } [ ',' ] ] '>' ;
generic          := attributes ( LIFETIME [ ':' bounds ]
                               | 'const' Identifier ':' type [ '=' generic_arg ]
                               | 'level' Identifier
                               | Identifier [ ':' bounds ] [ '=' type ] ) ;

predicates       := 'where' [ predicate { ',' predicate } [ ',' ] ] ;
predicate        := 'logic' Identifier
                  | Identifier '>=' expr
                  | [ 'for' '<' lifetimes '>' ] ( LIFETIME | type ) ':' bounds ;

bounds           := bound { '+' bound } ;
bound            := LIFETIME | 'use' '<' captures '>' | '(' trait_bound ')' | trait_bound ;
trait_bound      := [ '?' ] [ 'for' '<' lifetimes '>' ] path ;

param_list       := hinted_param { ',' hinted_param } [ ',' ] ;
hinted_param     := attributes ( receiver | pat [ ':' type ] ) ;
receiver         := [ '&' [ LIFETIME ] ] [ 'pin' ] [ 'mut' | 'const' ] 'self' [ ':' type ] ;

clause           := clause_kw [ '*' ] [ Identifier ] '{' antt '}'
                  | 'ghost' Identifier ':' '{' antt '}'
                  | 'for' StringLiteral '{' antt '}' ;
clause_kw        := 'requires' | 'ensures'
                  | ( 'always' | 'canceled' | 'panics_only_if' | 'spec' | 'total_if' ) ; (* only before '{' or Identifier *)

type             := path [ '!' token_group ]
                  | '&' [ LIFETIME ] ( 'pin' ( 'mut' | 'const' ) | [ 'mut' | 'const' ] ) type
                  | '*' ( 'const' | 'mut' ) type
                  | '(' [ type { ',' type } [ ',' ] ] ')'
                  | '[' type [ ';' expr ] ']'
                  | 'dyn' bounds
                  | 'impl' bounds
                  | [ 'for' '<' lifetimes '>' ] [ 'unsafe' ] [ 'extern' StringLiteral ] 'fn' [ '<' levels '>' ] '(' [ fn_type_params ] ')' [ '->' type ]
                  | '!' | '_' ;

path             := [ '::' ] segment { '::' segment }
                  | '<' type [ 'as' path ] '>' '::' segment { '::' segment } ;
segment          := Identifier [ [ '::' ] '<' generic_args '>' | [ '<' levels '>' ] '(' [ type_list ] ')' [ '->' type ] ] ;
generic_arg      := LIFETIME | Literal | '-' Number | Identifier '=' type | '{' body '}' | type '=' type | type ':' bounds | type ;

pat              := [ '|' ] pat_alt { '|' pat_alt } ;
pat_alt          := '_' | '..'
                  | [ 'ref' ] [ 'pin' ] [ 'mut' | 'const' ] Identifier [ '@' pat_alt ]
                  | [ '-' ] Literal [ ( '..' | '..=' ) [ [ '-' ] Literal ] ]
                  | ( '..' | '..=' ) [ '-' ] Literal
                  | '&' [ 'mut' ] pat_alt
                  | '(' [ pat { ',' pat } [ ',' ] ] ')'
                  | '[' [ pat { ',' pat } [ ',' ] ] ']'
                  | path [ '(' [ pat { ',' pat } [ ',' ] ] ')' | '{' [ field_pat { ',' field_pat } [ ',' ] ] [ '..' ] '}' | '!' token_group ] ;

body             := { statement } [ expr ] ;
statement        := ';'
                  | attributes 'let' pat [ ':' type ] [ '=' expr ] [ 'else' '{' body '}' ] ';'
                  | item
                  | attributes expr [ ';' ] ;

expr             := expr_assign ; (* 13-level precedence climbing per RLS-4.4; no comparison chaining, no cast suffix, no range-assign *)
expr_primary     := Literal | path [ '!' token_group | '{' field_inits '}' ]
                  | '(' [ expr { ',' expr } [ ',' ] ] ')'
                  | '[' [ expr ';' expr | expr { ',' expr } [ ',' ] ] ']'
                  | [ 'move' ] ( '||' | '|' [ closure_params ] '|' ) [ '->' type ] { clause } ( expr | '{' body '}' )
                  | 'async' [ 'move' ] ( { clause } '{' body '}' | ( '||' | '|' [ closure_params ] '|' ) expr )
                  | 'if' cond '{' body '}' [ 'else' ( if_expr | '{' body '}' ) ]
                  | 'match' expr_no_struct '{' { attributes pat [ 'if' expr ] '=>' expr [ ',' ] } '}'
                  | [ LIFETIME ':' ] ( 'loop' '{' body '}' | 'while' cond '{' body '}' | 'for' pat 'in' expr_no_struct '{' body '}' | '{' body '}' )
                  | 'unsafe' '{' body '}' | 'const' '{' body '}'
                  | 'do' '{' body '}' 'finally' '{' body '}'
                  | 'return' [ expr ] | 'break' [ LIFETIME ] [ expr ] | 'continue' [ LIFETIME ]
                  | 'prove' '!' '{' antt '}' ;
```

# Appendix C. Glossary

|**Term**|**Meaning in Rattle / AnTT**|**Provenance**|
|---|---|---|
|`abbrev`|AnTT modifier marking a definition transparent everywhere (required in `specs/` for tactics and in `Invariants.antt`)|[D]|
|`allowance`|Per-path effect cap in `specs/Allows.antt` (`no_more`, `heap_aborts`, `fallible_allocations`, `allocations`, `calls_named`, `unrestricted`)|[D]|
|`by_hand`|Suffix (`f-by_hand`, `X-facts-by_hand`) for handwritten separation-logic MIR proofs overriding automatic proof generation|[D] [E: github.com/anthropics/rattle/blob/main/rattle/docs/BY_HAND.md, 2026-12-19]|
|`claim`|Top-level specification predicate on a program or IO log|[D]|
|`elastic`|`ghost is_elastic = { true };` on `unsafe impl Owns`: permits an internal loan to escape on one branch only|[E: github.com/anthropics/rattle/blob/main/rattle/docs/BY_HAND.md, 2026-12-19]|
|`form`|Sized library struct standing for no-size syntax (`#[str_form]`, `#[slice_form]`, `#[dyn_form]`, `#[tail_form]`, etc.)|[D]|
|`fuel`|Dev-build optimization budget (`0` = no inlining; default `-1`)|[D] [E: uploaded:09_repo_bundle_other_tests_prover_library_runn.txt, 2026-12-19]|
|`ghost`|Erased proof-only entity: imports, struct invariant fields, function parameters, trait/impl members|[G] [D]|
|`goal`|Proof obligation generated as a field of `needs.f-needs {𝓁}` (or `f-GOAL-goal`)|[D]|
|`hidden`|Private-field part of a modeled type opaque across crates, requiring instance binders like `string-String-read-Hidden`|[D] [E: github.com/anthropics/rattle/blob/main/skills/rattle/references/errors.md, 2026-12-19]|
|`hint`|Semantically dropped outer attribute (`#[allow(...)]`) before statements, parameters, or match arms|[G] [E: modulovalue.com/blog/bugs-in-a-verified-parser/, 2026-12-19]|
|`keyed`|Generic container annotated `#[keyed_by(Ord)]` / `#[keyed_by(Hash, ...)]` tying invariants to trait methods|[D]|
|`known`|Context record parameter (`λ known. ...`) carrying facts from each step leading to a goal (`known.STEP.FIELD`)|[D]|
|`level`|(1) AnTT universe level (`<level l>`, `where logic l`); (2) numeric lock level on `Mutex<T, Leveled>`|[G] [D]|
|`loose`|Lawless Rust-dialect comparison traits and collections (`std::lang::rust::LooseOrd`, `from_native`/`into_native`)|[D]|
|`model`|`impl Model for T`: defines the mathematical AnTT `Value` clauses see|[D]|
|`owns`|`unsafe impl Owns for T`: defines separation-logic `owned`, `lent`, and `pinned` memory ownership|[D] [E: github.com/anthropics/rattle/blob/main/rattle/docs/BY_HAND.md, 2026-12-19]|
|`probe`|AnTT `{! e !}` expression testing whether term `e` matches a hole's expected type|[D] [E: github.com/anthropics/rattle/blob/main/antt/docs/primer.md, 2026-12-19]|
|`ring`|Generated AnTT mutual data block for recursive Rattle structs/enums (bounded by `MAX_RING_SIZE`)|[D]|
|`shut`|Default opacity of AnTT definitions (do not unfold without `abbrev`, `unfolding`, or `unfold ... in`)|[D] [E: github.com/anthropics/rattle/blob/main/skills/antt/SKILL.md, 2026-12-19]|
|`sketch`|AnTT declaration containing a `?` hole (admitted by signature only under `--allow-holes`)|[E: uploaded:01_repo_bundle_all_markdown_documents.txt, 2026-12-19]|
|`sliced`|Bazel attribute verifying only items reachable from the target program|[D] [E: uploaded:02_repo_bundle_all_markdown_documents.txt, 2026-12-19]|
|`stage`|Thread-local liveness stage (`types.POOL-stage`, `AreAlive`, `MayLockAtExit`)|[D]|
|`twin`|Un-trusted AnTT mirror of a Rattle reference function proved equal via `ensures { result ≡ twin.f x }`|[E: github.com/anthropics/rattle/blob/main/rattle/examples/exprc/README.md, 2026-12-19]|
|`unconfined`|Mark (`#[unconfined]`) allowing arbitrary IO and exit; prevents `main` from proving `#[total]` or `ensures`|[D]|
|`unseen`|Recursive type outside supported ring shapes (opaque in clauses; equal values imply equal fields, not conversely)|[D]|
|`verdict`|Verified executable (`NAME.verdict`) and axiom list (`NAME.verdict.axioms`) produced by passing `bazel build`|[D]|

# Appendix D. Cheat Sheet for LLM System Prompts

> Imperative drop-in reference (~1,300 words, well under the 4,000-token limit) [D] [E].
> 
>   

**MANDATORY RULES FOR WRITING RATTLE (****`.rt`****) AND ANTT (****`.antt`****):**

  

1. **LINEAR BY DEFAULT:** Every `struct`, `enum`, unconstrained generic `T`, closure, and `dyn` is LINEAR and MUST be consumed once. Add `#[derive(Drop)]` (or `#[derive_where(Drop)]` when phantom/unused type params exist), `+ Drop` on generic `T` / `impl Fn` / `Box<dyn S + Drop>`, and `+ Unconditional` (`use std::marker::Unconditional`) on `Fn` bounds called without proving `requires`. Consume linear enum fields in EVERY `match` arm including panicking arms (`Some(_x) => unreachable!()`, NEVER `Some(_)`). Iterate linear items with `while let`, NOT `for`. Never hold linear values across `.await`.
    
2. **OPERATORS GENERATE GOALS (ZERO RUNTIME CHECKS):** In `.rt`, `+ - * -a` require no overflow; `/ %` require nonzero divisor and no signed `MIN / -1`; `<< >>` require `0 <= n < bits`; `a[i]` requires `i < len`; `&a[i..j]` requires `i <= j <= len` (plus UTF-8 char boundaries for `str`); `n as T` requires `n` fits in `T`; `f32`/`f64` ops and `sqrt` require non-NaN. Put `#![targets("x86_64-linux")]` at crate root for 64-bit `usize` proofs. Use `wrapping_*` to wrap, `MaybeNan::new(x)` (`m * 2.0`, NOT `2.0 * m`) for NaN-tolerant floats, `num::casts::FloatCast` for saturating float→int, and `Simd<T, N>` (power of 2 `≤ 64`) for wrapping/NaN-permitting vectors.
    
3. **UNSUPPORTED RUST & PARSER BUGS (****`3237c14`****):** Never write `static mut`, `union`, `#[repr(packed)]`, `#[repr(C)]` on enums, `asm!`, `core::arch`, `include_bytes!`, proc macros, `catch_unwind`, `a < b < c`, `x as T.m()` without parens around cast, `try` (reserved), or `r#requires`/`r#ensures`/`r#ghost`. Avoid three parser bugs: (1) no hint attribute (`#[allow(...)]`) before a char/string/byte literal match arm; (2) no supertrait named `always`/`canceled`/`panics_only_if`/`spec`/`total_if` right before `{`; (3) no `for "target" { ... }` directly after `-> impl Trait`. Never call `.unwrap()` on `mutex.lock()` or `handle.join()`.
    
4. **CONTRACT CLAUSES (****`.rt`** **ONLY, NEVER** **`.rs`****):** Place clauses AFTER `where` and BEFORE `{` (multi-line clauses start on line below `{`): `requires [name] { P }`, `ensures [name] { Q }`, `ghost x: { X }`, `total_if { T }`, `panics_only_if { K }`, `canceled { C }`, `requires/always/ensures io { ... }`, `requires*/ensures* { ... }`. Marks: `#[total]`, `#[never_panics]`, `#[partial]`, `#[unconfined]`. Never add `requires`/`ensures` to a trait `impl` method (declare on the `trait` over a `ghost` member). For `main` with `println!`, use `#[unconfined] #[partial] fn main()` with NO `ensures`. Add `#[partial]` to `#[test]` functions in `#![total]` crates.
    
5. **CLAUSE VALUE MODELS:** Unsigned ints = `ℕ` (subtraction stops at 0!); signed ints = `ℤ` (MUST use `+ℤ`, `-ℤ`, `*ℤ`, `<ℤ`, `≤ℤ`, `pos n`, `pos 0 -ℤ pos 5`); `bool` = `Bool` (`b ≡ true`, NEVER bare `b`); `&T` = `x.now`; `&mut T` = `x.old` / `x.new`; `Vec<T>`/`[T; N]` = `List T`; `Box<T>` = `T`; tuples = flat `.0 .1 .2`; constants/variants = `types.K`, `types.Variant` (NEVER bare `Some K` in a pattern—binds a fresh variable! Write `result ≡ Some types.K`). Function application uses spaces, NO parens (`f a b`, `length xs.now`). Spaces REQUIRED around every operator (`a + b`) and inside `[ 1, 2 ]`. Escape AnTT reserved parameter names with guillemets (`«data»`); never name parameters `deriving` or `tt`. Import extra AnTT names via `ghost { from M use a, b as c };`.
    
6. **MODELS & INVARIANTS:** Struct invariants are `ghost name: { P }` in named structs. For `impl Model for S`, declare ALL `pub` fields before private fields, define `ghost Value = { ... };` and `ghost S = { λ f1 f2. ... };`. Inside private methods, expose a modeled struct's invariant by reading a field via `let _ = &self.f;` or `let _f = self.f;` (NOT `let _ = self.f;`).
    
7. **ANTT FILES (****`specs/`****,** **`proofs/`****):** AnTT imports NOTHING implicitly—paste prelude/list/path imports into every `.antt` file. Use ONLY `RattleGenerated.Prelude.ℕ` (`Prim.Native.Nat`), NEVER `std.Nat.ℕ`. Mark `specs/Lib.antt` definitions `abbrev pub` (plain `pub` is shut and invisible to tactics). Open `proofs/Lib.antt` with `from RattleGenerated.Prelude use ThisTarget` and `mod proofs ⦃this_target : ThisTarget⦄ where`, and export `default_tactic`. Label every loop (`'scan: while ...`) and put `abbrev pub f {𝓁} : f-given {𝓁, _}` in `proofs/Invariants.antt` (`mod invariants ⦃this_target : ThisTarget⦄ where`) with invariant (`now.v.old` current, `now.args.v.old` entry, `now.x-iterator` for `for` loops) and `-measure` (`length now.xs` WITHOUT `.now`) for total `while`/`loop`. Generic proofs bind `(g : _)` first; hidden-type binders (`⦃h : ...-Hidden {𝓁}⦄`) come BEFORE `(g : _)`.
    
8. **DROP LEAN/AGDA HABITS:** No `by`, `sorry`, `->`, `∀`, `fun =>`, `rfl`, `≠`, `match`, `if then else`, `termination_by`, or numeric patterns. Use `omega`, `grind`, `grind_qf`, `cc`, `rw (a, ← b) t`, `simp (a) t`, `?name`, `→`, `(x : A) → P`, `λ x. e`, `refl`, `≢`, `elim e [ p ↦ a | q ↦ b ]`, `cond c a b`, `zero`/`suc n`, `f {A = ℕ}`, `let x : T = e in ...`. Tactics do NO induction: prove a `pub` recursive helper lemma above `default_tactic` and add it to `default_tactic`.
    
9. **WORKFLOW:** Iterate with `bazel run //PKG:NAME.dev` (`-- --only PREFIX`), supply loop invariants first, answer only remaining open goals (`pub f-GOAL : needs.f-GOAL-goal`), and NEVER treat work as verified until `bazel build //PKG:NAME` exits 0 without weakening contracts or adding `proved = False`/`unproved`/`axioms`.
    

# Appendix E. Contrast Tables

## E.1 Rattle vs Rust

|**Dimension**|**Rattle (Plain `.rt`)**|**Rust**|**Provenance**|
|---|---|---|---|
|Linearity|**Linear by default** (`Drop` opt-in via `#[derive(Drop)]` / `T: Drop`)|Affine by default (`Drop` implicit)|[D]|
|Arithmetic / indexing / casts / floats|Unchecked at runtime; generates static proof obligations|Debug panics / release wraps; runtime bounds checks; lossy `as`; NaN allowed|[D]|
|Unsized types (`str`, `[T]`, `dyn`)|**None**; every type is sized (`&[T]`, `Box<dyn T>` are 2-word `*_form` structs)|First-class DSTs (`?Sized`)|[D]|
|Pinning|First-class `&pin mut T`, `&pin const T`, `pin` fields|Library `Pin<P>` wrapper + unsafe projection|[G] [D]|
|Panics|Always abort (`SIGILL`); stack overflow `SIGTRAP`; no unwinding|Unwind by default (`catch_unwind`) or abort|[D]|
|`Mutex::lock` / `JoinHandle::join`|Return guard / value directly (no `Result`); `Mutex<T, Leveled>` proves deadlock freedom|Return `Result` (poisoning); no deadlock proof|[D]|
|Generics compilation|Verified once polymorphically; Swift-style runtime tables or specialization|Monomorphization only|[D] [E: github.com/anthropics/rattle/blob/main/rattle/RELATED_WORK.md, 2026-12-19]|
|`unsafe` & inline assembly|Machine-checked in AnTT separation logic / x86 model (`asm fn`)|Trusted / unverified (`asm!`)|[D] [E: github.com/anthropics/rattle/blob/main/rattle/examples/zlib/README.md, 2026-12-19]|
|Traits & impls|Named impls (`as Name`), `ghost` members, `final` methods, trait laws|Coherent unnamed impls; no ghost members or trait laws|[G] [D]|
|Backend verification|Verified self-hosted x86-64 Linux backends down to machine bytes|Unverified LLVM backend|[D]|

## E.2 AnTT vs Agda and AnTT vs Lean 4

|**Dimension**|**AnTT**|**Agda (Cubical)**|**Lean 4**|**Provenance**|
|---|---|---|---|---|
|Core theory|Predicative Cartesian cubical DTT + HITs + univalence + `Prop` irrelevance|De Morgan cubical DTT + HITs|DTT + `Prop` + quotients + classical axioms common|[E: github.com/anthropics/rattle/blob/main/antt/README.md, 2026-12-19]|
|Kernel|Small fast kernel + Aeneas-verified slow kernel (`antt-core`)|No minimal separate kernel|Small C++ kernel (plus Lean4Lean)|[E: github.com/anthropics/rattle/blob/main/antt/README.md, 2026-12-19]|
|Tactics|Bidirectional term-level calls (`omega`, `grind`, `grind_qf`, `rw`, `simp`); NO mutable goal state|Reflection; manual terms|Imperative `by` scripts with mutable goal state|[E: github.com/anthropics/rattle/blob/main/antt/README.md, 2026-12-19]|
|Unfolding|**Shut by default** (`abbrev`, `unfoldable`, `unfolding`, `unfold ... in`)|Transparent by default (`abstract` opts out)|Transparent by default (`opaque`, `@[irreducible]`)|[E: github.com/anthropics/rattle/blob/main/antt/README.md, 2026-12-19]|
|Operators & imports|`◌+◌`, explicit `from M use`, zero implicit imports|`_+_`, `open import`|Custom syntax/notations, auto-opened Prelude|[E: github.com/anthropics/rattle/blob/main/skills/antt/SKILL.md, 2026-12-19]|
|Patterns & recursion|Clauses / single-scrutinee `elim`; structural recursion only; no numeral/as/dot patterns|Dependent matching, dot patterns, copatterns|`match`, `termination_by`, well-founded recursion|[E: github.com/anthropics/rattle/blob/main/antt/docs/primer.md, 2026-12-19]|
|Implicits & tuples|Named `{x = e}` only (bare `{0}` = universe levels); flat 0-indexed `.0 .1 .2`|Positional `{e}` or named; nested pairs|Positional `@f` / named `(x := e)`; 1-indexed `.1 .2`|[E: github.com/anthropics/rattle/blob/main/skills/antt/SKILL.md, 2026-12-19]|

## E.3 Rattle vs Sibling Verification Systems

|**System**|**Source Language**|**Proof Engine / Logic**|**Unsafe Code**|**Borrow Checker**|**Verified Compilation to Machine Code?**|**Provenance**|
|---|---|---|---|---|---|---|
|**Rattle**|Rattle (`.rt`) + Rust dialect (`.rs`)|AnTT (cubical DTT + Iris/RustBelt/Nola separation logic + tactics)|**Verified** in separation logic (`BY_HAND`) + `asm fn`|**Untrusted** (AnTT checks emitted proofs)|**Yes** (MIR → x86-64 Linux ELF against `x86-model`; front end trusted)|[D] [E: github.com/anthropics/rattle/blob/main/rattle/docs/THREAT_MODEL.md, 2026-12-19]|
|**Verus**|Rust (`verus!` macro; `exec`/`proof`/`spec` modes)|Z3 SMT + linear ghost permissions|Not directly verified (safe `PPtr` replacements)|**Trusted** (`rustc`)|No (`rustc`/LLVM)|[E: andrew.cmu.edu/user/bparno/papers/verus-ghost.pdf, 2026-12-19]|
|**Creusot**|Safe Rust + Pearlite (`^x` prophecies)|Why3 / Coma → SMT (Alt-Ergo, Z3, CVC5)|Not verified (trusted specs)|**Trusted** (`rustc`)|No (`rustc`/LLVM)|[E: jhjourdan.mketjh.fr/pdf/denis2022creusot.pdf, 2026-12-19]|
|**Prusti**|Safe Rust + Rust-expr specs + pledges|Viper separation logic → Z3|Not verified (trusted specs)|**Trusted** (`rustc`)|No (`rustc`/LLVM)|[E: pm.inf.ethz.ch/publications/AstrauskasBilyFialaGrannanMathejaMuellerPoliSummers22.pdf, 2026-12-19]|
|**Aeneas**|Safe Rust (Charon LLBC)|Functional translation to Lean / Coq / F* / HOL4|Not verified|**Trusted** (`rustc`)|No (`rustc`/LLVM)|[E: arxiv.org/abs/2206.07185, 2026-12-19]|
|**Dafny**|Dafny (imperative/OO, dynamic frames)|Boogie → Z3 SMT|N/A (managed targets)|N/A|No (unverified codegen)|[E: dafny.org/latest/VerificationOptimization/VerificationOptimization, 2026-12-19]|
|**F******* **/ Low*******|F* (dependent types + monadic effects)|Z3 SMT + interactive tactics|Low* C subset memory model|N/A|Partial (KaRaMeL → C; relies on C compiler or CompCert)|[E: arxiv.org/pdf/2308.11921, 2026-12-19]|
|**Why3**|WhyML (intermediate verification language)|Polymorphic FOL → multi-prover drivers (Z3, Alt-Ergo, CVC4/5, Rocq, Isabelle)|N/A|N/A|No (OCaml extraction / verification backend)|[E: why3.org/, 2026-12-19]|

# Appendix S. Source Ledger

**RLS-S.1.** Every primary, repository, post-release, academic, and rejected source consulted for this specification is catalogued below [D] [E]:

  

|**Citation Ref(s)**|**URL / Identifier**|**Date / Access**|**Class**|**Key Contributions**|**Reliability (1–5)**|
|---|---|---|---|---|---|
|1–10|Seed Dossier (Part B) & verbatim repository file excerpts (`anthropics/rattle` @ `3237c14`)|2026-12-17 / 2026-12-19|Primary (`[G]`/`[D]`/`[E]`)|Formal lexical & syntactic grammar, AST constructors, FFI `rattle_exports`/`rattle_join`, `CrateInfo` provider, `#[derive(Clone, Copy)]`, `core`/`std` inventories, `zlib`/`proved`/`slots`/`scoped` verbatim tests & proofs, `Arithmetic.antt`|5|
|19, 39, 311|`https://github.com/anthropics/rattle/blob/main/README.md`|2026-12-17 / 2026-12-19|Primary (`[E]`)|Goals, status warnings, demos, security considerations, all 10 Open Questions, foundational acknowledgments|5|
|69, 70, 141, 157|`https://github.com/anthropics/rattle/blob/main/NOTICE` & `LICENSE`|2026-12-17 / 2026-12-19|Primary (`[E]`)|Apache-2.0 license, third-party notice map (Intel XED, Lean 4, Cephes, Linux, SplitMix64, `third_party/`)|5|
|71, 188, 257|`https://github.com/anthropics/rattle/blob/main/rattle/README.md`|2026-12-17 / 2026-12-19|Primary (`[E]`)|`rattle build --unproved` CLI flags, `.rti` files, testing commands, folder layout, bootstrapping overview|5|
|73, 142, 160|`https://github.com/anthropics/rattle/blob/main/antt/README.md`|2026-12-17 / 2026-12-19|Primary (`[E]`)|AnTT architecture, Rust 1.99 nightly pin, fast vs Aeneas-verified slow kernel, `antt-core --show`, `overflow-checks = true`, `Bag` HIT, Mathlib 6-min cold check|5|
|114, 164, 173|`https://github.com/anthropics/rattle/blob/main/rattle/docs/GUIDE.md`|2026-12-17 / 2026-12-19|Primary (`[E]`)|Cross-verification of contracts, `Even`, `max`, `prove!`, linearity, operators, threads, Bazel setup|5|
|119, 143|`https://github.com/anthropics/rattle/blob/main/rattle/docs/THREAT_MODEL.md`|2026-12-17 / 2026-12-19|Primary (`[E]`)|Verbatim threat model, TCB vs untrusted components, machine assumptions, known holes, audit summary|5|
|121, 172|`https://github.com/anthropics/rattle/blob/main/rattle/docs/BY_HAND.md`|2026-12-17 / 2026-12-19|Primary (`[E]`)|Separation-logic assertions, script commands, `impl Owns` members (`agrees`, `is_elastic`, `allows`), `AtomicInvariant`, `implementing_listed`|5|
|68, 144, 192, 225|`https://github.com/anthropics/rattle/blob/main/rattle/RELATED_WORK.md`|2026-12-17 / 2026-12-19|Primary (`[E]`)|Component-by-component research lineage (WebAssembly structured MIR, Polonius, Swift generics, Mimalloc, RustBelt/Iris/Nola/RefinedRust, Maranget)|5|
|118, 208|`https://github.com/anthropics/rattle/blob/main/antt/docs/sources.md`|2026-12-17 / 2026-12-19|Primary (`[E]`)|AnTT type-theory papers (Sterling, ABCFHL, AFH, CH, Cavallo, Cockx & Devriese, Slattery & Sterling, Gilbert et al., cooltt, cctt, redtt, Cubical Agda)|5|
|171|`https://github.com/anthropics/rattle/blob/main/rattle/compiler/backend/refinement/DETAILS.md`|2026-12-17 / 2026-12-19|Primary (`[E]`)|`IsCompiledFrom`/`IsBuiltFrom`/`IsAssembled`, `RuntimeConfig`, stack/vDSO/RDTSC/PIE/seccomp limits, `pwritev2` reporting, `fetch_or` spin|5|
|161, 189, 206|`https://github.com/anthropics/rattle/blob/main/rattle/bootstrap.sh`|2026-12-17 / 2026-12-19|Primary (`[E]`)|Exact 6-stage (Stage 0–5) self-hosting bootstrap script and Stage 4/5 byte-for-byte diff check|5|
|116, 159, 170|`https://github.com/anthropics/rattle/blob/main/skills/rattle/SKILL.md`|2026-12-17 / 2026-12-19|Primary (`[E]`)|Verification workflow, value-model table, invariants, rulesets table, copy templates, failure habits|5|
|152, 211|`https://github.com/anthropics/rattle/blob/main/skills/antt/SKILL.md`|2026-12-17 / 2026-12-19|Primary (`[E]`)|Complete AnTT skill, tactics matrix, native vs unary `ℕ`, error table, Lean/Agda habits to drop|5|
|165, 212|`https://github.com/anthropics/rattle/blob/main/skills/rattle/references/errors.md`|2026-12-17 / 2026-12-19|Primary (`[E]`)|Complete 34-entry Rattle error and open-goal catalogue, hidden-part binder placement, loop/model/trait fixes|5|
|115, 281|`https://github.com/anthropics/rattle/blob/main/skills/rattle/references/large.md`|2026-12-17 / 2026-12-19|Primary (`[E]`)|Large-crate proof strategy (~1,000-line split), O3 notes, SIMD lane-at-a-time ops, `asm fn` unproved-body caveat|5|
|122, 196, 210|`https://github.com/anthropics/rattle/blob/main/antt/docs/primer.md`|2026-12-17 / 2026-12-19|Primary (`[E]`)|AnTT primer TOC, modifier order, numeral rules, universe syntax, `antt report`, what AnTT lacks|5|
|168, 207, 209|`examples/{exprc,ray_tracer,zlib}/README.md`|2026-12-17 / 2026-12-19|Primary (`[E]`)|Verified compiler `Prints`/`Ready`, ray tracer `SpecConverges`/`May`/Embree 4.4, zlib 500-line spec/AVX-512 `asm fn`/Zen 5 benchmarks|5|
|169, 254, 255|`x86-model/{README,x86/docs/CLAIM,x86-examples/README}.md`|2026-12-17 / 2026-12-19|Primary (`[E]`)|Hardware assumptions A1–A49, Haswell+/Zen+ scope, Linux 7.0 boot (52M steps), Lean/GCC/Doom/Java/nginx/Python runs, Ubuntu 26.04, Linux 6.7+|5|
|33, 43, 113|`https://modulovalue.com/blog/bugs-in-a-verified-parser/`|2026-12-19|Primary External Report (`[E]`)|Discovery & minimal repros of 3 parser spec bugs (Issue #53); confirmed hint attribute semantics and `for "x86-64-v3" { .. }` target clauses|5|
|174, 177, 199, 229|`https://github.com/anthropics/rattle/issues` (`#8`, `#20`, `#42`, `#53`, `#68`, `#69`)|2026-12-18–19|Issue Tracker (`[E]`)|Post-release bugs (Windows checkout `CON`/`*`, `antt help`, primer unused imports, OOB panic message omission)|4|
|15, 45, 92, 256, 279|`mlq.ai`, `hyper.ai/de`, `agentlanguages.dev`, `claudefolio.com`|2026-12-18–19|Secondary Commentary (`[E]`)|Corroboration of release timeline (Dec 17–19), >10,000 stars, German-language parser bug summary, language positioning|3|
|247, 258, 268, 276, 280, 282–304|Verus (CMU), Creusot (Inria), Prusti (ETH), Aeneas (arXiv), RefinedRust 2 (OOPSLA 2026), Dafny, F*/Low*, Why3|Various / 2026-12-19|Academic Papers / Docs (`[E]`)|Grounded sibling-system contrast table (Appendix E.3) and OOPSLA 2026 RefinedRust citation|5|
|64, 65|Secondary extracted summaries of `MACROS.md` & `errors.md`/`SKILL.md`|2026-12-19|Extracted Notes|Ref. 65 corroborated verbatim by repo files; Ref. 64 inverted the "A macro can't" heading (conflict explicitly resolved in favor of `[D]` per `RLS-0.2`)|3 (65: 4)|
|63, 66, 111, 140|Unattributed extracted summaries (`REFERENCE.md`, `borrowck`, `Syntax.antt`, `finally.rt`)|2026-12-19|**REJECTED**|Contradicted `[G]`/`[D]` and GitHub primaries (falsely claimed `derive(Copy)` unsupported, `decreases`/`invariant` clauses, rustc CFG MIR `BasicBlock`/`goto`, `try`/`jump` syntax, AnTT `match`/`>>=`); excluded from normative rules|1 (Rejected)|

# Self-Audit Report

Per Section A6, all eight specification integrity checks were verified before finalizing this specification [D]:

1. **Keywords & Punctuation (B4.1, B4.3 → Ch. 3):** **PASS.** All 44 keywords, 12 reserved words, 18 contextual words, 48 punctuation tokens in exact longest-match priority order with token kinds, and 7 macro-fragment tokens appear in Chapter 3 and Appendix A.
    
2. **AST Node Constructors (B5.6 → Ch. 4):** **PASS.** All 24 AST sorts, `many`/`maybe` wrappers, and every node constructor and documented field list from B5.6 appear in `RLS-4.22` and Appendix A.4, with unspecified field lists explicitly marked `[?]` and zero fabricated field names.
    
3. **Contract Clauses, Marks, and Desugaring (B8 → Ch. 15):** **PASS.** Every clause (`requires`, `ensures`, named clauses, `ghost`, `total_if`, `panics_only_if`, `canceled`, `requires/always/ensures io`, `requires*/ensures*`, `spec`, `spec rows`, `spec defaults`, `for "target"`), every mark (`#[total]`, `#[never_panics]`, `#[partial]`, `#[unconfined]`, `#![total]`, `#![never_panics]`, `#![total(derives)]`), `limited_to`, thread-account triples, and `specs/Allows.antt` appear in Chapter 15 with full desugaring (`RLS-15.13`).
    
4. **Bazel Attributes (B3 → Ch. 18):** **PASS.** Every Bazel attribute from B3 plus FFI/test attributes (`crate`, `image`, `status`) appears in `RLS-18.3` and Appendix A.5.
    
5. **Unknowns Register (B15/B16 → Ch. 24):** **PASS.** Every item in B15 and B16 is registered in Chapter 24 (`U-01`–`U-16`) as resolved, partially resolved, or unresolved (`[?]`), with explicit remaining questions and `[I]` hypotheses.
    
6. **Executable Honesty:** **PASS.** No example is claimed to compile or verify; every example is tagged `[from-seed]`, `[from-external]`, or `[constructed — untested]`.
    
7. **Provenance Discipline:** **PASS.** Every rule carries an explicit provenance tag (`[G]`, `[D]`, `[E]`, `[I]`, `[?]`); all source conflicts were recorded and resolved strictly under `RLS-0.2`.
    
8. **Provisional Tagging:** **PASS.** Only features explicitly called provisional/still changing by primary documentation—contract clause syntax (`Ch. 15`), `#[default_in_dyn]` (`RLS-9.10`), and contract-generating macros (`Ch. 20`)—are marked `PROVISIONAL`.