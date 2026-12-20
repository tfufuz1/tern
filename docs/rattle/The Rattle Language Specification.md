# The Rattle Language Specification for LLMs

This normative specification defines the **Rattle** programming language (`.rt` and Rust-dialect `.rs` source files), the subset of the **AnTT** proof assistant (`.antt` files) required to author Rattle contracts, specifications, and proofs, and the Bazel/CLI verification toolchain as published by Anthropic on 2026-12-17 in `github.com/anthropics/rattle` (commit `3237c1496bb7566637d2bacf51c67d8c984d4e56`) `[D][E]`. Rattle is an unmaintained, unaudited research preview with known soundness and parser-specification holes; it MUST NOT be used for production deployment or for verifying untrusted code `[D][E]`. Every rule carries a stable ID (`RLS-<chapter>.<n>`), RFC 2119 requirement keywords, and explicit epistemic provenance (`[G]`, `[D]`, `[E]`, `[I]`, or `[?]`) `[D]`.

  

## Executive Coverage Map

Percentages reflect the highest-trust provenance tag (`[G] > [D] > [E] > [I] > [?]`) across all numbered rules in each chapter `[I]`:

  

|**Ch.**|**Chapter**|**`[G]`**|**`[D]`**|**`[E]`**|**`[I]`**|**`[?]`**|
|---|---|---|---|---|---|---|
|0|Reader's Guide|0%|100%|0%|0%|0%|
|1|Identity and Status|0%|55%|45%|0%|0%|
|2|The Three-Language Stack and File Types|33%|50%|17%|0%|0%|
|3|Lexical Grammar|88%|0%|6%|0%|6%|
|4|Syntactic Grammar|86%|5%|9%|0%|0%|
|5|Name Resolution, Modules, Crates, and Targets|17%|83%|0%|0%|0%|
|6|Types|50%|50%|0%|0%|0%|
|7|Ownership and Linearity|0%|100%|0%|0%|0%|
|8|Borrowing and Pinning|0%|50%|50%|0%|0%|
|9|Generics and Traits|30%|60%|10%|0%|0%|
|10|Expressions and Operators with Proof Obligations|78%|22%|0%|0%|0%|
|11|Control Flow and Statements|89%|0%|0%|0%|11%|
|12|Panics, Abort, Termination, and Failure Modes|0%|86%|14%|0%|0%|
|13|Concurrency and Async|0%|80%|20%|0%|0%|
|14|Unsafe Code, Raw Memory, Assembly, and FFI|12%|50%|38%|0%|0%|
|15|The Contract Language|31%|63%|6%|0%|0%|
|16|Proofs|0%|75%|25%|0%|0%|
|17|AnTT as a Language|0%|78%|22%|0%|0%|
|18|Build System|0%|67%|33%|0%|0%|
|19|The Rust Dialect|0%|100%|0%|0%|0%|
|20|Macros|20%|80%|0%|0%|0%|
|21|Standard Library Map|0%|75%|25%|0%|0%|
|22|Guarantees and Trust|0%|75%|25%|0%|0%|
|23|Worked Programs|0%|38%|0%|62%|0%|
|24|Unknowns and Open Questions Register|0%|0%|38%|15%|47%|
|25|LLM Failure Atlas|15%|50%|35%|0%|0%|
|26|Conformance Checklist|20%|45%|35%|0%|0%|

## 0. Reader's Guide

### 0.1 Provenance Tags and Conflict Precedence

`RLS-0.1` Every normative rule, construct field, and factual claim in this specification MUST carry one or more provenance tags `[D]`:

  

|**Tag**|**Meaning**|**Trust Rank**|
|---|---|---|
|`[G]`|Stated by the formal lexer, parser, or AST specifications (`compiler/syntax/specs/*.antt`) in the seed dossier.|1|
|`[D]`|Stated by repository documentation (`README.md`, `docs/*.md`, `skills/*/SKILL.md`) in the seed dossier.|2|
|`[E]`|Verified directly in repository files (`github.com/anthropics/rattle`, commit `3237c14`, accessed 2026-12-19) or external sources cataloged with URL and access date in Appendix S.|2 (repo) / 3 (external)|
|`[I]`|Logical inference from explicitly stated tagged premises.|4|
|`[?]`|Unknown or not determinable from available sources; logged in Chapter 24.|5|

`RLS-0.2` Whenever sources conflict, `[G]` MUST supersede all other sources; `[D]` and primary repository `[E]` documents MUST supersede external secondary commentary; post-2026-12-17 external bug reports MAY document discrepancies in the released specification without overruling `[G]` `[D]`.

  

`RLS-0.3` Any construct or rule described by the repository documentation as "provisional" or "still changing" MUST carry the explicit marker `PROVISIONAL` `[D]`.

  

### 0.2 Normative Vocabulary, Rule IDs, and Executable Honesty

`RLS-0.4` The uppercase keywords **MUST**, **MUST NOT**, **REQUIRED**, **SHALL**, **SHALL NOT**, **SHOULD**, **SHOULD NOT**, **RECOMMENDED**, **MAY**, and **OPTIONAL** are interpreted strictly per RFC 2119 `[D]`.

  

`RLS-0.5` Every normative rule carries a stable identifier `RLS-<chapter>.<n>`, and cross-references cite exact rule IDs `[D]`.

  

`RLS-0.6` No code example in this document was compiled or verified by a live Rattle compiler. Every example MUST carry exactly one honesty tag: `[from-seed]`, `[from-external]`, or `[constructed — untested]` `[D]`.

  

### 0.3 Grammar Notation

`RLS-0.7` EBNF rules in Chapters 3, 4, and Appendix B use single-quoted `'tok'` for literal keywords or punctuation, `UPPERCASE` for lexical token classes (`IDENT`, `LIFETIME`, `LITERAL`, `NUMBER`, `STRING`), `[ X ]` for optional `X`, `{ X }` for zero or more repetitions, `{ X ',' }` for comma-separated sequences allowing a trailing comma, `X | Y` for deterministic ordered alternation, `ε` for empty input, and `antt` for embedded AnTT text delimited per `RLS-2.3`–`RLS-2.4` `[D]`.

  

## 1. Identity and Status

`RLS-1.1` **Language Identity.** Rattle is a Rust-like, dependently-typed systems programming language authored by Ben Driscoll, Rohan Yadav, and `sujayakar` (reported in secondary press as Sujay Jayakar) at Anthropic and released on 2026-12-17 at `github.com/anthropics/rattle` (initial commit `3237c1496bb7566637d2bacf51c67d8c984d4e56`) `[D][E]`.

  

`RLS-1.2` **Status and Security Warning.** Rattle is published strictly as a research preview. It is **not maintained**, **not accepting contributions**, and **not security audited**. Both Rattle and AnTT contain known holes; neither MUST be used for production deployment or for verifying untrusted or malicious code `[D][E]`.

  

`RLS-1.3` **Design Goals.** Rattle pursues three explicit engineering goals `[D][E]`. First, **correctness**: end-to-end formal verification of general-purpose programs down to x86-64 executable bytes running on a formal Linux user-space model, with memory safety by default and explicit environmental assumptions `[D][E]`. Second, **fast compilation**: an engineering _aim_ (not a benchmarked claim) of 10× faster debug builds than Rust and under 100 ms edit-to-binary incremental compilation `[D][E]`. Third, **fast binaries**: Rust-level systems expressiveness compiled by a formally verified, self-hosted O3 backend aimed at LLVM-O3 performance `[D][E]`.

  

`RLS-1.4` **AI-Assisted Design Rationale.** Rattle and AnTT are designed around a workflow in which LLMs author code and proofs while a small proof checker verifies them. The repository ships two Agent Skills (`skills/rattle` and `skills/antt`) formatted in the Agent Skills specification `[D][E]`.

  

`RLS-1.5` **License and Third-Party Notices.** Source code is licensed under Apache-2.0 (`Copyright 2026 Anthropic PBC`) except where folder-specific `NOTICE` or license files specify otherwise (`rattle/NOTICE`, `antt/NOTICE.md`, `antt/mathlib/NOTICE.md`, `x86-model/x86/NOTICE` covering Intel XED, Lean 4, and Cephes, `x86-model/x86-user/NOTICE` covering Linux, `x86-model/x86-run/NOTICE` covering SplitMix64, and `rattle/bootstrap/notices.md` covering statically linked musl 1.2.5/1.2.6 and LLVM libunwind/`compiler_builtins`) `[D][E]`.

  

`RLS-1.6` **Supported Target Platform.** The sole supported target is x86-64 Linux without glibc; building and running the compiler requires an x86-64 Linux host with AVX2 support `[D][E]`.

  

`RLS-1.7` **Repository Layout.** The repository holds 379 Markdown files `[D]` (a third-party clone audit by `aq-score.com` on 2026-12-19 counted 59,151 files totaling 1,007 MB on disk: 41,131 `.antt` files, 8,002 `.rt` files, and 1,281 symlinks `[E]`) across four top-level folders `[D][E]`:

  

|**Top-Level Folder**|**Contents**|**Key Subfolders**|**Provenance**|
|---|---|---|---|
|`rattle/`|Rattle compiler, program logic, standard library, examples, Bazel rules, docs|`compiler/` (25 crates), `library/` (9 crates), `logic/` (16+ AnTT libs), `bootstrap/`, `reference/`, `examples/`, `tests/`, `docs/`, `tools/`, `bazel/`, `antt/`, `third_party/`|`[D][E]`|
|`antt/`|AnTT dependent type theory and proof assistant (Rust)|`docs/`, `lib/`, `mathlib/`, `tools/`, `port/`|`[D][E]`|
|`x86-model/`|Formal x86-64 CPU and Linux 6.18 user-space models (Lean 4 & AnTT)|`x86/`, `x86-user/`, `x86-run/`, `x86-examples/`, `x86-demo/`|`[D][E]`|
|`skills/`|Agent Skills packages for coding LLMs|`skills/rattle/`, `skills/antt/`|`[D][E]`|

`RLS-1.8` **Relation to Rust, AnTT, Lean, and** **`x86-model`****.** Rattle adopts Rust's surface syntax, MIR structure, Polonius borrow-checking model, and standard library APIs, while making types linear by default, adding native pinning (`withoutboats`, _Pinned Places_, 2024), and writing contracts and proofs in **AnTT** `[D][E]`. AnTT implements predicative Cartesian cubical type theory with higher inductive types (drawing on Sterling 2021, ABCFHL 2021, Cavallo–Harper 2019, AFH 2018, `cooltt`, `redtt`, Cubical Agda, Kovács's `cctt`/`smalltt`, and Slattery–Sterling 2026) `[D][E]`. The x86-64 and Linux user-space models exist in parallel Lean 4 (executable via `x86-run` and tested against real hardware and Linux 6.18.66) and AnTT (imported by Rattle's verified backend refinement proofs) implementations `[D][E]`.

  

`RLS-1.9` **Foundational Literature Lineage.** Rattle's logic, compiler, and semantics build explicitly on: Iris (JFP 2018), RustBelt (POPL 2018), RustBelt Meets Relaxed Memory (POPL 2020), RustHornBelt (PLDI 2022), RefinedRust (PLDI 2024 & OOPSLA 2026), and Nola (PLDI 2025) for separation logic and prophecy reasoning; MiniRust, Miri (POPL 2026), Interaction Trees (POPL 2020), Choice Trees (POPL 2023), and VIP (POPL 2022) for MIR semantics; Leino–Müller–Smans (ESOP 2010), Jacobs et al. (ECOOP 2015), and Reinhard–Jacobs (CAV 2021) for deadlock freedom and termination; CompCert (CACM 2009), Concurrent CompCert (2020), and Cho et al. (PLDI 2022) for verified compilation under weak memory; Swift generics (Pestov & McCall 2017), LLVM optimization passes, Zig data-oriented compiler tables, Mimalloc (APLAS 2019), and StarMalloc (OOPSLA 2024) for runtime and allocator contracts; and Stratified Synthesis (PLDI 2016) and x86-TSO (CACM 2010) for processor semantics `[D][E]`.

  

`RLS-1.10` **Published Demonstrations (Preliminary Anthropic Results).** The repository includes verified demonstrations whose performance figures Anthropic labels preliminary and which have not been independently replicated `[D][E]`:

  

- `examples/exprc`: Verified expression-language compiler to x86-64 Linux ELF with a one-line theorem asserting printed bytes match an interpreter `[D][E]`.
    
- `examples/zlib`: Three verified DEFLATE/zlib implementations (including proved inline AVX-512 `asm fn` kernels) against one ~500-line RFC 1950/1951 reference decoder; preliminary Anthropic benchmarks on an AMD EPYC 9R45 (Zen 5) over 42 held-out files report whole-file decompression about 1.5× faster than `libdeflate` (without streaming or preset dictionaries) `[D][E]`.
    
- `examples/ray_tracer`: Three-layer verification from Kajiya's rendering equation over real numbers (`solution`) through a real-valued nondeterministic path tracer (`picture`) down to floating-point, 8-wide SIMD, BVH, multi-threaded, and AVX-512 Rattle code (`render`); preliminary Anthropic benchmarks on 12 vCPUs of an Intel Ice Lake Xeon report render times 0.9×–1.0× Intel Embree 4.4 on 5.2M–11.4M shape scenes and 1.2×–1.6× on small scenes, while BVH build alone is 4×–5× slower than Embree `[D][E]`.
    
- `antt/mathlib`: Over 230,000 Lean Mathlib theorems translated and checked in AnTT `[D][E]` (secondary review `tiandiren.tw` quoting `antt/mathlib/README.md` reports 230,852+ of 230,940 theorems checked in ~6 minutes on 16 cores `[E]`), plus a 1.4 GB AnTT translation of an un-peer-reviewed Lean proof of the Generalized Riemann Hypothesis based on Levent Alpöge's work with Claude `[D][E]`.
    
- `x86-model`: Executable Lean x86 model booting 4-core Linux (and nested KVM) and running GCC, Python, OpenJDK with JIT, nginx, Doom, and Lean itself checking a proof about the x86 model `[D][E]`.
    

## 2. The Three-Language Stack and File Types

`RLS-2.1` **File Extensions and Roles.** Every Rattle crate integrates three languages across four file kinds `[D][E]`:

  

|**File Kind**|**Location**|**Language**|**Role**|**Provenance**|
|---|---|---|---|---|
|`.rt`|`src/`|Rattle + embedded AnTT|Executable systems code, contracts, `ghost` items/fields/imports, `prove!`, `asm fn`.|`[D][E]`|
|`.rs`|`src/`|Rattle Rust-dialect|Executable code without contracts, marks, or ghost code; implicit `#![dialect(Rust)]`.|`[D][E]`|
|`.antt`|`specs/`, `proofs/`, `lemmas/`|AnTT|Contract vocabulary (`specs/`), invariants/measures (`proofs/Invariants.antt`), proofs (`proofs/`), reusable lemmas (`lemmas/`).|`[D][E]`|
|`BUILD.bazel`|Crate root|Starlark (Bazel)|Crate targets (`rattle_library`, `rattle_binary`, etc.), deps, optimization, axioms, limits.|`[D][E]`|

`RLS-2.2` **Exact Positions Where AnTT Text May Appear Inside** **`.rt`** **Files.** AnTT text MUST NOT appear in `.rs` files `[D]`. Inside `.rt` files, AnTT text occurs in exactly six grammatical contexts `[G][D]`:

  

1. Contract clauses on functions, closures, and `async` blocks (`requires`, `ensures`, `requires*`, `ensures*`, `requires io`, `always io`, `ensures io`, `total_if`, `panics_only_if`, `canceled`, `spec`, `spec rows`, `spec defaults`, `for "target"`, and named forms) `[G][D][E]`.
    
2. Ghost parameter clauses (`ghost ident: { antt }`) `[G][D]`.
    
3. Ghost import items (`ghost { from M use ... };` and `ghost { use Path as alias };`) `[G][D]`.
    
4. Ghost trait and impl items (`ghost ident [: { antt }] [= { antt }];`) `[G][D]`.
    
5. Ghost struct fields (`ghost ident: { antt }`) inside named struct definitions `[G][D]`.
    
6. Ghost assertion statements inside bodies (`prove! { antt };`) `[G][D]`.
    

`RLS-2.3` **Top-Level AnTT Block Delimiting (****`AnttText`****).** Outside function bodies, the closing `}` of `{ antt }` MUST be located using AnTT's own lexical rules: braces occurring inside AnTT comments and AnTT strings do NOT close the enclosing `{ ... }` `[G][E]`.

  

`RLS-2.4` **Function-Body Scanning Interaction (Lazy Body Skipping).** During file-outline parsing, function bodies are skipped using Rattle's own bracket, string, char, and comment scanner before `parse_body` runs `[G]`. Therefore, any AnTT text inside a function body (`prove!`, closure clauses, `async` block clauses, or local items) MUST NOT contain an unmatched `{`, `}`, `"`, or `/*` inside an AnTT comment; for an item nested inside a body, this prohibition extends to every bracket pair `( )`, `[ ]`, `{ }` `[G][E]`.

  

`RLS-2.5` **Multiline Clause Indentation.** Any contract clause whose AnTT expression spans multiple lines MUST start below its opening `{` `[D]`.

  

`RLS-2.6` **Line Endings in AnTT Files.** All `.antt` files and `antt-project.json` MUST use Unix LF (`U+000A`) line endings; Windows CRLF (`U+000D`) is rejected with `Parse: carriage return (U+000D): use LF line endings` `[E]`.

  

## 3. Lexical Grammar

### 3.1 Encoding, Forbidden Characters, and File Limits

`RLS-3.1` **UTF-8 Character Length.** Input files are lexed as UTF-8 byte sequences whose per-character byte width is determined from the leading byte: `< 0x80` = 1 byte, `< 0xE0` = 2 bytes, `< 0xF0` = 3 bytes, otherwise 4 bytes `[G]`.

  

`RLS-3.2` **Non-ASCII Bytes, Forbidden Characters, and File Size Limit.** Any maximal run of non-ASCII bytes (`>= 0x80`) outside string/char literals and comments MUST lex as a single `Unknown` token `[G]`. Files failing `Characters.antt::has_forbidden` MUST be rejected; the exact `has_forbidden` character predicate and numeric value of `MAX_FILE_BYTES` are `[?]` (logged in Chapter 24, `UNK-01`) `[G][?]`.

  

### 3.2 Whitespace and Comments

`RLS-3.3` **Whitespace.** ASCII whitespace bytes are skipped between tokens `[G]`.

  

`RLS-3.4` **Line Comments.** `//` begins a line comment extending up to, but excluding, the next newline byte `[G]`. Doc comments (`///`, `//!`) attach as `#[doc = "..."]` attributes visible to derive macros per `RLS-20.4` `[E]`.

  

`RLS-3.5` **Nested Block Comments.** `/*` starts a block comment that **MUST nest**: each inner `/*` increments nesting depth and requires a matching `*/`. An unclosed block comment produces an error token `[G]`.

  

### 3.3 Words, Keywords, Reserved Words, Raw Identifiers, and Contextual Words

`RLS-3.6` **Words.** A word is a maximal contiguous run of ASCII alphanumerics (`A-Z`, `a-z`, `0-9`) and `_` starting with an ASCII letter or `_`. If it matches an active keyword spelling it takes that keyword's token kind; if it matches an active reserved word it takes token kind `Reserved` and is rejected as an identifier; otherwise it takes `Identifier` `[G]`.

  

`RLS-3.7` **Complete Keyword Table (44 Keywords in** **`.rt`****).** Every keyword below produces a token kind named after its spelling `[G]`:

  

|**Keyword**|**`.rt` Token Kind**|**`.rs` Dialect Status**|**Legal as `r#word`?**|
|---|---|---|---|
|`_`|`_`|Keyword|**NO**|
|`Self`|`Self`|Keyword|**NO**|
|`as`|`as`|Keyword|Yes|
|`async`|`async`|Keyword|Yes|
|`await`|`await`|Keyword|Yes|
|`break`|`break`|Keyword|Yes|
|`const`|`const`|Keyword|Yes|
|`continue`|`continue`|Keyword|Yes|
|`crate`|`crate`|Keyword|**NO**|
|`do`|`do`|Keyword|Yes|
|`dyn`|`dyn`|Keyword|Yes|
|`else`|`else`|Keyword|Yes|
|`ensures`|`ensures`|Ordinary `Identifier`|**NO**|
|`enum`|`enum`|Keyword|Yes|
|`extern`|`extern`|Keyword|Yes|
|`false`|`false`|Keyword|Yes|
|`final`|`final`|Keyword|Yes|
|`fn`|`fn`|Keyword|Yes|
|`for`|`for`|Keyword|Yes|
|`ghost`|`ghost`|Ordinary `Identifier`|**NO**|
|`if`|`if`|Keyword|Yes|
|`impl`|`impl`|Keyword|Yes|
|`in`|`in`|Keyword|Yes|
|`let`|`let`|Keyword|Yes|
|`loop`|`loop`|Keyword|Yes|
|`match`|`match`|Keyword|Yes|
|`mod`|`mod`|Keyword|Yes|
|`move`|`move`|Keyword|Yes|
|`mut`|`mut`|Keyword|Yes|
|`pub`|`pub`|Keyword|Yes|
|`ref`|`ref`|Keyword|Yes|
|`requires`|`requires`|Ordinary `Identifier`|**NO**|
|`return`|`return`|Keyword|Yes|
|`self`|`self`|Keyword|**NO**|
|`static`|`static`|Keyword|Yes|
|`struct`|`struct`|Keyword|Yes|
|`super`|`super`|Keyword|**NO**|
|`trait`|`trait`|Keyword|Yes|
|`true`|`true`|Keyword|Yes|
|`type`|`type`|Keyword|Yes|
|`unsafe`|`unsafe`|Keyword|Yes|
|`use`|`use`|Keyword|Yes|
|`where`|`where`|Keyword|Yes|
|`while`|`while`|Keyword|Yes|

`union` is **NOT** a keyword in Rattle; unions are unsupported `[G][D]`.

  

`RLS-3.8` **Reserved Words (12 Words).** `abstract`, `become`, `box`, `gen`, `macro`, `override`, `priv`, `try`, `typeof`, `unsized`, `virtual`, and `yield` lex as token kind `Reserved` and MUST be rejected as identifiers in `.rt` files `[G]`. In `.rs` files, `gen` (along with `ensures`, `ghost`, and `requires`) lexes as an ordinary `Identifier` `[G]`.

  

`RLS-3.9` **Raw Identifiers (****`r#word`****).** `r#word` lexes as `Identifier` if and only if `word` is a keyword in every file and is NOT one of `_`, `crate`, `Self`, `self`, `super`, `ensures`, `ghost`, or `requires` `[G]`. Writing `r#requires`, `r#ensures`, `r#ghost`, `r#_`, `r#self`, `r#Self`, `r#crate`, or `r#super` MUST be rejected `[G]`.

  

`RLS-3.10` **Contextual Words (18 Words).** Each word below lexes as `Identifier` (except `unsafe`, which is a keyword) and assumes grammatical meaning ONLY in its listed context `[G]`:

  

|**Contextual Word**|**Special Grammatical Position**|
|---|---|
|`pin`|Pinned references (`&pin mut`, `&pin const`), bindings (`pin x`), fields (`pin f: T`), receivers (`pin self`)|
|`raw`|Raw borrows (`&raw const e`, `&raw mut e`)|
|`level`|Generic level parameter (`<level l>`) immediately before `IDENT`|
|`logic`|Where-predicate (`logic l`) immediately before `IDENT`|
|`safe`|Item modifier immediately before `fn` or `static`|
|`asm`|Item modifier immediately before `fn`|
|`finally`|Immediately after `do { ... }`|
|`macro_rules`|Immediately before `!` at item position|
|`prove`|Immediately before `!` for ghost assertions|
|`always`, `canceled`, `panics_only_if`, `spec`, `total_if`|Contract clause keyword ONLY when followed by `{` or `IDENT` (subject to Parser Bug #2 in `RLS-4.10` `[E]`)|
|`rows`, `defaults`, `io`|Sub-clause names (`spec rows`, `spec defaults`, `requires io`, `always io`, `ensures io`)|
|`unsafe`|Permitted as an attribute name (`#[unsafe(...)]`)|

### 3.4 Punctuation and Macro-Expansion Tokens

`RLS-3.11` **Complete Punctuation Token Table (48 Tokens, Longest-Match First).** Punctuation MUST match longest-first, first-match-wins `[G]`:

  

|**Len**|**Lexeme**|**Token Kind**|**Len**|**Lexeme**|**Token Kind**|**Len**|**Lexeme**|**Token Kind**|
|---|---|---|---|---|---|---|---|---|
|3|`<<=`|`ShlEq`|2|`-=`|`MinusEq`|1|`=`|`Eq`|
|3|`>>=`|`ShrEq`|2|`*=`|`StarEq`|1|`!`|`Bang`|
|3|`..=`|`DotDotEq`|2|`/=`|`SlashEq`|1|`(`|`OpenParen`|
|2|`<<`|`Shl`|2|`%=`|`PercentEq`|1|`)`|`CloseParen`|
|2|`>>`|`Shr`|2|`&=`|`AndEq`|1|`[`|`OpenBracket`|
|2|`<=`|`Le`|2|`\|=`|`OrEq`|1|`]`|`CloseBracket`|
|2|`>=`|`Ge`|2|`^=`|`CaretEq`|1|`{`|`OpenBrace`|
|2|`==`|`EqEq`|1|`+`|`Plus`|1|`}`|`CloseBrace`|
|2|`!=`|`Ne`|1|`-`|`Minus`|1|`,`|`Comma`|
|2|`&&`|`AndAnd`|1|`*`|`Star`|1|`:`|`Colon`|
|2|`\|`|`OrOr`|1|`/`|`Slash`|1|`;`|`Semicolon`|
|2|`::`|`ColonColon`|1|`%`|`Percent`|1|`.`|`Dot`|
|2|`->`|`Arrow`|1|`&`|`And`|1|`?`|`Question`|
|2|`=>`|`FatArrow`|1|`\|`|`Or`|1|`#`|`Pound`|
|2|`..`|`DotDot`|1|`^`|`Caret`|1|`@`|`At`|
|2|`+=`|`PlusEq`|1|`<`|`Lt`|—|—|—|
|—|—|—|1|`>`|`Gt`|—|—|—|

`RLS-3.12` **Macro-Expansion-Only Token Kinds (7 Tokens).** Macro expansion emits seven synthetic fragment tokens that cannot be written directly in source: `OpenBlock`, `OpenBlockLike`, `OpenExpression`, `OpenPath`, `OpenType`, `OpenPattern`, and `CloseFragment` `[G]`.

  

### 3.5 Numbers, Strings, Chars, and Lifetimes

`RLS-3.13` **Numeric Literals.** A numeric token MUST start with an ASCII digit (`0-9`) `[G]`:

  

1. Scan maximal ASCII digits and `_`.
    
2. Optional fractional part: if `.` is followed by an ASCII digit, consume `.` plus digits/`_`. If `.` is followed by neither `.` nor an ASCII word byte (`A-Z`, `a-z`, `0-9`, `_`), consume the lone `.` (so `1.` is a decimal token, whereas `1..2` and `1.max(2)` leave `.` unconsumed) `[G]`.
    
3. Optional signed exponent: if `e+`, `e-`, `E+`, or `E-` follows, consume it plus trailing digits/`_`. An unsigned exponent (such as `1e3`) is absorbed into the trailing word suffix `[G]`.
    
4. Consume any contiguous trailing word characters (e.g., suffix `u8` or hex digits after `0x`). Numeric validity and overflow are checked in later passes `[G]`.
    

`RLS-3.14` **String, Byte String, C String, and Raw String Literals.** `"` begins a string literal supporting backslash escapes (unterminated → `Unknown`). Prefixes `b"` and `c"` denote byte strings and C strings. Raw strings `r"..."`, `r#"..."#` (with `k >= 0` matching `#` bytes) accept optional `b`/`c` prefixes (`br#"..."#`, `cr#"..."#`); an unclosed raw string consumes all remaining input `[G]`.

  

`RLS-3.15` **Char Literals, Byte Chars, and Lifetimes.** `'` begins a char literal iff the immediately following byte is `\` OR the byte immediately following the next UTF-8 character is `'`. Otherwise, if `'` is followed by an ASCII word byte, it lexes as a `Lifetime` token (`'a`, `'static`, `'_`); otherwise `Unknown`. Prefix `b'` starts a byte char ONLY when the char lookahead holds; `b'a` (without closing `'`) lexes as `Identifier("b")` followed by `Lifetime("'a")` `[G]`.

  

### 3.6 Worked Tokenization of Tricky Inputs

`RLS-3.16` **Canonical Tokenization Traces.** Applying `RLS-3.6`–`RLS-3.15` deterministically yields `[G][I]`:

  

|**Input**|**Exact Token Stream**|**Governing Rules**|
|---|---|---|
|`1..2`|`Number("1")`, `DotDot("..")`, `Number("2")`|`RLS-3.13`, `RLS-3.11`|
|`1.max(2)`|`Number("1")`, `Dot(".")`, `Identifier("max")`, `OpenParen("(")`, `Number("2")`, `CloseParen(")")`|`RLS-3.13`, `RLS-3.6`|
|`1e-3`|`Number("1e-3")`|`RLS-3.13` (signed exponent `e-`)|
|`b'a`|`Identifier("b")`, `Lifetime("'a")`|`RLS-3.15` (no closing `'` after `a`)|
|`'a'`|`Char("'a'")`|`RLS-3.15` (1-byte UTF-8 `a` + `'`)|
|`r#type`|`Identifier("type")`|`RLS-3.9` (`type` legal raw ident)|
|`br#"x"#`|`ByteRawString("br#\"x\"#")`|`RLS-3.14`|
|`a < b < c`|`Identifier("a")`, `Lt`, `Identifier("b")`, `Lt`, `Identifier("c")`|Lexes cleanly; **parse error** by `RLS-4.3`|

## 4. Syntactic Grammar

`RLS-4.1` **Deterministic Single-Tree Parsing and Lazy Function Bodies.** Rattle's grammar NEVER backtracks, guaranteeing at most one parse tree per input `[G]`. Internally the parser is non-recursive with no syntactic nesting depth limit `[G]`. File parsing proceeds in two phases: first, top-level item outlines are parsed while `{ body }` spans are skipped via Rattle's bracket/string/comment rules; second, each function body is parsed independently (`parse_body`), and items inside bodies are parsed as standalone items `[G]`. A file is valid iff its outline, every body, and every nested item parse `[G]`.

  

### 4.1 Operator Precedence and Syntactic Prohibitions

`RLS-4.2` **Expression Precedence and Associativity Table (1 = Loosest, 13 = Tightest).** Binary operators are left-associative except assignment (level 1); right operands of non-assignment binary operators parse at `level + 1`, and right operands of range operators parse at level 3 `[G]`:

  

|**Level**|**Category**|**Operators**|**Associativity**|**Right-Operand Constraint**|
|---|---|---|---|---|
|1|Assignment|`=`, `+=`, `-=`, `*=`, `/=`, `%=`, `&=`, `\|=`, `^=`, `<<=`, `>>=`|**Right**|Level 1|
|2|Range|`..`, `..=`|Non-associative|Level 3; MUST NOT be followed by assignment|
|3|Logical OR|`\|`|Left|Level 4|
|4|Logical AND|`&&`|Left|Level 5|
|5|Comparison|`==`, `!=`, `<`, `<=`, `>`, `>=`|**Non-chaining**|Level 6|
|6|Bitwise OR|`\|`|Left|Level 7|
|7|Bitwise XOR|`^`|Left|Level 8|
|8|Bitwise AND|`&`|Left|Level 9|
|9|Shift|`<<`, `>>`|Left|Level 10|
|10|Additive|`+`, `-`|Left|Level 11|
|11|Multiplicative|`*`, `/`, `%`|Left|Level 12|
|12|Cast|`as`|Left|Type (no immediate `(`, `[`, `?`, `.`)|
|13|Prefix / Borrow|`-`, `!`, `*`, `&`, `&mut`, `&pin mut`, `&pin const`, `&raw const`, `&raw mut`|Right (prefix)|Level 13|

`RLS-4.3` **Comparison Chaining Prohibited.** Chained comparisons such as `a < b < c` or `a == b == c` MUST be rejected at parse time `[G]`.

  

`RLS-4.4` **Cast-Then-Suffix Prohibited.** A cast target type in `e as T` MUST NOT be immediately followed by `(`, `[`, `?`, or `.` without parenthesizing `(e as T)` `[G]`.

  

`RLS-4.5` **Struct Literals in Conditions Prohibited.** Unparenthesized struct literals `P { f: e }` MUST NOT appear in the condition or scrutinee of `if`, `while`, `match`, or `for` `[G]`.

  

`RLS-4.6` **Block-Expression Statement Termination.** A block-like expression statement (`{ }`, `if`, `match`, `loop`, `while`, `for`, `unsafe { }`, `const { }`, `async { }`, `do { } finally { }`) terminates at its closing `}` without `;` UNLESS immediately followed by `.` or `?` `[G]`.

  

`RLS-4.7` **Closure Block-Body Requirement.** Any closure carrying a return type `-> T` or any contract clause MUST have a `{ ... }` block body `[G]`.

  

`RLS-4.8` **Modifier Sequence and Predicate Termination.** Item modifiers parse in the fixed order `['final'] ['const' (ahead: async|unsafe|extern|fn)] ['async'] ['unsafe'] ['safe' (ahead: fn|static) | 'asm' (ahead: fn)]`, with per-declaration legality checked after parsing `[G]`. A `where` predicate list terminates at `{`, `;`, `=`, or the start of a contract clause `[G]`.

  

`RLS-4.9` **Where-Predicate and Path Forms.** `where` predicates accept `'logic' IDENT`, `IDENT '>=' expr`, and `['for' '<' lifetimes '>'] (LIFETIME | type) ':' bounds` `[G]`. Paths allow optional leading `::`, qualified `<T as Trait>::Name`, `Fn(A, B) -> C` sugar, and level-bearing `Fn<m>(u8)`; in type position generic arguments follow a segment directly (`Vec<u8>`), and in expression position after `::` (`Vec::<u8>::new`) `[G]`.

  

`RLS-4.10` **Known Verified-Parser Specification Bugs (Commit** **`3237c14`****).** Three valid-looking inputs are rejected by the formally verified parser due to specification gaps in `Grammar/*.antt` (reported 2026-12-19 by Modestas Valauskas, GitHub Issue `#53`) `[E]`:

  

1. **Hint attribute before char/string/byte literal**: `#[allow(unreachable_patterns)] 'a' => 1` in a `match` arm is falsely rejected because the hint stray-token check inspects the token after `]` and rejects string, char, and byte literals (`#[allow(...)] 1 => 1` is accepted) `[E]`.
    
2. **Trait supertrait named like a contextual clause keyword**: `trait Shown: spec {}` (or `always`, `canceled`, `panics_only_if`, `total_if`) is falsely rejected because bound-list parsing stops at `<clause_word> '{'` even in trait headers (`trait Shown: spec + Sized {}` is accepted) `[E]`.
    
3. **Target clause after** **`impl Trait`** **return type**: `fn f() -> impl Copy for "x86-64-v3" { .. } { 1 }` is falsely rejected because any `for` after a bound list is parsed as a higher-ranked bound `for<...>` rather than checking for `<` (`-> u8 for "x86-64-v3"` and `-> impl Copy ensures { .. }` are accepted) `[E]`.
    

### 4.2 Abstract Syntax Sorts and Node Constructors (`Ast.antt`)

`RLS-4.11` **AST Sort System.** `compiler/syntax/specs/Ast.antt` defines **24** primary sorts plus `many` and `maybe` wrappers: `path`, `segment`, `argument`, `type`, `bound`, `pat`, `field_pat`, `expr`, `field_expr`, `arm`, `parameter`, `clause`, `statement`, `qualifier`, `attribute`, `generic`, `predicate`, `visibility`, `field_def`, `fields`, `variant`, `import`, `declaration`, and `item` `[G]`.

  

`RLS-4.12` **Complete AST Node Constructor Catalogue.** Field lists marked `[G]` are stated verbatim in the seed dossier's `Ast.antt` extract; field lists marked `[I]` are inferred from B5.1–B5.5 grammar productions where `Ast.antt` omitted field names; exact constructor names for the three sorts `qualifier`, `attribute`, and `visibility` are `[?]` `[G][I][?]`:

  

|**Sort**|**Node Constructor**|**Ordered Fields & Provenance**|
|---|---|---|
|`path`|`plain_path`, `qualified_path`|`plain_path(segments)` `[G]`; `qualified_path(ty, trait?, segments)` `[G]`|
|`segment`|`plain_segment`, `fn_segment`, `level_fn_segment`|`plain_segment(name, arguments)` `[G]`; `fn_segment(name, inputs, output?)` `[G]`; `level_fn_segment(name, levels, inputs, output?)` `[G]`|
|`argument`|`type_argument`, `lifetime_argument`, `literal_argument`, `const_argument`, `associated_type`, `generic_associated_type`, `associated_bound`|`type_argument(ty)` `[I]`; `lifetime_argument(lifetime)` `[I]`; `literal_argument(literal)` `[I]`; `const_argument(expr)` `[G]`; `associated_type(name, ty)` `[G]`; `generic_associated_type(left, ty)` `[G]`; `associated_bound(left, bounds)` `[G]`|
|`type`|`named_type`, `never_type`, `inferred_type`, `reference_type`, `pointer_type`, `slice_type`, `array_type`, `tuple_type`, `fn_type`, `dyn_type`, `impl_type`, `macro_type`|`named_type(path)` `[I]`; `never_type()` `[I]`; `inferred_type()` `[I]`; `reference_type(lifetime?, access{is_pinned, is_mutable}, target)` `[G]`; `pointer_type(is_mutable, target)` `[G]`; `slice_type(elem)` `[I]`; `array_type(element, count)` `[G]`; `tuple_type(elems)` `[I]`; `fn_type(lifetimes, is_unsafe, abi?, levels, inputs, output?)` `[G]`; `dyn_type(bounds)` `[G]`; `impl_type(bounds)` `[G]`; `macro_type(path, group)` `[I]`|
|`bound`|`lifetime_bound`, `use_bound`, `trait_bound`|`lifetime_bound(lifetime)` `[I]`; `use_bound(captures)` `[G]`; `trait_bound(is_optional, lifetimes, name)` `[G]`|
|`pat`|`wildcard`, `rest_pattern`, `path_pattern`, `binding`, `at_pattern`, `literal_pattern`, `range_pattern`, `reference_pattern`, `tuple_pattern`, `slice_pattern`, `or_pattern`, `variant_pattern`, `struct_pattern`, `macro_pattern`|`wildcard()` `[I]`; `rest_pattern()` `[I]`; `path_pattern(path)` `[I]`; `binding(by_reference, access, name)` `[G]`; `at_pattern(binding, pat)` `[I]`; `literal_pattern(is_negative, token)` `[G]`; `range_pattern(lo?, hi?, inclusive)` `[I]`; `reference_pattern(is_mut, pat)` `[I]`; `tuple_pattern(pats)` `[I]`; `slice_pattern(pats)` `[I]`; `or_pattern(pats)` `[I]`; `variant_pattern(path, pats)` `[I]`; `struct_pattern(name, fields, has_rest)` `[G]`; `macro_pattern(path, group)` `[I]`|
|`field_pat`|`field_pattern`|`field_pattern(name, value)` `[G]`|
|`expr`|`literal`, `named`, `unary`, `borrow`, `raw_borrow`, `binary`, `range`, `cast`, `call`, `method_call`, `field`, `index`, `try`, `await`, `struct`, `tuple`, `array`, `repeat`, `closure`, `macro`, `ghost_macro`, `let_test`, `return`, `break`, `continue`, `block`, `labeled`, `unsafe`, `const_block`, `async`, `async_closure`, `do_finally`, `if_else`, `match`, `loop`, `while`, `for`|`literal(tok)` `[I]`; `named(path)` `[I]`; `unary(operator, operand)` `[G]`; `borrow(access, place)` `[G]`; `raw_borrow(is_mut, place)` `[I]`; `binary(left, operator, right)` _(incl. assignments)_ `[G]`; `range(lo?, hi?, inclusive)` `[I]`; `cast(expr, ty)` `[I]`; `call(fn, args)` `[I]`; `method_call(recv, name, args)` `[I]`; `field(base, field)` `[I]`; `index(base, idx)` `[I]`; `try(expr)` `[I]`; `await(expr)` `[I]`; `struct(path, fields, base?)` `[I]`; `tuple(exprs)` `[I]`; `array(exprs)` `[I]`; `repeat(val, count)` `[I]`; `closure(is_move, parameters, result?, clauses, body)` `[G]`; `macro(path, group)` `[I]`; `ghost_macro(name, text)` `[G]`; `let_test(pat, expr)` `[I]`; `return(expr?)` `[I]`; `break(label?, expr?)` `[I]`; `continue(label?)` `[I]`; `block(stmts)` `[I]`; `labeled(label, block)` `[I]`; `unsafe(block)` `[I]`; `const_block(block)` `[I]`; `async(is_move, clauses, body)` `[G]`; `async_closure(is_move, params, result?, body)` `[I]`; `do_finally(body, cleanup)` `[G]`; `if_else(cond, then, else?)` `[I]`; `match(scrutinee, arms)` `[I]`; `loop(label?, body)` `[I]`; `while(label?, cond, body)` `[I]`; `for(label?, pat, iter, body)` `[I]`|
|`field_expr`|`field_value`|`field_value(name, value)` `[I]`|
|`arm`|`match_arm`|`match_arm(left, guard?, body)` `[G]`|
|`parameter`|`pattern_parameter`, `receiver`|`pattern_parameter(left, ty?)` `[G]`; `receiver(lifetime?, access, name)` `[G]`|
|`clause`|`contract_clause`|`contract_clause(keyword, has_star, name?, text)` `[G]`|
|`statement`|`evaluate`, `let_statement`, `item_statement`|`evaluate(expr, has_semicolon)` `[G]`; `let_statement(left, ty?, value?, otherwise?)` `[G]`; `item_statement(item)` `[I]`|
|`generic`|`lifetime_parameter`, `type_parameter`, `const_parameter`, `level_parameter`|`lifetime_parameter(..)` `[G]`; `type_parameter(.., default?)` `[G]`; `const_parameter(.., default?)` `[G]`; `level_parameter(..)` `[G]`|
|`predicate`|`level_bound`, `logic_level`, `bounded`|`level_bound(name, least)` `[G]`; `logic_level(name)` `[G]`; `bounded(lifetimes, subject, bounds)` `[G]`|
|`field_def`|`real_field`, `ghost_field`|`real_field(attributes, visibility, is_pinned, name?, ty)` `[G]`; `ghost_field(attributes, visibility, name, ty-text)` `[G]`|
|`fields`|`no_fields`, `tuple_fields`, `named_fields`|`no_fields()` `[G]`; `tuple_fields(fields)` `[I]`; `named_fields(fields)` `[I]`|
|`variant`|`variant_named`|`variant_named(attributes, name, parts, discriminant?)` `[G]`|
|`import`|`import_all`, `import_name`, `import_within`, `import_group`|`import_all()` `[G]`; `import_name(name, alias?)` `[G]`; `import_within(prefix, inner)` `[I]`; `import_group(imports)` `[I]`|
|`declaration`|`impl_item`, `inner_attribute`, `function_item`, `struct_item`, `enum_item`, `trait_item`, `type_alias`, `const_item`, `static_item`, `module_item`, `extern_crate`, `extern_block`, `ghost_item`, `ghost_use`, `use_item`, `macro_rules`, `macro_item`|`impl_item(generics, polarity?, trait?, self_type, name?, predicates, members)` `[G]`; `inner_attribute(attr)` `[I]`; `function_item(abi?, name, generics, parameters, result?, predicates, clauses, body?)` `[G]`; `struct_item(name, generics, fields, predicates)` `[I]`; `enum_item(name, generics, predicates, variants)` `[I]`; `trait_item(name, generics, supertraits, predicates, members)` `[G]`; `type_alias(..)` `[I]`; `const_item(..)` `[I]`; `static_item(..)` `[I]`; `module_item(..)` `[I]`; `extern_crate(..)` `[I]`; `extern_block(..)` `[I]`; `ghost_item(name, ty?, value?)` `[G]`; `ghost_use(text)` `[G]`; `use_item(import)` `[I]`; `macro_rules(name, group)` `[I]`; `macro_item(path, group)` `[I]`|
|`item`|`declared`, `malformed`|`declared(attributes, visibility, modifiers{is_final, is_const, is_async, is_unsafe, word?}, declaration)` `[G]`; `malformed` _(error recovery)_ `[G]`|
|`qualifier`, `attribute`, `visibility`|Constructor names `[?]`|Sorts listed in `Ast.antt`; individual constructor identifiers not in seed `[?]`|

### 4.3 Per-Construct Specifications: Items, Modifiers, Attributes, and Patterns

**Entry RLS-4.13: Function Declaration (****`fn`****) and Modifiers**

  

|**Field**|**Specification**|
|---|---|
|ID|`RLS-4.13`|
|Construct|`function_item` (`fn`) and item modifiers (`final`, `const`, `async`, `unsafe`, `safe`, `asm`)|
|Syntax|`{attribute} visibility modifiers ['extern' STRING] 'fn' IDENT [generics] '(' {hinted_param ','} ')' ['->' type] [predicates] {clause} (';' \| '{' body '}')` `[G]`. Example: `#[total] pub fn max(x: u8, y: u8) -> u8 ensures { result ≡ specs.larger x y } { if x < y { y } else { x } }` `[from-seed]`.|
|Static rules|1. Clauses MUST appear after `where` predicates and before `;` or `{` `[D]`. 2. Function bodies are parsed lazily after file outline parsing (`RLS-4.1`) `[G]`. 3. Modifiers combine in fixed order (`RLS-4.8`); `final` applies to trait methods, `asm` to inline assembly functions, `safe` to `extern` functions/statics `[G][D]`. 4. Beside a macro-generated clause, each parameter MUST be a plain identifier or `_` `[E]`.|
|Dynamic rules|Executes lowered MIR body; contract clauses and `ghost` parameters NEVER execute at runtime `[D]`.|
|Obligations|Generates `needs.NAME-needs {𝓁}` containing goals for `returns`, `returns-clause-NAME`, operators, callee `requires`, loops, `ends`, and `allowed` `[D][E]`.|
|Contract view|Exported in `Rattle.CRATE.contracts`; verified callers observe ONLY the function's contract, NEVER its body `[D][E]`.|
|Differences|Unlike Rust, functions accept AnTT clauses, `<level l>` generics, `asm fn`, and `final` trait methods, and are confined by default `[D]`.|
|Errors|`beside a clause, each parameter must be a name or '_'` `[E]`; `an impl's method takes its ghost, requires and ensures clauses from its trait` `[E]`.|
|Pitfalls|Putting clauses before `where`; putting `requires`/`ensures` on an `impl Trait` method instead of the `trait` `[D][E]`.|
|Provenance|`[G][D][E]`|
|Examples|Positive `[from-seed]`: `#[total] pub fn max(x: u8, y: u8) -> u8 ensures { result ≡ specs.larger x y } { if x < y { y } else { x } }`. Negative `[constructed — untested]`: `fn f<T>(x: T) ensures { ⊤ } where T: Copy { x }` (clause before `where`).|

**Entry RLS-4.14: Struct Declaration (****`struct`****)**

  

|**Field**|**Specification**|
|---|---|
|ID|`RLS-4.14`|
|Construct|`struct_item` (`struct`)|
|Syntax|`{attribute} visibility 'struct' IDENT [generics] ( '(' tuple_fields ')' [predicates] ';' \| [predicates] ( '{' named_fields '}' \| ';' ) )` `[G]`. Example: `#[derive(Drop)] pub struct Even { n: u8, ghost even: { n % 2 ≡ 0 }, }` `[from-seed]`.|
|Static rules|1. Structs are linear by default and MUST NOT exit scope without `Drop` or `Copy` `[D]`. 2. Named structs MAY include `ghost ident: { antt }` invariant fields and `pin ident: type` fields `[G][D]`. 3. If a struct has `impl Model`, all `pub` fields MUST be declared before private fields because MIR orders fields public-first `[D]`. 4. A struct with `impl Owns` MUST NOT declare `ghost` invariant fields `[D]`.|
|Dynamic rules|Only real fields exist in memory; `ghost` fields have zero runtime size `[D]`.|
|Obligations|Construction and mutation of structs with `ghost` fields generate `invariant_of-NAME` goals `[D][E]`.|
|Contract view|Without `Model`/`Owns`, clauses see a record in `Rattle.CRATE.types` with field names (or `field-0`, `field-1` for tuple structs) `[D][E]`.|
|Differences|Linear by default (not affine); supports `ghost` fields and native `pin` fields `[D]`.|
|Errors|`a value that can't be dropped is lost here` when dropping a linear struct `[E]`.|
|Pitfalls|Omitting `#[derive(Drop)]`; declaring a private field before a `pub` field on a modeled struct `[D]`.|
|Provenance|`[G][D][E]`|
|Examples|Positive `[from-seed]`: `#[derive(Drop)] pub struct Countdown { start: Seen<u32>, left: u32, ghost within: { left ≤ start.1 }, }`. Negative `[constructed — untested]`: `struct S { a: u8 } fn f() { let _s = S { a: 1 }; }` (drops linear `S`).|

**Entry RLS-4.15: Enum Declaration (****`enum`****)**

  

|**Field**|**Specification**|
|---|---|
|ID|`RLS-4.15`|
|Construct|`enum_item` (`enum`)|
|Syntax|`{attribute} visibility 'enum' IDENT [generics] [predicates] '{' { {attribute} IDENT fields ['=' expr] ',' } '}'` `[G]`. Example: `#[derive(Clone, Copy)] enum Link { End, Row(u32), }` `[from-external]`.|
|Static rules|1. Linear by default unless `Drop` or `Copy` is derived or implemented `[D]`. 2. `#[repr(C)]` and 128-bit `#[repr(...)]` MUST NOT be used on enums `[D]`. 3. Recursive enums form rings bounded by `limits::MAX_RING_SIZE` (~70 enums of 6 variants) `[D]`.|
|Dynamic rules|Uses rustc-style discriminant tag and niche layouts `[E]`.|
|Obligations|Every `match` arm on a linear enum MUST consume its linear fields, even diverging arms (`Some(_x) => unreachable!()`) `[D][E]`.|
|Contract view|Exposed in `Rattle.CRATE.types` as `m-Enum` (constructors `types.Variant` or `types.m-E.Variant`; in `specs/`: `Error.Invalid`) `[D][E]`.|
|Differences|Linear by default; no `repr(C)` or 128-bit `repr` on enums `[D]`.|
|Errors|`module Rattle.app.types has no E that can be named from here` `[E]`.|
|Pitfalls|Using `Some(_) => unreachable!()` on `Option<Linear>`; writing unqualified variant names in clause patterns (`RLS-15.13`) `[D][E]`.|
|Provenance|`[G][D][E]`|
|Examples|Positive `[from-external]`: `#[derive(Clone, Copy)] enum Link { End, Row(u32), }`. Negative `[constructed — untested]`: `#[repr(C)] enum E { A, B }` (unsupported enum `repr`).|

**Entry RLS-4.16: Trait (****`trait`****) and Implementation (****`impl`****) Declarations**

  

|**Field**|**Specification**|
|---|---|
|ID|`RLS-4.16`|
|Construct|`trait_item` (`trait`) and `impl_item` (`impl`)|
|Syntax|`'trait' IDENT [generics] [':' bounds] [predicates] '{' {item} '}'` and `'impl' [generics] ['!' \| '?'] [path 'for'] type ['as' IDENT] [predicates] '{' {item} '}'` `[G]`. Example: `impl Ord for Point as ByX { ... }` `[from-seed]`.|
|Static rules|1. A trait MAY declare `ghost name: { Type };` members and `final fn` methods `[G][D]`. 2. An `impl Trait for T` MUST NOT add `ghost` params, `requires`, or `ensures` to trait methods; those MUST live on the `trait` `[D][E]`. 3. An `impl` MAY refine termination (`total_if`) and define `ghost name = { expr };` `[D]`. 4. `as Name` defines a **named impl** (`RLS-9.6`); grammar accepts `!` and `?` polarities subject to semantic checks `[G][D]`.|
|Dynamic rules|Dispatches statically or via Swift-style runtime witness tables `[D][E]`.|
|Obligations|Handwritten `PartialEq`/`Ord` impls MUST prove trait laws in `specs/Impls.antt` and `proofs/Impls.antt` `[D][E]`.|
|Contract view|Trait bounds appear as `T-Shape`, `Self-Shape`, `T-Shape-2`, `dyn-Shape`; trait constants as `T-Bounded.MAX` `[D]`.|
|Differences|Named impls (`as Name`), `ghost` trait members, `final` methods, mandatory algebraic laws on `PartialEq`/`Ord` `[D]`.|
|Errors|`an impl's method takes its ghost, requires and ensures clauses from its trait`; `this impl owes PartialEq's laws` `[E]`.|
|Pitfalls|Writing `trait T: spec {}` (hits Parser Bug #2, `RLS-4.10`); adding `ensures` to an `impl` method `[D][E]`.|
|Provenance|`[G][D][E]`|
|Examples|Positive `[from-seed]`: `pub trait Score { ghost value: { Self → ℕ }; fn score(&self) -> u8 ensures { result ≡ value self.now }; }`. Negative `[from-external]`: `trait Shown: spec {}` (Parser Bug #2).|

**Entry RLS-4.17: Type Aliases (****`type`****), Constants (****`const`****), and Statics (****`static`****)**

  

|**Field**|**Specification**|
|---|---|
|ID|`RLS-4.17`|
|Construct|`type_alias` (`type`), `const_item` (`const`), `static_item` (`static`)|
|Syntax|`'type' IDENT [generics] [':' bounds] [predicates] ['=' type] [predicates] ';'` ; `'const' (IDENT \| '_') ':' type ['=' expr] ';'` ; `'static' ['mut'] (IDENT \| '_') ':' type ['=' expr] ';'` `[G]`. Example: `const BLOCK: usize = 32;` `[from-external]`.|
|Static rules|1. `static mut` parses syntactically but MUST be rejected as unsupported `[G][D]`. 2. Statics or constants invoking library code (`AtomicUsize::new(0)`, `size_of`, cross-crate `const fn`) REQUIRE `const_eval = True` in `BUILD.bazel` `[D][E]`. 3. In the Rust dialect, trait `const N: usize;` desugars to `fn N() -> usize;` (`constants_as_methods`) `[D]`.|
|Dynamic rules|Constants evaluate at compile time (non-scalar constants as total functions); statics live in static memory initialized before `main` `[D]`.|
|Obligations|Initializer expressions MUST discharge all operator/call proof obligations `[I]` (premise: Rattle verifies all MIR bodies and constants `[D]`).|
|Contract view|Scalar constants (`int`, `bool`, `char`) appear as `types.LIMIT`, `types.window-SIZE`, `types.impl-Window-ALL`; non-scalar constants are total functions ensuring `result ≡ NAME-value`; statics have IDs `types.mod-NAME-id` `[D]`.|
|Differences|No `static mut`; non-scalar constants modeled as total functions; `const_eval = True` required for complex const eval `[D]`.|
|Errors|Build failure when `const_eval = True` is missing for library-calling statics/constants `[D][E]`.|
|Pitfalls|Matching a constant `LIMIT` inside an AnTT pattern (`Some LIMIT` binds a fresh variable; write `result ≡ Some types.LIMIT`) `[D][E]`.|
|Provenance|`[G][D][E][I]`|
|Examples|Positive `[from-external]`: `const BLOCK: usize = 32;`. Negative `[constructed — untested]`: `static mut X: u8 = 0;` (`static mut` unsupported).|

**Entry RLS-4.18: Modules (****`mod`****), Imports (****`use`****), and** **`extern`** **Items**

  

|**Field**|**Specification**|
|---|---|
|ID|`RLS-4.18`|
|Construct|`module_item` (`mod`), `use_item` (`use`), `extern_crate`, `extern_block`|
|Syntax|`'mod' IDENT (';' \| '{' {item} '}')` ; `'use' import ';'` ; `'extern' 'crate' IDENT ['as' IDENT] ';'` ; `'extern' STRING '{' {item} '}'` `[G]`. Example: `use std::marker::Model;` `[from-seed]`.|
|Static rules|1. `mod name;` resolves to `name.rt`, `name.rs`, or `name/mod.rs`; two matches MUST be rejected `[D]`. 2. `extern` blocks MUST NOT contain `static` items; `extern "system"` and `#[link]` are unsupported `[D]`. 3. `#[global_allocator]` inside inline `mod { .. }` is unsupported in the dialect `[E]`.|
|Dynamic rules|`mod`/`use` affect compile-time resolution only; `extern` declares foreign symbols linked into the binary `[D]`.|
|Obligations|Every `extern` function contract becomes an unproved axiom (`RLS-14.6`) `[D][E]`.|
|Contract view|Items in submodule `m` are prefixed `m-` in `Rattle.CRATE.types` and `needs` (`m-E`, `m-f`) `[D][E]`.|
|Differences|`.rt`/`.rs` dual lookup; no `extern` statics or `#[link]`; `extern` contracts are axioms `[D]`.|
|Errors|Ambiguous module error when both `foo.rt` and `foo.rs` exist `[D]`.|
|Pitfalls|Importing a named impl inside a function body (unsupported) `[E]`; writing `extern "Rattle"` inside a function body (unsupported in dialect) `[E]`.|
|Provenance|`[G][D][E]`|
|Examples|Positive `[from-seed]`: `use std::marker::Model;`. Negative `[constructed — untested]`: `extern "C" { static ERRNO: i32; }` (statics in `extern` blocks unsupported).|

**Entry RLS-4.19: Ghost Imports (****`ghost { ... };`****) and Ghost Items (****`ghost name ...;`****)**

  

|**Field**|**Specification**|
|---|---|
|ID|`RLS-4.19`|
|Construct|`ghost_use` and `ghost_item`|
|Syntax|`'ghost' '{' antt '}' ';'` and `'ghost' IDENT [':' '{' antt '}'] ['=' '{' antt '}'] ';'` `[G]`. Example: `ghost { from native.List use get_elem? as item_at };` `[from-seed]`.|
|Static rules|1. Forbidden in `.rs` files `[D]`. 2. Each `ghost { ... };` block MUST hold exactly one AnTT import (`from M use ...` or `use Path as alias`) with whole paths only (NO `*` globs, NO nested groups) `[D]`. 3. MUST NOT shadow any name already in scope (including `RattleGenerated.Prelude`) `[D]`. 4. MUST NOT import names colliding with library names (`text`, `native`, `std`) without renaming via `as`, and MUST NOT bind `result`, `self`, `Self`, or `io` `[D][E]`. 5. Imported names MUST be a single word or symbols only `[D]`.|
|Dynamic rules|Completely erased before code generation `[D]`.|
|Obligations|Elaborated and type-checked by AnTT `[D]`.|
|Contract view|Brings AnTT symbols into clause scope or defines trait/type/model ghost members (`Value`, `decode`, `definition`, `facts`, `allows`, `is_elastic`, `keeps_invariants`, `reads_ends`, `is_clone`) `[D][E]`.|
|Differences|No equivalent in Rust `[D]`.|
|Errors|`ghost` blocks refuse library re-export shortcuts like `Rattle.core.specs.utf8` `[E]`.|
|Pitfalls|Writing `ghost { from std.List use * };` (globs are legal in `specs/Lib.antt` but forbidden in `.rt` ghost blocks) `[D][E]`.|
|Provenance|`[G][D][E]`|
|Examples|Positive `[from-seed]`: `ghost Value = { ℕ };`. Negative `[constructed — untested]`: `ghost { from std.List use * };` (glob forbidden).|

**Entry RLS-4.20: Declarative Macros (****`macro_rules!`****) and Macro Items**

  

|**Field**|**Specification**|
|---|---|
|ID|`RLS-4.20` — `PROVISIONAL` (for contracts in macros)|
|Construct|`macro_rules` and `macro_item`|
|Syntax|`'macro_rules' '!' IDENT delim_group` and `path '!' delim_group [';']` `[G]`. Example: `counters! { next_small: u8, 255; }` `[from-seed]`.|
|Static rules|1. Declarative `macro_rules!` only; procedural macros are unsupported `[D]`. 2. Macros generating contracts MUST satisfy all 8 prohibitions in `RLS-20.3` `[D][E]`. 3. Macros inherit dialect settings from their calling module `[D]`.|
|Dynamic rules|Expanded during frontend macro expansion before type checking and MIR lowering `[E]`.|
|Obligations|Generated items/clauses are verified identically to hand-written source `[D]`.|
|Contract view|Substituted `$name` metavariables bind as AnTT `let` variables (`RLS-20.2`) `[D]`.|
|Differences|Supports emitting AnTT contracts/ghosts (with restrictions); no proc macros `[D]`.|
|Errors|`beside a clause, each parameter must be a name or '_'` `[E]`.|
|Pitfalls|Passing a suffixed literal (`255u8`) or signed literal (`-1`) into an AnTT contract macro argument (`RLS-20.2`) `[E]`.|
|Provenance|`[G][D][E]`|
|Examples|Positive `[from-seed]`: `counters! { next_small: u8, 255; next_large: u16, 65535; }`. Negative `[constructed — untested]`: `counters! { bad: u8, 255u8; }` (suffix disallowed in AnTT macro arg).|

**Entry RLS-4.21: Attributes (****`#[...]`****,** **`#![...]`****, Hints) and Visibility**

  

|**Field**|**Specification**|
|---|---|
|ID|`RLS-4.21`|
|Construct|`attribute` (outer `#[...]`, inner `#![...]`, hint attributes) and `visibility`|
|Syntax|`'#' ['!'] '[' (IDENT \| 'unsafe' \| IDENT '::' IDENT) ['=' expr \| '(' {expr ','} ')'] ']'` ; `visibility := ε \| 'pub' ['(' ('crate' \| 'self' \| 'super' \| 'in' path) ')']` `[G]`. Example: `#![targets("x86_64-linux")]` `[from-seed]`.|
|Static rules|1. Inner `#![...]` attributes appear at item start inside crates/modules; outer `#[...]` attributes prefix items, fields, variants, generic params, statements, parameters, match arms, and closures `[G]`. 2. Hint attributes (e.g., `#[allow(...)]`) are semantically dropped after stray-token checking, subject to Parser Bug #1 (`RLS-4.10`) `[E]`. 3. Lints (`allow`, `deny`) are erased; `cfg`/`cfg_attr` work only in `.rs` except `cfg(test)` in `.rt` `[D]`.|
|Dynamic rules|Compile-time directives only; zero runtime representation `[I]` (premise: frontend attributes `[D]`).|
|Obligations|Contract marks (`#[total]`, `#[never_panics]`, etc.) directly determine proof obligations (`RLS-15.9`) `[D]`.|
|Contract view|Attributes control totality, panic allowances, `*_form` desugaring, `#[keyed_by]`, and `#[track_caller]` extra `_` binder `[D]`.|
|Differences|Adds contract marks, `#[dialect]`, `#[targets]`, `#[derive_where]`, `#[keyed_by]`, `#[default_in_dyn]`, `*_form`×8, and `#[macro_derive]` `[D]`.|
|Errors|Parser Bug #1 rejects hints immediately before char/string/byte literal patterns `[E]`.|
|Pitfalls|Putting `#![dialect(Rust)]` or `#[total]` inside a `.rs` file (rejected; rename to `.rt`) `[D]`.|
|Provenance|`[G][D][E][I]`|
|Examples|Positive `[from-seed]`: `#[derive_where(Drop)]`. Negative `[from-external]`: `#[allow(unreachable_patterns)] 'a' => 1` (Parser Bug #1).|

**Entry RLS-4.22: Patterns (****`pat`****)**

  

|**Field**|**Specification**|
|---|---|
|ID|`RLS-4.22`|
|Construct|All 14 pattern forms (`wildcard`, `rest_pattern`, `path_pattern`, `binding`, `at_pattern`, `literal_pattern`, `range_pattern`, `reference_pattern`, `tuple_pattern`, `slice_pattern`, `or_pattern`, `variant_pattern`, `struct_pattern`, `macro_pattern`)|
|Syntax|`['\|'] pat_no_or {'\|' pat_no_or}` where `pat_no_or` covers `_`, `..`, `[ref] [pin] [mut\|const] IDENT ['@' pat]`, `[-] LITERAL`, ranges `a..b`/`a..=b`/`..b`/`a..`, `&[mut] pat`, `(pats)`, `[pats]`, `path[(pats) \| {field_pats}]` (struct field names may be numbers) `[G]`. Example: `let [first, .., last] = all;` `[from-external]`.|
|Static rules|1. In Rattle code, a lone identifier binds a variable unless it resolves to an item; **inside an AnTT clause pattern, a lone name ALWAYS binds a fresh variable** (`RLS-15.13`) `[G][D]`. 2. `_` drops the matched field (requires `Drop`); naming all fields of a linear struct consumes it `[D]`.|
|Dynamic rules|Compiles to nested switch decision trees (Maranget ML 2008) `[E]`.|
|Obligations|Array patterns generate NO bounds goals, except `as_array-rest-allowed` when a `#[never_panics]` function binds `rest @ ..` `[E]`.|
|Contract view|Match arms introduce `known.in-Variant` (fields + `.is`) `[E]`.|
|Differences|Supports `pin` binding modifier; linear consumption rules on `_`; strict separation from AnTT pattern semantics `[G][D]`.|
|Errors|`a value that can't be dropped is lost here` when `_` matches a linear value `[E]`.|
|Pitfalls|Using `Some(_)` instead of `Some(_x)` in diverging arms on linear enums `[D][E]`.|
|Provenance|`[G][D][E]`|
|Examples|Positive `[from-external]`: `let [first, .., last] = all;`. Negative `[from-external]`: `Some(_) => unreachable!()` on linear inner value.|

## 5. Name Resolution, Modules, Crates, and Targets

`RLS-5.1` **Crate Roots and Module File Lookup.** A binary crate root is `src/main.rt` (or `src/main.rs`) and a library crate root is `src/lib.rt` (or `src/lib.rs`) `[D][E]`. A declaration `mod name;` searches for `name.rt`, `name.rs`, or `name/mod.rs`; if more than one candidate exists, the compiler MUST reject the crate `[D]`.

  

`RLS-5.2` **Crate Name Rules.** The crate name is the Bazel target name up to the first `.` (e.g., target `app.o3` has crate name `app`) `[D]`. A crate name MUST be a valid identifier, MUST NOT be a keyword, MUST NOT be one of `alloc`, `os`, `access`, `heap`, or `global`, and MUST NOT collide with another crate in the same program `[D][E]`.

  

`RLS-5.3` **Visibility and Privacy.** Visibility defaults to module-private and accepts `pub`, `pub(crate)`, `pub(self)`, `pub(super)`, and `pub(in path)` `[G]`. Plain Rattle enforces privacy across public interfaces (relaxed only in the Rust dialect via `private_in_interfaces`) `[D]`. If a trait is private, another crate's function referencing a type carrying that trait cannot be proved `[E]`.

  

`RLS-5.4` **`use`** **Trees,** **`extern crate`****, and Named Impl Imports.** `use` trees support `*`, `{ ... }`, leading `::`, path nesting, and `as ident` / `as _` `[G]`. `extern crate name [as ident];` is supported `[G]`. When a crate root is `.rs`, `core` and `alloc` resolve to `std` `[D]`. Importing a named impl inside a function body, or naming the default impl in a module that overrides it, is NOT supported `[E]`.

  

`RLS-5.5` **Preludes.** Rattle code receives the `core`/`std` prelude (`core/src/prelude.rt`, bringing `Vec`, `Box`, `Option`, `Result`, etc. when `std` is in `deps`) `[D][E]`. Contract clauses in `.rt` files automatically bring `RattleGenerated.Prelude`, `specs`, `types`, and `contracts` into scope (`RLS-15.12`) `[D]`.

  

`RLS-5.6` **Target Architecture Attribute (****`#![targets(...)]`****).** Crates SHOULD declare `#![targets("x86_64-linux")]` at the top of the root `.rt` file `[D][E]`. Without it, proofs MUST hold for 32-bit `usize` as well as 64-bit `usize` (`2 ^ 32 ≤ address_space target`), creating extra width proof obligations on `usize` casts and arithmetic `[D][E]`.

  

## 6. Types

`RLS-6.1` **All Types Are Sized.** Every Rattle type has a runtime or witness-passed size: `str`, `[T]`, and `dyn Trait` are **NOT** types `[D][E]`. `&[T]`, `&str`, and `Box<dyn Trait>` are two-word library structs exposed via `*_form` attributes (`RLS-6.9`) `[D][E]`.

  

### 6.1 Per-Construct Specifications: Type Forms

**Entry RLS-6.2: Integer Types (****`u8`****–****`u128`****,** **`usize`****,** **`i8`****–****`i128`****,** **`isize`****)**

  

|**Field**|**Specification**|
|---|---|
|ID|`RLS-6.2`|
|Construct|Primitive unsigned and signed integer types|
|Syntax|`named_type` (`u8` \| `u16` \| `u32` \| `u64` \| `u128` \| `usize` \| `i8` \| `i16` \| `i32` \| `i64` \| `i128` \| `isize`) `[G][D]`.|
|Static rules|1. All integer types implement `Copy` and `Drop` `[I]` (premise: scalar primitives are `Copy` `[D]`). 2. Unconstrained integer literals default to `i32` `[E]`. 3. `usize`/`isize` width equals `usize_bits` of `ThisTarget` (64-bit under `#![targets("x86_64-linux")]`; otherwise 32-bit must also verify) `[D]`.|
|Dynamic rules|Two's-complement machine arithmetic with NO runtime overflow checks in plain Rattle; aborts on overflow in Rust dialect `[D]`.|
|Obligations|Operators generate overflow, non-zero divisor, shift-width, and cast-fit goals (`RLS-10.2`–`RLS-10.6`) `[D]`.|
|Contract view|Unsigned → native `ℕ` (`Prim.Native.Nat`, saturating `-` at 0); Signed → `ℤ` (`RattleIntegers.Integer`: `pos`, `negsuc`, `+ℤ`, `-ℤ`, `*ℤ`, `<ℤ`, `≤ℤ`) `[D][E]`.|
|Differences|Plain Rattle requires compile-time overflow proofs; clauses separate `ℕ` and `ℤ` operators `[D][E]`.|
|Errors|`expected type ℕ, but this has type ℤ` `[E]`.|
|Pitfalls|Writing `x < 100` for `i32` (must write `x <ℤ pos 100`); writing `-5` instead of `pos 0 -ℤ pos 5`; leaving `let mut i = 0;` untyped so it infers `i32` `[D][E]`.|
|Provenance|`[G][D][E][I]`|
|Examples|Positive `[from-seed]`: `x <ℤ pos 100`. Negative `[constructed — untested]`: `fn f(x: i32) requires { x < 100 } {}` (`ℕ` `<` applied to `ℤ`).|

**Entry RLS-6.3: Floating-Point Types (****`f32`****,** **`f64`****) and** **`std::num::MaybeNan<T>`**

  

|**Field**|**Specification**|
|---|---|
|ID|`RLS-6.3`|
|Construct|`f32`, `f64`, and `std::num::MaybeNan<T>`|
|Syntax|`f32` \| `f64` \| `MaybeNan<f32>` \| `MaybeNan<f64>` `[D]`. Example: `MaybeNan::<f32>::new(1.0)` `[from-seed]`.|
|Static rules|1. Construct via `MaybeNan::new(x)` for `f64` and `MaybeNan::<f32>::new(x)` for `f32` `[D]`. 2. Unsuffixed float literals coerce to `MaybeNan` on the right (`m * 2.0` works; `2.0 * m` does NOT) `[D]`. 3. Only plain operators and `f64::sqrt` rule out NaN; `mul_add`, `hypot`, iterator `sum`, and generic `Add` can still produce NaN `[D]`.|
|Dynamic rules|IEEE 754-2019 semantics with nondeterministic NaN payload bits `[E]`.|
|Obligations|Plain `f32`/`f64` arithmetic operators and `f64::sqrt` generate non-NaN goals (`not_nan_mul-result`, etc.); `MaybeNan` and `Simd` generate NO NaN goals `[D][E]`.|
|Contract view|Modeled as `Float`; default tactic `auto` does NOT know float arithmetic (even `a * 2.0`) `[D]`.|
|Differences|Rust allows NaN silently on all float operators; plain Rattle requires non-NaN proofs unless using `MaybeNan` or `Simd` `[D]`.|
|Errors|Open `not_nan_mul-result` when multiplying unconstrained `f64` `[E]`.|
|Pitfalls|Relying on `auto`/`omega` for float proofs; writing `2.0 * m` instead of `m * 2.0` `[D]`.|
|Provenance|`[D][E]`|
|Examples|Positive `[constructed — untested]`: `fn scale(m: MaybeNan<f64>) -> MaybeNan<f64> { m * 2.0 }`. Negative `[constructed — untested]`: `fn bad(m: MaybeNan<f64>) -> MaybeNan<f64> { 2.0 * m }`.|

**Entry RLS-6.4: Boolean (****`bool`****) and Character (****`char`****)**

  

|**Field**|**Specification**|
|---|---|
|ID|`RLS-6.4`|
|Construct|`bool` and `char`|
|Syntax|`bool` \| `char` `[G][D]`.|
|Static rules|1. Both implement `Copy` `[I]` (premise: scalar primitives `[D]`). 2. `char` represents a Unicode scalar value `[I]`.|
|Dynamic rules|`bool` stores 0 or 1 `[E]`; `char` stores a 32-bit scalar `[I]`.|
|Obligations|Slicing `&str` requires UTF-8 char boundaries (`specs.str.IsBoundary`) `[D][E]`.|
|Contract view|`bool` → data type `Bool` (NOT a proposition: write `b ≡ true`, `result ≡ ltb a 3`); `char` → `ℕ` `[D][E]`.|
|Differences|Clauses cannot use a `bool` expression directly as a logical formula `[D][E]`.|
|Errors|`expected type Type ?ℓ0, but this has type Bool`; `expected type Bool, but this has type Type 0` `[E]`.|
|Pitfalls|Writing `requires { flag }` instead of `requires { flag ≡ true }` `[E]`.|
|Provenance|`[G][D][E][I]`|
|Examples|Positive `[from-seed]`: `total_if { forever ≡ false }`. Negative `[constructed — untested]`: `fn f(b: bool) requires { b } {}`.|

**Entry RLS-6.5: Reference Types (****`&`****,** **`&mut`****,** **`&pin mut`****,** **`&pin const`****)**

  

|**Field**|**Specification**|
|---|---|
|ID|`RLS-6.5`|
|Construct|`reference_type`|
|Syntax|`'&' [LIFETIME] ['pin'] ['mut' \| 'const'] type` `[G]`. Example: `&'a pin mut T`, `&mut [u8]` `[from-seed]`.|
|Static rules|1. After `&`, `pin` MUST be followed by `mut` or `const` (`&pin T` is a syntax error) `[G]`. 2. Every reference type implements `Drop` `[D]`. 3. `Pin<&mut T>` aliases `&pin mut T`; `Pin<Box<T>>` aliases `PinBox<T>` `[D]`.|
|Dynamic rules|Non-null aligned pointer (or two-word struct for slice/str/dyn forms) `[D]`.|
|Obligations|Borrow checker supplies loan facts proved sound in AnTT; `&mut` borrows track prophecy `.new` values `[D][E]`.|
|Contract view|`x: &T` → `RefValue` read via `x.now` (omitting `.now` in measures); `x: &mut T` → `x.old` (entry/current) and `x.new` (borrow end; for `&mut [T]`, lengths agree) `[D][E]`.|
|Differences|Built-in `&pin mut` and `&pin const` reference kinds; RustHornBelt prophecy `.old`/`.new` contract model `[D][E]`.|
|Errors|`computed as far as they go, the two types are List ... (expected) and RefValue (List ℕ) (found)` when omitting `.now` `[E]`.|
|Pitfalls|Omitting `.now` on `&T` in clauses/invariants, or keeping `.now` inside a termination measure `[D][E]`.|
|Provenance|`[G][D][E]`|
|Examples|Positive `[from-seed]`: `pub fn push(&mut self, value: T) ensures { self.new ≡ self.old ++ [ value ] }`. Negative `[constructed — untested]`: `fn f(x: &pin u8) {}`.|

**Entry RLS-6.6: Raw Pointer Types (****`*const T`****,** **`*mut T`****)**

  

|**Field**|**Specification**|
|---|---|
|ID|`RLS-6.6`|
|Construct|`pointer_type`|
|Syntax|`'*' ('const' \| 'mut') type` `[G]`.|
|Static rules|1. Construction (`&raw const`, `&raw mut`, `.as_ptr()`) is safe; dereference `*p` and pointer arithmetic require `unsafe` `[G][D]`. 2. Raw pointers are `Copy` `[I]`.|
|Dynamic rules|Address paired with MiniRust/VIP exposed provenance `[E]`.|
|Obligations|Dereferencing raw pointers requires handwritten AnTT separation-logic proofs (`BY_HAND.md`) `[D][E]`.|
|Contract view|`Pointer` values in separation logic; a foreign function taking `*mut T` without `requires*` asserts it touches NO memory at that pointer `[E]`.|
|Differences|Raw pointer dereferences are formally verified in separation logic rather than left unchecked `[D][E]`.|
|Errors|Automatic tactic `auto` cannot discharge raw pointer separation-logic goals `[D]`.|
|Pitfalls|Using raw pointers where safe indices, `split_at_mut`, `Simd`, or `Slot<T>` avoid hand proofs `[D][E]`.|
|Provenance|`[G][D][E][I]`|
|Examples|Positive `[from-seed]`: `unsafe { &*self.buffer.as_ptr().add(index) }`. Negative `[constructed — untested]`: `fn bad(p: *const u8) -> u8 { *p }`.|

**Entry RLS-6.7: Arrays (****`[T; N]`****), Slices (****`&[T]`****), and Tuples (****`()`****,** **`(A, B, ...)`****)**

  

|**Field**|**Specification**|
|---|---|
|ID|`RLS-6.7`|
|Construct|`array_type`, `slice_type`, `tuple_type`|
|Syntax|`'[' type ';' expr ']'` \| `'[' type ']'` \| `'(' ')'` \| `'(' {type ','} ')'` `[G]`.|
|Static rules|1. Tuples and parameter lists MAY have arbitrary length `[D]`. 2. Every 16 tuple fields count as 1 level toward `max_type_depth` (default 128) `[D]`. 3. Bare `[T]` is NOT a sized type; `&[T]`/`&mut [T]` use `#[slice_form(...)]` `[D]`.|
|Dynamic rules|Contiguous storage; indexing has NO runtime bounds check in plain Rattle `[D]`.|
|Obligations|Non-literal indexing generates `in_bounds`/`index-requires` goals (`RLS-10.5`) `[D][E]`.|
|Contract view|`[T; N]` and `&[T]` → `List T`; tuples → flat `A × B × C` with `.0`..`.11` projections (for 2–12 fields) `[D]`.|
|Differences|Zero runtime bounds checks in plain Rattle; flat 0-indexed tuples in AnTT `[D]`.|
|Errors|`type_overflow` runtime `SIGTRAP` if nested tuple depth exceeds limit `[D][E]`.|
|Pitfalls|Writing `t.1` for the first element of a tuple in AnTT (first element is `t.0`) `[D][E]`.|
|Provenance|`[G][D][E]`|
|Examples|Positive `[from-external]`: `fn ends(all: [u8; 3]) -> u8 { let [first, .., last] = all; first & last }`. Negative `[constructed — untested]`: `fn f(x: [u8]) {}`.|

**Entry RLS-6.8: Function Pointers, Closures,** **`dyn`****,** **`impl Trait`****,** **`!`****, and** **`_`**

  

|**Field**|**Specification**|
|---|---|
|ID|`RLS-6.8`|
|Construct|`fn_type`, `dyn_type`, `impl_type`, `never_type`, `inferred_type`|
|Syntax|`['for' '<' lifetimes '>'] ['unsafe'] ['extern' STRING] 'fn' ['<' levels '>'] '(' {[IDENT ':'] type ','} ')' ['->' type]` \| `'dyn' bounds` \| `'impl' bounds` \| `'!'` \| `'_'` `[G]`.|
|Static rules|1. A `dyn` lists at most **16** traits including `Drop` `[D]`. 2. Bare `dyn Trait` is NOT a sized type; `Box<dyn Trait + Drop>` / `&dyn Trait` uses `#[dyn_form(...)]` `[D]`. 3. Closures and `dyn` are linear by default (add `+ Drop` if dropped) `[D][E]`. 4. `Fn` bounds and fn pointers require proving `requires` unless bounded `+ Unconditional` `[D]`. 5. `impl Trait` return types on `pin`-parameter functions REQUIRE `use<>` `[D]`. 6. A `dyn` cannot hide a named impl, and a call through `dyn for<..>` cannot name a type left open by `dyn` `[E]`.|
|Dynamic rules|`dyn` uses two-word fat pointer (data + vtable); `!` is uninhabited `[D]`.|
|Obligations|`dyn` calls in `#[total]`/`#[never_panics]` code generate `CallsEnd`, `CallsNeverPanic`, `DropEnds`, `DropNeverPanics`; total fn pointers use `step-fn-is_total`/`the-fn-is_total` `[D][E]`.|
|Contract view|`dyn` loses totality and trait ghost members (unless handled specially); upcasting to `Fn` or ghost-member traits requires `Unconditional` on both `dyn`s `[E]`.|
|Differences|Level-polymorphic `fn<m>(...)`; linear `dyn`/`impl Fn`; `Unconditional` bound; 16-trait cap `[G][D]`.|
|Errors|`a value that can't be dropped is lost here`; `no proof can be generated yet for a dyn whose ghost members nothing gives` `[E]`.|
|Pitfalls|Omitting `+ Drop` on `Box<dyn S>` or `impl Fn(...)`; using `dyn` in `#[total]` code instead of generics or enums `[D][E]`.|
|Provenance|`[G][D][E]`|
|Examples|Positive `[from-external]`: `impl Fn(u8) -> u8 + Drop + Unconditional`. Negative `[from-external]`: `Box<dyn S>` exiting scope without `+ Drop`.|

### 6.2 Form Attributes, Limits, Rings, and `Unseen` Types

**Entry RLS-6.9: The** **`*_form`** **Attribute Family**

  

|**Field**|**Specification**|
|---|---|
|ID|`RLS-6.9`|
|Construct|`#[str_form(X)]`, `#[slice_form(X)]`, `#[dyn_form(X)]`, `#[tail_ref_form(X, O)]`, `#[tail_form(X)]`, `#[sized_form(X)]`, `#[ref_form(X)]`, `#[form_in(G, X)]`|
|Syntax|`'#' '[' ('str_form' \| 'slice_form' \| 'dyn_form' \| 'tail_form' \| 'sized_form' \| 'ref_form') '(' path ')' ']'` ; `'#' '[' ('tail_ref_form' \| 'form_in') '(' path ',' path ')' ']'` `[D][I]`.|
|Static rules|1. Enables writing unsized syntax (`G<str>`, `G<[T]>`, `G<dyn Trait>`) mapped onto sized wrapper structs `[D]`. 2. User crates MAY apply `#[dyn_form(X)]`, `#[tail_form(X)]`, and `#[tail_ref_form(X, O)]` to their own types `[D]`.|
|Dynamic rules|Compiles directly to the underlying sized wrapper struct (e.g., two-word fat pointer) `[D]`.|
|Obligations|Inherited from the underlying sized wrapper struct `[I]` (premise: `*_form` is syntax sugar `[D]`).|
|Contract view|Contracts observe the model of the sized form struct (e.g., `RefStr` → `List ℕ`) `[D][E]`.|
|Differences|Replaces Rust's built-in `?Sized` unsized types with explicit sized-struct mappings `[D]`.|
|Errors|Using `str`, `[T]`, or `dyn T` in a wrapper lacking the corresponding `*_form` attribute `[D]`.|
|Pitfalls|Assuming `&P` under `P: ?Sized` in the Rust dialect is always 2 words (it is 1 word even for text `[E]`).|
|Provenance|`[D][E][I]`|
|Examples|Positive `[from-seed]`: `#[dyn_form(X)]`, `#[tail_ref_form(X, O)]`. Negative `[constructed — untested]`: `struct MyBox<T>(*mut T);` used as `MyBox<str>` without form attributes.|

`RLS-6.10` **Type Depth, Size, and Generic Table Limits.** Default maximum type depth is `128` (`--//bazel:max_type_depth` / `--max-type-depth`) `[D]`. Each `impl` behind a bound counts 1 level and each 16 tuple fields count 1 level `[D]`. Oversized, self-containing, or over-deep types instantiated dynamically in generic code are NOT rejected at compile time; they abort at runtime with `SIGTRAP` (`type_overflow`) `[D][E]`. Runtime generic tables reserve 256 MiB of virtual address space by default (`table_space`); exhausting it aborts even verified programs, and an overly low `ulimit -v` kills the process with `SIGSEGV` `[D]`.

  

`RLS-6.11` **Recursive Types ("Rings") and** **`Unseen`** **Types.** Self-recursive and mutually recursive structs/enums recursing through supported containers (`Box`, `Vec`, `Option`, pairs) become **rings** encoded as AnTT mutual `data` blocks with field-order constructors (`make` for structs), generated helper types (`Node-list`, `Node-option`, `Json-Object-pair`), and views (`Node-list-view`/`-back`), capped by `limits::MAX_RING_SIZE` (~70 enums of 6 variants) `[D]`. Types recursing through unsupported containers or references (e.g., `struct Link<T: 'static>(&'static T); struct Chain(Link<Chain>);`, refused with `'recur through \`Link`'`when given a`Model [E]`) become` Unseen`(opaque: equal values imply equal fields, but NOT conversely)`[D]`.

  

## 7. Ownership and Linearity

`RLS-7.1` **Three Ownership Classes.** Every Rattle type belongs to one of three classes `[D][E]`:

  

1. **Linear (default)**: A value MUST be consumed (moved, destructured, or discarded via `unsafe` `mem::forget_linear`) exactly once on every path; letting it exit scope or overwriting it is a compile-time error `[D]`.
    
2. **`Drop`** **(affine)**: Values MAY exit scope, invoking field drops and any user destructor `fn drop(&mut self)` `[D]`.
    
3. **`Copy`**: Values MAY exit scope and MAY be duplicated bitwise by `memcpy`; `Copy` types MUST NOT have a destructor `[D]`.
    

`RLS-7.2` **Generic Parameters Are Linear by Default.** In `fn f<T>(x: T)`, `T` does NOT implement `Drop`; generic code that drops `T` MUST require `T: Drop` (except in the Rust dialect, where `implicit_drop` adds `Drop` implicitly) `[D]`.

  

`RLS-7.3` **Deriving** **`Drop`****.** `#[derive(Drop)]` requires `Drop` on **every** type parameter of the type, including parameters appearing solely in `PhantomData<T>` `[D]`. `#[derive_where(Drop)]` derives `Drop` without adding automatic `Drop` bounds on type parameters `[D]`. A type with any linear field MUST NOT implement `Drop` `[D]`.

  

`RLS-7.4` **Custom Destructors, Field Moves, and Recursive Drops.** Writing `impl Drop for T { fn drop(&mut self); }` (bodyless semicolon form) drops all fields and makes `T` non-`Copy` `[D]`. Code MUST NOT move a field out of a type with a custom destructor (use `mem::take`, `Option::take`, or `ManuallyDrop`) `[D]`. A recursive type's derived `Drop` is `#[total]` ONLY if the type or crate is `#[total]` AND `proofs/Invariants.antt` provides `NAME-impl-Drop-drop-size`; types recursing through `Vec<Self>` do NOT receive an automatic total drop and MUST use `#[derive(Drop)] #[partial] #[never_panics]` `[D][E]`.

  

`RLS-7.5` **Consuming Linear Values.** Destructuring a linear struct via a pattern naming every field consumes it (`_` fields are dropped and require `Drop`) `[D]`. A `match` consumes a linear enum ONLY if **every** arm consumes its linear fields, including diverging arms (`Some(_rest) => unreachable!()`, NOT `Some(_) => unreachable!()`) `[D][E]`. Because `for` drops its iterator, iterate linear items with `while let Some(x) = iter.next()` `[D]`. A linear value MUST NOT remain live across `.await` `[D]`. Containers of linear items can be consumed without dropping elements via `unsafe` `mem::forget_linear` `[D]`.

  

`RLS-7.6` **Memory Leaks.** Linearity prevents accidental scope drops but does NOT rule out leaks: values can still leak through statics, `Rc` cycles, `Slot`, or `ManuallyDrop`, and no contract rules out leaks `[D][E]`.

  

## 8. Borrowing and Pinning

`RLS-8.1` **Polonius Per-Path Loan Tracking.** Rattle's borrow checker follows Polonius (tracking origins, loans, and kills per control-flow path) `[D][E]`. Returning a borrow along one branch of an `if`/`match` does NOT block mutating or reusing the place along other branches `[D][E]`.

  

`RLS-8.2` **Two-Phase Borrows, Reborrows, and Placeholders.** Rattle implements two-phase borrows (Rust RFC 2025 for nested method calls), reborrowing, drop liveness, placeholders, and closure outlives-bound propagation modeled on `rustc` `[E]`. Undocumented borrow-checker corner cases from `compiler/borrowck/README.md` are logged in Chapter 24 (`UNK-10`) `[?]`.

  

`RLS-8.3` **Untrusted Borrow Checker.** The borrow checker is **NOT** trusted; AnTT independently verifies the separation-logic proofs generated from borrow-checker loan outputs `[D][E]`.

  

`RLS-8.4` **Integrated Pinning (****`pin`** **Fields and** **`&pin`** **References).** Pinning follows withoutboats's _Pinned Places_ (2024) `[D][E]`. Struct fields marked `pin` are structurally pinned when the enclosing value is pinned; a type is `Unpin` iff every `pin` field is `Unpin` `[D]`. Pinned locals have distinct type numbers with no movable place, CANNOT be moved by any step, and MUST be dropped before their scope ends `[E]`. `Box::pin`, `as_mut`, `set`, and `pin!` are provided `[D]`. A type's invariant MUST NOT remain broken across `.await` behind a `&mut` reference because the suspended future may be forgotten `[E]`.

  

## 9. Generics and Traits

`RLS-9.1` **Separate Verification and Optional Monomorphization.** Every generic function is verified **once** for all types satisfying its bounds `[D][E]`. At code generation, the compiler MAY emit one shared copy using Swift-style runtime type metadata and witness tables (baseline/shared codegen) OR specialize copies (`quick-specialize` / O3) `[D][E]`.

  

### 9.1 Per-Construct Specifications: Generics, Levels, Bounds, and Trait Modifiers

**Entry RLS-9.2: Lifetime, Type, and Const Generic Parameters**

  

|**Field**|**Specification**|
|---|---|
|ID|`RLS-9.2`|
|Construct|`lifetime_parameter`, `type_parameter`, `const_parameter`|
|Syntax|`LIFETIME [':' bounds]` \| `IDENT [':' bounds] ['=' type]` \| `'const' IDENT ':' type ['=' generic_arg]` `[G]`.|
|Static rules|1. Type parameters are linear by default (`T: Drop` required to drop `T`) `[D]`. 2. Const generic parameters support integers and `bool` `[D]`.|
|Dynamic rules|Type parameters pass runtime layout/witness tables unless specialized; const parameters pass values `[D][E]`.|
|Obligations|Verified polymorphically once; generic `-needs`/`-given` take `(g : _) → ... g` `[D][E]`.|
|Contract view|Const parameters appear directly under their source names (`ℕ`, `ℤ`, `Bool`) `[D]`.|
|Differences|Linear `T` by default; `level` parameters added (`RLS-9.3`) `[D]`.|
|Errors|`expected a type, but f-given {𝓁, ?ℓ0} has type (f-contract {𝓁}).Generics → Type` when omitting `(g : _)` `[E]`.|
|Pitfalls|Forgetting `T: Drop` in generic functions or `(g : _)` in `Invariants.antt` `[D][E]`.|
|Provenance|`[G][D][E]`|
|Examples|Positive `[from-seed]`: `pub struct Stack<T> { slots: [Slot<T>; 8], ... }`. Negative `[constructed — untested]`: `fn drop_it<T>(x: T) {}` (missing `T: Drop`).|

**Entry RLS-9.3: Universe Level Parameters (****`level l`****) and Level Predicates**

  

|**Field**|**Specification**|
|---|---|
|ID|`RLS-9.3`|
|Construct|`level_parameter`, `level_bound`, `logic_level`|
|Syntax|`'level' IDENT` (in `<...>`) ; `'logic' IDENT` \| `IDENT '>=' expr` (in `where`) `[G]`. Example: `fn f<level l>() where l >= 1, logic l` `[from-seed]`.|
|Static rules|1. The logic binds an implicit level `𝓁` (`l` in source); extra levels `<level m>` MAY be bound `[D]`. 2. Paths referencing a level-parameterized item MUST supply ALL level arguments or NONE (`Fn<m>(u8)`, `x.g::<m, _>()`) `[D]`. 3. A function MUST NOT call itself recursively at strictly higher universe levels `[D]`.|
|Dynamic rules|Erased at runtime; zero runtime overhead `[I]` (premise: AnTT universe stratification `[D]`).|
|Obligations|Verified once for all levels; proofs MUST bind level parameters in exact source order (`pub f {m 𝓁} : needs.f-needs {m, 𝓁}`) `[D]`.|
|Contract view|Specs pass levels in braces (`specs.heap.taken {l} ...`, `Unit {0}`); conditions stay at their own levels with no automatic `Lift` `[D][E]`.|
|Differences|Unique to Rattle; absent in Rust `[D]`.|
|Errors|`can't infer a level that is written as a blank`; `expected type Type 0, but this has type Type 𝓁` (insert `Lift ⊤` in `elim` arms) `[E]`.|
|Pitfalls|Passing only a subset of levels in a path; mixing `Type 0` and `Type 𝓁` across `elim` arms `[D][E]`.|
|Provenance|`[G][D][E][I]`|
|Examples|Positive `[from-seed]`: `fn f<level l>() where l >= 1, logic l`. Negative `[constructed — untested]`: `fn bad<level l, level m>() {} fn c<level l>() { bad::<l>(); }`.|

**Entry RLS-9.4: Trait, Lifetime, and Capture Bounds**

  

|**Field**|**Specification**|
|---|---|
|ID|`RLS-9.4`|
|Construct|`lifetime_bound`, `use_bound`, `trait_bound`|
|Syntax|`bounds := bound {'+' bound}` ; `bound := LIFETIME \| 'use' '<' captures '>' \| '(' trait_bound ')' \| trait_bound` ; `trait_bound := ['?'] ['for' '<' lifetimes '>'] path` `[G]`.|
|Static rules|1. Plain Rattle adds NO implicit `Drop` bound and NO implicit `Unconditional` bound on `Fn` traits `[D]`. 2. Associated types, GATs (`type = type`, `type : bounds`), `for<'a>` HRTBs, and `use<...>` capture bounds are supported `[G][D]`. 3. `impl Trait` return types on `pin`-parameter functions REQUIRE `use<>` `[D]`. 4. Naming a bound in generic code is NOT supported; operating over two orders requires two distinct type parameters `[E]`.|
|Dynamic rules|Supplies compile-time or runtime witness records `[D][E]`.|
|Obligations|Each `impl` behind a bound counts 1 level toward `max_type_depth` `[D]`.|
|Contract view|Bound records named `T-Trait`, `Self-Trait`, `T-Trait-2`, `dyn-Trait` `[D]`.|
|Differences|No implicit `Drop`/`Unconditional`; `?Sized` works only in Rust dialect (`unsized_syntax`) `[D]`.|
|Errors|`g-requires : pre self.now arguments` when calling `Fn` bound without `Unconditional` `[E]`.|
|Pitfalls|Assuming `F: Fn(u8)` is callable unconditionally without `+ Unconditional` `[D][E]`.|
|Provenance|`[G][D][E]`|
|Examples|Positive `[from-seed]`: `F: Fn(u8) + Drop + Unconditional`. Negative `[constructed — untested]`: `fn f<F: Fn(u8)>(g: F) { g(1); }` (missing `Unconditional` and `Drop`).|

`RLS-9.5` **Trait Laws and Owed Impl Members.** Handwritten `PartialEq`, `Eq`, `PartialOrd`, `Ord`, or `Hash` impls in plain Rattle MUST provide their spec function in `specs/Impls.antt` (`mod impls`) and prove algebraic laws in `proofs/Impls.antt` (`mod impl_proofs`) `[D][E]`. Derived impls prove their laws automatically from their fields' impls (without bounding associated types like `T::Item`) `[E]`.

  

**Entry RLS-9.6: Named Impls (****`as Name`****) and** **`#[keyed_by(...)]`**

  

|**Field**|**Specification**|
|---|---|
|ID|`RLS-9.6`|
|Construct|Named trait implementation (`impl Trait for T as Name`) and `#[keyed_by(Trait)]`|
|Syntax|`'impl' [generics] path 'for' type 'as' IDENT [predicates] '{' {item} '}'` `[G]` ; `'#' '[' 'keyed_by' '(' path ')' ']'` `[D]`.|
|Static rules|1. Permits multiple distinct trait impls for one `(Trait, Type)` pair `[D]`. 2. Two routes to an impl yield distinct types; declare the strongest bound needed `[E]`. 3. Annotate a `#[keyed_by(...)]` type's named impl at value construction (not after a cast, `match`, or `==`) `[E]`. 4. Lookups on `BTreeMap<ByX, V>` take the default impl unless `ByX` is imported or performed in a key-generic function `[E]`. 5. A `dyn` CANNOT hide a named impl; named impls can give a type two impls of an `unsafe trait` `[E]`.|
|Dynamic rules|Selects the named witness table for dispatch `[I]` (premise: Swift-style witness dispatch `[E]`).|
|Obligations|Proves trait laws and invariants against the named impl's members (`T-Ord.cmp`) `[D]`.|
|Contract view|Impls sharing a name are disambiguated by count (`impl-Name`, `impl-Name-2`); reordering them swaps their members in `specs/Impls.antt` `[E]`.|
|Differences|Rust enforces global coherence (at most one impl per `(Trait, Type)`) `[D]`.|
|Errors|Type mismatch between two routes to the same named impl `[E]`.|
|Pitfalls|Using a named impl with Rust-dialect loose maps/sets (remains memory-safe but can leave keys unordered or duplicated!) `[E]`.|
|Provenance|`[G][D][E][I]`|
|Examples|Positive `[from-seed]`: `impl Ord for Point as ByX`. Negative `[constructed — untested]`: `Box<dyn ByX>` hiding named impl.|

**Entry RLS-9.7:** **`final`** **Trait Methods and** **`#[default_in_dyn]`**

  

|**Field**|**Specification**|
|---|---|
|ID|`RLS-9.7` — `PROVISIONAL` (`#[default_in_dyn]`)|
|Construct|`final fn` trait methods and `#[default_in_dyn]`|
|Syntax|`'final' 'fn' ...` inside `trait` `[G][D]` ; `'#' '[' 'default_in_dyn' ']'` `[D]`.|
|Static rules|1. `final fn` prevents impls from overriding the default method body `[D]`. 2. A default trait body with an allowance MAY call only required methods and earlier defaults `[E]`. 3. `#[default_in_dyn]` supplies default ghost members in every `dyn` (`PROVISIONAL`) `[D]`.|
|Dynamic rules|Executes the trait's fixed default implementation `[D]`.|
|Obligations|`final fn` is verified ONCE on the trait rather than re-verified per `impl` `[D]`.|
|Contract view|Method contract fixed on the trait `[D]`.|
|Differences|Rust has no `final` trait methods `[D]`.|
|Errors|Overriding a `final fn` in an `impl` is rejected `[I]` (premise: `final` prevents override `[D]`).|
|Pitfalls|Omitting `final` on helper trait methods when many impls exist, causing redundant re-verification `[D]`.|
|Provenance|`[G][D][E][I]`|
|Examples|Positive `[constructed — untested]`: `trait S { fn raw(&self) -> u8; final fn is_zero(&self) -> bool { self.raw() == 0 } }`. Negative `[constructed — untested]`: overriding `is_zero` in `impl S for T`.|

`RLS-9.8` **Iterator Overrides and Trait Ghost Parameter Propagation.** Custom `impl Iterator` blocks MAY override ONLY `size_hint`, `nth`, `nth_back`, `count`, and `last` beyond `next` `[D]`. A trait inherits the ghost parameters of types in its method headers and supertraits, and any struct holding `dyn Trait` in a field inherits those ghost parameters `[E]`.

  

## 10. Expressions and Operators with Proof Obligations

`RLS-10.1` **Zero Runtime Checks in Plain Rattle.** In plain Rattle (`.rt` without `#![dialect(Rust)]`), checked operators emit **no runtime checks**; instead, the compiler emits static AnTT proof obligations whose discharge guarantees the machine instruction is safe `[D][E]`.

  

### 10.1 Per-Construct Specifications: Operators and Expressions

**Entry RLS-10.2: Arithmetic Operators (****`+`****,** **`-`****,** **`*`****, Unary** **`-`****,** **`+=`****,** **`-=`****,** **`*=`****)**

  

|**Field**|**Specification**|
|---|---|
|ID|`RLS-10.2`|
|Construct|`binary` (`+`, `-`, `*`, `+=`, `-=`, `*=`) and `unary` (`-`)|
|Syntax|`expr ('+' \| '-' \| '*' \| '+=' \| '-=' \| '*=') expr` \| `'-' expr` `[G]`.|
|Static rules|1. Operands MUST match in numeric type (or implement the `ops` trait) `[I]`. 2. Precedence: unary `-` level 13, `*` level 11, `+`/`-` level 10, compound assignments level 1 `[G]`.|
|Dynamic rules|Executes raw machine arithmetic with NO overflow/NaN check in plain Rattle; aborts on overflow in Rust dialect (`checked_operations`) `[D]`.|
|Obligations|Integers: prove no overflow/underflow (`overflow_add-VAR`, `overflow_sub-VAR`, `overflow_mul-VAR`) `[D][E]`. Floats (`f32`/`f64`): prove result is not NaN (`not_nan_mul-result`, etc.) `[D][E]`.|
|Contract view|Unsigned: `a + b`, `a - b` (saturating at 0 on `ℕ`), `a * b`; Signed: `a +ℤ b`, `a -ℤ b`, `a *ℤ b`; Float: `Float` ops `[D]`.|
|Differences|Plain Rattle proves no-overflow statically rather than wrapping or panicking `[D]`.|
|Errors|Open `overflow_add-*` or `not_nan_mul-result` goal `[E]`.|
|Pitfalls|Adding lengths of two generic `&[T]` slices (`a.len() + b.len()`) fails because `T` may be zero-sized — require `length a.now + length b.now < 2 ^ 32` `[E]`; use `wrapping_add` or `MaybeNan` when wrapping/NaN is wanted `[D]`.|
|Provenance|`[G][D][E][I]`|
|Examples|Positive `[from-seed]`: `pub fn f(count: u8) -> u8 requires { count < 255 } ensures { result ≡ count + 1 } { count + 1 }`. Negative `[constructed — untested]`: `fn f(a: u8, b: u8) -> u8 { a + b }`.|

**Entry RLS-10.3: Division and Remainder (****`/`****,** **`%`****,** **`/=`****,** **`%=`****)**

  

|**Field**|**Specification**|
|---|---|
|ID|`RLS-10.3`|
|Construct|`binary` (`/`, `%`, `/=`, `%=`)|
|Syntax|`expr ('/' \| '%' \| '/=' \| '%=') expr` `[G]`.|
|Static rules|1. Precedence level 11 (`/`, `%`), level 1 (`/=`, `%=`) `[G]`.|
|Dynamic rules|Executes hardware division with NO zero-divisor or overflow check in plain Rattle; aborts in Rust dialect `[D]`.|
|Obligations|1. Prove divisor `b != 0` AND quotient does not overflow (rules out signed `MIN / -1`) `[D]`. 2. Exemption: unsigned division by a nonzero literal (e.g., `a / 2`) generates NO goal `[E]`. 3. Floats: prove result is not NaN `[D]`.|
|Contract view|Unsigned: `a / b`, `a % b` (note AnTT `n / 0 = 0`, though Rattle forbids `b = 0`); Signed: import `signed` ruleset (`Rattle.core.specs.Lemmas.Numbers.Integers.Signed`) `[D][E]`.|
|Differences|Rust checks divisor and `MIN / -1` at runtime; plain Rattle proves both statically `[D]`.|
|Errors|Open signed division goals without `signed` ruleset `[E]`.|
|Pitfalls|Forgetting the `MIN / -1` overflow case on signed integers `[D]`.|
|Provenance|`[G][D][E]`|
|Examples|Positive `[from-seed]`: `let (left, right) = (a / 2, b / 2);` (literal nonzero divisor: zero goals). Negative `[constructed — untested]`: `fn d(a: i8, b: i8) -> i8 requires { b ≢ pos 0 } { a / b }` (misses `-128 / -1`).|

**Entry RLS-10.4: Bitwise Shifts (****`<<`****,** **`>>`****) and Bitwise Logic (****`&`****,** **`|`****,** **`^`****,** **`!`****)**

  

|**Field**|**Specification**|
|---|---|
|ID|`RLS-10.4`|
|Construct|`binary` (`<<`, `>>`, `&`, `\|`, `^`, compound assignments) and `unary` (`!`)|
|Syntax|`expr ('<<' \| '>>' \| '&' \| '\|' \| '^' \| '<<=' \| '>>=' \| '&=' \| '\|=' \| '^=') expr` \| `'!' expr` `[G]`.|
|Static rules|1. Precedence: `!` level 13, `<<`/`>>` level 9, `&` level 8, `^` level 7, `\|` level 6 `[G]`.|
|Dynamic rules|Executes raw shift/bitwise instruction with NO runtime shift-count mask in plain Rattle `[D]`.|
|Obligations|1. `a << n`, `a >> n`: prove `0 <= n < bits(a)` (`overflow_shr-*`, `overflow_shl-*`) `[D][E]`. 2. Exemption: literal shift strictly below a fixed integer width generates NO goal `[E]`. 3. `&`, `\|`, `^`, `!` generate NO overflow goals `[I]`.|
|Contract view|On `u32`: `a & b` → `bit_and a b`; `x << k` → `x * 2 ^ k % 2 ^ 32`; `x >> k` → `x / 2 ^ k`; `!x` → `2 ^ 32 - 1 - x` `[D]`.|
|Differences|Rust masks shifts in release; plain Rattle requires `0 <= n < width` proof `[D]`.|
|Errors|Open `1 << k ≡ 2 ^ k` goal without `with_powers` ruleset `[E]`.|
|Pitfalls|Omitting `with_powers` (`Rattle.core.specs.Lemmas.Auto`) or `digit_laws`/`bit_laws` (`native.Bits`) `[E]`.|
|Provenance|`[G][D][E][I]`|
|Examples|Positive `[from-external]`: `let upper = (product >> 125) as u64;`. Negative `[constructed — untested]`: `fn f(x: u32, k: u32) -> u32 { x << k }`.|

**Entry RLS-10.5: Indexing (****`a[i]`****) and Slicing (****`&a[i..j]`****,** **`&mut a[i..j]`****)**

  

|**Field**|**Specification**|
|---|---|
|ID|`RLS-10.5`|
|Construct|`index`|
|Syntax|`expr '[' expr ']'` `[G]`. Example: `&all[start..end]` `[from-external]`.|
|Static rules|1. Index MUST be `usize` or a `usize` range `[I]`.|
|Dynamic rules|Unchecked memory read/write or slice creation in plain Rattle; aborts in Rust dialect (`&s[i..j]` becomes `s.get(i..j).unwrap()`) `[D]`.|
|Obligations|1. `a[i]`: prove `i < length a` (`in_bounds`/`index-requires`); exempt when `i` is a literal below an array's literal length `[D][E]`. 2. `&a[i..j]`: prove `i ≤ j ≤ length a`, plus UTF-8 char boundaries (`specs.str.IsBoundary`) for `&str` `[D][E]`.|
|Contract view|`xs[i]` introduces `known.element-xs.is : get_elem? xs i ≡ Some v`; writes produce `set xs i v`; `&all[i..j]` ensures `result.now ≡ drop i (take j all.now)` `[D][E]`.|
|Differences|Zero runtime bounds checks in plain Rattle `[D]`.|
|Errors|Open `result ≡ get_or xs.now i 0` without `with_elements` ruleset `[E]`.|
|Pitfalls|Writing `xs[i]` inside an AnTT clause instead of `get_elem? xs i ≡ Some v` or `get_or xs i 0` `[D][E]`.|
|Provenance|`[G][D][E][I]`|
|Examples|Positive `[from-external]`: `fn middle(all: &[u8], start: usize, end: usize) -> &[u8] requires ordered { start ≤ end } requires within { end ≤ length all.now } ensures { result.now ≡ drop start (take end all.now) } { &all[start..end] }`. Negative `[constructed — untested]`: `fn bad(xs: &[u8], i: usize) -> u8 { xs[i] }`.|

**Entry RLS-10.6: Type Casts (****`e as T`****)**

  

|**Field**|**Specification**|
|---|---|
|ID|`RLS-10.6`|
|Construct|`cast`|
|Syntax|`expr 'as' type` `[G]`.|
|Static rules|1. Precedence level 12 `[G]`. 2. Target type `T` MUST NOT be directly followed by `(`, `[`, `?`, or `.` (`RLS-4.4`) `[G]`.|
|Dynamic rules|Executes conversion with NO truncation check in plain Rattle; truncates integers and saturates float→int in Rust dialect (`lossy_casts`) `[D]`.|
|Obligations|Integer casts MUST prove the value fits in `T` (unless `#![targets("x86_64-linux")]`, `usize` may be 32-bit); use `num::casts::FloatCast` for saturating float→int casts `[D]`.|
|Contract view|Preserves mathematical integer value (`ℕ`/`ℤ`); casting an enum discriminant creates `known.match-E` (`value`, `range`, `branch`) `[E][I]`.|
|Differences|Rust `as` truncates silently; plain Rattle requires a lossless fit proof `[D]`.|
|Errors|Open range-fit goal on narrowing or `usize` casts `[D]`.|
|Pitfalls|Writing `x as u64.wrapping_add(1)` instead of `(x as u64).wrapping_add(1)` `[G]`.|
|Provenance|`[G][D][E][I]`|
|Examples|Positive `[from-external]`: `let upper = (product >> 125) as u64;`. Negative `[constructed — untested]`: `fn f(x: u32) -> u8 { x as u8 }`.|

**Entry RLS-10.7: Comparison, Logical, Range, Assignment, Borrow, and Dereference Operators**

  

|**Field**|**Specification**|
|---|---|
|ID|`RLS-10.7`|
|Construct|`binary` (`==`, `!=`, `<`, `<=`, `>`, `>=`, `&&`, `\|`, `=`), `range` (`..`, `..=`), `borrow` (`&`, `&mut`, `&pin mut`, `&pin const`), `raw_borrow` (`&raw const`, `&raw mut`), `unary` (`*`)|
|Syntax|Per `RLS-4.2` `[G]`.|
|Static rules|1. Comparisons MUST NOT chain (`RLS-4.3`) `[G]`. 2. Ranges MUST NOT be followed by assignment `[G]`. 3. `&mut` borrows require disjointness per Polonius (`RLS-8.1`) `[D]`. 4. Dereferencing raw pointers `*p` requires `unsafe` `[D]`.|
|Dynamic rules|`&&` and `\|` short-circuit; `=` moves/assigns and drops overwritten `Drop` place (forbidden if overwritten place holds an unconsumed linear value) `[D][I]`.|
|Obligations|Comparing slices/strings with `==` needs `with_lists` in `default_tactic` `[E]`; dereferencing raw pointers requires hand separation-logic proof `[D]`.|
|Contract view|`&mut` borrow creates `known.borrow-p` and `known.end-p` (`.new`, slice `.length`); tests create `known.if-*` / `known.loop-*-test` `[E]`.|
|Differences|Plain Rattle comparisons require lawful `PartialEq`/`Ord`; `&pin mut`/`&pin const` are built-in borrow forms `[G][D]`.|
|Errors|Parse error on `a < b < c`; linear-overwrite error on reassigning live linear local `[G][D]`.|
|Pitfalls|Overwriting a live linear local variable instead of consuming it first `[D]`.|
|Provenance|`[G][D][E][I]`|
|Examples|Positive `[from-seed]`: `if x < y { y } else { x }`. Negative `[constructed — untested]`: `let b = a < b < c;`.|

**Entry RLS-10.8: Calls, Method Calls, Field Access, and Aggregate Literals**

  

|**Field**|**Specification**|
|---|---|
|ID|`RLS-10.8`|
|Construct|`call`, `method_call`, `field`, `struct`, `tuple`, `array`, `repeat`|
|Syntax|`expr '(' {expr ','} ')'` ; `expr '.' IDENT ['::' '<' args '>'] '(' {expr ','} ')'` ; `expr '.' (IDENT \| NUMBER)` ; `path '{' {field_val ','} ['..' expr] '}'` ; `'(' {expr ','} ')'` ; `'[' {expr ','} ']'` ; `'[' expr ';' expr ']'` `[G]`.|
|Static rules|1. Struct literals are forbidden unparenthesized in `if`/`while`/`match`/`for` conditions (`RLS-4.5`) `[G]`. 2. Method lookup in Rust dialect has known priority gotchas (`RLS-19.5`); use `Trait::method(&v)` when critical `[D]`.|
|Dynamic rules|Evaluates operands and invokes callee or constructs aggregate `[I]`.|
|Obligations|Every call generates `CALL-requires` (plus `-ends` in `#[total]` callers, `-allowed` in `#[never_panics]` callers); struct construction generates `invariant_of-NAME` if the struct has `ghost` fields `[D][E]`.|
|Contract view|Call `let b = g(a)` adds `known.g` or `known.g-b` with `.result` and `.ensures` (`.value` or `.NAME`) `[E]`.|
|Differences|Callee contracts (never bodies) govern callers; ghost args supplied in `Invariants.antt` `[D][E]`.|
|Errors|`CALL-requires` open goal; `record ... has no field` on mis-guessed call step name `[E]`.|
|Pitfalls|Expecting a caller to see inside a callee's body (strengthen callee's `ensures` instead!) `[D][E]`.|
|Provenance|`[G][D][E][I]`|
|Examples|Positive `[from-external]`: `Labeled { label, ..old }`. Negative `[constructed — untested]`: `if S { a: 1 } == s {}`.|

**Entry RLS-10.9: SIMD Types and Operators (****`Simd<T, N>`****,** **`Mask`****)**

  

|**Field**|**Specification**|
|---|---|
|ID|`RLS-10.9`|
|Construct|`Simd<T, N>` and `Mask` operations|
|Syntax|`Simd<T, N>` where `N` is a power of two `<= 64` `[D]`.|
|Static rules|1. Generic SIMD code MUST bound `LaneCount<N>: SupportedLaneCount` and `T: Lanes<N>` `[D]`. 2. `usize` lanes support NO casts and NO arithmetic `[D]`. 3. Swizzles: `swizzle`, `shuffle`, `swizzle_dyn`, `swizzle_dyn_within`, `simd_swizzle!` `[D]`.|
|Dynamic rules|Integer lanes wrap on overflow; shifts take count modulo lane width; float lanes MAY become NaN; integer `/` and `%` PANIC on zero divisor; `strict_add`/`strict_sub` panic on overflow `[D]`. On O3, float↔int casts, integer div, and non-literal swizzles execute lane-by-lane `[E]`.|
|Obligations|Ordinary SIMD operators generate **NO** overflow or NaN proof goals; `unchecked_*` SIMD methods REQUIRE no-overflow proofs `[D][E]`.|
|Contract view|Seen as a `List` of `N` lanes; add `lanes` ruleset (`Rattle.core.specs.Lemmas.Numbers.Simd`). Note: proofs CANNOT deduce `1 ≤ N ≤ 64` from `SupportedLaneCount` `[D][E]`.|
|Differences|Opposite of scalar Rattle operators (SIMD operators need no overflow/NaN proofs) `[D]`.|
|Errors|Open lane goals if `lanes` ruleset is omitted `[E]`.|
|Pitfalls|Assuming `SupportedLaneCount` lets a proof deduce `N ≤ 64`; doing arithmetic on `Simd<usize, N>` `[D]`.|
|Provenance|`[D][E]`|
|Examples|Positive `[constructed — untested]`: `fn vadd(a: Simd<u32, 4>, b: Simd<u32, 4>) -> Simd<u32, 4> { a + b }`. Negative `[constructed — untested]`: `fn bad(a: Simd<u32, 128>) {}` (`N > 64`).|

## 11. Control Flow and Statements

`RLS-11.1` **Statement Kinds and Temporary Scopes.** Statements consist of `let_statement`, `evaluate(expr, has_semicolon)`, `item_statement`, empty `;`, and `prove! { antt };` `[G][D]`. Temporary drop scopes follow Rust 2024 rules unless an older `crate_edition` is set in `.rs` mode (`RLS-19.4`) `[D][E]`.

  

### 11.1 Per-Construct Specifications: Statements and Control Flow

**Entry RLS-11.2:** **`let`** **and** **`let ... else`** **Statements**

  

|**Field**|**Specification**|
|---|---|
|ID|`RLS-11.2`|
|Construct|`let_statement`|
|Syntax|`{attribute} 'let' pat [':' type] ['=' expr] ['else' block] ';'` `[G]`.|
|Static rules|1. The `else` block of `let ... else` MUST diverge (`!`) `[I]` (standard Rust rule matching `let_statement(left, ty?, value?, otherwise?)` `[G]`). 2. Uninitialized `let x: T;` must be initialized before use `[I]`.|
|Dynamic rules|Evaluates initializer, matches pattern, or executes diverging `else` block `[I]`.|
|Obligations|`let _ = expr;` drops `expr` (requires `Drop`); note `let _ = self.n;` does NOT unlock a modeled struct's invariant (use `let _ = &self.n;` or `let _n = self.n;`) `[E]`.|
|Contract view|Introduces step named after the bound variable (`known.sum.is`, `known.g-b`) `[E]`.|
|Differences|Linear bindings MUST be consumed before scope exit `[D]`.|
|Errors|`a value that can't be dropped is lost here` if linear local exits scope `[E]`.|
|Pitfalls|Using `let mut i = 0;` without type annotation when `usize`/`u32` is intended (may default to `i32` → `ℤ` mismatch in clauses) `[E]`.|
|Provenance|`[G][D][E][I]`|
|Examples|Positive `[from-seed]`: `let (left, right) = (a / 2, b / 2);`. Negative `[constructed — untested]`: `let Some(x) = o else { 0 };`.|

**Entry RLS-11.3: Conditional (****`if`** **/** **`if let`** **/** **`else`****)**

  

|**Field**|**Specification**|
|---|---|
|ID|`RLS-11.3`|
|Construct|`if_else` and `let_test`|
|Syntax|`'if' cond_no_struct block ['else' (if_expr \| block)]` where `cond_no_struct` allows `let pat = expr` chains `[G]`.|
|Static rules|1. Unparenthesized struct literals are forbidden in `cond_no_struct` (`RLS-4.5`) `[G]`. 2. Branches MUST agree on type and linear variable consumption `[I]`.|
|Dynamic rules|Evaluates condition and executes matching branch `[I]`.|
|Obligations|Branch joins expose `known.if-COND.branch`; proofs split via `elim known.if-COND.branch [ inl way ↦ ... \| inr way ↦ ... ]` `[D][E]`.|
|Contract view|Test records `known.if-VAR.is` (e.g., `if-offset-lt1024`); join records changed places, `.io`, and `.branch` `[E]`.|
|Differences|Syntactically identical to Rust; exposes named `if-*` proof steps `[D][E]`.|
|Errors|`record needs.f-known-0 has no field ...` on mis-guessed condition name `[E]`.|
|Pitfalls|Failing to split `known.if-*.branch` in manual proofs when arms return different expressions `[D]`.|
|Provenance|`[G][D][E][I]`|
|Examples|Positive `[from-seed]`: `if x < y { y } else { x }`. Negative `[constructed — untested]`: `if S { a: 1 } == s {}`.|

**Entry RLS-11.4: Pattern Matching (****`match`****)**

  

|**Field**|**Specification**|
|---|---|
|ID|`RLS-11.4`|
|Construct|`match` and `match_arm`|
|Syntax|`'match' expr_no_struct '{' { {attribute} pat ['if' expr] '=>' expr [','] } '}'` `[G]`.|
|Static rules|1. Exhaustiveness checked (Maranget JFP 2007) `[E]`. 2. Every arm MUST consume linear fields of a linear scrutinee, including `unreachable!()` arms `[D]`. 3. Parser Bug #1 (`RLS-4.10`): hint attribute before char/string/byte literal arm is falsely rejected `[E]`.|
|Dynamic rules|Compiles to nested switches (Maranget ML 2008; Le Fessant–Maranget ICFP 2001) `[E]`.|
|Obligations|Very large `match` joins (~200 arms) can exceed AnTT's 50M step limit; return per arm (`=> return x`) or split functions `[E]`. Match guards are difficult to prove `[D]`.|
|Contract view|Arms expose `known.in-Variant` (fields + `.is`); join exposes `known.match-e.branch` `[D][E]`.|
|Differences|Linear consumption required in diverging arms; avoid match guards in verified code `[D]`.|
|Errors|`no proof can be generated yet for a function whose proof exceeds antt's step or memory limit` `[E]`.|
|Pitfalls|Using `Some(_) => unreachable!()` on linear inner values; using match guards instead of plain arms + `if` `[D][E]`.|
|Provenance|`[G][D][E]`|
|Examples|Positive `[from-seed]`: `Some(_rest) => unreachable!()`. Negative `[from-external]`: `match c { #[allow(unreachable_patterns)] 'a' => 1, _ => 0 }`.|

**Entry RLS-11.5: Loops (****`loop`****,** **`while`****,** **`for`****) and Labeled Blocks (****`'a: { ... }`****)**

  

|**Field**|**Specification**|
|---|---|
|ID|`RLS-11.5`|
|Construct|`loop`, `while`, `for`, `labeled`|
|Syntax|`[LIFETIME ':'] ('loop' block \| 'while' cond_no_struct block \| 'for' pat 'in' expr_no_struct block \| block)` `[G]`.|
|Static rules|1. `for` drops its iterator (iterator MUST be `Drop`; use `while let` for linear iterators) `[D]`. 2. Labels target `break`/`continue` and name loop invariants (`'scan: while` → `scan`) `[G][D]`.|
|Dynamic rules|Standard structured iteration; in `for i in a..b` over integers, dialect counts with no `Step` impl `[E]`.|
|Obligations|Every loop needs an invariant in `proofs/Invariants.antt` (`loop-X-init`, `loop-X-preserved`); `#[total]` `while`/`loop` also needs `loop-X-measure` (`for` usually does not) `[D][E]`. A loop keeps ONLY facts stated in its invariant `[D]`.|
|Contract view|Loop field name = label (`scan`), else `for` var (`loop-x`), else first `while` condition var (`loop-i`). Slice/`Vec` `for` exposes `now.x-iterator`; `a..b` exposes `now.i`, `now.i-end` (next step wraps `% address_space target`) `[D][E]`.|
|Differences|No inline loop invariants in `.rt`; all invariants and measures live in `proofs/Invariants.antt` `[D]`.|
|Errors|`loop-i is not a field of record f-given`; `omega` failing on `for i in a..b` wrap (use `grind_qf`/`auto`) `[E]`.|
|Pitfalls|Using `now.v.new` in a loop invariant (use `now.v.old` current and `now.args.v.old` entry); forgetting struct invariants on mutated fields `[D][E]`.|
|Provenance|`[G][D][E]`|
|Examples|Positive `[from-seed]`: `for &x in readings { if x > limit { count += 1; } }`. Negative `[constructed — untested]`: `#[total] fn f() { loop {} }`.|

**Entry RLS-11.6: Jumps (****`return`****,** **`break`****,** **`continue`****) and Try (****`?`****)**

  

|**Field**|**Specification**|
|---|---|
|ID|`RLS-11.6`|
|Construct|`return`, `break`, `continue`, `try` (`?`)|
|Syntax|`'return' [expr]` \| `'break' [LIFETIME] [expr]` \| `'continue' [LIFETIME]` \| `expr '?'` `[G]`.|
|Static rules|1. All linear locals live at jump points MUST be consumed before exiting scope `[I]` (premise: `RLS-7.1`).|
|Dynamic rules|Transfers control to function exit, loop/block exit, loop header, or early `Err`/`None` return `[I]`.|
|Obligations|Every early `return` and `?` error path MUST discharge all function `ensures` (`returns-in_err-STEP-clause-NAME`) `[E]`.|
|Contract view|`?` creates `known.in_ok-x` and `known.in_err-x` (same fields as a match arm) `[E]`.|
|Differences|Generates explicit `in_ok-*`/`in_err-*` step records in proof contexts `[E]`.|
|Errors|Open `returns-in_err-*` goal when `?` error return violates postcondition `[E]`.|
|Pitfalls|Assuming `?` bypasses `ensures` clauses `[I]`.|
|Provenance|`[G][E][I]`|
|Examples|Positive `[from-seed]`: `if items[i] == key { return Some(i); }`. Negative `[constructed — untested]`: `fn f(x: Linear) { return; }` (drops live linear `x`).|

**Entry RLS-11.7: Closures, Async Closures, and** **`.await`**

  

|**Field**|**Specification**|
|---|---|
|ID|`RLS-11.7`|
|Construct|`closure`, `async_closure`, `await`|
|Syntax|`['async'] ['move'] ('\|' \| '\|' {pat [':' type] ','} '\|') ('->' type {clause} block \| {clause} block \| expr)` ; `expr '.await'` `[G]`.|
|Static rules|1. Closures with `-> T` or any clause MUST have a block body (`RLS-4.7`) `[G]`. 2. Async closures CANNOT have contract clauses and CANNOT lend captures yet `[D]`. 3. Linear values and ghost variables MUST NOT live across `.await` `[D][E]`.|
|Dynamic rules|Captures environment per Rust 2021 field-capture rules `[E]`; `.await` polls a pinned future `[D]`.|
|Obligations|Closure clauses are verified against body; `FnMut` with explicit `ensures` also proves `after.x ≡ x` for read-only captures; closures capturing `&mut` are hard to prove `[D][E]`.|
|Contract view|Field capture `s.part` appears as `s-part`; `&`-captured `w` appears as `w` (not `w.now`); after `.await`, callee ensures move to `ensures.lower` `[D][E]`.|
|Differences|Closures accept inline AnTT contract clauses; linear by default `[G][D]`.|
|Errors|Open `overflow_*` inside `f-closure-1-FnMut-call_mut` when closure lacks precondition `[E]`.|
|Pitfalls|Writing expression-body closure with `-> T` or clauses; using `.map(\|x\| v.push(*x))` instead of `for` loops `[G][E]`.|
|Provenance|`[G][D][E]`|
|Examples|Positive `[from-seed]`: `\|n: u8\| -> u8 requires { n < 9 } ensures { result ≡ n + 1 } { n + 1 }`. Negative `[constructed — untested]`: `async \| ensures { ⊤ } { 1 }`.|

**Entry RLS-11.8:** **`do { ... } finally { ... }`**

  

|**Field**|**Specification**|
|---|---|
|ID|`RLS-11.8`|
|Construct|`do_finally`|
|Syntax|`'do' block 'finally' block` `[G]`.|
|Static rules|1. `finally` acts as a contextual keyword immediately after `do { ... }` `[G]`. 2. Exact typing, linearity, and early-jump rules are `[?]` (test `rattle/reference/tests/programs/elaboration/finally.rt` exists in repo; logged in `UNK-03`) `[E][?]`.|
|Dynamic rules|Elaborates `cleanup` on exit from `body` (panics still abort immediately without running cleanup per `RLS-12.1`; exact semantics `[?]`) `[I][?]`.|
|Obligations|`[?]`|
|Contract view|`[?]`|
|Differences|Absent from standard Rust `[G]`.|
|Errors|`[?]`|
|Pitfalls|Avoid emitting `do ... finally` until its formal semantics are documented; prefer RAII `Drop` guards `[I]`.|
|Provenance|`[G][E][I][?]`|
|Examples|Positive `[constructed — untested]`: `do { work(); } finally { done(); }`. Negative: `[?]`.|

**Entry RLS-11.9:** **`unsafe`****,** **`const`****,** **`async`** **Blocks, and** **`prove!`**

  

|**Field**|**Specification**|
|---|---|
|ID|`RLS-11.9`|
|Construct|`unsafe`, `const_block`, `async`, and `ghost_macro` (`prove!`)|
|Syntax|`'unsafe' block` \| `'const' block` \| `'async' ['move'] {clause} block` \| `'prove' '!' '{' antt '}' ';'` `[G]`.|
|Static rules|1. `unsafe` blocks MAY carry `#[total]`/`#[never_panics]`; crate-level marks do NOT apply automatically to `unsafe` blocks `[E]`. 2. `async` blocks accept the same contract clauses as `async fn` `[G][D]`. 3. `prove! { P };` MUST obey body-delimiter constraints (`RLS-2.4`) and MUST NOT be emitted by a macro (`RLS-20.3`) `[G][E]`.|
|Dynamic rules|`const {}` evaluates at compile time; `prove! { P };` NEVER executes at runtime `[D]`.|
|Obligations|`prove! { P };` adds goal `prove` and provides fact `known.prove` to subsequent goals `[D][E]`.|
|Contract view|`prove!` is NOT part of the function's public contract `[D]`; `async` blocks are passed over by `Allows.antt` `[E]`.|
|Differences|`prove!` is a Rattle ghost assertion; `async` blocks accept AnTT clauses; `unsafe` is verified in logic `[D]`.|
|Errors|Parse failure if AnTT comment inside `prove!` has unmatched `{`, `}`, `"`, or `/*` `[G]`.|
|Pitfalls|Assuming `prove! { P }` exposes `P` to callers (put caller-visible facts in `ensures`) `[D]`.|
|Provenance|`[G][D][E]`|
|Examples|Positive `[from-seed]`: `let (left, right) = (a / 2, b / 2); prove! { left + right < 256 }; left + right`. Negative `[constructed — untested]`: `prove! { -- unmatched " quote\n 1 ≡ 1 };`.|

## 12. Panics, Abort, Termination, and Failure Modes

`RLS-12.1` **Panic = Abort (****`SIGILL`****).** Rattle has **NO** stack unwinding and **NO** `catch_unwind` `[D]`. Every panic immediately kills the process with `SIGILL` without running any destructors `[D][E]`.

  

`RLS-12.2` **Panic Output and** **`report`** **Syscall.** Standard library panics normally print to stderr via the `report` syscall (lowered to Linux `pwritev2` on fd 2 with offset `-1` and flags `0`; direct user invocation of `pwritev2` with offset `-1` and flags `0` faults) `[D][E]`. User `panic!` and `assert!` print messages ONLY in unconfined crates; in confined plain Rattle, they abort silently `[D][E]`. A post-release GitHub issue notes that index-out-of-bounds panics omit the index and length `[E]`.

  

`RLS-12.3` **Stack Overflow, Type Overflow, and Table Exhaustion (****`SIGTRAP`****).** Stack exhaustion, generic `type_overflow` (oversized or too-deep types), and generic table exhaustion kill the process silently with `SIGTRAP` `[D][E]`. An overly low `ulimit -v` kills table mapping with `SIGSEGV` `[D]`.

  

`RLS-12.4` **Heap Exhaustion and** **`try_*`** **Methods.** Allocation and freeing are modeled as total on a fair run; ordinary allocating operations (`Box::new`, `Vec::push`) abort on out-of-memory, whereas `try_*` methods return `Err` `[D]`. MIR itself MAY abort for heap exhaustion even if Linux has not rejected a syscall `[E]`.

  

`RLS-12.5` **Failure Modes Permitted in Verified Programs.** Even a verified `#[total]` binary MAY still abort via: (1) stack overflow at any call (explicitly permitted by the backend refinement theorem — a binary that immediately overflows its stack vacuously meets any contract, so verified binaries MUST still be executed to test progress), (2) heap exhaustion, (3) thread exhaustion, (4) witness-table exhaustion, (5) `type_overflow`, or (6) external fatal signals (`SIGKILL`, `SIGTERM`, `SIGINT`, `SIGQUIT`) `[D][E]`.

  

`RLS-12.6` **Termination (****`#[total]`****).** A `#[total]` function is proved panic-free and terminating on every fair run where no thread is starved and Linux answers the runtime's own syscalls `[D][E]`. Because user syscalls may block indefinitely, `#[total]` code performs NO IO except via a foreign function whose axiom states termination `[D][E]`.

  

`RLS-12.7` **`.unwrap()`** **Behavior.** `.unwrap()` and `.expect()` abort (`SIGILL`) on `None`/`Err` and are disallowed in `#[never_panics]`/`#[total]` code unless the `Some`/`Ok` branch is proved `[D]`. `Mutex::lock()` and `JoinHandle::join()` do NOT return `Result` and MUST NOT be followed by `.unwrap()` `[D]`.

  

## 13. Concurrency and Async

`RLS-13.1` **Threads and** **`JoinHandle`****.** `std::thread::spawn` and scoped threads (`std::thread::scope`, `std::thread::Scope`) are supported `[D][E]`. `JoinHandle::join()` returns `T` directly (NOT `Result`, no `.unwrap()`); dropping a `JoinHandle` detaches the thread; joining counts as acquiring a lock at the handle's level `[D]`. A scoped thread's closure `ensures` propagates directly to the caller's `.join()` `[E]`.

  

`RLS-13.2` **Plain** **`Mutex<T>`** **vs. Deadlock-Free** **`Mutex<T, Leveled>`****.** Plain `Mutex<T>` needs no deadlock proof and MAY deadlock; `lock()` returns the guard directly (no `.unwrap()`) `[D]`. `Mutex<T, Leveled>` takes a numeric ghost level in `Mutex::with_level` (supplied in `proofs/Invariants.antt`, e.g., `with_level-locked-ghosts = record { level = some 0 }`) `[D]`. Verified code MUST acquire leveled locks strictly highest-to-lowest and make ONLY `#[total]` calls while any leveled lock is held `[D]`. `this-call.lock_limit` counts heap as `0`, mutex as `level + 1`, and `JoinHandle` as its level (`main-lock_limit` defaults to `2^32`) `[D]`. Only a `#[total]` `main` (which performs no IO) is formally proved deadlock-free `[D]`. Known front-end limits: calling `unlock()` on a parameter guard with a level in a total function, holding a leveled lock across `.await`, acquiring two leveled locks in opposite orders across branches, or calling `unlock()` inside total `async fn`/IO/starred functions causes `-owes_nothing` goals to fail `[E]`. A `Mutex` in a static holding a cell has no level `[E]`.

  

`RLS-13.3` **Atomics and Weak Memory Ordering.** Rattle models acquire/release weak memory (`RustBelt Meets Relaxed Memory`), and `Ordering::Relaxed` currently behaves as acquire/release `[D][E]`. Atomic types MUST be aligned to their size; unsupported native `fetch` ops lower to compare-exchange loops (safe, no liveness); atomics are opaque in clauses `[D][E]`. At O3 on whole programs that never spawn threads (and where foreign code `IsTame`), `swap`, `fetch`, and `compare_exchange` on written integers MAY lower to plain loads/stores (except in functions with `with_witness`) `[E]`.

  

`RLS-13.4` **`Send`** **and** **`Sync`****.** Standard Rust `Send`/`Sync` auto-trait rules apply `[D]`. A future is `Send`/`Sync` iff its arguments and every variable live across an `.await` are `Send`/`Sync`; any variable ever borrowed counts as live until the end of its block `[D]`. `arena::local::Arena` is `Send` but NOT `Sync` `[E]`.

  

`RLS-13.5` **Async, Futures, Wakers, and Cancellation.** `async fn` and `async` blocks support `requires`, `ensures`, `canceled { C }`, and `#[total]` (`#[total]` proves each poll terminates; `ensures` describes the future's methods/completion; `canceled` holds if dropped before ready) `[D][E]`. `async fn` CANNOT carry a raw `spec` clause yet; `async` closures CANNOT carry clauses or lend captures; `AsyncFn` and generators do NOT exist `[D][E]`. Polling a ready future panics (`SIGILL`) `[D]`. Neither linear values nor ghost variables may live across `.await` `[D][E]`. In the Rust dialect, `impl Future` omitting `finish` receives `fn finish(pin self) {}` `[D]`.

  

## 14. Unsafe Code, Raw Memory, Assembly, and FFI

`RLS-14.1` **Verified** **`unsafe`****.** `unsafe` marks code whose safety exceeds the borrow checker and MUST be proved in AnTT separation logic (`requires*`, `ensures*`, `impl Owns`, handwritten proofs per `docs/BY_HAND.md`) `[D][E]`.

  

`RLS-14.2` **Safe Raw-Memory Alternatives:** **`Slot<T>`** **and** **`Seen<T>`****.** `std::slot::Slot<T>` provides flagless storage for a `T` whose clause model is `Option T`: `put`, `get`, `get_mut`, `take`, and `clear` are safe (all except `put` require `Some`), with `slot::empty_array()` and `slot::values`; a `Slot<T>` NEVER drops its value `[D]`. `std::cell::Seen<T>` is a zero-sized snapshot constructed via `Seen::of(&x)` whose snapshotted value is `s.1` `[D]`.

  

`RLS-14.3` **`MaybeUninit`** **and** **`ManuallyDrop`** **Caveats.** `MaybeUninit::zeroed`, `assume_init_read`, `ManuallyDrop::take`, and `ManuallyDrop::drop` reside in `core/src/mem/unproved.rt` and prevent obtaining a verified verdict if reached `[D]`.

  

`RLS-14.4` **Allocators.** An `Allocator` lends each allocated block paired with one right to free it (bound to address, size, and alignment), preventing double-free and use-after-free while the ledger stays private (`reallocate` and `allocate_zeroed` supported) `[D][E]`. Standard allocators are `Heap` (default), `Global` (`#[global_allocator]` or `Heap`; `GlobalAlloc` is missing), `arena::local::Arena` (single-threaded, non-growing, `!Sync`), and `bump` (`core`-only thread-local bump allocator whose free is a no-op) `[D][E]`.

  

### 14.1 Per-Construct Specifications: Inline Assembly and FFI

**Entry RLS-14.5: Verified Inline Assembly (****`asm fn`****)**

  

|**Field**|**Specification**|
|---|---|
|ID|`RLS-14.5`|
|Construct|`asm fn` with target machine-code clause `for "target" { ... }`|
|Syntax|`{attribute} visibility 'asm' 'fn' IDENT '(' params ')' ['->' type] {clause} 'for' STRING '{' antt '}' '{' reference_body '}'` `[G][E]`.|
|Static rules|1. Machine code uses `machine_code [ dst src, ... ]` (destination operand FIRST); import mnemonics via `ghost { from RattleAssembly.Mnemonics use ... };` (exposed as `assembly.f-body`) or write a `Body` `abbrev` in `specs/` `[E]`. 2. Borrows pass by address without copying; struct parameters MUST have ≥1 field, `#[repr(C)]` if >1 field, only scalars/arrays/`Simd`/nested structs (NO `Mask`), be non-generic, have NO padding, NO `ghost` fields, and NO `impl Owns` `[E]`. 3. Supported ops: `mov`, `cmp`, `test`, `add`, `sub`, `mul`, `div`, `fmadd231`, 512-bit AVX-512 (masks select register lanes, not memory); wider constants silently truncate `[E]`. 4. Unsupported: `push`, `pop`, integer division, float estimates (`vrcpps`), AES/SHA/ADX, certain 8/16/32-bit forms (`cmp al (imm 10)`, `test al al`, `mov al (at rdi 0)`, `movsx eax al`, `lea eax (at rdi 1)`); unknown flags yield goal `⊥` (only `cmp` sets signed `jg`, not `js`; `shr`/`imul`/`tzcnt`/memory-writing arithmetic leave flags unknown) `[E]`. 5. Subject to Parser Bug #3 (`RLS-4.10`) after `-> impl Trait` `[E]`.|
|Dynamic rules|Never inlined; calls nothing; cannot read past slice end. Verified builds execute machine code (controlled by Bazel `processor`); unproved builds run the Rattle reference body `[D][E]`.|
|Obligations|Prove both the reference Rattle body AND `Implements` (`f-asm-by_hand`) using `begin`, `run`, `IsEntry`, `within area index`, `From` labels, and `Proofs/{Lanes,Bits,Masks,Filling,Floats}` `[E]`.|
|Contract view|Callers observe ONLY the function contract, preserving end-to-end executable verification `[E]`.|
|Differences|No `asm!` or `core::arch`; assembly is verified directly against x86-model semantics `[D][E]`.|
|Errors|Testing an unknown flag yields goal `⊥` `[E]`.|
|Pitfalls|Benchmarking `asm fn` with `--unproved` (runs the slow Rattle reference body instead of assembly!) `[E]`.|
|Provenance|`[G][D][E]`|
|Examples|Positive `[from-external]`: `machine_code [ add rcx r8, vpaddw ymm1 ymm2 (at rdi 32), ret ]`. Negative `[constructed — untested]`: `machine_code [ push rax, pop rax, ret ]` (`push`/`pop` unsupported).|

**Entry RLS-14.6: Foreign Functions (****`extern "C"`****,** **`extern "Rattle"`****)**

  

|**Field**|**Specification**|
|---|---|
|ID|`RLS-14.6`|
|Construct|`extern_block` and foreign `function_item`|
|Syntax|`'extern' STRING '{' {item} '}'` ; `'extern' STRING 'fn' ...` `[G]`.|
|Static rules|1. C FFI supported; `#[link]`, `extern "system"`, and statics in `extern` blocks are unsupported `[D]`. 2. `extern "Rattle"` in a body is unsupported in the dialect `[E]`. 3. Programs called INTO by foreign code require `proved = False` `[D]`.|
|Dynamic rules|Invokes external ABI symbol; C library integration uses `rattle_exports`, `cc_binary`, and `rattle_join` (`RLS-14.7`) `[E]`.|
|Obligations|Foreign function contracts are **NOT** proved; each becomes an axiom printed in `NAME.verdict.axioms`, and verification stops at MIR (backend FFI handling, linker, and libc are trusted) `[D][E]`.|
|Contract view|A foreign import taking a raw pointer with NO `requires*` falsely claims it touches NO memory at that pointer; returning `&mut` borrowed from `p` MUST state `(result.old ≡ c) × (p.new ≡ result.new)` `[E]`.|
|Differences|Foreign contracts are explicit axioms surfaced in the verdict rather than unchecked `unsafe extern` `[D][E]`.|
|Errors|False foreign axiom silently voids all guarantees including memory safety `[D][E]`.|
|Pitfalls|Importing `memset` taking `*mut u8` without `requires*`, allowing callers to prove buffer contents unchanged `[E]`.|
|Provenance|`[G][D][E]`|
|Examples|Positive `[from-external]`: `ensures { (result.old ≡ c) × (p.new ≡ result.new) }`. Negative `[constructed — untested]`: `extern "C" { fn memset(p: *mut u8, c: i32, n: usize); }` (missing `requires*`/`ensures*`).|

`RLS-14.7` **Exporting Rattle Libraries to Foreign Executables/Shared Objects.** A library crate with exports and no `main` is linked via `rattle_exports`, `cc_binary`, and `rattle_join` `[E]`. Runtime constraints: (1) run/load ONLY the `rattle_join` output (an unjoined binary dies before `main`); (2) at most one Rattle library per image, with an explicit `#[global_allocator]` if using `std`; (3) shared objects MUST link with `-z nodelete`, have separate heaps (free via allocating DSO), and initialize first in `.init_array` (earlier calls panic); (4) foreign threads receive thread locals on first call, borrow a default-sized Rattle stack (coroutine stacks MUST NOT reside inside a Rattle stack), and MUST NOT unwind or `longjmp` past a Rattle frame `[E]`.

  

## 15. The Contract Language

`RLS-15.1` **`PROVISIONAL`** **Status.** The surface syntax of contract clauses, the `spec` form naming other clauses, and `#[default_in_dyn]` are explicitly marked `PROVISIONAL` ("still changing") by the repository documentation `[D][E]`.

  

`RLS-15.2` **Clause Placement and Mathematical Semantics.** Clauses appear after the signature and any `where` clause, in any order, immediately before `;` or `{ body }` `[G][D][E]`. Clause text is AnTT, evaluates over mathematical values, and NEVER executes at runtime `[D]`.

  

### 15.1 Per-Construct Specifications: Clauses, Marks, Invariants, and Models

**Entry RLS-15.3: Precondition (****`requires`****) and Postcondition (****`ensures`****) —** **`PROVISIONAL`**

  

|**Field**|**Specification**|
|---|---|
|ID|`RLS-15.3` — `PROVISIONAL`|
|Construct|`requires` and `ensures` (unnamed and named)|
|Syntax|`('requires' \| 'ensures') [IDENT] '{' antt '}'` `[G][D]`. Example: `ensures hit { (i : ℕ) → result ≡ Some i → item_at items.now i ≡ Some key }` `[from-seed]`.|
|Static rules|1. Body MUST have an AnTT type (`Type 0`, etc.), NOT `Bool` `[D][E]`. 2. Unnamed `ensures` is `.ensures.value`; named `ensures foo` is `.ensures.foo` (goal `returns-clause-foo`); multiple `requires` are `.NAME` or `.unnamed-2` `[D][E]`. 3. `ensures` binds `result`; `requires` MUST NOT reference `result` or `.new` `[D][E]`. 4. Forbidden on `impl Trait` methods `[D][E]`.|
|Dynamic rules|Never checked at runtime `[D]`.|
|Obligations|Callers prove `CALL-requires` / `CALL-requires-clause-NAME`; callee proves `returns` / `returns-clause-NAME` `[D][E]`.|
|Contract view|Desugars to `partial any_effects P run Q` (`RLS-15.10`) `[D]`.|
|Differences|Written in AnTT rather than Rust expressions `[D]`.|
|Errors|`an impl's method takes its ghost, requires and ensures clauses from its trait` `[E]`.|
|Pitfalls|Mentioning `.new` in `requires` (silently makes contract vacuous!) `[E]`; writing Rust call syntax `f(a, b)` instead of `f a b` `[E]`.|
|Provenance|`[G][D][E]`|
|Examples|Positive `[from-seed]`: `requires { index < length self.now } ensures { specs.IsAt self.now index result.now }`. Negative `[constructed — untested]`: `fn f(x: &mut u8) requires { x.new ≡ 0 } {}`.|

**Entry RLS-15.4: Ghost Parameter Clause (****`ghost x: { X }`****) —** **`PROVISIONAL`**

  

|**Field**|**Specification**|
|---|---|
|ID|`RLS-15.4` — `PROVISIONAL`|
|Construct|`ghost` parameter clause|
|Syntax|`'ghost' IDENT ':' '{' antt '}'` `[G][D]`. Example: `ghost limit: { ℕ }` `[from-external]`.|
|Static rules|1. Visible only to clauses of the function and closures within it, NOT runtime code `[D][E]`. 2. Static/thread-local entries in `Invariants.antt` CANNOT have ghost parameters `[E]`. 3. Caller `-ghosts` records see ONLY the caller's parameters (NOT local variables; wrap in a helper function to pass a local) `[E]`.|
|Dynamic rules|Erased completely at runtime `[D]`.|
|Obligations|Callers provide values in `proofs/Invariants.antt` (`callee-ghosts = record { limit = 5 }` or `λ args. record { ... }`) `[D][E]`.|
|Contract view|Wraps the function's spec in `(x : X) → ...` `[D]`.|
|Differences|Supplied out-of-band in `Invariants.antt` rather than as erased runtime arguments `[D]`.|
|Errors|`record ...f-plain_parameters has no field b` when referencing a local in `-ghosts` `[E]`.|
|Pitfalls|Trying to pass ghost arguments at the Rattle call site `[D]`.|
|Provenance|`[G][D][E]`|
|Examples|Positive `[from-external]`: `via = record { below-ghosts = λ args. record { limit = args.b + 1 } }`. Negative `[constructed — untested]`: `fn f() ghost k: { ℕ } { let _ = k; }`.|

**Entry RLS-15.5: Termination, Panic, and Cancellation Clauses (****`total_if`****,** **`panics_only_if`****,** **`canceled`****) —** **`PROVISIONAL`**

  

|**Field**|**Specification**|
|---|---|
|ID|`RLS-15.5` — `PROVISIONAL`|
|Construct|`total_if`, `panics_only_if`, `canceled`|
|Syntax|`('total_if' \| 'panics_only_if' \| 'canceled') [IDENT] '{' antt '}'` `[G][D]`. Example: `panics_only_if { ⊥ }` `[from-external]`.|
|Static rules|1. Recognized as clauses ONLY when followed by `{` or `IDENT` `[G]`. 2. `canceled { C }` applies to `async fn` and `async` blocks `[D]`. 3. `panics_only_if { ⊥ }` guarantees strict panic-freedom even on generic functions (where `#[never_panics]` allows bound methods to panic) `[E]`.|
|Dynamic rules|Never checked at runtime `[D]`.|
|Obligations|`total_if { T }` emits `-ends` goals for total callers; `panics_only_if { K }` emits `-allowed` goals; `canceled { C }` proves `C` at every suspension point if dropped `[D][E]`.|
|Contract view|Desugars to `total_if T (panics_only_if K) P run Q` (`RLS-15.10`) `[D]`.|
|Differences|First-class conditional termination and panic predicates `[D]`.|
|Errors|Open `keep-allowed` on generic `#[never_panics]` fn calling no bound methods (use `panics_only_if { ⊥ }`) `[E]`.|
|Pitfalls|Assuming `#[never_panics]` on a generic function means `panics_only_if { ⊥ }` `[E]`.|
|Provenance|`[G][D][E]`|
|Examples|Positive `[from-external]`: `#[partial] pub fn never_panics() -> u32 panics_only_if { ⊥ } { std::thread::scope(\|_\| panics_only_if { ⊥ } { 1u32 }) }`. Negative `[constructed — untested]`: `fn sync_fn() canceled { ⊤ } {}`.|

**Entry RLS-15.6: IO Clauses (****`requires io`****,** **`always io`****,** **`ensures io`****) —** **`PROVISIONAL`**

  

|**Field**|**Specification**|
|---|---|
|ID|`RLS-15.6` — `PROVISIONAL`|
|Construct|`requires io`, `always io`, `ensures io`|
|Syntax|`('requires' \| 'always' \| 'ensures') 'io' '{' antt '}'` `[G][D]`.|
|Static rules|1. Constrain system calls made by safe code (say nothing about foreign code syscalls) `[E]`. 2. `requires io` and `ensures io` bind `io.old` and `io.new`; `always io` binds `io.log` (holds after every syscall made by the function or files it opens) `[D][E]`. 3. IO clauses own "session 0" and sub-session creation; objects like `File` own sub-sessions (`fs::logged::{Logged, Stream, Accessor}`, `Own`, `Kept`) `[D][E]`.|
|Dynamic rules|Syscalls run via `os` wrappers; IO log is purely ghost `[D]`.|
|Obligations|Discharged over `List Exchange` (`Rattle.std.specs.System.Io`, `Rattle.std.specs.Lemmas.Io`) `[E]`.|
|Contract view|Desugars via `owning A B run`; in callers, plain ensures move to `ensures.plain` beside `ensures.io` `[D][E]`.|
|Differences|Pure separation-logic syscall trace specification `[D][E]`.|
|Errors|`mark the function #[unconfined]` when doing unspecified IO `[E]`.|
|Pitfalls|Mistaking syscall log guarantees for on-disk file persistence `[D][E]`.|
|Provenance|`[G][D][E]`|
|Examples|Positive `[constructed — untested]`: `fn f() requires io { ⊤ } ensures io { ⊤ } {}`. Negative `[constructed — untested]`: `#[total] fn f() requires io { ⊤ } {}`.|

**Entry RLS-15.7: Starred Clauses (****`requires*`****,** **`ensures*`****) and Raw Specs (****`spec`****,** **`spec rows`****,** **`spec defaults`****) —** **`PROVISIONAL`**

  

|**Field**|**Specification**|
|---|---|
|ID|`RLS-15.7` — `PROVISIONAL`|
|Construct|`requires*`, `ensures*`, `spec`, `spec rows`, `spec defaults`|
|Syntax|`('requires' \| 'ensures') '*' [IDENT] '{' antt '}'` ; `'spec' ['rows' \| 'defaults'] '{' antt '}'` `[G][D]`.|
|Static rules|1. `requires*`/`ensures*` specify raw separation-logic ownership for `unsafe` code `[D]`. 2. `spec { λ run. ... }` is NOT yet supported on `async fn` `[E]`. 3. On a closure, `spec` MUST be one `partial` or `total` (or `total_triple` on `FnOnce` for `OnAccount`); on closures and trait methods, a triple MUST NOT have an outer operator or non-`λ`/non-`run` argument `[E]`. 4. A `spec` naming other clauses (`PROVISIONAL`) MUST have exact shape `λ run. total_if (λ call _. bounds-end call) (λ call _. panics_only_if (bounds-panic call)) requires run ensures` `[D][E]`. 5. `spec rows` permits handwritten triples whose ownership differs from signature types; `spec defaults` proves other clauses imply `#[total]` defaults `[D][E]`.|
|Dynamic rules|Never executed `[D]`.|
|Obligations|Requires separation-logic proofs by hand (`BY_HAND.md`) `[D]`.|
|Contract view|`requires*`/`ensures*` use `owning A B run`; triples bind `this-call`, parameters, `result`, plus trailing `_` under `#[track_caller]` `[D]`.|
|Differences|Exposes Iris/RustBelt separation-logic triples directly in source `[D]`.|
|Errors|A `spec` ending in `requires run ensures` (or any closure `spec`) silently replaces `#![total]`/`#![never_panics]` without requiring `#[partial]`! `[E]`.|
|Pitfalls|Accidentally weakening `#![total]` on `main` via a raw `spec` `[E]`.|
|Provenance|`[G][D][E]`|
|Examples|Positive `[from-seed]`: `spec { λ run. total_if (λ call _. bounds-end call) (λ call _. panics_only_if (bounds-panic call)) requires run ensures }`. Negative `[constructed — untested]`: `async fn f() spec { λ run. ⊤ } {}`.|

**Entry RLS-15.8: Target Clauses (****`for "target" { ... }`****)**

  

|**Field**|**Specification**|
|---|---|
|ID|`RLS-15.8`|
|Construct|`for` target clause (`for "target" { antt }`)|
|Syntax|`'for' STRING '{' antt '}'` `[G]`. Example: `fn f() -> u8 for "x86-64-v3" { .. } { 1 }` `[from-external]`.|
|Static rules|1. Specifies target-specific assembly (`machine_code [...]` on `asm fn`) or per-target contract clauses `[E]`. 2. Parser Bug #3 (`RLS-4.10`): rejected immediately after `-> impl Trait` return types `[E]`.|
|Dynamic rules|Selects target-specific code when Bazel `processor` matches (`RLS-14.5`) `[D][E]`.|
|Obligations|Verified against the named x86 target profile `[E]`.|
|Contract view|Associates AnTT body/claims with the specified target string `[E]`.|
|Differences|Unique to Rattle's verified target/assembly system `[E]`.|
|Errors|Parse error after `-> impl Copy` (Parser Bug #3) `[E]`.|
|Pitfalls|Placing `for "x86-64-v3"` directly after an `impl Trait` return type `[E]`.|
|Provenance|`[G][D][E]`|
|Examples|Positive `[from-external]`: `fn f() -> u8 for "x86-64-v3" { .. } { 1 }`. Negative `[from-external]`: `fn f() -> impl Copy for "x86-64-v3" { .. } { 1 }`.|

**Entry RLS-15.9: Contract Marks (****`#[total]`****,** **`#[never_panics]`****,** **`#[partial]`****,** **`#[unconfined]`****, Crate Defaults)**

  

|**Field**|**Specification**|
|---|---|
|ID|`RLS-15.9`|
|Construct|`#[total]`, `#[never_panics]`, `#[partial]`, `#[unconfined]`, `#![total]`, `#![never_panics]`, `#![total(derives)]`|
|Syntax|`'#' ['!'] '[' ('total' ['(' 'derives' ')'] \| 'never_panics' \| 'partial' \| 'unconfined') ']'` `[G][D]`.|
|Static rules|1. `#![total]`/`#![never_panics]` apply crate-wide (including `#[test]` functions) unless overridden by `#[partial]`, `total_if`, or `panics_only_if` `[D][E]`. 2. `#![total(derives)]` applies to derived impls while exempting author/macro bodies `[D]`. 3. `#[unconfined]` permits arbitrary IO/exit (`println!`); on `main`, it forbids `#[total]` and `ensures` (only `limited_to` permitted); on trait impls, it belongs on the specific impl method `[D][E]`. 4. Crate marks do NOT apply to `unsafe` blocks (which MAY carry their own marks) `[E]`.|
|Dynamic rules|Compile-time verification directives only `[D]`.|
|Obligations|See desugaring table `RLS-15.10` `[D]`.|
|Contract view|Desugars into `partial`/`total_if` triples `[D]`.|
|Differences|No equivalent in Rust `[D]`.|
|Errors|`an unconfined main may exit with any status, so it can't promise anything`; `assert_eq!abort-...-allowed` in `#![total]` tests `[E]`.|
|Pitfalls|Putting `println!` in `main` with `ensures`; forgetting `#[partial]` on `#[test]` in `#![total]` crates `[D][E]`.|
|Provenance|`[G][D][E]`|
|Examples|Positive `[from-external]`: `#[unconfined] #[partial] fn main()`. Negative `[constructed — untested]`: `#[total] #[unconfined] fn main() -> u8 ensures { result ≡ 0 } { println!("hi"); 0 }`.|

### 15.2 Desugaring Table and Allowances

`RLS-15.10` **Complete Desugaring of Marks and Clauses to Triples.** Conditions are single lambdas binding `this-call`, each parameter, and `result` for `post` (plus trailing `_` under `#[track_caller]`) `[D]`:

  

|**Surface Clauses / Marks**|**Desugared Triple Form**|**Notes**|
|---|---|---|
|_(no clauses or marks)_|`partial any_effects ⊤ run ⊤`|Memory-safe; confined; may panic or diverge `[D]`|
|`requires { P } ensures { Q }`|`partial any_effects P run Q`|Partial correctness `[D]`|
|`+ panics_only_if { K }`|`partial (panics_only_if K) P run Q`|`K = ⊥` forbids panics `[D]`|
|`+ total_if { T }`|`total_if T (panics_only_if K) P run Q`|Terminates when `T` holds `[D]`|
|`#[never_panics]`|`partial (panics_only_if (bounds-panic call)) P run Q`|`K = ⊥` with no trait bounds `[D]`|
|`#[total]`|`total_if (bounds-end call) (panics_only_if (bounds-panic call)) P run Q`|`T = ⊤, K = ⊥` with no bounds `[D]`|
|`ghost x: { X }`|`(x : X) → <inner spec>`|Universal binder around triple `[D]`|
|`requires* { A } ensures* { B }` / `io`|`owning A B run`|Separation-logic / IO ownership `[D]`|
|`limited_to ... this-clauses run`|Effect wrapper (`all_but system_calls`, `no_effects`, `any_effects`, `panics_only_if K`)|Effect restriction `[D]`|
|Account-binding triples|`partial_triple`, `total_triple`, `acquiring A debt T run Q`, `releasing A debt run`|Thread lock-account triples `[D][E]`|

`RLS-15.11` **Crate Allowances (****`specs/Allows.antt`****).** The reserved file `specs/Allows.antt` lists `(path, Allowance)` pairs (paths use `::`; `""` is crate root; derived impls use e.g. `vec::Vec::impl-Drop`) using allowances `no_more`, `heap_aborts`, `fallible_allocations`, `allocations`, `calls_named [ "openat", "close" ]`, and `unrestricted` `[D][E]`. **Caveats:** `Allows.antt` does NOT limit `main`, `async` functions/blocks, or certain module functions; an entry frees every item sharing that path name (e.g., `fn run` and `trait run` defaults); banning `"write"` leaves `"writev"` and `"pwrite64"` unbanned `[E]`.

  

### 15.3 Value-Model Table, Clause Scope, and Escaping

`RLS-15.12` **How Values Appear in Clauses and Specs.** `[D][E]`:

  

|**Rattle Type / Expression**|**AnTT Representation in Clauses / Specs**|
|---|---|
|`u8..u128`, `usize`|`ℕ` (`Prim.Native.Nat`; `-` saturates at 0; `usize` bits from `ThisTarget`/`usize_bits`)|
|`i8..i128`, `isize`|`ℤ` (`RattleIntegers.Integer`: `pos`, `negsuc`, `◌+ℤ◌`, `◌-ℤ◌`, `◌*ℤ◌`, `◌<ℤ◌`, `◌≤ℤ◌`)|
|`bool`|`Bool` (data type: `b ≡ true`, `result ≡ ltb a 3`)|
|`f32`, `f64`|`Float` (`auto` cannot reason about floats)|
|`char`|`ℕ`|
|`&str`, `String`|`List ℕ` (UTF-8 bytes; use `bytes "ab"` from `text.TextBytes`)|
|`Vec<T>`, `[T; N]`, `&[T]`|`List T` (`get_elem? xs i ≡ Some v`, `set xs i v`, `length xs`)|
|`x: &T`|`x.now` (in measures: `now.x`)|
|`x: &mut T`|`x.old` (entry/current) and `x.new` (borrow end; for `&mut [T]`, lengths match)|
|`(A, B, C)`|Flat `A × B × C` with `.0`..`.11` (tuples of 2–12 fields)|
|`Box<T>`|`T` directly|
|`enum E`, `struct S`, `const K`|`types.Variant`, `types.S`, `types.K` (submodule `m`: `types.m-E.Variant`; in `specs/`: `from Rattle.CRATE.types use m-E as E`)|
|`Slot<T>` / `Seen<T>`|`Option T` / snapshot accessed as `s.1`|
|`HashMap`/`HashSet` ; `BTreeMap`/`BTreeSet`|Unordered `List` of entries ; ordered `List` of entries|
|`Cell`, `RefCell`, `OnceCell`, `Mutex`, atomics, `Weak`|Opaque (any two equal in clauses)|
|`a & b`, `x << k`, `x >> k`, `!x` (`u32`)|`bit_and a b`, `x * 2 ^ k % 2 ^ 32`, `x / 2 ^ k`, `2 ^ 32 - 1 - x`|
|Closure captures|`s.part` → `s-part`; `&`-captured `w` → `w` (not `w.now`)|

`RLS-15.13` **Scope, Escaping, and Pattern Binding Inside Clauses.** Clauses see parameters, `result` (exit code in `main`), `specs` (ONLY direct exports of `specs/Lib.antt` — `pub mod Sub` does NOT expose `specs.Sub.x`; re-export via `pub from Sub use *` or `pub use Rattle.CRATE.specs.Sub as sub` `[E]`), `types`, `contracts`, `RattleGenerated.Prelude`, AnTT built-ins (`×`, `→`, `⊥`, `¬`, `tt`, `absurd`), and file-level `ghost { ... };` imports `[D][E]`. Clauses CANNOT call Rattle functions or write unimported full AnTT paths like `std.List.map` `[E]`.

  

- Escape AnTT reserved words (`data`, `record`, `module`, `package`, `open`, `elim`, `axiom`, `abbrev`, `unfold`, `unfolding`, `unfoldable`, `ruleset`, `mutual`, `infix`, `infixl`, `infixr`, `Type`, `coe`, `fcoe`, `tcoe`, `com`, `hcom`) with guillemets: `«data»`, `abbrev pub «open» {𝓁} : open-given {𝓁, _}` `[D]`.
    
- Parameters MUST NOT be named `deriving` or `tt`; naming variables/fields `specs`, `types`, `contracts`, or `length` shadows those names in clauses `[D][E]`.
    
- An unqualified name in an AnTT pattern ALWAYS binds a fresh variable (`Some LIMIT ↦ ...` matches ANY `Some`; write `result ≡ Some types.LIMIT`) `[D][E]`.
    

### 15.4 Type Invariants, Models, `Owns`, Derived Traits, Thread Locals, and `main`

**Entry RLS-15.14: Ghost Fields,** **`impl Model`****, and** **`unsafe impl Owns`**

  

|**Field**|**Specification**|
|---|---|
|ID|`RLS-15.14`|
|Construct|`ghost_field`, `impl Model for T`, `unsafe impl Owns for T`|
|Syntax|`ghost ident: { antt },` (in named struct) ; `impl Model for T { ghost Value = { ... }; ghost T = { λ fields. ... }; [ghost any = { ... };] [ghost facts = { λ it. ... };] }` ; `unsafe impl Owns for T { ghost Value = { ... }; ghost decode = { λ π model. ... }; ghost definition = { ... }; ... }` `[G][D][E]`.|
|Static rules|1. A struct with `impl Owns` MUST NOT have `ghost` invariant fields `[D]`. 2. For `impl Model`, `pub` fields MUST precede private fields; struct named `Value`/`any`/`given` uses `make_Value`/`make_any`/`make_given`; recursive modeled types need `ghost any` when every variant recurs; types recursing through references cannot implement `Model` (`'recur through ...'`) `[D][E]`. 3. A `ghost` field mentioning type parameters' values needs `X-is_parametric` in `Invariants.antt` `[D]`. 4. Optional `impl Owns` members: `facts`, `keeps_invariants = { true }`, `reads_ends = { true }`, `agrees`, `is_elastic = { true }`, `given`, and ghost parameters `ghost allows: { ... };` `[D][E]`.|
|Dynamic rules|Completely erased at runtime `[D]`.|
|Obligations|`ghost` fields generate `invariant_of-NAME`; `ghost facts` proved once as `X-facts-by_hand`; `impl Owns` methods accessing fields are proved by hand (`owned`, `lent`, `pinned`) `[D][E]`.|
|Contract view|Clauses see `Value` instead of raw fields (even in private methods — use `now.fields_of-self.f` in `Invariants.antt`); a modeled type's invariant becomes known inside a method body ONLY after reading a field (`let _ = &self.n;` or `let _n = self.n;`, NOT `let _ = self.n;`) and reaches callers ONLY if repeated in `ensures` `[D][E]`.|
|Differences|Built-in dependent abstraction functions and separation-logic ownership specs `[D]`.|
|Errors|`.n projects from a record, but this has type M-Value`; `recur through 'Link'` `[E]`.|
|Pitfalls|Writing `let _ = self.n;` expecting the invariant to appear; existentials `(it : types.Tally) × ...` ignore `Tally`'s ghost invariant! `[E]`.|
|Provenance|`[G][D][E]`|
|Examples|Positive `[from-seed]`: `impl Model for Even { ghost Value = { ℕ }; ghost Even = { λ n. n }; }`. Negative `[from-external]`: `struct Chain(Link<Chain>); impl Model for Chain ...` (refused).|

`RLS-15.15` **Derived Trait Contracts, Thread Locals,** **`main`****, and Collisions.** Derived `Clone` ensures `is_clone` (equality for `Copy`, else pair); handwritten `Clone` needs `ghost is_clone = { λ a b. b ≡ a };` (and `requires { IsEquality T-Clone.is_clone }` in generic code); `ExactClone` adds `K-Clone-exact` `[D][E]`. Derived `Default`, `Debug` (`shows`), comparisons, and `Hash` propagate field facts; derived `Drop` is `#[total]` iff every field drop is total, non-recursive, no `dyn`, and not `#[partial]` `[D]`. Thread locals have stages `types.POOL-stage` with `AreAlive`, `MayLockAtExit`, and `NAME-exit_level` `[D]`. `main` sits at crate root with zero parameters, MAY return `u8`, and only `main`'s verdict covers syscalls, panics, and heap aborts; other functions access argv via `env.arguments this-call.ends` `[D]`. Hash-based claims MUST name collisions explicitly (`result ≡ file ⊎ Collide result file`) `[D]`.

  

`RLS-15.16` **Known Invariant Front-End Limits.** Automatic invariant verification fails on branches or loops ending with a `&mut` to an array element's field, or `&mut` to a field through an index when the invariant sits behind a reference or `Model`, or writing such fields through two or more indices (`all[i].grid[j][k] = 1`) or while part of the element is borrowed `[E]`.

  

## 16. Proofs

`RLS-16.1` **Generated In-Memory Modules.** For crate `CRATE`, the compiler generates five virtual AnTT modules (never search for them on disk): `Rattle.CRATE.crate.needs`, `Rattle.CRATE.crate.given`, `Rattle.CRATE.crate.goals`, `Rattle.CRATE.contracts`, and `Rattle.CRATE.types` (alongside author-written `Rattle.CRATE.specs` and `Rattle.CRATE.crate.proofs.*`) `[D][E]`.

  

`RLS-16.2` **Mandatory Boilerplate and Module Names.** Every `.antt` file in `proofs/` (or `specs/Impls.antt`) citing goals or invariants MUST open with `[D][E]`:

  

```antt
from RattleGenerated.Prelude use ThisTarget
mod proofs ⦃this_target : ThisTarget⦄ where
```

The module name is `proofs` in `proofs/Lib.antt`, `invariants` in `proofs/Invariants.antt`, `impls` in `specs/Impls.antt`, `impl_proofs` in `proofs/Impls.antt`, and the filename stem elsewhere `[D]`. Every folder `NAME/` under `specs/`, `proofs/`, or `lemmas/` requires a sibling `NAME.antt` containing `pub mod` lines; `proofs/Invariants.antt` takes NO `pub mod` line `[D]`.

  

`RLS-16.3` **Default Tactic and Goal Answering.** Place `pub from Rattle.core.specs.Lemmas.Auto use auto as default_tactic` or `pub ruleset default_tactic = (auto, lem1, lem2)` (or module-scoped `m-default_tactic`) in `proofs/Lib.antt` `[D][E]`. Every unanswered goal is attempted by `default_tactic` `[D]`.

  

- Answer a **single goal** as `pub f-GOAL {𝓁} : needs.f-GOAL-goal {𝓁}` (recommended so `default_tactic` handles the rest) OR **all goals of** **`f`** via `pub f {𝓁} : needs.f-needs {𝓁}` filling every record field `[D][E]`.
    
- Generic functions: `pub f {𝓁} : (g : _) → needs.f-needs {𝓁} g` (record form), whereas single-goal form writes `f-GOAL generics known = ...` `[E]`.
    
- Hidden types (`String`, `HashMap`, etc.): bind requested hidden instances BEFORE generics: `pub f {𝓁} : ⦃h : string-String-read-Hidden {𝓁}⦄ → (g : _) → needs.f-needs {𝓁} g` (omit from `Invariants.antt` unless requested) `[D][E]`.
    

`RLS-16.4` **Item and Goal Naming Patterns.** Module paths use `-` (`m::f` → `m-f`; method `f` on `S<T>` → `impl-S-T-f`; collision `m::uses` → `m-uses-item-1`; second item → `m-item-2-f`; `extern` → `extern-f-2`) `[E]`. Standard goal suffixes: `returns`, `returns-clause-NAME`, `returns-in_err-STEP-clause-NAME`, `CALL-requires`, `CALL-requires-clause-NAME`, `overflow_add-VAR`, `overflow_shr-VAR`, `in_bounds`, `index-requires`, `not_nan_mul-result`, `prove`, `invariant_of-self`, `loop-X-init`, `loop-X-preserved`, `STEP-ends`, `STEP-allowed`, `as_array-rest-allowed`, `NAME-LABEL-goal`, `NAME-drop_at_exit-goal`, `NAME-facts-by_hand`, `NAME-by_hand`, `NAME-asm-by_hand` `[D][E]`.

  

`RLS-16.5` **`known`** **Record Step Fields (****`needs.f-at-GOAL`****).** `[D][E]`:

  

|**Construct**|**Step Field in `known`**|**Sub-Fields**|
|---|---|---|
|Function entry|`args`, `requires`, `target`|Argument names (`args.a`), `requires` (`.NAME`/`.unnamed-2`), target|
|Call `let b = g(a)`|`g` or `g-b`|`.result`, `.ensures` (`.value`/`.NAME`; `.plain`/`.io` for IO; `.lower` after `await`)|
|Operator `let sum = ...`|`sum`|`.result`, `.is`|
|Indexing `a[i]`|`element-a`|`.value`, `.is` (`get_elem? xs i ≡ Some v`)|
|`&mut` borrow / end|`borrow-p`, `end-p`|`.new`, slice `.length`|
|Test|`if-done`, `loop-i-test`, `if-offset-lt1024`|`.is`|
|Match arm / `?`|`in-Some`, `in_ok-x`, `in_err-x`|Variant fields, `.is`|
|Branch join|`if-done`, `match-e`|Changed places, `.io`, `.branch` (`inl way` / `inr way`)|
|Enum tag cast|`match-suit`|`.value`, `.range`, `.branch`|
|Loop|`scan` (label), `loop-i`, `loop-given`|Changed places, `.io`, `.invariant`|
|`prove! { P };`|`prove`|Fact `P`|
|Earlier goal|`at-GOAL`|Earlier goal's `known` record|

`RLS-16.6` **`proofs/Invariants.antt`** **Conventions.** Every entry in `Invariants.antt` MUST be declared `abbrev pub` `[E]`:

  

- Loop invariants (`loop-x = λ now. ...;`) use `now.xs.now` (`&`), `now.v.old` (current `&mut`), `now.args.v.old` (entry `&mut`), and `now.fields_of-self.f` (modeled `self`) `[D][E]`.
    
- Measures (`loop-i-measure = λ now. ...;`) use `now.xs` (NO `.now`) and `now.v` (NO `.old`) `[D][E]`.
    
- Total recursion uses `abbrev pub f-size` (and `T-impl-Drop-drop-size` for total recursive `Box` drops); ghost args use `callee-ghosts = record { ... }` (or `λ args. record { ... }`); parametric ghost fields use `X-is_parametric` `[D][E]`.
    

`RLS-16.7` **Standard Proof Rulesets.** `[D][E]`:

  

|**Ruleset / Lemmas**|**Module Path**|**Domain**|
|---|---|---|
|`auto`, `with_elements`, `with_lists`, `with_powers`|`Rattle.core.specs.Lemmas.Auto`|Arithmetic, lengths, `get_or`, slice/`str` `==`, `1 << k`|
|`elements`, `lengths`, `drop_of_length-le`|`native.List`|`++`, `take`, `drop`, `set`|
|`at_front`, `at_back`, `at_take`, `at_set_same`, `at_set_other`, `take_next`, `drop_next`, `swap_permutes`|`Rattle.core.specs.Lemmas.Unsafe.Elements`|`get_elem?`, index loops, swaps|
|`digit_laws`, `bit_laws`|`native.Bits`|Bit extraction, masks|
|`with_iterators`|`Rattle.alloc.specs.Lemmas.Collecting`|Iterators, `.collect()`|
|`with_maps`|`Rattle.std.specs.Lemmas.Lookups`|Map lookups|
|`lanes`|`Rattle.core.specs.Lemmas.Numbers.Simd`|SIMD lanes|
|`signed`|`Rattle.core.specs.Lemmas.Numbers.Integers.Signed`|Signed division|
|`with_exact_clones`|`[?]` (module path not stated in seed `[D]`)|`ExactClone`|

`RLS-16.8` **Induction, Axioms, Hand Proofs, and Forbidden Shortcuts.** Tactics NEVER perform induction: prove inductive lemmas structurally by cases as `pub` definitions and add them to `default_tactic` `[D][E]`. No axioms are enabled by default; opting into `"Prim.Axiom.lem"` (propositions only) or `"Prim.Axiom.ac"` (sets only) requires listing them in `axioms` on the crate and every dependent crate, and crates CANNOT declare custom axioms `[D]`. Unsafe code, `requires*`, or safe code emitting `"no proof can be generated yet"` requires handwritten separation-logic proofs (`NAME-by_hand` or labeled block `f-LABEL`) per `docs/BY_HAND.md` `[D][E]`. Never pass a build by weakening contracts, strengthening `requires`, or setting `proved = False`/`unproved`/`axioms` unless explicitly asked `[D][E]`.

  

## 17. AnTT as a Language

`RLS-17.1` **Core Type Theory and Term-Based Proofs.** AnTT implements predicative Cartesian cubical type theory with higher inductive types (HITs), Agda-like surface syntax, and no universe cumulativity (`Type 0`, `Type ℓ`) `[D][E]`. There are NO imperative tactic scripts: `omega`, `grind`, `grind_qf`, `cc`, `rw`, `rw⁻¹`, `simp`, `search`, `hlevel`, `grw`, and `first_of` are terms standing where a proof is expected `[D][E]`.

  

`RLS-17.2` **Project Configuration (****`antt-project.json`****) and Modules.** Standalone AnTT projects place `antt-project.json` next to `src/Lib.antt` with keys `"name"`, `"src"`, `"mounts"`, `"native-extensions"` (e.g., `["nat"]`, or `["nat", "char", "string"]` when using `Prim.Native.String` — note Issue `#18`/PR `#39` in `rattle/logic/floats` `[E]`), `"axioms"`, and `"edition"` `[D][E]`. A file `src/Foo.antt` is a module ONLY if its parent declares `pub mod Foo` `[D][E]`. Named modules require their own file; only anonymous section modules `mod _ {A : Type 0} where` may have indented bodies `[E]`.

  

`RLS-17.3` **Explicit Imports and Mandatory Spacing.** AnTT imports **nothing** implicitly (not even `ℕ`, `≡`, `<`, `refl`, or `List`) `[D][E]`. Import items via `from M use a, b as c, ◌+◌` (with `◌` per operand) and modules via `use M as m`; only `pub` declarations can be imported from outside `[D][E]`. **Spaces are mandatory** around every operator and inside list brackets: `a+b` lexes as ONE identifier, and `[1` triggers a `Parse` error — write `a + b` and `[ 1, 2 ]` `[D][E]`.

  

`RLS-17.4` **Core Surface Syntax (****`data`****,** **`record`****, Clauses,** **`elim`****,** **`let`****,** **`where`****,** **`do`****).** `[D][E]`:

  

- `data Tree {ℓ} (A : Type ℓ) : Type ℓ where leaf : Tree A | node : Tree A → A → Tree A → Tree A` (HIT path constructors supported: `swap : ... → x ≡ y`).
    
- `record R : Type 0 where pub f : A; ...`; construct `record { f = a; ... }`; update `record r { f = a }` or nested `record r { p.f = a }`.
    
- Functions bind universe levels `{ℓ}` immediately after the name in the signature ONLY (`size {ℓ} : {A : Type ℓ} → Tree A → ℕ`), followed by clauses; recursion MUST be strictly structural (no `termination_by`).
    
- `elim e [ p ↦ a | q ↦ b ]` takes ONE scrutinee (`elim (f x) [...]`). `(r → ih)` names an induction hypothesis ONLY on direct constructor fields of `elim` (forbidden in clauses and nested patterns `[E]`). `elim t [...]` does NOT refine a goal mentioning `t` — use clauses, function-form `elim [...]`, or `elim t as (λ x. M x) [...]` `[D][E]`.
    
- Lambdas: `λ x. e`; Π-types: `(x : A) → B`; Σ-types: `(x : A) × P x` (flat 0-indexed tuples `.0`, `.1`, `.2`); type ascription: `let x : T = e in body` (NO `(e : T)` syntax); `do` bindings use `←` (`a ← e`, NOT ASCII `<-`) `[E]`.
    
- Implicit term args pass by name `f {A = ℕ}` (bare `{0}` is universe levels ONLY); instances use `⦃m : Monoid A⦄` and `instance abbrev` `[D][E]`.
    
- `where` helpers REQUIRE explicit type signatures, take NO `unfolding`/`abbrev`, and CANNOT call the enclosing function directly `[D][E]`.
    
- Bare holes `name = ?` print NO goal block; write `name x y = ?` or `name = ?h`; `{! e !}` probes a candidate term `[E]`.
    

`RLS-17.5` **Controlled Unfolding ("Definitions Are Shut").** Plain definitions are **opaque** even inside their own file `[D][E]`. Use `abbrev pub` to unfold everywhere (REQUIRED in Rattle `specs/Lib.antt` and `proofs/Invariants.antt`), `unfoldable pub` to allow callers to open a definition via `unfolding f` directly under a signature at the signature's exact column (applies to body only, NEVER signature; MUST be imported directly from the defining module, NOT through `pub from A use *`), and `unfold f in e` to unfold for one term (legal in signatures) `[D][E]`.

  

`RLS-17.6` **Native** **`ℕ`** **vs. Unary** **`std.Nat.ℕ`** **(NEVER Mix!).** Rattle contracts and specs MUST use native `Prim.Native.Nat.ℕ` and `native.List` (`length`, `take`, `drop`, `get_or`, `get_elem?`, `set`), NEVER unary `std.Nat.ℕ` or `std.List.length` `[D][E]`. For native `ℕ`, `omega`/`grind` work and closed arithmetic computes by `refl`, while open expressions like `n + 1`, `n + 0`, `suc m + n` are stuck (bridge via `omega`) `[E]`. Match with `zero` and `suc n`, write indices as `suc n` (never `n + 1`), note `n < m` is `suc n ≤ m`, subtraction stops at `0`, and `n / 0 = 0` `[D][E]`.

  

`RLS-17.7` **Tactics Reference.** Scope-reading tactics (`omega`, `grind`, `grind_qf`, `cc`, `search`, `hlevel`) read hypotheses in scope and accept `only (...)`; rule-only tactics (`rw`, `rw⁻¹`, `simp`, `grw`) use ONLY their explicit lemma list and reject `only` `[E]`. Append `steps n` to raise a tactic's internal budget `[E]`.

  

|**Tactic**|**Purpose**|**Key Rules**|
|---|---|---|
|`omega`|Linear native `ℕ`/`ℤ` arithmetic|Needs `"nat"`; `absurd omega` closes contradictions `[E]`|
|`grind`|Arithmetic + equations + case splits + `%` + products|List lemmas bare; may invent data witnesses `[E]`|
|`grind_qf`|Branching `Bool`/enum/`Option` code|Under `unfolding`; pass lemmas WITH arguments `[D][E]`|
|`cc`|Congruence closure, constructor injectivity/disjointness|Solves `a ≡ b` `[E]`|
|`rw L t` / `rw L at h`|Rewrite once (`← e` reverses; default `t = refl`)|Cannot rewrite pretypes (`RewritesIntoAPretype`) `[E]`|
|`simp L t`|Rewrite repeatedly to normal form|Does NOT unfold shut definitions `[E]`|
|`search L`|Backward lemma chaining|May invent data witnesses `[E]`|
|`hlevel`|`IsProp`, `IsSet`, `Discrete` proofs|Pair with `le_prop` / `native.Bridge` `[E]`|
|`grw L t`|Relational rewriting under `≤`|e.g., `grw (le_trans, h) t` `[E]`|
|`first_of (a, b)`|Sequential fallback|Cheapest tactic first `[E]`|
|`ring` / `lin`|Algebraic solvers (`RattleFloats.Solve.{Rat,Real}`, `lib/solver`)|Reified polynomial / linear real arithmetic `[E]`|

`RLS-17.8` **Lean / Agda Habits to Drop in AnTT.** `[D][E]`:

  

|**Lean / Agda Habit**|**Wrong in AnTT**|**Correct AnTT**|
|---|---|---|
|Tactic blocks|`by omega`, `by simp [a]`|`omega`, `simp (a)`|
|Rewrite sequence|`rw [a, ← b]; exact t`|`rw (a, ← b) t`|
|Holes / inference|`sorry`, `{!!}`, `_` as hole|`?name` (`_` asks inference; `{! e !}` probes)|
|Tight spacing|`a+b`, `[1, 2]`|`a + b`, `[ 1, 2 ]`|
|Arrows / lambdas / forall|`->`, `fun x => e`, `∀ x, P`|`→`, `λ x. e`, `(x : A) → P`|
|Tuples|`p.1`, `⟨a, b⟩`|`p.0`, `(a, b)` (0-indexed, flat `A × B × C`)|
|Equality / paths|`=`, `rfl`, `≠`, `trans`|`≡`, `refl`, `≢`, `p ∙ q`|
|Conditionals / match|`if c then a else b`, `match`|`cond c a b` / `ite d a b`; clauses or `elim`|
|Implicit passing|`f {ℕ}`, `@f`|`f {A = ℕ}` (bare `{0}` is universe level!)|
|Universes / ascription|`Prop`/`Set`, `(e : T)`|`Type 0`/`Type ℓ`; `let x : T = e in ...`|
|Patterns & recursion|`n@(suc m)`, `.x`, `()`, `termination_by`|No as/dot/absurd patterns (`elim i [ ]`, `absurd h`); structural only|
|Declarations|`theorem`/`def`/`example`/`postulate`|Named signature + clauses; `axiom` (if allowed)|

`RLS-17.9` **AnTT CLI, Step Limits, Diagnostics, and Soundness Caveats.** CLI tools: `antt check [--allow-holes] [--no-cache] [--step-limit N] [--timings] [--allow-axioms ...] [--allow-native-ext nat,char,string] FILE|DIR`, `antt info FILE:L:C[-L:C]`, `antt type FILE NAME`, `antt nf FILE NAME`, `antt fmt FILE`, `antt report FILE` (JSON with per-item steps), and `antt print --standalone FILE THEOREM` `[D][E]`. Exit codes: `0` accepted, `1` refused, `2` wrong invocation, `3` resource/step limit met (default 50,000,000 steps per declaration; Rattle cannot raise this limit) `[D][E]`. A `Parse` or `Layout` error (`line-between-two-blocks`, `line-in-a-block-opened-too-far-left`, `line-left-of-the-first-declaration`, `line-under-a-module-header-with-no-where`) voids the entire file `[D][E]`. Common elaborator/kernel errors include `TypeMismatch`, `unsolved ?k`, `CannotInfer`, `ExpectedRecord`, `ExpectedFunctionType`, `ImplicitNotDetermined`, `ImplicitRequired`, `ConstructorOfWrongType`, `NotStructural`, `MissingCases`, `IndexEquationNotSolved`, `RewriteNoOccurrence`, `RewritesIntoAPretype`, `WaitsForWhatItGoesBy`, `OccurrenceCannotBeAbstractedYet`, `RefusedByTheKernel`, `ResourceLimit`, `Scope`, and `DependsOnUnadmitted` `[D][E]`. **Soundness caveats:** AnTT's kernel is new and unread line-by-line by any human; a late rule equated all elements of an empty type; stale `.cache` files previously accepted false theorems after axiom/library edits (clear caches or use `--no-cache` outside Bazel) `[D][E]`.

  

## 18. Build System

`RLS-18.1` **Bazel Crate Layout.** A Bazel package holds `BUILD.bazel`, `src/`, optional `specs/`, `proofs/`, and `lemmas/` `[D]`. Every rule in the package automatically collects `src/`, `specs/`, and `proofs/`; additional variants over the same crate use dotted target names such as `NAME.o3` `[D]`.

  

`RLS-18.2` **Bazel Rules (****`@rattle//bazel:rules.bzl`****).** `[D][E]`:

  

- `rattle_binary`: executable target (generates `NAME`, `NAME.dev`, `NAME.tests`, `NAME.tests.dev`, `NAME.verdict`, `NAME.verdict.axioms`).
    
- `rattle_library`: library crate target.
    
- `rattle_logic`: exposes external AnTT libraries for `specs/`/`proofs/`.
    
- `rattle_exports` and `rattle_join`: export Rattle library symbols for C linking and join them with a `cc_binary`/DSO image (`RLS-14.7`).
    
- `program_test` (`//tests:defs.bzl`): internal repository test macro `[E]`.
    

`RLS-18.3` **Complete Bazel Rule Attribute Catalogue (26 Core Attributes + 2 Foreign-Join Attributes).** `[D][E]`:

  

|**Attribute**|**Rules**|**Meaning & Constraints**|
|---|---|---|
|`name`|All|Target name; prefix before first `.` is crate name (`RLS-5.2`).|
|`deps`|`binary`, `library`|Dependency crates (e.g., `["@rattle//library/std"]`).|
|`test_deps`|`binary`, `library`|Dependencies available only to `#[test]` functions.|
|`o3`|`binary`, `library`|Enables verified O3 optimizing backend (default: dev build).|
|`whole_program`|`binary`|With `o3 = True`, optimizes all crates as one object.|
|`profile`|`binary`|With `o3 = True`, profile file guiding O3 inlining/layout.|
|`fuel`|`binary`, `library`|Dev-build optimization budget (`0` = no inlining; `-1` = compiler default).|
|`stack_size`|`binary`|Stack size in bytes (used when `ulimit -s` is unlimited or > ~21 TiB).|
|`processor`|`binary`, `library`|Target processor profile gating which `asm fn` runs.|
|`const_eval`|`binary`, `library`|Required for `thread_local!`, statics/constants calling library code (`AtomicUsize::new`, `size_of`), or cross-crate `const fn`/layouts.|
|`crate_edition`|`binary`, `library`|Edition (`2015`, `2018`, `2021`, `2024`) for `.rs` files (default `2024`).|
|`crate_features`|`binary`, `library`|`cfg(feature = ...)` flags for `.rs` files.|
|`crate_env`|`binary`, `library`|Key-value env vars for `env!` in `.rs` files.|
|`debug_assertions`|`binary`, `library`|Enables `cfg(debug_assertions)` for `.rs` files.|
|`proved`|`binary`, `library`|`False` skips proofs of target and deps; verified crates MUST NOT depend on unproved ones.|
|`unproved`|`binary`, `library`|Module list omitted from the crate's theorem.|
|`axioms`|`binary`, `library`|AnTT axioms (e.g., `["Prim.Axiom.lem", "Prim.Axiom.ac"]`); EVERY crate above MUST list the same.|
|`logic`|`binary`, `library`|`rattle_logic` target when specs/proofs import external AnTT libraries.|
|`sliced`|`binary`, `library`|Restricts verdict to items reachable from the program.|
|`large`|`binary`, `library`|Reserves extra memory for proving steps.|
|`proof_megabytes`|`binary`, `library`|Explicit MiB memory reservation for proving steps.|
|`threads`|`binary`, `library`|Parallel thread count per step.|
|`table_space`|`binary`|Virtual address space for runtime generic tables (default 256 MiB).|
|`unproved_tests`|`binary`, `library`|Skips proofs on `#[test]` functions.|
|`needs_type_depth`|`binary`, `library`|Raises target type-depth allowance.|
|`visibility`|`logic`, `library`, etc.|Bazel package visibility (required on `rattle_logic`).|
|`crate`|`rattle_exports`, `rattle_join`|Rattle library target to export/join `[E]`.|
|`image`|`rattle_join`|C executable/shared-object target (`cc_binary`) to join `[E]`.|

`RLS-18.4` **Bazel Flags, Verdict Workflow, and Test Commands.** Global flags: `--//bazel:max_type_depth` (default `128`; setting `0` faults every launch and voids claims `[E]`), `--//bazel:max_macro_depth`, and `--output_groups=code` (code only, NO verdict `[E]`) `[D][E]`.

  

- `bazel build //PKG:NAME`: Verifies the entire crate INCLUDING `#[test]` functions; exit `0` is the verdict (produces `NAME.verdict` and `NAME.verdict.axioms`, printing only axioms and unusual-option notes) `[D]`.
    
- `bazel run //PKG:NAME.dev [-- --only PREFIX]`: Incremental recheck (`antt check --allow-holes`); **gives NO verdict** and skips tests (use `NAME.tests.dev` for tests) `[D][E]`.
    
- Tests: `bazel test //PKG:NAME_test`, `bazel test --define checked=off //...`, `bazel test //compiler:proved //compiler:verdicts` `[D][E]`.
    

`RLS-18.5` **`rattle`** **CLI Subcommands and Backend Presets.** Known CLI subcommands `[D][E]`:

  

- `rattle build --unproved --crate-name NAME --output FILE [--library-crates LIST] [--incremental] [--watch] [--fuel N] [--edition ED]`: Unproved compilation without Bazel (NO safety guarantees!).
    
- `rattle expand ROOT --crate-name NAME --output FILE`: Dumps macro expansions with `$name` values (`interface` options).
    
- `rattle object -O3 [--whole-program] [--profile FILE] [--baseline] [--notes]`: Emits `.rtb` (O3) or `.rto` (baseline) objects (`--notes` prints skipped optimization passes and un-inlined `#[inline(always)]` loop calls).
    
- `rattle verdict --image IMAGE --axiom PATH.. [--sliced]`: Manual verdict check.
    
- `rattle bodies`: Summarizes function sizes and bodies for MIR optimization.
    
- Limit options: `--max-type-depth`, `--max-macro-depth`, `--max-implied-bounds` (full `rattle --help` list `[?]`, `UNK-05`).
    
- Three codegen backends share one ABI and refinement theorem: `quick` (dev), `optimizing` (O3, 2 extra IRs, 1-block loop vectorizer up to 128 insns / 512 cells), and `baseline` (single-pass fallback for `--baseline`, `with_witness`, witness constants, >4,096 open-type values, >512 simultaneous borrows, self-storage pointers, or labels in storage) `[E]`.
    

`RLS-18.6` **Compiler Bootstrap Stages (****`./bootstrap.sh`****).** Requires x86-64 Linux with AVX2, 32 GiB RAM, `rustup` (`nightly-2026-08-15` / `rustc 1.99` + `x86_64-unknown-linux-musl`), `gcc`, Bazelisk (`bazel`), Bash 4.4+ (uses `declare -A`), GNU coreutils 8.31+ (uses `env -C`), and `../x86-model` (4–6 h on 12 cores; `./bootstrap.sh build/rattle` ~45 min) `[D][E]`:

  

1. **Stage 0**: Cargo builds `antt`, generates sources, and runs `bootstrap/mounts/generate.sh` `[E]`.
    
2. **Stage 1**: AnTT runs the minimal AnTT-written compiler (`reference/` front end + `bootstrap/` verified backend) to emit `build/stage1/bootstrap` (no prover) `[E]`.
    
3. **Stage 2**: Stage 1 compiles the full compiler with prover and links the AnTT image (`build/stage2/rattle`) `[E]`.
    
4. **Stage 3**: Stage 2 builds a dev-optimized compiler (`build/stage3/rattle`) `[E]`.
    
5. **Stage 4**: Stage 3 builds the full compiler with `-O3 --profile compiler/cli/rattle/profile.txt` (`build/stage4/rattle`) `[E]`.
    
6. **Stage 5**: Stage 4 rebuilds itself at `-O3` with the identical profile (`build/stage5/rattle`); `diff --recursive --brief build/stage4 build/stage5` MUST match byte-for-byte before installing `build/rattle` (unverified binary; `bootstrap/recheck` lets AnTT recheck backend proofs alone for `Claim {0, 0}` programs without `async`, `asm fn`, or FFI) `[D][E]`.
    

## 19. The Rust Dialect

`RLS-19.1` **Activation and Desugaring Model.** Any `.rs` file or module carrying `#![dialect(Rust)]` activates the Rust dialect (inherited by submodules unless `#![dialect(Rattle)]` overrides it) `[D]`. The dialect is trusted syntactic sugar to plain Rattle applied prior to borrow checking, MIR, and logic (proved memory-safe, with NO functional specification) `[D]`. Plain Rattle and dialect modules call each other freely `[D][E]`.

  

`RLS-19.2` **Restrictions in** **`.rs`** **Files.** Contracts, `ghost` items/fields/imports, marks (`#[total]`, `#[never_panics]`, `#[partial]`, `#[unconfined]`), and `#![dialect(...)]` MUST NOT appear in `.rs` files `[D]`. To attach contracts, rename to `.rt` (adding `#![dialect(Rust)]` if desired) or move the contracted items into a `.rt` module `[D][E]`. In `.rs` files, `ensures`, `ghost`, `requires`, and `gen` are ordinary identifiers `[G]`.

  

`RLS-19.3` **Complete 12-Setting Table.** All 12 settings are OFF in plain Rattle (edition 2026) and ON in the Rust dialect `[D]`:

  

|**Setting**|**Rust-Dialect Behavior**|
|---|---|
|`implicit_drop`|Types and generic type parameters implicitly implement/require `Drop`.|
|`implicit_unconditional`|`Fn` bounds/fn pointers implicitly require `Unconditional` (note `dyn Fn` lacks `Unconditional` `[E]`).|
|`implicit_alias_bounds`|Propagates implied bounds on type aliases.|
|`implicit_twins`|`dyn A` implements `DynDebug` when `trait A: Debug`.|
|`checked_operations`|`+ - * / % << >> [i]` check and abort on error; `&s[i..j]` → `s.get(i..j).unwrap()`; `x.sqrt()` and `s.split_at(n)` get precondition-free versions; floats may be NaN.|
|`lossy_casts`|Integer casts truncate; float→int casts saturate.|
|`constants_as_methods`|Trait `const N: usize;` becomes `fn N() -> usize;`.|
|`unsized_syntax`|`?Sized`, `impl A for str`, `type Target = str` work via reference forms (note `&P` under `P: ?Sized` is 1 word even for text `[E]`).|
|`loose_comparisons`|`Ord`/`PartialEq`/`Hash`/sorting/maps use lawless `std::lang::rust::LooseOrd` and loose collections (`from_native`/`into_native`); import `std::lang::rust::native` for lawful ones.|
|`private_in_interfaces`|Relaxes private-in-public interface checks.|
|`resetting_patterns`|Rust-compatible pattern binding reset semantics.|
|`unconfined_by_default`|Crate root only (`.rs` root): crate is unconfined (`println!` works everywhere) and `core`/`alloc` alias `std`.|

`RLS-19.4` **Conditional Compilation, Lints,** **`env!`****, and Editions.** `cfg`, `cfg_attr`, and `cfg!` work ONLY in `.rs` files (`.rt` supports ONLY `cfg(test)`); false `cfg` code and lint attributes (`allow`, `deny`) are erased before all other passes `[D]`. `env!` reads ONLY `crate_env` `[D]`. Edition defaults to **2024** unless `--edition`/`crate_edition` specifies `2015`, `2018`, or `2021` (older crates MUST declare their edition so temporary lock guards drop at the expected point) `[D]`. `HashMap::new()` uses a fixed seed in both dialects `[D]`.

  

`RLS-19.5` **Method-Lookup Gotchas and Residual Proof Obligations.** Library inherent methods beat user trait methods, `Pin` methods match first, and lifetimes are ignored in lookup; invoke `Trait::name(&v)` when a verdict depends on a specific trait method `[D]`. Macros inherit the calling module's dialect settings `[D]`. Even inside the Rust dialect, proofs are STILL required for: (1) calling functions with `requires`, (2) overriding `Iterator::{count, last, nth, nth_back}`, and (3) any explicit termination or no-panic claim `[D]`.

  

## 20. Macros

`RLS-20.1` **`macro_rules!`** **Support (****`PROVISIONAL`****).** Declarative `macro_rules!` macros are supported (Rust Reference + RFC 3698 hygiene and `derive()` rules; Thompson-NFA matcher refusing ambiguous fragments) `[G][D][E]`. Procedural macros, `include_bytes!`, `asm!`, and build scripts are NOT supported `[D]`.

  

`RLS-20.2` **Metavariable Substitution into AnTT Contracts (****`PROVISIONAL`****).** `macro_rules!` rules MAY emit contract clauses, `ghost` fields/members, and marks (`#[total]`, `#[never_panics]`), substituting `$name` into AnTT text as `let`-bound variables `[D]`. Substituted arguments MUST be unsuffixed unsigned integer literals (`255`, `0xff` representing `ℕ`, NO sign and NO suffix), `true`/`false`, or a `specs::...` item path `[D][E]`.

  

`RLS-20.3` **Eight Prohibitions on Macros Writing Contracts (****`PROVISIONAL`****).** Every contract of a crate MUST live in that crate's source. A macro MUST NOT `[D][E]`:

  

1. Write a contract into another crate or into a `.rs` file.
    
2. Write a contract when passed an item argument (a derive MAY unless a macro generated its type).
    
3. Take a contract from its caller (arguments MUST NOT include clauses, `ghost` code, `#[total]`, or `#[never_panics]`).
    
4. Assemble a mark from pieces or pass one on (must spell `#[name]` literally; sole exception: `#[partial]` starting its arguments).
    
5. Let its caller choose a clause's kind.
    
6. Add a `ghost` member to its caller's `impl`.
    
7. Write a contract inside a body (e.g., on a closure or in `prove!`).
    
8. Let its caller name a parameter of a function with clauses (refused in proved builds with `"beside a clause, each parameter must be a name or '_'"`; macro-named parameters keep their plain name in clauses and appear in proofs as `args.count!`).
    

`RLS-20.4` **Derive Macros and Helper Attributes.** Custom declarative derive macros use `#[macro_derive(attributes(error))]` to declare helper attributes placed after `#[derive(...)]` on types, variants, or fields; helper arguments MUST parse as expressions `[D][E]`. Derive macros see variant/field docs as `#[doc = ".."]`, see the type's own doc ONLY when written below `#[derive(...)]` in source text, and see NO comments if an outside type has a `ghost` field or macro-generated doc `[E]`.

  

`RLS-20.5` **Module Generation and** **`rattle expand`****.** A macro MAY write `mod name;` ONLY from `.rs` call sites `[D]`. Inspect expansions and substituted `$name` values via `rattle expand ROOT --crate-name NAME --output FILE` `[D][E]`.

  

## 21. Standard Library Map

`RLS-21.1` **Nine-Crate Layering (Bottom to Top).** Crates using `std` depend on `"@rattle//library/std"` `[D]`:

  

|**Layer**|**Crate**|**Role**|**Documented Modules / Key Types**|**Provenance**|
|---|---|---|---|---|
|1|`core`|No-heap, no-OS foundation (only `intrinsics.rt` and `operations.rt` lack bodies, mapping to MIR ops)|`algebra`, `alloc`, `any`, `array`, `cell` (`Seen`, `Cell`, `RefCell`, `OnceCell`, `LazyCell`, `KeyedCell`), `char`, `clone`, `cmp`, `convert`, `default`, `ffi`, `future`, `hash`, `hint`, `intrinsics`, `iter`, `lang::rust`, `marker` (`Model`, `Owns`, `Unconditional`), `mem`, `num` (`MaybeNan`, `casts::FloatCast`), `object`, `operations`, `ops`, `option`, `panicking`, `patterns`, `prelude`, `process`, `ptr`, `result`, `simd`, `slice`, `slot`, `str`, `sync`, `task`, `time`, `tuple`|`[D][E]`|
|2|`alloc`|Heap-backed containers|`boxed` (`Box`), `vec` (`Vec`, `Zeroable`, `extending`, `fallible`, `growing`, `into_iter`, `raw_parts`, `slots`, `zeroed`, `unproved.rt`)|`[D][E]`|
|3|`os`|Thin Linux 6.18 syscall wrappers, futex locks, `ThreadLocal`|Syscall wrappers, `lock`, `semaphore`, `thread_local`|`[D][E]`|
|4|`access`|Access-control / OS permission layer|`access`|`[D]`|
|5|`heap`|Default heap allocator (`Heap`)|`Heap`|`[D]`|
|6|`global`|Global allocator indirection (`Global`)|`Global` (`#[global_allocator]` or `Heap`)|`[D]`|
|7|`arena`|Single-threaded non-growing arena|`given`, `local` (`arena::local::Arena`)|`[D][E]`|
|8|`bump`|`core`-only thread-local bump allocator|`bump`|`[D][E]`|
|9|`std`|Full standard library|`collections` (`HashMap`, `HashSet`, `BTreeMap`, `BTreeSet`, `VecDeque`, `BinaryHeap`, `LinkedList`), `env`, `fmt`, `fs` (`logged::{Logged, Stream, Accessor}`), `guard`, `io` (`Read`, `Write`, `BufReader`, `BufWriter`, `Cursor`, `vectored`), `lang::rust`, `macros`, `net` (`dns`, `ip`, `tcp`, `udp`, `socket`), `object`, `os::fd`, `path`, `rc`, `slot`, `string`, `sync` (`Arc`, `Mutex`, `RwLock`, `Condvar`, `Latch`, `mpsc`), `thread` (`Scope`, `JoinHandle`)|`[D][E]`|

`RLS-21.2` **Per-Area Contract Coverage Status.** `[D][E]`:

  

|**Library Area**|**Coverage Status**|**Notes**|
|---|---|---|
|Slices, `Vec`, `Slot`, `Box`, `str::chars`, `Option`, `Result`, `Simd`, `Mutex<T, Leveled>`, `io::vectored`, `fs::logged`|**Has functional contracts**|Contracts specify models (`List`, `Option`, UTF-8 `IsUtf8`/`IsBoundary`, syscall `Exchange` logs).|
|`HashMap`/`HashSet`, `BTreeMap`/`BTreeSet`, `VecDeque`, `Mutex<T>`, `RwLock`, `Arc`/`Rc`|**Proved safe / partial functional contracts**|Maps/sets expose entry lists with `#[keyed_by(..)]`; `Arc`/`Rc` counts have NO contracts; `extend` semantics mostly missing.|
|Iterator adapters (`filter`, `map`), `fmt` options, UTF-8/number parsing (partial), Unicode case mapping, `ThreadLocal` retention, `lend`|**Proved safe / no functional contracts**|Memory-safe, but adapter chains cannot easily be folded into functional proofs (`errors.md` #7).|
|`core/src/mem/unproved.rt` (`MaybeUninit::zeroed`, `assume_init_read`, `ManuallyDrop::take/drop`), `core/src/slice/disjoint/unproved.rt`, `alloc/src/vec/unproved.rt`, `std/src/object/unproved.rt`, `align_to`, `offset_of!`, some `Box::new_uninit`/`spare_capacity_mut`|**Unproved**|Reaching any of these prevents a verified verdict (requires `proved = False`).|

`RLS-21.3` **Notable Library Absences.** Missing: `GlobalAlloc`, `ptr::read_volatile`, allocator parameters on `String`/maps/`VecDeque`/`Rc`/`Arc`, `os::linux` wrappers for `mmap`/`mprotect`/`sigaltstack`/`io_uring`, and process spawning (`std::process::Command`) `[D]`.

  

`RLS-21.4` **Library Contract Notation and Spec Imports.** Library contracts use `x.now`, `x.old`/`x.new`, `total_if`, `panics_only_if`, `spec defaults`, `spec rows`, `this-call.lock_limit`, `AreAlive stages this-call`, `partial_triple`/`total_triple`, `acquiring`/`releasing`, `requires io`/`ensures io`/`always io` (`Own`, `Kept`), `requires*`/`ensures*`, `x-model`, `x-mir`, `T-name`, `T-decode ends`, `lifetime-a`, and `D-is_total` `[D]`. Because `specs` inside a library's contract names THAT library's `specs/`, user proofs citing e.g. `specs.utf8.encode` MUST import from the underlying defining path (`use Rattle.core.specs.Text.Utf8 as utf8`), NOT `Rattle.core.specs.utf8` `[E]`.

  

## 22. Guarantees and Trust

`RLS-22.1` **What a Verified Build (****`bazel build`** **Exit 0) Guarantees.** Conditional on a sound Trusted Computing Base (`RLS-22.2`) and Machine Assumptions (`RLS-22.3`), every fair run of a verified binary without foreign code guarantees `[D][E]`:

  

1. **Zero undefined behavior** for every input and every thread schedule.
    
2. **Exact satisfaction of** **`main`****'s contract** (including panic-freedom if stated), refining a fair MIR execution syscall-for-syscall unless killed by an external fatal signal.
    
3. **Termination and deadlock freedom** when `main` is `#[total]`, no thread is starved, and Linux answers runtime syscalls.
    

`RLS-22.2` **Trusted Computing Base (TCB) vs. Untrusted/Verified Components.** `[D][E]`:

  

|**Component**|**Status**|**Audit & Testing History**|
|---|---|---|
|AnTT kernel, elaborator, cache, Rattle–AnTT interface|**TRUSTED**|New; kernel NOT read line-by-line by any human; attacked one morning on an earlier toolchain with nothing false passing, then modified (empty-type equality rule, store/scope changes); stale caches previously accepted false theorems.|
|Rattle front end (source → MIR lowering & contract reader)|**TRUSTED**|Best-effort; compared against an independent compiler; AI audits uncovered dozens of front-end, FFI, and contract bugs (some open/unlisted); silent miscompilations still verify against the wrong MIR.|
|Formal definitions (MIR semantics, program logic, theorem statements, stdlib contracts)|**TRUSTED**|Stdlib contracts rule out heap overflow, use-after-free, and double free.|
|x86-64-v3 & Linux 6.18 formal models|**TRUSTED**|Lean twin tested on real server CPUs and Linux 6.18.66 (≥50,000 calls and 90–350 cases/kind per round; skips ~50% of threaded tests; a few unexplained refused traces); AnTT copy assumed equivalent.|
|Driver, `rattle` executable, bootstrap, musl, Bazel, SHA-256|**TRUSTED**|`rattle` binary is unverified (statically links AnTT + musl); `bootstrap/recheck` lets AnTT alone recheck pure backend proofs.|
|Borrow checker & proof generator|**NOT TRUSTED**|Output independently checked by AnTT (prover survived ~230 adversarial attacks and >1,000 false-claim tests beyond known holes, with one silently ignored module limit).|
|Verified backend (`quick`, `baseline`, `O3`)|**PROVED** (no FFI)|Fuzzed against MIR interpreter; AI audits found zero miscompilations in programs without foreign code.|

`RLS-22.3` **Unchecked Machine and OS Assumptions (****`THREAT_MODEL.md`****,** **`x86/docs/CLAIM.md`****,** **`refinement/DETAILS.md`****).** None are checked at runtime `[D][E]`:

  

- x86-64-v3 processor obeying assumptions A1–A49 (`x86/docs/CLAIM.md`: Accesses A1–A10, Paging A11–A19, Code A20–A21, System regs A22–A26, Start A27, Platform A28–A35, Hypervisor A37–A41, Stuck user code A42–A43, Errata A44–A49) and Linux 6.18 kernel.
    
- No debugger; no external process modifies memory, registers, or executable; process NEVER opens special files like `/proc/self/mem` (even via symlink); fds `0`, `1`, `2` open at startup; sufficient `ulimit`s; no seccomp filter blocking runtime syscalls (`restart_syscall`, `sysinfo`, `getrlimit`, read-only `rt_sigprocmask`/`rt_sigaction`, `exit_group`, `pwritev2` for `report`; note `statmount`, `listmount`, `name_to_handle_at`, `lsm_get_self_attr`, `msgsnd`, `msgrcv` take 1 extra arg vs standard Linux signatures, and `__vdso_clock_gettime` uses ≤4088 bytes of stack).
    
- Only expected signals arrive (`SIGKILL`, subscribed signals, default-fatal non-hardware signals; core-dumping signals only before first thread creation; `SIGPIPE` ignored and unblocked).
    

`RLS-22.4` **Decision Table: Misleading Contracts and Verification Boundaries.** `[D][E]`:

  

|**If you see X...**|**It does **NOT** mean Y...**|**Mechanism / Mitigation**|
|---|---|---|
|`bazel build` exits 0 on `#[total] fn main()`|That `main` cannot abort with `SIGTRAP` or OOM|Stack overflow (permitted at any call), heap/thread/table exhaustion, and `type_overflow` can still abort; always execute the binary!|
|`bazel run //pkg:name.dev` exits 0|A verified verdict or passing tests|`.dev` permits `?` holes and skips tests; only `bazel build` yields a verdict.|
|`bazel build` succeeds on `rattle_library`|That library contracts are sound|Unlinked libraries may contain unproved modules; rely on library contracts only from a verified binary.|
|`ensures { elim result [ Some LIMIT ↦ ⊤ \| None ↦ ⊥ ] }`|That `result` equals constant `LIMIT`|Unqualified `LIMIT` in a pattern binds a fresh variable matching ANY `Some`; write `result ≡ Some types.LIMIT`.|
|`requires { x.new ≡ 0 }` (or `(x).new`)|A meaningful contract|`.new` in a precondition/invariant can silently vacate the contract.|
|`ensures { (it : types.Tally) × P it }`|That `it` obeys `Tally`'s `ghost` invariant|Existentials over structs ignore `ghost` invariants and can fabricate impossible values.|
|`ensures io { ... }`|Physical disk contents|IO contracts constrain Linux syscall `Exchange` logs only.|
|`specs/Allows.antt` banning `"write"`|That writes are impossible (or `main`/`async` limited)|`writev`/`pwrite64` remain unbanned; `Allows.antt` skips `main` and `async`.|
|`spec { ... requires run ensures }` under `#![total]`|That the function remains `#[total]`|Silently overrides `#![total]`/`#![never_panics]` without `#[partial]`.|
|`extern "C"` with `requires`/`ensures`|Verified foreign code or binary|Foreign contracts are unproved axioms (`NAME.verdict.axioms`); verification ends at MIR.|
|`rattle build --unproved` binary|Memory safety|Unproved builds carry ZERO guarantees; even safe code may corrupt memory.|
|Verified `#[total]` executable|Constant-time or side-channel security|Timing, memory usage, caches, and speculation are outside the formal model.|

## 23. Worked Programs

### 23.1 Line-by-Line Analysis of Seed Examples (`[from-seed]`)

`RLS-23.1` **Bounds-Check-Free Accessor (****`at`****).** `[from-seed]` `[D]`: `#[total]` proves panic-freedom and termination; `requires { index < length self.now }` shifts the bounds check onto callers (`&self` → `self.now`); `ensures { specs.IsAt self.now index result.now }` relates the returned `&T` (`result.now`) to the spec predicate; `unsafe { &*self.buffer.as_ptr().add(index) }` executes with zero runtime bounds check and is verified by hand in separation logic.

  

`RLS-23.2` **`max`** **Crate (Spec + Code + Proof).** `[from-seed]` `[D]`: `specs/Lib.antt` exports `abbrev pub larger : ℕ → ℕ → ℕ` (`cond (ltb x y) y x`) using `abbrev` so proofs see through it; `src/lib.rt` declares `#[total] pub fn max(x: u8, y: u8) -> u8 ensures { result ≡ specs.larger x y }`; `proofs/Lib.antt` opens with `from RattleGenerated.Prelude use ThisTarget` and `mod proofs ⦃this_target : ThisTarget⦄ where`, imports `Rattle.a.crate.needs as needs` and `inl, inr`, and fills `pub max {𝓁} : needs.max-needs {𝓁}` with `record { returns = λ known. elim known.if-x-y.branch [ inl way ↦ grind_qf | inr way ↦ grind_qf ] }`.

  

`RLS-23.3` **`Even`** **(Ghost Invariant +** **`Model`****) and** **`Stack<T>`** **(****`Slot<T>`** **+** **`Model`****).** `[from-seed]` `[D]`: `Even` derives `Drop`, asserts `ghost even: { n % 2 ≡ 0 }`, and implements `Model` (`ghost Value = { ℕ }; ghost Even = { λ n. n };`) so `Even::new()` states `ensures { result ≡ 0 }`. `Stack<T>` stores `slots: [Slot<T>; 8]` (seen as `List (Option T)`) and `len: usize` with `ghost packed: { len ≤ 8 × specs.AreFullIn slots 0 len }`, maps `Model` to `List T` via `specs.contents (specs.take len slots)`, and lets `pop(&mut self)` discharge `self.len -= 1` and `self.slots[self.len].take()` from `requires { 0 < length self.old }`.

  

`RLS-23.4` **`count_above`****,** **`small`****, and** **`find`** **Loops.** `[from-seed]` `[D]`: `#![targets("x86_64-linux")]` fixes `usize` to 64 bits; `ghost { from native.List use get_elem? as item_at };` imports `item_at` into `.rt` clauses; `count_above` iterates `for &x in readings` with `loop-x` invariant over `now.x-iterator` in `proofs/Invariants.antt` (no measure needed for `for`); `find` uses named clauses `ensures hit` / `ensures miss` (`returns-clause-hit`/`returns-clause-miss`) over a `while` loop (which needs both `loop-i` and `loop-i-measure`).

  

`RLS-23.5` **`Countdown`** **(****`Seen<T>`****),** **`Score`** **(Trait Ghost Member),** **`counters!`** **(Macro), and** **`normalize`** **(Rust Dialect).** `[from-seed]` `[D]`: `Countdown` stores zero-sized `start: Seen<u32>` and asserts `ghost within: { left ≤ start.1 }`; `Score` puts `ghost value: { Self → ℕ };` and `ensures { result ≡ value self.now };` on the trait while `impl Score for Card` provides only `ghost value = { λ it. it.rank };` and the body; `counters!` substitutes unsuffixed unsigned `$limit` into `requires { count < $limit }`; `normalize` uses `.rs`/`#![dialect(Rust)]` for contract-free memory safety.

  

### 23.2 Ten Complete Constructed Crates (`[constructed — untested]`)

All ten crates below are `[constructed — untested]` from the normative rules of Chapters 2–21 `[I]`.

  

`RLS-23.6` **Crate 1:** **`while`** **Loop with Invariant & Measure (****`sum_prefix`****)** `[constructed — untested]` `[I]`:

  

```bazel
# BUILD.bazel
load("@rattle//bazel:rules.bzl", "rattle_library")
rattle_library(name = "sum_prefix", deps = ["@rattle//library/std"])
```

```rattle
// src/lib.rt
#![targets("x86_64-linux")]

#[total]
pub fn sum_to(n: u32) -> u64
    requires { n ≤ 1000 }
    ensures { result ≡ specs.tri n }
{
    let mut i: u32 = 0;
    let mut acc: u64 = 0;
    while i < n {
        i += 1;
        acc += i as u64;
    }
    acc
}
```

```antt
-- specs/Lib.antt
from Prim.Native.Nat use suc, zero, ℕ, ◌+◌

abbrev pub tri : ℕ → ℕ
tri zero = 0
tri (suc k) = tri k + suc k
```

```antt
-- proofs/Invariants.antt
from RattleGenerated.Prelude use ThisTarget
mod invariants ⦃this_target : ThisTarget⦄ where

from Prim.Native.Nat use ℕ, ◌*◌, ◌+◌, ◌-◌, ◌≤◌
from Rattle.sum_prefix.crate.given use sum_to-given
from Rattle.sum_prefix.specs use tri
from std.Path use ◌≡◌

abbrev pub sum_to {𝓁} : sum_to-given {𝓁, _}
sum_to = record {
  loop-i = λ now. (now.i ≤ now.n) × (now.acc ≡ tri now.i) × (now.acc ≤ now.i * 1000);
  loop-i-measure = λ now. now.n - now.i;
}
```

```antt
-- proofs/Lib.antt
from RattleGenerated.Prelude use ThisTarget
mod proofs ⦃this_target : ThisTarget⦄ where

pub from Rattle.core.specs.Lemmas.Auto use auto as default_tactic
```

`RLS-23.7` **Crate 2: Total Recursion with** **`-size`** **(****`rec_sum`****)** `[constructed — untested]` `[I]` (note: exact generated signature of `sum_rec-size` in `Invariants.antt` is inferred `[I]`):

  

```bazel
# BUILD.bazel
load("@rattle//bazel:rules.bzl", "rattle_library")
rattle_library(name = "rec_sum", deps = ["@rattle//library/std"])
```

```rattle
// src/lib.rt
#![targets("x86_64-linux")]

#[total]
pub fn sum_rec(n: u16) -> u32
    requires { n ≤ 1000 }
    ensures { result ≡ specs.tri n }
{
    if n == 0 {
        0
    } else {
        (n as u32) + sum_rec(n - 1)
    }
}
```

```antt
-- specs/Lib.antt
from Prim.Native.Nat use suc, zero, ℕ, ◌+◌

abbrev pub tri : ℕ → ℕ
tri zero = 0
tri (suc k) = suc k + tri k
```

```antt
-- proofs/Invariants.antt
from RattleGenerated.Prelude use ThisTarget
mod invariants ⦃this_target : ThisTarget⦄ where

from Prim.Native.Nat use ℕ
from Rattle.rec_sum.crate.given use sum_rec-given

-- Exact generated type of f-size is inferred [I] from B9 ("abbrev pub f-size")
abbrev pub sum_rec-size : ℕ → ℕ
sum_rec-size n = n

abbrev pub sum_rec {𝓁} : sum_rec-given {𝓁, _}
sum_rec = record {}
```

```antt
-- proofs/Lib.antt
from RattleGenerated.Prelude use ThisTarget
mod proofs ⦃this_target : ThisTarget⦄ where

pub from Rattle.core.specs.Lemmas.Auto use auto as default_tactic
```

`RLS-23.8` **Crate 3: Linear Enum & Exhaustive Consumption (****`linear_token`****)** `[constructed — untested]` `[I]`:

  

```bazel
# BUILD.bazel
load("@rattle//bazel:rules.bzl", "rattle_library")
rattle_library(name = "linear_token", deps = ["@rattle//library/std"])
```

```rattle
// src/lib.rt
#![targets("x86_64-linux")]

pub struct Ticket {
    id: u32,
}

pub enum Outcome {
    Issued(Ticket),
    Denied(u32),
}

#[total]
pub fn redeem(t: Ticket) -> u32
    ensures { result ≡ t.id }
{
    let Ticket { id } = t;
    id
}

#[total]
pub fn resolve(o: Outcome) -> u32
    ensures { result ≡ specs.outcome_val o }
{
    match o {
        Outcome::Issued(ticket) => redeem(ticket),
        Outcome::Denied(code) => code,
    }
}
```

```antt
-- specs/Lib.antt
from Prim.Native.Nat use ℕ
from Rattle.linear_token.types use Outcome

abbrev pub outcome_val : Outcome → ℕ
outcome_val (Outcome.Issued t) = t.id
outcome_val (Outcome.Denied c) = c
```

```antt
-- proofs/Lib.antt
from RattleGenerated.Prelude use ThisTarget
mod proofs ⦃this_target : ThisTarget⦄ where

pub from Rattle.core.specs.Lemmas.Auto use auto as default_tactic
```

`RLS-23.9` **Crate 4: Model, Ghost Invariant, and** **`Seen<T>`** **(****`bounded_counter`****)** `[constructed — untested]` `[I]`:

  

```bazel
# BUILD.bazel
load("@rattle//bazel:rules.bzl", "rattle_library")
rattle_library(name = "bounded_counter", deps = ["@rattle//library/std"])
```

```rattle
// src/lib.rt
#![targets("x86_64-linux")]

use std::cell::Seen;
use std::marker::Model;

#[derive(Drop)]
pub struct Bounded {
    pub value: u32,
    cap: Seen<u32>,
    ghost within: { value ≤ cap.1 },
}

impl Model for Bounded {
    ghost Value = { ℕ × ℕ };
    ghost Bounded = { λ value cap. (value, cap.1) };
}

impl Bounded {
    #[total]
    pub fn new(limit: u32) -> Bounded
        ensures { result ≡ (0, limit) }
    {
        Bounded { value: 0, cap: Seen::of(&limit) }
    }

    #[total]
    pub fn inc(&mut self)
        requires { self.old.0 < self.old.1 }
        ensures { (self.new.0 ≡ self.old.0 + 1) × (self.new.1 ≡ self.old.1) }
    {
        let _ = &self.cap;
        self.value += 1;
    }
}
```

```antt
-- specs/Lib.antt
from Prim.Native.Nat use ℕ
```

```antt
-- proofs/Lib.antt
from RattleGenerated.Prelude use ThisTarget
mod proofs ⦃this_target : ThisTarget⦄ where

pub from Rattle.core.specs.Lemmas.Auto use auto as default_tactic
```

`RLS-23.10` **Crate 5: Trait with Ghost Member and Named Impl (****`metric_demo`****)** `[constructed — untested]` `[I]`:

  

```bazel
# BUILD.bazel
load("@rattle//bazel:rules.bzl", "rattle_library")
rattle_library(name = "metric_demo", deps = ["@rattle//library/std"])
```

```rattle
// src/lib.rt
#![targets("x86_64-linux")]

#[derive(Clone, Copy)]
pub struct Pair {
    pub x: u16,
    pub y: u16,
}

pub trait Weight {
    ghost weight: { Self → ℕ };

    #[total]
    fn get_weight(&self) -> u32
        ensures { result ≡ weight self.now };
}

impl Weight for Pair {
    ghost weight = { λ p. p.x };

    fn get_weight(&self) -> u32 {
        self.x as u32
    }
}

impl Weight for Pair as BySum {
    ghost weight = { λ p. p.x + p.y };

    fn get_weight(&self) -> u32 {
        (self.x as u32) + (self.y as u32)
    }
}
```

```antt
-- specs/Lib.antt
from Prim.Native.Nat use ℕ
```

```antt
-- proofs/Lib.antt
from RattleGenerated.Prelude use ThisTarget
mod proofs ⦃this_target : ThisTarget⦄ where

pub from Rattle.core.specs.Lemmas.Auto use auto as default_tactic
```

`RLS-23.11` **Crate 6: Closures with Contracts and** **`Unconditional`** **(****`apply_demo`****)** `[constructed — untested]` `[I]`:

  

```bazel
# BUILD.bazel
load("@rattle//bazel:rules.bzl", "rattle_library")
rattle_library(name = "apply_demo", deps = ["@rattle//library/std"])
```

```rattle
// src/lib.rt
#![targets("x86_64-linux")]

use std::marker::Unconditional;

#[total]
pub fn apply_uncond<F: Fn(u8) -> u8 + Drop + Unconditional>(f: F, x: u8) -> u8 {
    f(x)
}

#[total]
pub fn bump_small(n: u8) -> u8
    requires { n < 200 }
    ensures { result ≡ n + 1 }
{
    let step = |v: u8| -> u8
        requires { v < 200 }
        ensures { result ≡ v + 1 }
    {
        v + 1
    };
    step(n)
}
```

```antt
-- specs/Lib.antt
from Prim.Native.Nat use ℕ
```

```antt
-- proofs/Lib.antt
from RattleGenerated.Prelude use ThisTarget
mod proofs ⦃this_target : ThisTarget⦄ where

pub from Rattle.core.specs.Lemmas.Auto use auto as default_tactic
```

`RLS-23.12` **Crate 7: Threads and** **`Mutex<T, Leveled>`** **(****`leveled_demo`****)** `[constructed — untested]` `[I]`:

  

```bazel
# BUILD.bazel
load("@rattle//bazel:rules.bzl", "rattle_library")
rattle_library(name = "leveled_demo", deps = ["@rattle//library/std"])
```

```rattle
// src/lib.rt
#![targets("x86_64-linux")]

use std::sync::{Leveled, Mutex};

#[total]
pub fn read_ordered() -> u32 {
    let high: Mutex<u32, Leveled> = Mutex::with_level(10);
    let low: Mutex<u32, Leveled> = Mutex::with_level(20);
    let g_high = high.lock();
    let g_low = low.lock();
    let total = (*g_high).wrapping_add(*g_low);
    drop(g_low);
    drop(g_high);
    total
}
```

```antt
-- specs/Lib.antt
from Prim.Native.Nat use ℕ
```

```antt
-- proofs/Invariants.antt
from RattleGenerated.Prelude use ThisTarget
mod invariants ⦃this_target : ThisTarget⦄ where

from Rattle.leveled_demo.crate.given use read_ordered-given
from std.Option use some

abbrev pub read_ordered {𝓁} : read_ordered-given {𝓁, _}
read_ordered = record {
  with_level-high-ghosts = record { level = some 2 };
  with_level-low-ghosts = record { level = some 1 };
}
```

```antt
-- proofs/Lib.antt
from RattleGenerated.Prelude use ThisTarget
mod proofs ⦃this_target : ThisTarget⦄ where

pub from Rattle.core.specs.Lemmas.Auto use auto as default_tactic
```

`RLS-23.13` **Crate 8:** **`async fn`****,** **`pin`** **Fields, and** **`canceled`** **(****`async_demo`****)** `[constructed — untested]` `[I]`:

  

```bazel
# BUILD.bazel
load("@rattle//bazel:rules.bzl", "rattle_library")
rattle_library(name = "async_demo", deps = ["@rattle//library/std"])
```

```rattle
// src/lib.rt
#![targets("x86_64-linux")]

#[derive(Drop)]
pub struct Holder<T: Drop> {
    pub pin inner: T,
}

#[total]
pub async fn compute_sum(a: u32, b: u32) -> u32
    requires { a + b < 1000 }
    ensures { result ≡ a + b }
    canceled { ⊤ }
{
    a + b
}
```

```antt
-- specs/Lib.antt
from Prim.Native.Nat use ℕ
```

```antt
-- proofs/Lib.antt
from RattleGenerated.Prelude use ThisTarget
mod proofs ⦃this_target : ThisTarget⦄ where

pub from Rattle.core.specs.Lemmas.Auto use auto as default_tactic
```

`RLS-23.14` **Crate 9:** **`Simd<T, N>`** **Vector Arithmetic (****`simd_demo`****)** `[constructed — untested]` `[I]`:

  

```bazel
# BUILD.bazel
load("@rattle//bazel:rules.bzl", "rattle_library")
rattle_library(name = "simd_demo", deps = ["@rattle//library/std"])
```

```rattle
// src/lib.rt
#![targets("x86_64-linux")]

use core::simd::Simd;

#[total]
pub fn add_lanes(a: Simd<u32, 4>, b: Simd<u32, 4>) -> Simd<u32, 4>
    ensures { length result ≡ 4 }
{
    a + b
}
```

```antt
-- specs/Lib.antt
from Prim.Native.Nat use ℕ
```

```antt
-- proofs/Lib.antt
from RattleGenerated.Prelude use ThisTarget
mod proofs ⦃this_target : ThisTarget⦄ where

from Rattle.core.specs.Lemmas.Auto use auto
from Rattle.core.specs.Lemmas.Numbers.Simd use lanes

pub ruleset default_tactic = (auto, lanes)
```

`RLS-23.15` **Crate 10: Confined Helper + Unconfined** **`main`** **+ IO Contract (****`io_demo`****)** `[constructed — untested]` `[I]` (note: exact import module path and binding name for `specs/Allows.antt` are `[?]`, logged in `UNK-11`):

  

```bazel
# BUILD.bazel
load("@rattle//bazel:rules.bzl", "rattle_binary")
rattle_binary(name = "io_demo", deps = ["@rattle//library/std"])
```

```rattle
// src/main.rt
#![targets("x86_64-linux")]

#[total]
fn pure_exit_code(x: u8) -> u8
    requires { x < 100 }
    ensures { result ≡ x }
{
    x
}

fn no_op_io()
    requires io { ⊤ }
    ensures io { io.new ≡ io.old }
{
}

#[unconfined]
#[partial]
fn main() -> u8 {
    let code = pure_exit_code(0);
    no_op_io();
    println!("status: {}", code);
    code
}
```

```antt
-- specs/Lib.antt
from Prim.Native.Nat use ℕ
```

```antt
-- proofs/Lib.antt
from RattleGenerated.Prelude use ThisTarget
mod proofs ⦃this_target : ThisTarget⦄ where

pub from Rattle.core.specs.Lemmas.Auto use auto as default_tactic
```

## 24. Unknowns and Open Questions Register

`RLS-24.1` **Consolidated Unknowns Register (Every Seed B15 & B16 Hole Audited).** `[D][E][I][?]`:

  

|**ID**|**Open Question (Seed B15/B16)**|**Status**|**Sources Checked**|**Resolution or Best Hypothesis `[I]`**|
|---|---|---|---|---|
|`UNK-01`|Exact predicate of `Characters.antt::has_forbidden` and numeric value of `MAX_FILE_BYTES`.|**Partially Resolved**|Syntax specs, GitHub Issue `#19`, `aq-score.com` `[E]`.|AnTT rejects `U+000D` (CRLF) `[E]`; non-ASCII outside strings/comments lexes as `Unknown` `[G]`. Exact `has_forbidden` byte predicate (likely control/NUL/BiDi chars `[I]`) and `MAX_FILE_BYTES` value remain `[?]`.|
|`UNK-02`|Meaning of hint attributes (`Hints.antt`, `at_hinted_call`, `at_tool`).|**Partially Resolved**|Valauskas audit (`modulovalue.com`, Issue `#53`) `[E]`.|Hints are semantically ignored attributes (e.g., `#[allow(...)]`) allowed before arms/params/stmts/fields/closures and dropped after stray-token checks (Bug #1 before char/string/byte literals) `[E]`. Internal combinators `at_hinted_call`/`at_tool` remain `[?]`.|
|`UNK-03`|Semantics of `do { } finally { }` and `for "name" { ... }`.|**Split** (`for` Resolved; `do..finally` Unresolved)|`modulovalue.com`, `logic/assembly`, `zlib/README.md`, `reference` index `[E]`.|`for "target" { ... }` is **RESOLVED**: target-specific clause for `asm fn` (`machine_code [...]`) and per-target contracts `[E]`. `do { } finally { }` parses to `do_finally(body, cleanup)` (`finally.rt` exists in `reference/tests`), likely running cleanup on non-panicking exit `[I]`; exact rules remain `[?]`.|
|`UNK-04`|Exhaustive closed list of built-in attributes and derives (`Names/Attributes.antt`).|**Partially Resolved**|`GUIDE.md`, `REFERENCE.md`, `MACROS.md`, `core`/`std` sources `[D][E]`.|33+ attributes documented in Appendix A (`total`, `never_panics`, `partial`, `unconfined`, `derive`, `derive_where`, `may_dangle`, `keyed_by`, `default_in_dyn`, `*_form`×8, `macro_derive`, `track_caller`, `test`, `global_allocator`, `targets`, `dialect`, `repr`, `inline`, `cfg`, `cfg_attr`, `lang`, `doc`, `allow`, `deny`, `unsafe`). Exhaustive closed table from `Names/Attributes.antt` remains `[?]`.|
|`UNK-05`|Complete `rattle --help` CLI options and all Bazel rule definitions (`bazel/*.bzl`).|**Substantially Resolved**|`rattle/README.md`, `GUIDE.md`, `bootstrap.sh`, `rules.bzl` excerpt `[E]`.|Subcommands (`build`, `expand`, `object`, `verdict`, `bodies`) and rules (`rattle_binary`, `rattle_library`, `rattle_logic`, `rattle_exports`, `rattle_join`, `program_test`) documented in Chapter 18 `[E]`. Exact defaults of `LIMIT_ATTRIBUTES`/`MALLOC_TUNING` and full `rattle --help` remain `[?]`.|
|`UNK-06`|Full standard library module inventory and per-function contracts.|**Substantially Resolved** (inventory) / **Open** (per-fn)|Standard library bundle indexes (`core`, `alloc`, `arena`, `bump`, `std`, `os`, `heap`) `[E]`.|Top-level crates, modules, and `unproved.rt` list documented in Chapter 21 `[E]`. Complete per-function contract table across 1,145+ library files remains `[?]`.|
|`UNK-07`|Exact inductive definition of MIR syntax (`logic/semantics/language/src/Syntax.antt`).|**Partially Resolved**|`RELATED_WORK.md`, `logic/` indexes, `backend` docs `[E]`.|Structural design established (Wasm blocks/exits, MiniRust bytes/provenance, Swift witnesses, ITrees/CTrees, VIP, `with_witness`, `aggregate`, `ptr`, `Scalar`). Exact `Syntax.antt` constructor list remains `[?]`.|
|`UNK-08`|Exhaustive generated goal names per construct.|**Substantially Resolved**|`derivation/README.md`, `errors.md`, `zlib`/`proved` proofs `[E]`.|Primary goal and `known` field conventions documented in `RLS-16.4`–`RLS-16.5` `[E]`. Any rare unprinted internal goal suffix remains `[?]`.|
|`UNK-09`|Precise syntax of `asm fn` and `extern "Rattle"` / FFI.|**Substantially Resolved**|`logic/assembly`, `zlib/README.md`, FFI docs `[E]`.|`asm fn` syntax/instructions/proofs and C library linking (`rattle_exports`/`rattle_join`) documented in Chapter 14 `[E]`. Exact linking ABI of `extern "Rattle"` items remains `[?]`.|
|`UNK-10`|Borrow-checker corner cases (`compiler/borrowck/README.md`).|**Unresolved**|`RELATED_WORK.md`, `borrowck` searches `[E]`.|Polonius + RFC 2025 two-phase + `rustc` conflict/reborrow lineage confirmed `[E]`; the specific "Corner cases" section remains `[?]`.|
|`UNK-11`|`Notation.antt`, `Literals.antt` escapes, `ItemText.antt`, exact `Ast.antt` constructors for `qualifier`/`attribute`/`visibility`, `Allows.antt` exact imports, `with_exact_clones` module path, complete `RattleGenerated.Prelude` list.|**Partially Resolved**|`skills/rattle/SKILL.md`, `logic/generated` index `[D][E]`.|55 documented `RattleGenerated.Prelude` symbols listed in Appendix A; literal goal exemptions resolved `[E]`. Remaining internal combinators, escape table, `Allows.antt` module path, and `with_exact_clones` path remain `[?]`.|
|`UNK-12`|Exact text of `x86-user/docs/CLAIM.md` U1–U13 and exact `lean-toolchain`/`.bazelversion` pins.|**Partially Resolved**|`x86/docs/CLAIM.md`, `x86-user/docs/COVERAGE.md`, `aq-score.com`, `NOTICE`, `bootstrap/notices.md` `[E]`.|Rust pin (`nightly-2026-08-15`/`rustc 1.99`), Linux 6.18.66 / 6.7+, Bash 4.4+, coreutils 8.31+, musl 1.2.5/1.2.6, third-party notices, and `x86` A1–A49 resolved `[E]`. Exact text of U1–U13 and `lean-toolchain`/`.bazelversion` strings remain `[?]`.|
|`UNK-13`|Provisional features and post-2026-12-17 reported bugs.|**Resolved**|`GUIDE.md`, `REFERENCE.md`, `MACROS.md`, `modulovalue.com`, `aq-score.com`, GitHub Issues `[D][E]`.|Provisional features tagged `PROVISIONAL`; post-release issues (`#53` 3 parser bugs, `#8`, `#13`, `#18`/PR `#39`, `#19`/PR `#40`, OOB panic omission) integrated across Chapters 4, 12, and 17 `[E]`.|

## 25. LLM Failure Atlas (105 Concrete Mistakes)

`RLS-25.1` Each entry pairs a high-frequency LLM error from Rust, Lean 4, or Agda habits with the correct Rattle/AnTT form and governing rule `[G][D][E]`:

  

### 25.1 Ownership, Linearity, and `Drop` (1–14)

|**#**|**Wrong Code**|**Right Code**|**Rule**|
|---|---|---|---|
|1|`struct S { x: u8 } fn f() { let s = S { x: 1 }; }`|`#[derive(Drop)] struct S { x: u8 } fn f() { let s = S { x: 1 }; }`|`RLS-7.1`|
|2|`fn ignore<T>(x: T) {}`|`fn ignore<T: Drop>(x: T) {}`|`RLS-7.2`|
|3|`#[derive(Drop)] struct Tag<T>(PhantomData<T>);`|`#[derive_where(Drop)] struct Tag<T>(PhantomData<T>);`|`RLS-7.3`|
|4|`fn f(b: Box<dyn Show>) {}`|`fn f(b: Box<dyn Show + Drop>) {}`|`RLS-6.8`|
|5|`fn f(g: impl Fn(u8) -> u8) {}`|`fn f(g: impl Fn(u8) -> u8 + Drop + Unconditional) {}`|`RLS-6.8`|
|6|`match opt_lin { Some(_) => unreachable!(), None => {} }`|`match opt_lin { Some(_v) => unreachable!(), None => {} }`|`RLS-7.5`|
|7|`for item in linear_iter { consume(item); }`|`while let Some(item) = linear_iter.next() { consume(item); }`|`RLS-7.5`|
|8|`let S { a, _ } = linear_s;` (linear second field)|`let S { a, b } = linear_s; consume(b);`|`RLS-7.5`|
|9|`async fn f(x: Linear) { step().await; consume(x); }`|Consume `x` before `.await` (no linear values across `.await`).|`RLS-13.5`|
|10|`impl Drop for HasLinearField { fn drop(&mut self) {} }`|Remove `impl Drop` or make every field `Drop`.|`RLS-7.3`|
|11|`let f = s.field;` (out of custom-`Drop` `s`)|`let f = mem::take(&mut s.field);` or `ManuallyDrop`|`RLS-7.4`|
|12|`#[derive(Drop)] #[total] enum Tree { Node(Vec<Tree>) }`|`#[derive(Drop)] #[partial] #[never_panics] enum Tree { Node(Vec<Tree>) }`|`RLS-7.4`|
|13|`#[derive(Drop)] #[total] enum List { Cons(u8, Box<List>), Nil }` alone|Add `List-impl-Drop-drop-size` in `proofs/Invariants.antt`.|`RLS-7.4`|
|14|Letting `Slot<T>` go out of scope expecting `T` to drop|Call `slot.take()` or `slot.clear()` (`Slot` never drops `T`).|`RLS-14.2`|

### 25.2 Operators, Arithmetic, Casts, and Floats (15–26)

|**#**|**Wrong Code**|**Right Code**|**Rule**|
|---|---|---|---|
|15|`fn inc(x: u8) -> u8 { x + 1 }`|`fn inc(x: u8) -> u8 requires { x < 255 } { x + 1 }`|`RLS-10.2`|
|16|`fn wrap(a: u32, b: u32) -> u32 { a + b }` (intending wrap)|`fn wrap(a: u32, b: u32) -> u32 { a.wrapping_add(b) }`|`RLS-10.2`|
|17|`fn div(a: i32, b: i32) -> i32 requires { b ≢ pos 0 } { a / b }`|Also exclude `a = i32::MIN, b = -1`.|`RLS-10.3`|
|18|`fn shl(x: u32, k: u32) -> u32 { x << k }`|`fn shl(x: u32, k: u32) -> u32 requires { k < 32 } { x << k }`|`RLS-10.4`|
|19|`fn get(xs: &[u8], i: usize) -> u8 { xs[i] }`|`fn get(xs: &[u8], i: usize) -> u8 requires { i < length xs.now } { xs[i] }`|`RLS-10.5`|
|20|`fn cast(n: usize) -> u64 { n as u64 }` (without target)|Add `#![targets("x86_64-linux")]` at crate root.|`RLS-5.6`|
|21|`fn trunc(x: u32) -> u8 { x as u8 }` (expecting truncation)|Add `requires { x < 256 }` or write `(x & 0xff) as u8`.|`RLS-10.6`|
|22|`fn dbl(x: f64) -> f64 { x * 2.0 }` (expecting `auto` proof)|Use `MaybeNan<f64>` (`m * 2.0`) or `RattleFloats` proofs.|`RLS-6.3`|
|23|`let y: MaybeNan<f64> = 2.0 * m;`|`let y: MaybeNan<f64> = m * 2.0;`|`RLS-6.3`|
|24|`let x = MaybeNan::new(1.0f32);`|`let x = MaybeNan::<f32>::new(1.0f32);`|`RLS-6.3`|
|25|`fn total_len<T>(a: &[T], b: &[T]) -> usize { a.len() + b.len() }`|Add `requires { length a.now + length b.now < 2 ^ 32 }` (ZST slices).|`RLS-10.2`|
|26|`let n = x as usize.min(10);`|`let n = (x as usize).min(10);`|`RLS-4.4`|

### 25.3 Rattle Syntax, Lexing, and Parser Hazards (27–38)

|**#**|**Wrong Code**|**Right Code**|**Rule**|
|---|---|---|---|
|27|`if a < b < c { ... }`|`if a < b && b < c { ... }`|`RLS-4.3`|
|28|`if Point { x: 0 } == p { ... }`|`if (Point { x: 0 }) == p { ... }`|`RLS-4.5`|
|29|`let r#requires = 1;` (in `.rt`)|Rename (`requires`/`ensures`/`ghost` cannot be `r#` raw idents).|`RLS-3.9`|
|30|`let r#self = 1;` or `let r#crate = 1;`|Rename (`_`, `self`, `Self`, `crate`, `super` cannot be `r#`).|`RLS-3.9`|
|31|`union U { a: u32, b: f32 }`|Unsupported; use `enum` or raw memory.|`RLS-3.7`|
|32|`static mut G: usize = 0;`|Use `Mutex`, atomics, or `ThreadLocal`.|`RLS-4.17`|
|33|`fn f(x: &pin u8) {}`|`fn f(x: &pin const u8) {}` or `fn f(x: &pin mut u8) {}`|`RLS-6.5`|
|34|`let c = \|x: u8\| -> u8 ensures { result ≡ x } x;`|`let c = \|x: u8\| -> u8 ensures { result ≡ x } { x };`|`RLS-4.7`|
|35|`match c { #[allow(unreachable_patterns)] 'a' => 1, _ => 0 }`|Omit hint before char/string/byte literal (Parser Bug #1).|`RLS-4.10`|
|36|`trait Shown: spec {}`|`trait Shown: spec + Sized {}` or rename trait (Parser Bug #2).|`RLS-4.10`|
|37|`fn f() -> impl Copy for "x86-64-v3" { .. } { 1 }`|Use concrete return type with `for "..."` (Parser Bug #3).|`RLS-4.10`|
|38|`prove! { -- unmatched " quote\n 1 ≡ 1 };`|Keep `{`, `}`, `"`, `/*` balanced inside AnTT comments in bodies.|`RLS-2.4`|

### 25.4 Contracts, Clauses, Value Models, and Scoping (39–57)

|**#**|**Wrong Code**|**Right Code**|**Rule**|
|---|---|---|---|
|39|`fn f<T>(x: T) ensures { ⊤ } where T: Copy { x }`|`fn f<T>(x: T) where T: Copy ensures { ⊤ } { x }`|`RLS-15.2`|
|40|`requires { b }` (for `b: bool`)|`requires { b ≡ true }`|`RLS-6.4`|
|41|`requires { x < 100 }` (for `x: i32`)|`requires { x <ℤ pos 100 }`|`RLS-6.2`|
|42|`ensures { result ≡ -5 }` (for `i32`)|`ensures { result ≡ pos 0 -ℤ pos 5 }`|`RLS-6.2`|
|43|`ensures { result ≡ xs.len() }`|`ensures { result ≡ length xs.now }`|`RLS-15.12`|
|44|`ensures { result ≡ specs.max(a, b) }`|`ensures { result ≡ specs.max a b }`|`RLS-15.12`|
|45|`requires { index < length xs }` (for `xs: &[u8]`)|`requires { index < length xs.now }`|`RLS-6.5`|
|46|`ensures { xs.now ≡ xs.old ++ [ v ] }` (for `&mut Vec`)|`ensures { xs.new ≡ xs.old ++ [ v ] }`|`RLS-6.5`|
|47|`requires { xs.new ≡ [] }`|Never reference `.new` in `requires` or invariants.|`RLS-15.3`|
|48|`ensures { elim result [ Some LIMIT ↦ ⊤ \| None ↦ ⊥ ] }`|`ensures { result ≡ Some types.LIMIT }`|`RLS-15.13`|
|49|`ensures { result ≡ "ab" }` (for `&str`)|`ghost { from text.TextBytes use bytes };` + `result ≡ bytes "ab"`|`RLS-15.12`|
|50|`ensures { std.List.length xs.now ≡ 0 }`|Use `length xs.now` or `ghost { from ... use ... };`.|`RLS-15.13`|
|51|`ghost { from std.List use * };`|`ghost { from std.List use map, reverse };`|`RLS-4.19`|
|52|`ghost { from M use text };`|`ghost { from M use text as my_text };`|`RLS-4.19`|
|53|`fn f(data: u8) ensures { data < 10 }`|`fn f(data: u8) ensures { «data» < 10 }`|`RLS-15.13`|
|54|`fn f(length: usize, xs: &[u8]) ensures { length < length xs.now }`|Rename parameter `len` (`length` shadows prelude `length`).|`RLS-15.13`|
|55|`fn f(deriving: u8)` or `fn f(tt: u8)` with clauses|Rename parameter (`deriving` and `tt` forbidden in clauses).|`RLS-15.13`|
|56|`#[total] fn main() { println!("hi"); }`|`#[unconfined] #[partial] fn main() { println!("hi"); }`|`RLS-15.9`|
|57|`#[test] fn t() { assert_eq!(f(), 1); }` in `#![total]` crate|`#[test] #[partial] fn t() { assert_eq!(f(), 1); }`|`RLS-15.9`|

### 25.5 Models, Invariants, Traits, and Generics (58–68)

|**#**|**Wrong Code**|**Right Code**|**Rule**|
|---|---|---|---|
|58|`struct M { priv_a: u8, pub b: u8 }` with `impl Model`|Declare `pub b: u8` BEFORE `priv_a: u8`.|`RLS-4.14`|
|59|`struct Bad { p: *mut u8, ghost g: { ⊤ } }` + `unsafe impl Owns`|Remove `ghost` field (use `ghost facts` in `impl Owns`).|`RLS-15.14`|
|60|`impl Trait for S { fn m(&self) -> u8 ensures { ... } { ... } }`|Put `ensures` on `trait Trait` over a `ghost` member.|`RLS-4.16`|
|61|Assuming modeled `self`'s invariant without reading a field|Insert `let _ = &self.field;` or `let _f = self.field;` (NOT `let _ = self.field;`).|`RLS-15.14`|
|62|Reading `now.self.n` in `Invariants.antt` for modeled `self`|Write `now.fields_of-self.n`.|`RLS-16.6`|
|63|`#[never_panics] fn keep<T: Foo>(x: T)` calling no bound method|Use `panics_only_if { ⊥ }` for unconditional panic-freedom.|`RLS-15.5`|
|64|Handwritten `impl PartialEq for A` without `specs/Impls.antt`|Add `impl-PartialEq-for-A-eq` in `specs/Impls.antt` and laws in `proofs/Impls.antt`.|`RLS-9.5`|
|65|`c.set(3); c.get()` expecting `ensures { result ≡ 3 }`|`Cell` is opaque in clauses; pass `&mut` instead.|`RLS-15.12`|
|66|Using `Box<dyn S>` in `#[total]` code expecting totality|Use `<B: S>` generics or an `enum` of concrete impls.|`RLS-6.8`|
|67|`#[repr(C)] enum E { A, B }`|Remove `#[repr(C)]` on enums.|`RLS-4.15`|
|68|Writing `o.map(\|x\| v.push(*x))` in verified code|Use `if let Some(x) = o { v.push(*x); }` or a `for` loop.|`RLS-21.2`|

### 25.6 Concurrency, Locks, and Async (69–74)

|**#**|**Wrong Code**|**Right Code**|**Rule**|
|---|---|---|---|
|69|`let g = mutex.lock().unwrap();`|`let g = mutex.lock();`|`RLS-13.2`|
|70|`let r = handle.join().unwrap();`|`let r = handle.join();`|`RLS-13.1`|
|71|Locking `Mutex<T, Leveled>` level 1 then level 2|Lock highest level first, then lower levels (2 then 1).|`RLS-13.2`|
|72|Calling non-total function while holding leveled mutex guard|Make every call while holding a leveled lock `#[total]`.|`RLS-13.2`|
|73|`async fn f() spec { λ run. ... } {}`|Use `requires`/`ensures`/`canceled`.|`RLS-13.5`|
|74|`async \| requires { ⊤ } { 1 }`|Use `async { ... }` block or `async fn`.|`RLS-13.5`|

### 25.7 AnTT Syntax, Opacity, Tactics, and Proofs (75–96)

|**#**|**Wrong Code**|**Right Code**|**Rule**|
|---|---|---|---|
|75|Writing `.antt` file with zero imports (`f : ℕ → ℕ`)|Import `ℕ`, `≡`, `<`, `List`, etc. from `RattleGenerated.Prelude`.|`RLS-17.3`|
|76|`from std.Nat use ℕ` in Rattle `specs/Lib.antt`|`from Prim.Native.Nat use ℕ` (or `RattleGenerated.Prelude`).|`RLS-17.6`|
|77|`pub f : ℕ → ℕ` in `specs/Lib.antt` (shut!)|`abbrev pub f : ℕ → ℕ`|`RLS-17.5`|
|78|`pub f {𝓁} : f-given {𝓁, _}` in `Invariants.antt`|`abbrev pub f {𝓁} : f-given {𝓁, _}`|`RLS-16.6`|
|79|`a+b` or `[1, 2]` in AnTT|`a + b` and `[ 1, 2 ]`|`RLS-17.3`|
|80|`by omega` or `rw [a, ← b]; refl`|`omega` and `rw (a, ← b) refl`|`RLS-17.8`|
|81|`fun x => x + 1` or `∀ x, P x`|`λ x. x + 1` and `(x : ℕ) → P x`|`RLS-17.8`|
|82|`p.1` and `p.2` for pair fields|`p.0` and `p.1` (0-indexed).|`RLS-17.8`|
|83|`f {ℕ} x`|`f {A = ℕ} x` (bare `{0}` is universe level only).|`RLS-17.4`|
|84|`(e : T)` type ascription|`let x : T = e in ...`|`RLS-17.4`|
|85|`elim f x [ ... ]`|`elim (f x) [ ... ]`|`RLS-17.4`|
|86|`elim x [ zero ↦ ... \| suc n ↦ ... ]` expecting goal refinement|Use clauses, `elim [...]`, or `elim x as (λ k. M k) [...]`.|`RLS-17.4`|
|87|Matching `n + 1` or proving `suc i ≡ i + 1` by `refl`|Match `suc n`; bridge `i + 1 ≡ suc i` with `omega`.|`RLS-17.6`|
|88|`pub mod Sizes` in `specs/Lib.antt`, citing `specs.Sizes.x` in `.rt`|Add `pub from Sizes use *` or `pub use Rattle.CRATE.specs.Sizes as sizes`.|`RLS-15.13`|
|89|`unfolding f` after importing `f` via `specs/Lib.antt` re-export|Import `f` directly from its defining file `Rattle.CRATE.specs.A`.|`RLS-17.5`|
|90|Using `omega` on `for i in a..b` counter step|Use `grind_qf` or `auto` (`(i + 1) % address_space target`).|`RLS-11.5`|
|91|Writing `now.xs.now` in `loop-i-measure`|Write `now.xs` in measures (`now.xs.now` in invariants).|`RLS-16.6`|
|92|Writing `now.v.new` in a loop invariant for `&mut v`|Write `now.v.old` (current) and `now.args.v.old` (entry).|`RLS-16.6`|
|93|Expecting `grind`/`auto` to do induction|Prove recursive `pub` lemma by cases and add to `default_tactic`.|`RLS-16.8`|
|94|Using `known.g.ensures` directly as equality|Project `known.g.ensures.value` (or `.ensures.NAME`).|`RLS-16.5`|
|95|Writing `pub mod Invariants` inside `proofs/Lib.antt`|Omit `pub mod Invariants`.|`RLS-16.2`|
|96|Saving `.antt` files with Windows CRLF (`\r\n`)|Save with Unix LF (`\n`) only.|`RLS-2.6`|

### 25.8 Build, Macros, Dialect, and Workflow (97–105)

|**#**|**Wrong Code / Action**|**Right Code / Action**|**Rule**|
|---|---|---|---|
|97|`thread_local!` or `AtomicUsize::new(0)` static without `const_eval`|Add `const_eval = True` in `BUILD.bazel`.|`RLS-18.3`|
|98|Treating `bazel run //pkg:name.dev` exit 0 as verified|Run `bazel build //pkg:name` for a real verdict.|`RLS-18.4`|
|99|Adding `#[total]` or `ensures` inside a `.rs` file|Rename to `.rt` (optionally with `#![dialect(Rust)]`).|`RLS-19.2`|
|100|Naming a user crate `alloc`, `os`, `access`, `heap`, or `global`|Choose a non-reserved identifier crate name.|`RLS-5.2`|
|101|Having both `src/foo.rt` and `src/foo.rs` for `mod foo;`|Keep exactly one file per module.|`RLS-5.1`|
|102|Passing `255u8` or `-1` into a `macro_rules!` AnTT clause|Pass unsuffixed unsigned literal `255` (`ℕ` only).|`RLS-20.2`|
|103|Macro passing caller `$x:ident` as parameter of contracted fn|Name parameter inside macro itself (or `_`).|`RLS-20.3`|
|104|Benchmarking `asm fn` with `rattle build --unproved`|Benchmark with a proved `o3 = True` build.|`RLS-14.5`|
|105|`#[test]` calling `assert!` in `#![total]` crate without `#[partial]`|Add `#[partial]` to the test function.|`RLS-15.9`|

## 26. Conformance Checklist (160 Yes/No Self-Checks)

`RLS-26.1` Before emitting any Rattle crate, verify every applicable check `[G][D][E]`:

  

### 26.1 Crate Layout and `BUILD.bazel` (1–20)

1. Is the crate name (target prefix before `.`) a valid non-keyword identifier? (`RLS-5.2`)
    
2. Is the crate name NOT `alloc`, `os`, `access`, `heap`, or `global`? (`RLS-5.2`)
    
3. Does the crate root exist at `src/main.rt` or `src/lib.rt` (or `.rs` for dialect)? (`RLS-5.1`)
    
4. Does every `mod name;` match at most ONE of `name.rt`, `name.rs`, `name/mod.rs`? (`RLS-5.1`)
    
5. Does `BUILD.bazel` load from `"@rattle//bazel:rules.bzl"` (or `"//bazel:rules.bzl"` inside repo)? (`RLS-18.2`)
    
6. Are all dependencies (e.g., `"@rattle//library/std"`) listed in `deps`? (`RLS-18.3`)
    
7. Is `const_eval = True` set if using `thread_local!`, `AtomicUsize::new`, `size_of`, or cross-crate `const fn` in statics/constants? (`RLS-18.3`)
    
8. Are any classical `axioms = [...]` listed identically on every dependent crate? (`RLS-16.8`)
    
9. Are `proved = False`, `unproved`, and `axioms` omitted unless explicitly requested? (`RLS-16.8`)
    
10. Does every subfolder `NAME/` in `specs/`, `proofs/`, `lemmas/` have a sibling `NAME.antt` with `pub mod` lines? (`RLS-16.2`)
    
11. Is `pub mod Invariants` omitted from `proofs/Lib.antt`? (`RLS-16.2`)
    
12. Do all `.antt` files and `antt-project.json` use LF (`\n`) endings with zero `\r` bytes? (`RLS-2.6`)
    
13. Does the root `.rt` file declare `#![targets("x86_64-linux")]` when `usize` width matters? (`RLS-5.6`)
    
14. Is `logic = ...` referencing a `rattle_logic` target if specs/proofs import external AnTT libraries? (`RLS-18.3`)
    
15. If exporting to C, are `rattle_exports`/`rattle_join` wired and `#[global_allocator]` provided if using `std`? (`RLS-14.7`)
    
16. Is `crate_edition` set explicitly for pre-2024 `.rs` crates? (`RLS-19.4`)
    
17. Do alternate build rules over the same crate use dotted names (`NAME.o3`)? (`RLS-18.1`)
    
18. Do `specs/Allows.antt` paths use `::` (and `""` for crate root)? (`RLS-15.11`)
    
19. Are crate names globally unique across the entire program? (`RLS-5.2`)
    
20. Is final verification checked with `bazel build` (NOT `.dev`)? (`RLS-18.4`)
    

### 26.2 Lexical and Syntactic Validity of `.rt` / `.rs` (21–45)

21. Are there zero non-ASCII bytes outside string/char literals and comments in `.rt`? (`RLS-3.2`)
    
22. Are all nested block comments `/* ... */` balanced? (`RLS-3.5`)
    
23. Are all 12 reserved words avoided as identifiers in `.rt`? (`RLS-3.8`)
    
24. Are `requires`, `ensures`, `ghost`, `_`, `self`, `Self`, `crate`, `super` never used after `r#`? (`RLS-3.9`)
    
25. Is `union` never used? (`RLS-3.7`)
    
26. Is `static mut` never used? (`RLS-4.17`)
    
27. Are all comparisons unchained (no `a < b < c`)? (`RLS-4.3`)
    
28. Are all `e as T` casts parenthesized before `.`, `(`, `[`, or `?`? (`RLS-4.4`)
    
29. Are struct literals inside `if`/`while`/`match`/`for` conditions parenthesized? (`RLS-4.5`)
    
30. Does every `&pin` reference write `mut` or `const`? (`RLS-6.5`)
    
31. Does every closure with `-> T` or any clause use a `{ ... }` block body? (`RLS-4.7`)
    
32. Do all clauses sit AFTER `where` and BEFORE `{` or `;`? (`RLS-15.2`)
    
33. Do multiline clauses start indented below their opening `{`? (`RLS-2.5`)
    
34. Are AnTT comments inside bodies free of unmatched `{`, `}`, `"`, or `/*`? (`RLS-2.4`)
    
35. Are `.rs` files free of contracts, marks, `ghost` code, and `#![dialect(...)]`? (`RLS-19.2`)
    
36. Are hint attributes `#[...]` omitted immediately before char/string/byte match patterns (Bug #1)? (`RLS-4.10`)
    
37. Are `spec`/`always`/`canceled`/`panics_only_if`/`total_if` avoided as lone trait supertraits (Bug #2)? (`RLS-4.10`)
    
38. Are `for "target" { ... }` clauses avoided after `-> impl Trait` return types (Bug #3)? (`RLS-4.10`)
    
39. Are `#[repr(C)]` and 128-bit `#[repr(...)]` omitted on all enums? (`RLS-4.15`)
    
40. Are `#[repr(packed)]`, `asm!`, `core::arch`, `include_bytes!`, `#[link]`, and `extern "system"` avoided? (`RLS-14.5`, `RLS-14.6`)
    
41. Are `cfg`/`cfg_attr`/`cfg!` (except `cfg(test)`) omitted in `.rt` files? (`RLS-19.4`)
    
42. Are range expressions never immediately followed by assignment? (`RLS-4.2`)
    
43. Are `extern` blocks free of `static` items? (`RLS-4.18`)
    
44. Are level arguments in paths either ALL given or ALL omitted? (`RLS-9.3`)
    
45. Do `pin`-parameter functions returning `impl Trait` include `use<>`? (`RLS-9.4`)
    

### 26.3 Ownership, Linearity, Borrowing, and Types (46–68)

46. Does every droppable struct/enum carry `#[derive(Drop)]`, `#[derive_where(Drop)]`, `#[derive(Copy)]`, or `impl Drop`? (`RLS-7.1`, `RLS-7.3`)
    
47. Do generic structs with unused/phantom type params use `#[derive_where(Drop)]`? (`RLS-7.3`)
    
48. Does every generic function dropping `T` require `T: Drop`? (`RLS-7.2`)
    
49. Does every droppable `Box<dyn S>` or `impl Fn(...)` include `+ Drop`? (`RLS-6.8`)
    
50. Does every `dyn` list at most 16 traits including `Drop`? (`RLS-6.8`)
    
51. Are bare `str`, `[T]`, and `dyn Trait` never used as sized types in plain Rattle? (`RLS-6.1`)
    
52. Does every `match` arm on a linear enum consume linear fields, even `unreachable!()` arms (`Some(_x) => unreachable!()`)? (`RLS-7.5`)
    
53. Are `while let` loops used instead of `for` on linear iterators? (`RLS-7.5`)
    
54. Are zero linear values and zero ghost variables held live across `.await`? (`RLS-7.5`, `RLS-13.5`)
    
55. Do `impl Drop` types have zero linear fields? (`RLS-7.3`)
    
56. Does no code move a field out of a custom-destructor type? (`RLS-7.4`)
    
57. Do `#[derive(Drop)] #[total]` recursive `Box` types supply `T-impl-Drop-drop-size`? (`RLS-7.4`)
    
58. Are `Vec<Self>`-recursive types marked `#[partial] #[never_panics]` instead of `#[total]`? (`RLS-7.4`)
    
59. Are `pub` fields declared before private fields in every `Model` struct? (`RLS-4.14`)
    
60. Do `unsafe impl Owns` structs omit `ghost` invariant fields? (`RLS-15.14`)
    
61. Are `Simd<T, N>` lane counts powers of two `<= 64`, with `T != usize` for arithmetic/casts? (`RLS-10.9`)
    
62. Are `MaybeNan<f64>`/`MaybeNan::<f32>::new` used with unsuffixed literals on the RIGHT (`m * 2.0`)? (`RLS-6.3`)
    
63. Are `unproved.rt` items (`MaybeUninit::zeroed`, `assume_init_read`, `ManuallyDrop::take/drop`, `align_to`, `offset_of!`) avoided? (`RLS-14.3`, `RLS-21.2`)
    
64. Are `Mutex::lock()` and `JoinHandle::join()` called WITHOUT `.unwrap()`? (`RLS-13.1`, `RLS-13.2`)
    
65. Are `Mutex<T, Leveled>` locks taken highest→lowest with only `#[total]` calls while held? (`RLS-13.2`)
    
66. Are `#[keyed_by(...)]` named impls annotated at value construction? (`RLS-9.6`)
    
67. Do `asm fn` struct arguments meet `#[repr(C)]`, non-generic, no-padding, no-`Mask`, no-ghost, no-`Owns` rules? (`RLS-14.5`)
    
68. Do `Iterator` impls override only `size_hint`, `nth`, `nth_back`, `count`, or `last`? (`RLS-9.8`)
    

### 26.4 Operators and Proof Obligations (69–82)

69. Does every plain `+`, `-`, `*`, unary `-` have bounds preventing overflow (or use `wrapping_*`)? (`RLS-10.2`)
    
70. Does every `/` and `%` exclude divisor `0` AND signed `MIN / -1`? (`RLS-10.3`)
    
71. Does every `<<` and `>>` prove `0 <= shift < width`? (`RLS-10.4`)
    
72. Does every `a[i]` prove `i < length a`? (`RLS-10.5`)
    
73. Does every `&a[i..j]` prove `i ≤ j ≤ length a` (plus char boundaries for `&str`)? (`RLS-10.5`)
    
74. Does every `n as T` integer cast prove lossless fit? (`RLS-10.6`)
    
75. Does every plain `f32`/`f64` operator and `sqrt` have a non-NaN proof strategy (or use `MaybeNan`/`Simd`)? (`RLS-6.3`)
    
76. Does adding two generic `&[T]` lengths bound ZST overflow (`length a.now + length b.now < 2 ^ 32`)? (`RLS-10.2`)
    
77. Are `Fn` bounds either `+ Unconditional` or called with proofs of their `requires`? (`RLS-9.4`)
    
78. Are `panic!`/`assert!`/`unwrap()` excluded from `#[never_panics]`/`#[total]` paths unless unreachable? (`RLS-12.7`)
    
79. Are `println!` calls confined to `#[unconfined]` functions (and `#[unconfined] #[partial] fn main()` with no `ensures`)? (`RLS-15.9`)
    
80. Are `#[test]` functions using `assert!` in `#![total]` crates marked `#[partial]`? (`RLS-15.9`)
    
81. Are safe indices, `split_at_mut`, `Simd`, or `Slot<T>` preferred over raw pointers? (`RLS-14.2`)
    
82. Do `extern` imports with raw pointers carry `requires*`/`ensures*` if touching memory, and `&mut` returns tie `p.new ≡ result.new`? (`RLS-14.6`)
    

### 26.5 Contract Clauses and Ghost Declarations (83–112)

83. Do all `requires`/`ensures` produce an AnTT type (`Type 0`, etc.), NOT `Bool`? (`RLS-6.4`, `RLS-15.3`)
    
84. Are `bool` values tested explicitly (`b ≡ true`, `result ≡ ltb a b`)? (`RLS-6.4`)
    
85. Do signed integers exclusively use `ℤ` operators (`+ℤ`, `-ℤ`, `*ℤ`, `<ℤ`, `≤ℤ`, `pos`, `negsuc`)? (`RLS-6.2`)
    
86. Do `&T` parameters use `.now` in clauses and loop invariants? (`RLS-6.5`)
    
87. Do `&mut T` parameters use `.old`/`.new` in `ensures`, and NEVER `.new` in `requires` or invariants? (`RLS-15.3`, `RLS-15.12`)
    
88. Are function calls in clauses curried (`f a b`, `length xs.now`) without Rust parentheses/methods? (`RLS-15.12`)
    
89. Are spaces placed around EVERY operator and inside `[ a, b ]`? (`RLS-17.3`)
    
90. Are zero Rattle functions called inside clauses? (`RLS-15.13`)
    
91. Are zero unimported full AnTT paths (`std.List.map`) written directly in clauses? (`RLS-15.13`)
    
92. Does every `ghost { ... };` block hold one whole-path import with no `*`, no prelude shadowing, and no unaliased `text`/`native`/`std`/`result`/`self`/`Self`/`io`? (`RLS-4.19`)
    
93. Are AnTT reserved words used as parameters escaped with guillemets (`«data»`, `«open»`)? (`RLS-15.13`)
    
94. Are `deriving` and `tt` unused as parameter names, and do parameters avoid shadowing `specs`, `types`, `contracts`, `length`? (`RLS-15.13`)
    
95. Are constants/variants never matched unqualified in AnTT patterns (`result ≡ Some types.LIMIT`)? (`RLS-15.13`)
    
96. Are submodule types qualified `types.m-E.Variant` in clauses? (`RLS-15.12`)
    
97. Are trait method `ghost`/`requires`/`ensures` clauses placed on `trait`, NEVER on `impl Trait`? (`RLS-4.16`)
    
98. Do methods on modeled types read a field (`let _ = &self.n;` or `let _n = self.n;`) before relying on the ghost invariant? (`RLS-15.14`)
    
99. Do modeled accessors repeat private invariants in `ensures` if callers need them? (`RLS-15.14`)
    
100. Are strings in clauses wrapped with `bytes "..."`? (`RLS-15.12`)
    
101. Do generic functions calling no bound methods use `panics_only_if { ⊥ }` for strict panic-freedom? (`RLS-15.5`)
    
102. Are `spec` clauses omitted on `async fn` and checked against overriding `#![total]`? (`RLS-15.7`)
    
103. Do closure `spec` clauses consist of a single `partial`/`total` (or `total_triple` on `FnOnce`) with no outer operator? (`RLS-15.7`)
    
104. Do handwritten `PartialEq`/`Ord` impls include `specs/Impls.antt` and `proofs/Impls.antt`? (`RLS-9.5`)
    
105. Do handwritten `Clone` impls supply `ghost is_clone = { λ a b. b ≡ a };` when needed? (`RLS-15.15`)
    
106. Do hash-based claims explicitly allow collisions (`⊎ Collide ...`)? (`RLS-15.15`)
    
107. Are existentials `(it : types.S) × ...` never trusted to enforce `S`'s `ghost` invariant? (`RLS-15.14`, `RLS-22.4`)
    
108. Do `macro_rules!` rules writing contracts satisfy all 8 prohibitions in `RLS-20.3`? (`RLS-20.3`)
    
109. Are numeric macro args in AnTT clauses unsuffixed and unsigned (`255`, `0xff`)? (`RLS-20.2`)
    
110. Do `#[macro_derive(attributes(...))]` helper args parse as expressions? (`RLS-20.4`)
    
111. Are `specs/Lib.antt` submodule items re-exported via `pub from Sub use *` or `pub use Rattle.CRATE.specs.Sub as sub`? (`RLS-15.13`)
    
112. Is every contract non-vacuous (satisfiable `requires`, falsifiable if body is broken)? (`RLS-22.4`)
    

### 26.6 AnTT Specs, Invariants, and Proofs (113–160)

113. Does every `.antt` file explicitly import every symbol, operator (`◌+◌`), constructor (`Some`, `refl`), and type it uses? (`RLS-17.3`)
    
114. Does every Rattle spec/proof use native `Prim.Native.Nat.ℕ` and `native.List.length` (NEVER `std.Nat.ℕ`)? (`RLS-17.6`)
    
115. Are `specs/` functions/predicates marked `abbrev pub` (or `unfoldable pub` with explicit `unfolding`)? (`RLS-17.5`)
    
116. Do spec predicates return `Type 0` (or explicit `Type ℓ`)? (`RLS-17.4`)
    
117. Does every `proofs/` file (and `specs/Impls.antt`) start with `from RattleGenerated.Prelude use ThisTarget` and `mod <name> ⦃this_target : ThisTarget⦄ where`? (`RLS-16.2`)
    
118. Are module names `proofs` (`proofs/Lib.antt`), `invariants` (`Invariants.antt`), `impls` (`specs/Impls.antt`), `impl_proofs` (`proofs/Impls.antt`)? (`RLS-16.2`)
    
119. Does `proofs/Lib.antt` export `default_tactic`? (`RLS-16.3`)
    
120. Are all helper lemmas added to `default_tactic` marked `pub`? (`RLS-16.8`)
    
121. Are all entries in `proofs/Invariants.antt` marked `abbrev pub`? (`RLS-16.6`)
    
122. Do loop invariants preserve all required bounds, lengths, struct invariants, and `&mut` state? (`RLS-11.5`)
    
123. Do total `while` and `loop` constructs supply `-measure` fields? (`RLS-11.5`)
    
124. Do invariants use `now.xs.now` (`&`) and `now.v.old`/`now.args.v.old` (`&mut`), while measures use `now.xs` and `now.v`? (`RLS-16.6`)
    
125. Do modeled-`self` invariants access fields via `now.fields_of-self.FIELD`? (`RLS-16.6`)
    
126. Do slice `for` invariants use `now.x-iterator` and range `a..b` invariants use `now.i`/`now.i-end`? (`RLS-11.5`)
    
127. Are loops with ambiguous names labeled (`'scan: while` → `scan`)? (`RLS-11.5`)
    
128. Do total recursive functions provide `abbrev pub f-size`? (`RLS-16.6`)
    
129. Do `-ghosts` records reference ONLY caller parameters (`args.*`), never local variables? (`RLS-15.4`)
    
130. Do generic `-needs`/`-given` definitions bind `(g : _) → ... g`, with hidden instances `⦃h : ...-Hidden {𝓁}⦄` BEFORE `(g : _)`? (`RLS-16.3`)
    
131. Are universe levels `{m 𝓁}` bound in exact source order? (`RLS-9.3`)
    
132. Are `unfolding NAME` lines directly beneath the signature at the signature's column, importing `NAME` from its defining file? (`RLS-17.5`)
    
133. Are `unfolding` directives never relied upon inside signatures (use `unfold f in e` or `abbrev`)? (`RLS-17.5`)
    
134. Are all tuple projections 0-based (`.0`, `.1`, `.2`) and flat? (`RLS-17.4`)
    
135. Are all implicit term args passed by name (`f {A = ℕ}`), not bare `{ℕ}`? (`RLS-17.4`)
    
136. Are all type ascriptions written `let x : T = e in ...` (never `(e : T)`)? (`RLS-17.4`)
    
137. Are all `elim` scrutinees single parenthesized atoms (`elim (f x) [...]`)? (`RLS-17.4`)
    
138. Does every goal-refining `elim` use clauses, `elim [...]`, or `elim t as (λ x. M x) [...]`? (`RLS-17.4`)
    
139. Are `(r → ih)` binders used ONLY on direct constructor fields of `elim`? (`RLS-17.4`)
    
140. Do nested `elim` expressions use distinct variable names? (`RLS-17.4`)
    
141. Are `yes` and `no` avoided as pattern variables? (`RLS-17.8`)
    
142. Are `ℕ` patterns written `zero` and `suc n` (never `0` or `n + 1`)? (`RLS-17.6`)
    
143. Are `suc i` and `i + 1` bridged via `omega` (never `refl`)? (`RLS-17.6`)
    
144. Is every recursive AnTT definition strictly structural on a direct pattern variable? (`RLS-17.4`)
    
145. Do `where` helpers have explicit signatures, no `unfolding`/`abbrev`, and no direct calls to the enclosing function? (`RLS-17.4`)
    
146. Are all tactics written as terms (no `by`) with parenthesized lists `(a, ← b)`? (`RLS-17.7`)
    
147. Is `only (...)` used ONLY on `omega`/`grind`/`grind_qf`/`cc`/`search`/`hlevel` (never `rw`/`simp`/`grw`)? (`RLS-17.7`)
    
148. Are `grind_qf` lemmas given explicit arguments while `grind` lemmas are listed bare? (`RLS-17.7`)
    
149. Are `for i in a..b` counter steps solved with `grind_qf`/`auto` (not `omega`)? (`RLS-11.5`)
    
150. Are needed rulesets (`with_elements`, `with_lists`, `with_powers`, `with_iterators`, `with_maps`, `lanes`, `signed`, `elements`, `lengths`, `digit_laws`, `bit_laws`) added to `default_tactic`? (`RLS-16.7`)
    
151. Are call postconditions projected via `known.call.ensures.value` / `.ensures.NAME`? (`RLS-16.5`)
    
152. Are branch splits handled with `elim known.if-COND.branch [ inl way ↦ ... | inr way ↦ ... ]`? (`RLS-11.3`)
    
153. Are existential/sum witnesses written explicitly where `grind`/`search` could fabricate data? (`RLS-17.7`)
    
154. Is `Lift ⊤` used when `elim` arms mix `Type 0` and `Type 𝓁`? (`RLS-9.3`)
    
155. Are zero `?` holes or `{! ... !}` probes left in final proof files? (`RLS-17.9`)
    
156. Are zero `rw`/`simp` calls rewriting pretypes? (`RLS-17.7`)
    
157. Are large `match` functions split or returning per arm to stay under the 50M step limit? (`RLS-11.4`, `RLS-17.9`)
    
158. Do standalone `antt-project.json` files declare required `"native-extensions"` (`"nat"`, `"char"`, `"string"`)? (`RLS-17.2`)
    
159. Are library spec imports (e.g., `utf8`) taken from their defining module path rather than `Rattle.core.specs.utf8`? (`RLS-21.4`)
    
160. Are all constructed code examples honestly flagged as untested? (`RLS-0.6`)
    

## Appendix A. Machine-Readable Tables

```json
{
  "spec_version": "rattle-2026-12-17-3237c14",
  "keywords_rt": [
    "_", "Self", "as", "async", "await", "break", "const", "continue", "crate",
    "do", "dyn", "else", "ensures", "enum", "extern", "false", "final", "fn",
    "for", "ghost", "if", "impl", "in", "let", "loop", "match", "mod", "move",
    "mut", "pub", "ref", "requires", "return", "self", "static", "struct",
    "super", "trait", "true", "type", "unsafe", "use", "where", "while"
  ],
  "keywords_disallowed_as_raw_ident": [
    "_", "crate", "Self", "self", "super", "ensures", "ghost", "requires"
  ],
  "keywords_ordinary_in_rs": [
    "ensures", "ghost", "requires", "gen"
  ],
  "reserved_words": [
    "abstract", "become", "box", "gen", "macro", "override",
    "priv", "try", "typeof", "unsized", "virtual", "yield"
  ],
  "contextual_words": [
    {"word": "pin", "context": "references, bindings, struct fields, receivers"},
    {"word": "raw", "context": "&raw const / &raw mut"},
    {"word": "level", "context": "generic level parameter before IDENT"},
    {"word": "logic", "context": "where-predicate logic IDENT"},
    {"word": "safe", "context": "item modifier before fn or static"},
    {"word": "asm", "context": "item modifier before fn"},
    {"word": "finally", "context": "after do { ... }"},
    {"word": "macro_rules", "context": "before !"},
    {"word": "prove", "context": "before !"},
    {"word": "always", "context": "contract clause head before { or IDENT"},
    {"word": "canceled", "context": "contract clause head before { or IDENT"},
    {"word": "panics_only_if", "context": "contract clause head before { or IDENT"},
    {"word": "spec", "context": "contract clause head before { or IDENT"},
    {"word": "total_if", "context": "contract clause head before { or IDENT"},
    {"word": "rows", "context": "clause name after spec"},
    {"word": "defaults", "context": "clause name after spec"},
    {"word": "io", "context": "clause name after requires/always/ensures"},
    {"word": "unsafe", "context": "permitted as attribute name"}
  ],
  "punctuation_longest_first": [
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
  "macro_fragment_tokens": [
    "OpenBlock", "OpenBlockLike", "OpenExpression",
    "OpenPath", "OpenType", "OpenPattern", "CloseFragment"
  ],
  "operator_precedence": [
    {"level": 1, "assoc": "right", "ops": ["=", "+=", "-=", "*=", "/=", "%=", "&=", "|=", "^=", "<<=", ">>="]},
    {"level": 2, "assoc": "none", "ops": ["..", "..="], "note": "rhs level 3; no trailing assignment"},
    {"level": 3, "assoc": "left", "ops": ["||"]},
    {"level": 4, "assoc": "left", "ops": ["&&"]},
    {"level": 5, "assoc": "non-chaining", "ops": ["==", "!=", "<", "<=", ">", ">="]},
    {"level": 6, "assoc": "left", "ops": ["|"]},
    {"level": 7, "assoc": "left", "ops": ["^"]},
    {"level": 8, "assoc": "left", "ops": ["&"]},
    {"level": 9, "assoc": "left", "ops": ["<<", ">>"]},
    {"level": 10, "assoc": "left", "ops": ["+", "-"]},
    {"level": 11, "assoc": "left", "ops": ["*", "/", "%"]},
    {"level": 12, "assoc": "left", "ops": ["as"], "note": "target type cannot be followed by ( [ ? ."},
    {"level": 13, "assoc": "prefix", "ops": ["-", "!", "*", "&", "&mut", "&pin mut", "&pin const", "&raw const", "&raw mut"]}
  ],
  "ast_sorts_24": [
    "path", "segment", "argument", "type", "bound", "pat", "field_pat",
    "expr", "field_expr", "arm", "parameter", "clause", "statement",
    "qualifier", "attribute", "generic", "predicate", "visibility",
    "field_def", "fields", "variant", "import", "declaration", "item"
  ],
  "ast_constructors_with_explicit_seed_fields": {
    "path": {"plain_path": ["segments"], "qualified_path": ["ty", "trait?", "segments"]},
    "segment": {"plain_segment": ["name", "arguments"], "fn_segment": ["name", "inputs", "output?"], "level_fn_segment": ["name", "levels", "inputs", "output?"]},
    "argument": {"type_argument": ["?"], "lifetime_argument": ["?"], "literal_argument": ["?"], "const_argument": ["expr"], "associated_type": ["name", "ty"], "generic_associated_type": ["left", "ty"], "associated_bound": ["left", "bounds"]},
    "type": {"named_type": ["?"], "never_type": [], "inferred_type": [], "reference_type": ["lifetime?", "access{is_pinned,is_mutable}", "target"], "pointer_type": ["is_mutable", "target"], "slice_type": ["?"], "array_type": ["element", "count"], "tuple_type": ["?"], "fn_type": ["lifetimes", "is_unsafe", "abi?", "levels", "inputs", "output?"], "dyn_type": ["bounds"], "impl_type": ["bounds"], "macro_type": ["?"]},
    "bound": {"lifetime_bound": ["?"], "use_bound": ["captures"], "trait_bound": ["is_optional", "lifetimes", "name"]},
    "pat": {"wildcard": [], "rest_pattern": [], "path_pattern": ["?"], "binding": ["by_reference", "access", "name"], "at_pattern": ["?"], "literal_pattern": ["is_negative", "token"], "range_pattern": ["?"], "reference_pattern": ["?"], "tuple_pattern": ["?"], "slice_pattern": ["?"], "or_pattern": ["?"], "variant_pattern": ["?"], "struct_pattern": ["name", "fields", "has_rest"], "macro_pattern": ["?"]},
    "field_pat": {"field_pattern": ["name", "value"]},
    "expr": {"literal": ["?"], "named": ["?"], "unary": ["operator", "operand"], "borrow": ["access", "place"], "raw_borrow": ["?"], "binary": ["left", "operator", "right"], "range": ["?"], "cast": ["?"], "call": ["?"], "method_call": ["?"], "field": ["?"], "index": ["?"], "try": ["?"], "await": ["?"], "struct": ["?"], "tuple": ["?"], "array": ["?"], "repeat": ["?"], "closure": ["is_move", "parameters", "result?", "clauses", "body"], "macro": ["?"], "ghost_macro": ["name", "text"], "let_test": ["?"], "return": ["?"], "break": ["?"], "continue": ["?"], "block": ["?"], "labeled": ["?"], "unsafe": ["?"], "const_block": ["?"], "async": ["is_move", "clauses", "body"], "async_closure": ["?"], "do_finally": ["body", "cleanup"], "if_else": ["?"], "match": ["?"], "loop": ["?"], "while": ["?"], "for": ["?"]},
    "field_expr": {"field_value": ["?"]},
    "arm": {"match_arm": ["left", "guard?", "body"]},
    "parameter": {"pattern_parameter": ["left", "ty?"], "receiver": ["lifetime?", "access", "name"]},
    "clause": {"contract_clause": ["keyword", "has_star", "name?", "text"]},
    "statement": {"evaluate": ["expr", "has_semicolon"], "let_statement": ["left", "ty?", "value?", "otherwise?"], "item_statement": ["?"]},
    "generic": {"lifetime_parameter": ["?"], "type_parameter": ["..", "default?"], "const_parameter": ["..", "default?"], "level_parameter": ["?"]},
    "predicate": {"level_bound": ["name", "least"], "logic_level": ["name"], "bounded": ["lifetimes", "subject", "bounds"]},
    "field_def": {"real_field": ["attributes", "visibility", "is_pinned", "name?", "ty"], "ghost_field": ["attributes", "visibility", "name", "ty-text"]},
    "fields": {"no_fields": [], "tuple_fields": ["?"], "named_fields": ["?"]},
    "variant": {"variant_named": ["attributes", "name", "parts", "discriminant?"]},
    "import": {"import_all": [], "import_name": ["name", "alias?"], "import_within": ["?"], "import_group": ["?"]},
    "declaration": {"impl_item": ["generics", "polarity?", "trait?", "self_type", "name?", "predicates", "members"], "inner_attribute": ["?"], "function_item": ["abi?", "name", "generics", "parameters", "result?", "predicates", "clauses", "body?"], "struct_item": ["?"], "enum_item": ["?"], "trait_item": ["name", "generics", "supertraits", "predicates", "members"], "type_alias": ["?"], "const_item": ["?"], "static_item": ["?"], "module_item": ["?"], "extern_crate": ["?"], "extern_block": ["?"], "ghost_item": ["name", "ty?", "value?"], "ghost_use": ["text"], "use_item": ["?"], "macro_rules": ["?"], "macro_item": ["?"]},
    "item": {"declared": ["attributes", "visibility", "modifiers{is_final,is_const,is_async,is_unsafe,word?}", "declaration"], "malformed": []},
    "qualifier": {"unknown_constructors": ["?"]},
    "attribute": {"unknown_constructors": ["?"]},
    "visibility": {"unknown_constructors": ["?"]}
  },
  "documented_attributes": [
    "total", "total(derives)", "never_panics", "partial", "unconfined",
    "targets", "dialect", "derive", "derive_where", "may_dangle", "keyed_by",
    "default_in_dyn", "str_form", "slice_form", "dyn_form", "tail_ref_form",
    "tail_form", "sized_form", "ref_form", "form_in", "macro_derive",
    "track_caller", "test", "global_allocator", "repr", "inline",
    "cfg", "cfg_attr", "lang", "doc", "allow", "deny", "unsafe"
  ],
  "contract_clauses": [
    "requires", "ensures", "requires*", "ensures*",
    "requires io", "always io", "ensures io",
    "ghost", "total_if", "panics_only_if", "canceled",
    "spec", "spec rows", "spec defaults", "for \"target\""
  ],
  "bazel_rule_attributes": [
    "name", "deps", "test_deps", "o3", "whole_program", "profile", "fuel",
    "stack_size", "processor", "const_eval", "crate_edition", "crate_features",
    "crate_env", "debug_assertions", "proved", "unproved", "axioms", "logic",
    "sliced", "large", "proof_megabytes", "threads", "table_space",
    "unproved_tests", "needs_type_depth", "visibility", "crate", "image"
  ],
  "rattle_generated_prelude_documented_names": [
    "ℕ", "ℤ", "Bool", "true", "false", "List", "[]", "Option", "Some", "None",
    "Result", "Ok", "Err", "inl", "inr", "length", "max", "min", "take", "drop",
    "cond", "eqb", "ltb", "leb", "bit_and", "bit_or", "bit_xor", "not", "pos",
    "refl", "⊤", "ThisTarget",
    "◌+◌", "◌-◌", "◌*◌", "◌/◌", "◌%◌", "◌^◌", "◌++◌", "◌∷◌",
    "◌≡◌", "◌≢◌", "◌<◌", "◌≤◌", "◌>◌", "◌≥◌", "◌⊎◌", "◌↔◌",
    "◌&&◌", "◌||◌", "◌+ℤ◌", "◌-ℤ◌", "◌*ℤ◌", "◌<ℤ◌", "◌≤ℤ◌"
  ]
}
```

Provenance: `[G][D][E][?]`.

  

## Appendix B. Complete EBNF Grammar

```ebnf
file             := { item } ;
item             := '#' '!' attribute_body
                  | macro_invocation_item
                  | { attribute } visibility modifiers declaration ;

attribute        := '#' attribute_body ;
attribute_body   := '[' attr_name [ '=' expr | '(' [ expr { ',' expr } [ ',' ] ] ')' ] ']' ;
attr_name        := IDENT | 'unsafe' | IDENT '::' IDENT ;

visibility       := ε
                  | 'pub' [ '(' ( 'crate' | 'self' | 'super' | 'in' path ) ')' ] ;

modifiers        := [ 'final' ]
                    [ 'const' (* ahead: async | unsafe | extern | fn *) ]
                    [ 'async' ]
                    [ 'unsafe' ]
                    [ 'safe' (* ahead: fn | static *) | 'asm' (* ahead: fn *) ] ;

declaration      := [ 'extern' STRING ] 'fn' IDENT [ generics ] '(' [ param_list ] ')'
                      [ '->' type ] [ predicates ] { clause } ( ';' | '{' body '}' )
                  | 'struct' IDENT [ generics ]
                      ( '(' tuple_fields ')' [ predicates ] ';'
                      | [ predicates ] ( '{' named_fields '}' | ';' ) )
                  | 'enum' IDENT [ generics ] [ predicates ] '{' [ variant_list ] '}'
                  | 'trait' IDENT [ generics ] [ ':' bounds ] [ predicates ] '{' { item } '}'
                  | 'impl' [ generics ] [ '!' | '?' ] [ path 'for' ] type [ 'as' IDENT ]
                      [ predicates ] '{' { item } '}'
                  | 'type' IDENT [ generics ] [ ':' bounds ] [ predicates ]
                      [ '=' type ] [ predicates ] ';'
                  | 'const' ( IDENT | '_' ) ':' type [ '=' expr ] ';'
                  | 'static' [ 'mut' ] ( IDENT | '_' ) ':' type [ '=' expr ] ';'
                  | 'mod' IDENT ( ';' | '{' { item } '}' )
                  | 'use' import ';'
                  | 'extern' 'crate' IDENT [ 'as' IDENT ] ';'
                  | 'extern' STRING '{' { item } '}'
                  | 'ghost' '{' antt '}' ';'
                  | 'ghost' IDENT [ ':' '{' antt '}' ] [ '=' '{' antt '}' ] ';'
                  | 'macro_rules' '!' IDENT delim_group ;

param_list       := hinted_param { ',' hinted_param } [ ',' ] ;
hinted_param     := { attribute } ( receiver | pat [ ':' type ] ) ;
receiver         := [ '&' [ LIFETIME ] ] [ 'pin' ] [ 'mut' | 'const' ] 'self' [ ':' type ] ;

named_fields     := [ named_field { ',' named_field } [ ',' ] ] ;
named_field      := { attribute } visibility ( 'ghost' IDENT ':' '{' antt '}'
                                             | [ 'pin' ] IDENT ':' type ) ;
tuple_fields     := [ tuple_field { ',' tuple_field } [ ',' ] ] ;
tuple_field      := { attribute } visibility [ 'pin' ] type ;

variant_list     := variant { ',' variant } [ ',' ] ;
variant          := { attribute } IDENT [ '(' tuple_fields ')' | '{' named_fields '}' ]
                      [ '=' expr ] ;

import           := '*'
                  | '{' [ import { ',' import } [ ',' ] ] '}'
                  | [ '::' ] IDENT '::' import
                  | IDENT [ 'as' ( IDENT | '_' ) ] ;

generics         := '<' [ generic { ',' generic } [ ',' ] ] '>' ;
generic          := { attribute } ( LIFETIME [ ':' bounds ]
                                  | 'const' IDENT ':' type [ '=' generic_arg ]
                                  | 'level' IDENT
                                  | IDENT [ ':' bounds ] [ '=' type ] ) ;

predicates       := 'where' [ predicate { ',' predicate } [ ',' ] ] ;
predicate        := 'logic' IDENT
                  | IDENT '>=' expr
                  | [ 'for' '<' lifetime_list '>' ] ( LIFETIME | type ) ':' bounds ;

bounds           := bound { '+' bound } ;
bound            := LIFETIME
                  | 'use' '<' [ capture_list ] '>'
                  | '(' trait_bound ')'
                  | trait_bound ;
trait_bound      := [ '?' ] [ 'for' '<' lifetime_list '>' ] path ;

generic_arg      := LIFETIME
                  | LITERAL | '-' NUMBER
                  | IDENT '=' type
                  | '{' body '}'
                  | type '=' type
                  | type ':' bounds
                  | type ;

path             := [ '::' ] segment { '::' segment }
                  | '<' type [ 'as' path ] '>' '::' segment { '::' segment } ;
segment          := IDENT [ [ '::' ] '<' [ generic_arg { ',' generic_arg } [ ',' ] ] '>' ]
                  | IDENT [ '<' level_list '>' ] '(' [ type_list ] ')' [ '->' type ] ;

type             := path [ '!' delim_group ]
                  | '&' [ LIFETIME ] [ 'pin' ( 'mut' | 'const' ) | 'mut' | 'const' ] type
                  | '*' ( 'const' | 'mut' ) type
                  | '(' [ type { ',' type } [ ',' ] ] ')'
                  | '[' type [ ';' expr ] ']'
                  | 'dyn' bounds
                  | 'impl' bounds
                  | [ 'for' '<' lifetime_list '>' ] [ 'unsafe' ] [ 'extern' STRING ]
                      'fn' [ '<' level_list '>' ] '(' [ fn_param_types ] ')' [ '->' type ]
                  | '!'
                  | '_' ;

pat              := [ '|' ] pat_no_or { '|' pat_no_or } ;
pat_no_or        := '_' | '..'
                  | [ 'ref' ] [ 'pin' ] [ 'mut' | 'const' ] IDENT [ '@' pat_no_or ]
                  | [ '-' ] LITERAL [ ( '..' | '..=' ) [ '-' ] LITERAL ]
                  | ( '..' | '..=' ) [ '-' ] LITERAL
                  | '&' [ 'mut' ] pat_no_or
                  | '(' [ pat { ',' pat } [ ',' ] ] ')'
                  | '[' [ pat { ',' pat } [ ',' ] ] ']'
                  | path [ '!' delim_group
                         | '(' [ pat { ',' pat } [ ',' ] ] ')'
                         | '{' [ field_pat { ',' field_pat } [ ',' ] ] '}' ] ;
field_pat        := '..' | ( IDENT | NUMBER ) ':' pat | [ 'ref' ] [ 'mut' ] IDENT ;

clause           := clause_head [ '*' ] [ IDENT ] '{' antt '}'
                  | 'ghost' IDENT ':' '{' antt '}'
                  | 'for' STRING '{' antt '}' ;
clause_head      := 'requires' | 'ensures'
                  | ( 'always' | 'canceled' | 'panics_only_if' | 'spec' | 'total_if' )
                    (* ahead: '{' | IDENT *) ;

body             := { statement } [ expr ] ;
statement        := ';'
                  | { attribute } 'let' pat [ ':' type ] [ '=' expr ] [ 'else' block ] ';'
                  | item
                  | { attribute } expr ( ';' | (* block-like not followed by '.' or '?' *) ) ;

block            := '{' body '}' ;
expr             := (* Pratt precedence climbing levels 1..13 per RLS-4.2 *)
                  | LITERAL | path [ '!' delim_group | '{' field_exprs '}' ]
                  | '(' [ expr { ',' expr } [ ',' ] ] ')'
                  | '[' [ expr ';' expr | expr { ',' expr } [ ',' ] ] ']'
                  | [ 'async' ] [ 'move' ] ( '||' | '|' [ closure_params ] '|' )
                      ( '->' type { clause } block | { clause } block | expr )
                  | 'async' [ 'move' ] { clause } block
                  | 'if' cond_no_struct block [ 'else' ( if_expr | block ) ]
                  | 'match' expr_no_struct '{' { { attribute } pat [ 'if' expr ] '=>' expr [ ',' ] } '}'
                  | [ LIFETIME ':' ] ( 'loop' block | 'while' cond_no_struct block
                                     | 'for' pat 'in' expr_no_struct block | block )
                  | 'unsafe' block | 'const' block | 'do' block 'finally' block
                  | 'return' [ expr ] | 'break' [ LIFETIME ] [ expr ] | 'continue' [ LIFETIME ]
                  | 'prove' '!' '{' antt '}' ;
```

Provenance: `[G][D]`.

  

## Appendix C. Glossary

|**Term**|**Normative Meaning in Rattle / AnTT**|**Provenance**|
|---|---|---|
|`abbrev`|AnTT modifier causing unconditional unfolding everywhere; required in Rattle `specs/` and `Invariants.antt`.|`[D][E]`|
|`allowance`|Entry in `specs/Allows.antt` (`no_more`, `heap_aborts`, `fallible_allocations`, `allocations`, `calls_named`, `unrestricted`) bounding effects.|`[D]`|
|`AnTT`|Anthropic's predicative Cartesian cubical type theory proof assistant (`.antt`) checking Rattle contracts and proofs.|`[D][E]`|
|`claim`|Ghost IO/ownership assertion passed as a ghost parameter, or a top-level theorem statement (`Claim {κ, μ}`).|`[D][E]`|
|`dialect`|Rust-compatibility mode (`#![dialect(Rust)]` or `.rs`) desugaring checked ops, lossy casts, implicit `Drop`, and loose comparisons into plain Rattle.|`[D]`|
|`form`|One of the eight `*_form` attributes mapping unsized syntax (`&[T]`, `&str`, `Box<dyn T>`) onto sized wrapper structs.|`[D]`|
|`ghost`|Compile-time-only code/data (`ghost` invariants, trait/impl members, parameters, imports) erased before runtime.|`[D]`|
|`given`|Generated virtual AnTT module (`Rattle.CRATE.crate.given`) defining `f-given` records filled by `proofs/Invariants.antt`.|`[D][E]`|
|`goal`|A proof obligation field of `needs.f-needs` (or standalone `needs.f-GOAL-goal`).|`[D][E]`|
|`hidden`|A modeled type with private fields whose internal invariant is hidden from external crates, generating `*-read-Hidden` instances.|`[D][E]`|
|`hint`|Semantically ignored `#[...]` attribute (e.g., `#[allow(...)]`) before arms, params, statements, fields, or closures.|`[G][E]`|
|`known`|The `needs.f-at-GOAL` record argument (`λ known. ...`) carrying facts accumulated along prior execution steps.|`[D][E]`|
|`level`|Either a universe level parameter (`<level l>`, `logic l`, `𝓁`) or a deadlock-prevention lock rank for `Mutex<T, Leveled>`.|`[G][D]`|
|`linear`|Default ownership class in plain Rattle: values MUST be consumed exactly once without silent drop.|`[D]`|
|`loose`|Lawless Rust-dialect comparison traits (`std::lang::rust::LooseOrd`) and separate loose collections (`from_native`/`into_native`).|`[D]`|
|`Model`|`std::marker::Model` trait defining the mathematical AnTT `Value` type and field mapper visible to clauses.|`[D]`|
|`needs`|Generated virtual AnTT module (`Rattle.CRATE.crate.needs`) defining `f-needs` and `f-at-GOAL` context types.|`[D][E]`|
|`Owns`|`unsafe trait Owns` defining separation-logic ownership (`Value`, `decode`, `definition { owned, lent, pinned }`) for raw-memory types.|`[D][E]`|
|`ring`|Self-recursive or mutually recursive structs/enums encoded as an AnTT mutual `data` block (capped by `limits::MAX_RING_SIZE`).|`[D]`|
|`shut`|AnTT default opacity: plain definitions do not compute until opened via `unfolding`, `unfold ... in`, or `abbrev`.|`[D][E]`|
|`stage`|Either a thread-local lifetime phase (`types.POOL-stage`) or one of the 6 compiler bootstrap stages (`Stage 0`–`Stage 5`).|`[D][E]`|
|`twin`|A pure AnTT function mirroring a Rattle reference implementation (as in `exprc`/`zlib`) proved equivalent via `ensures`.|`[E]`|
|`unconfined`|Mark (`#[unconfined]`) allowing arbitrary IO and exit (`println!`); unconfined `main` cannot promise `ensures` or `#[total]`.|`[D][E]`|
|`Unseen`|Opaque AnTT representation for types recursing in unsupported ways (equal values imply equal fields, not conversely).|`[D]`|
|`verdict`|Exit `0` of `bazel build`, emitting `NAME.verdict` and `NAME.verdict.axioms` (NOT produced by `.dev` or `--unproved`).|`[D][E]`|

## Appendix D. Cheat Sheet for LLM System Prompts

The imperative cheat sheet below fits well under 4,000 tokens (~1,450 tokens) `[G][D][E]`:

# Rattle + AnTT Authoring Rules (Commit 3237c14)

## 1. Crate Structure & Build

- Root: `src/main.rt` or `src/lib.rt`; put `#![targets("x86_64-linux")]` on line 1.
    
- Layout: `src/` (`.rt`), `specs/Lib.antt` (`specs.*`), `proofs/Lib.antt` (`mod proofs`), `proofs/Invariants.antt` (`mod invariants` — NO `pub mod Invariants` line!).
    
- Subfolders `NAME/` in `specs/` or `proofs/` require sibling `NAME.antt` with `pub mod` lines. Re-export specs via `pub from Sub use *` or `pub use Rattle.CRATE.specs.Sub as sub`.
    
- Never name a crate `alloc`, `os`, `access`, `heap`, `global`, or a keyword.
    
- Add `const_eval = True` in `BUILD.bazel` for `thread_local!` or statics/constants calling library code (`AtomicUsize::new`, `size_of`).
    
- Iterate with `bazel run //PKG:NAME.dev` (`-- --only PREFIX`); finish ONLY when `bazel build //PKG:NAME` exits 0. Never weaken contracts or add `proved = False`/`unproved`/`axioms` unless asked.
    
- Use Unix LF (`\n`) ONLY in all `.antt` files (CRLF fails with Parse error).
    

## 2. Rattle Language Traps (vs. Rust)

- **Linear by default**: Structs, enums, `T`, `Box<dyn S>`, `impl Fn` CANNOT go out of scope without `Drop`/`Copy`. Write `#[derive(Drop)]`, `#[derive_where(Drop)]` (if `T` is phantom/linear), `T: Drop`, `Box<dyn S + Drop>`, `impl Fn(u8) -> u8 + Drop + Unconditional`.
    
- **Linear matches & loops**: Bind linear fields in EVERY arm including diverging arms (`Some(_x) => unreachable!()`, NOT `Some(_) => unreachable!()`). Use `while let` instead of `for` on linear iterators. No linear values or ghost vars across `.await`.
    
- **Operators require proofs (zero runtime checks)**: `+ - * unary-` (no overflow; or `wrapping_*`), `/ %` (divisor != 0 AND no signed `MIN / -1`), `<< >>` (`0 <= n < width`), `a[i]` (`i < len`), `&a[i..j]` (`i <= j <= len` + char boundary), `n as T` (fits), `f32`/`f64` ops + `sqrt` (not NaN; use `MaybeNan<f64>` with literal on RIGHT `m * 2.0`, or `Simd<T, N>` which wraps/allows NaN).
    
- **No unsized types**: `str`, `[T]`, `dyn T` are not types; `&str`, `&[T]`, `Box<dyn T + Drop>` are 2-word structs.
    
- **Unsupported**: `static mut`, `union`, `repr(C)`/128-bit `repr` on enums, `repr(packed)`, `asm!`, proc macros, `catch_unwind`.
    
- **Panics abort (****`SIGILL`****)**; stack/table/type overflow aborts (`SIGTRAP`).
    
- **Concurrency**: `mutex.lock()` and `handle.join()` do NOT return `Result` — NO `.unwrap()`. For `Mutex<T, Leveled>`, lock highest→lowest level; all calls under lock must be `#[total]`.
    
- **Pinning**: `&pin mut T` and `&pin const T` (never `&pin T`); `pin` fields on structs.
    
- **Syntax**: No `a < b < c`; parenthesize `(x as T).m()` and `if (S { .. }) == s`; closures with `-> T` or clauses MUST use `{ ... }` body; never use `r#requires`, `r#ensures`, `r#ghost`; avoid `#[allow(..)]` before char/string/byte match patterns, `trait T: spec {}`, and `-> impl Trait for "target"`.
    
- **Rust dialect (****`.rs`** **or** **`#![dialect(Rust)]`****)**: Never write contracts, marks (`#[total]`), or `ghost` in `.rs` files.
    

## 3. Contracts (AnTT Inside Braces After `where`)

- Clauses sit AFTER `where`, BEFORE `{`/`;`. Multiline clauses start indented below `{`.
    
- Models: `u*`/`usize` → `ℕ` (`-` stops at 0); `i*`/`isize` → `ℤ` (`+ℤ`, `-ℤ`, `*ℤ`, `<ℤ`, `≤ℤ`, `pos`, `negsuc`; `-5` is `pos 0 -ℤ pos 5`); `bool` → `Bool` (`b ≡ true`); `Vec`/`[T; N]`/`&[T]` → `List T` (`length`, `get_elem?`, `set`); `&T` → `x.now`; `&mut T` → `x.old`/`x.new` (NEVER `.new` in `requires`!); `Box<T>` → `T`; `&str` → bytes (`bytes "ab"`).
    
- Curried application with spaces everywhere: `f a b`, `length xs.now`, `a + b`, `[ 1, 2 ]`.
    
- **Pattern trap**: Unqualified names in AnTT patterns ALWAYS bind fresh variables (`Some LIMIT` matches ANY `Some`). Write `result ≡ Some types.LIMIT`.
    
- Escape AnTT reserved words in clauses/proofs: `«data»`, `«open»`. Never name params `deriving` or `tt`; avoid shadowing `specs`, `types`, `contracts`, `length`.
    
- Traits: put `ghost`, `requires`, `ensures` on `trait`, NEVER on `impl Trait`.
    
- Modeled structs (`impl Model`): declare `pub` fields first; read a field (`let _ = &self.f;`) in methods to unlock the struct's `ghost` invariant; repeat private invariants in `ensures`.
    
- `println!` requires `#[unconfined]`. An unconfined `main` (`#[unconfined] #[partial] fn main()`) cannot have `ensures` or `#[total]`; put contracts on helper functions. Add `#[partial]` to `#[test]` functions using `assert!` in `#![total]` crates.
    
- Ghost imports in `.rt`: one `ghost { from M use a, b as c };` per block, whole paths only, no `*`, rename names clashing with `text`/`native`/`std`.
    

## 4. AnTT Specs, Invariants & Proofs

- Import EVERYTHING explicitly (paste prelude block from `RattleGenerated.Prelude`). ALWAYS use native `Prim.Native.Nat.ℕ` and `native.List.length` (NEVER `std.Nat.ℕ`).
    
- **Definitions are shut**: use `abbrev pub` in `specs/Lib.antt` and `proofs/Invariants.antt`. For `unfoldable pub f`, import from defining file and place `unfolding f` directly under proof signature.
    
- Every proof/invariant file starts with: `from RattleGenerated.Prelude use ThisTarget` `mod proofs ⦃this_target : ThisTarget⦄ where` (`mod invariants` in `Invariants.antt`).
    
- `proofs/Lib.antt` default tactic: `pub from Rattle.core.specs.Lemmas.Auto use auto as default_tactic` (or `pub ruleset default_tactic = (auto, ...)`). Add `with_elements`, `with_lists`, `with_powers`, `with_iterators`, `with_maps`, `lanes`, `signed` as needed.
    
- Loop invariants (`Invariants.antt`): `loop-x` (or label `'scan` → `scan`). Use `now.x-iterator` (`for &x in slice`), `now.xs.now` (`&` in invariant), `now.xs` (`&` in measure), `now.v.old`/`now.args.v.old` (`&mut`), `now.fields_of-self.f` (modeled `self`). Total `while`/`loop` needs `-measure`; total recursion needs `abbrev pub f-size`.
    
- No `by`, no `sorry` (`?name`), no `->` (`→`), no `fun x =>` (`λ x.`), no `∀` (`(x : A) →`), no `p.1` (`p.0`, flat tuples), no `f {ℕ}` (`f {A = ℕ}`), no `(e : T)` (`let x : T = e in ...`), no `n + 1` in patterns (`suc n`; bridge `i + 1 ≡ suc i` with `omega`).
    
- Tactics do NO induction: prove recursive `pub` helper lemmas structurally by cases and add to `default_tactic`. Use `grind_qf`/`auto` (not `omega`) on `for i in a..b` counter steps.
    

## Appendix E. Contrast Tables

### E.1 Rattle vs. Rust

|**Dimension**|**Rattle (Plain `.rt`)**|**Rust**|**Provenance**|
|---|---|---|---|
|Default ownership|**Linear** (must consume once; `Drop` opt-in)|Affine (implicit drop unless `Copy`)|`[D]`|
|Arithmetic & indexing|Zero runtime checks; compile-time AnTT proof goals|Debug panics / release wraps; runtime bounds checks|`[D]`|
|Float NaN|Plain `f32`/`f64` ops require non-NaN proofs (`MaybeNan` opts in)|NaN permitted silently everywhere|`[D]`|
|Unsized types|`str`, `[T]`, `dyn T` are NOT types (`*_form` structs)|First-class DSTs (`?Sized`)|`[D]`|
|Panics|Abort only (`SIGILL`); no unwinding / `catch_unwind`|Unwind (default) or abort|`[D]`|
|Pinning|Native `&pin mut`/`&pin const` & `pin` fields|Library `Pin<P>` wrapper|`[D][E]`|
|Generics|Verified once; Swift-style witness tables OR specialization|Always monomorphized|`[D][E]`|
|Impls|Supports named impls (`impl T for S as Name`) & trait laws|Single orphan-checked impl per `(Trait, Type)`|`[D]`|
|`unsafe` & inline asm|Verified in AnTT separation logic (`asm fn` proved against x86)|Trusted unchecked (`unsafe`, `asm!`)|`[D][E]`|
|Compiler backend|Verified self-hosted backend (`quick`/`baseline`/`O3`)|Unverified `rustc` + LLVM|`[D][E]`|
|Ecosystem & targets|x86-64 Linux only, Bazel monorepo, unaudited research preview|Multi-platform, Cargo/crates.io, production|`[D][E]`|

### E.2 AnTT vs. Agda

|**Dimension**|**AnTT**|**Agda**|**Provenance**|
|---|---|---|---|
|Type theory|Predicative Cartesian cubical type theory + HITs (no cumulativity)|Martin-Löf / De Morgan Cubical Agda (optional cumulativity)|`[D][E]`|
|Interval ops|No `~ i` / `i ∧ j` surface ops (library `sym`, `p ∙ q`)|De Morgan algebra `~ i`, `i ∧ j`, `i ∨ j`|`[E]`|
|Opacity|**Shut by default** (`abbrev`, `unfoldable`, `unfolding`)|Transparent by default (`abstract`/`opaque` opt-in)|`[D][E]`|
|Automation|Built-in term-level `omega`, `grind`, `grind_qf`, `cc`, `rw`, `simp`|Minimal built-in tactics|`[D][E]`|
|Operators & imports|`◌+◌`, `from M use ...`|`_+_`, `open import`|`[D][E]`|
|Tuples & patterns|Flat 0-indexed `.0 .1`; no dot-patterns `.x`, no absurd `()`|Nested pairs; dot-patterns & absurd patterns|`[E]`|
|Implementation|Rust; declaration-level parallel checking & caching|Haskell|`[E]`|

### E.3 AnTT vs. Lean 4

|**Dimension**|**AnTT**|**Lean 4**|**Provenance**|
|---|---|---|---|
|Core theory|Predicative Cartesian cubical type theory (HITs/univalence native; no `Prop` sort)|Calculus of Inductive Constructions with impredicative `Prop` & quotient axioms|`[D][E]`|
|Proof style|Proof terms only (`omega`, `rw L t` inline); NO `by` scripts|Interactive `by` tactic monad scripts + terms|`[D][E]`|
|Equality|Path type `≡` (`refl`, `sym`, `∙`, `ap`, `fun_ext`)|Propositional `Eq` (`=`, `rfl`, `Eq.symm`, `propext`, `funext`)|`[E]`|
|Universes|Non-cumulative `Type 0`, `Type ℓ`; propositions are `Type 0` (`IsProp`)|`Prop : Type 0 : Type 1 ...`|`[E]`|
|Recursion|Structural recursion only (no `termination_by`)|Structural + well-founded (`termination_by`) + partial|`[E]`|
|Definition unfolding|Shut by default even in same file|Semireducible / reducible transparency|`[E]`|
|Syntax details|`→`, `λ x. e`, `.0`/`.1`, `f {A = ℕ}`, `let x : T = e in ...`, LF-only|`->`/`→`, `fun x => e`, `.1`/`.2`, `@f`, `(e : T)`|`[E]`|

### E.4 Rattle vs. Sibling Verification Systems (Contrast Only)

|**System**|**Source Language**|**Spec / Proof Engine**|**Unsafe / Inline Asm**|**Backend Verified?**|**Key Contrast vs. Rattle**|**Provenance**|
|---|---|---|---|---|---|---|
|**Rattle**|Rattle (`.rt`, `.rs` dialect)|AnTT (cubical ITP + `omega`/`grind`)|Verified via separation logic + verified `asm fn`|**Yes** (to x86-64 ELF model, excluding FFI)|End-to-end down to x86 bytes & verified O3; unaudited research preview, trusted front end.|`[D][E]`|
|**Verus**|Rust subset|Rust-like `spec fn` + SMT (Z3), linear `tracked` ghost|Linear `PointsTo` permissions|No (trusts `rustc` + LLVM)|Fast SMT automation on Rust crates; SMT instability & unverified compiler backend.|`[E]`|
|**RefinedRust**|Rust (MIR)|Separation-logic refinement types in Rocq/Iris|Foundational `unsafe` verification (traits/iterators 2026)|No (trusts `rustc` + LLVM)|Direct intellectual ancestor of Rattle's logic; no verified backend.|`[E]`|
|**Creusot**|Safe Rust|Pearlite specs → Why3 → SMT (prophecies)|Safe Rust primarily (trusted specs for unsafe)|No (trusts `rustc` + LLVM)|Prophecy model inspired RustHornBelt/Rattle; trusts Why3/SMT and `rustc`/LLVM.|`[E]`|
|**Prusti**|Safe Rust|Rust-expr specs → Viper (dynamic frames/wands) → Z3|Limited unsafe support|No (trusts `rustc` + LLVM)|Automatic core safety proofs; SMT timeouts on nonlinear math; unverified backend.|`[E]`|
|**Aeneas**|Safe Rust (MIR → LLBC)|Pure functional translation to Lean / Rocq / F*|Safe Rust subset only|No (trusts `rustc` + LLVM)|Clean functional proofs in Lean/Rocq; cannot verify raw pointers/unsafe/asm.|`[E]`|
|**Kani**|Rust|Bounded model checking (CBMC / SAT)|Unsafe/FFI within unwind bounds|No|Automatic bug finding; bounded only (not unbounded proof).|`[E]`|
|__Dafny / F__ _/ Why3_*|Dedicated languages|Boogie/Z3 (Dafny), Z3 + dep. types (F*), multi-prover (Why3)|Low*/C extraction (F*), GC runtimes (Dafny)|No (except CompCert targets)|Mature verification ecosystems; lack Rattle's integrated Rust ownership + verified x86-O3 stack.|`[E]`|

## Appendix S. Source Ledger

|**ID**|**Source / URL**|**Access Date**|**Kind**|**Key Contributions**|**Reliability (1–5)**|
|---|---|---|---|---|---|
|S1|Seed Dossier (PART B: `Tokens.antt`, `Operators.antt`, `Grammar/*.antt`, `Ast.antt`, `GUIDE.md`, `REFERENCE.md`, `SKILL.md`)|2026-12-19|Primary formal spec & docs|Authoritative `[G]` lexical/syntactic grammar, AST constructors, operator precedence, core semantics, contracts, AnTT essentials.|5|
|S2|`https://github.com/anthropics/rattle/blob/main/README.md`|2026-12-19|Primary repo README|Official identity, goals, demos, security considerations, 10 open questions, acknowledgments, Apache-2.0 license.|5|
|S3|`https://github.com/anthropics/rattle/blob/main/rattle/README.md`|2026-12-19|Primary repo README|Directory layout, prerequisites, build/test commands, timings, status details.|5|
|S4|`https://github.com/anthropics/rattle/blob/main/rattle/docs/GUIDE.md`|2026-12-19|Primary repo docs|Ownership classes, operator proofs, SIMD, threads, pinning/async, dialect, contracts, Bazel/CLI workflow.|5|
|S5|`https://github.com/anthropics/rattle/blob/main/rattle/docs/THREAT_MODEL.md` & `THREAT_MODEL_DETAILS.md`|2026-12-19|Primary repo docs|Guarantees, TCB, machine assumptions, FFI axioms, known holes, misleading contracts, front-end limits.|5|
|S6|`https://github.com/anthropics/rattle/blob/main/skills/rattle/SKILL.md` & `references/{errors,large,lemmas}.md`|2026-12-19|Primary agent skill|Verification loop, standard AnTT import block, value models, loop invariants, ruleset table, all 36 concrete diagnostics.|5|
|S7|`https://github.com/anthropics/rattle/blob/main/skills/antt/SKILL.md` & `antt/docs/primer.md`|2026-12-19|Primary agent skill & primer|Complete AnTT syntax, opacity rules, native vs. unary `ℕ`, tactics, Lean/Agda habits table, errors, CLI, step limits.|5|
|S8|`https://github.com/anthropics/rattle/blob/main/rattle/RELATED_WORK.md` & `antt/docs/sources.md`|2026-12-19|Primary repo literature map|Exact academic foundations for every Rattle compiler/logic module and AnTT cubical kernel/elaborator/tactics.|5|
|S9|`https://github.com/anthropics/rattle/blob/main/rattle/bootstrap.sh` & `bootstrap/{README,notices}.md`|2026-12-19|Primary build script & docs|6 bootstrap stages (Stage 0–5), flags, byte-for-byte reproducibility diff, musl 1.2.5/1.2.6 & libunwind notices.|5|
|S10|`https://github.com/anthropics/rattle/blob/main/rattle/compiler/backend/refinement/DETAILS.md`|2026-12-19|Primary compiler docs|Exact refinement guarantees, signal rules, `report`=`pwritev2`, stack sizing, `SIGTRAP`/`SIGILL`, syscall arity/ABI details.|5|
|S11|`https://github.com/anthropics/rattle/blob/main/x86-model/README.md`, `x86/docs/CLAIM.md`, `x86-user/docs/{CLAIM,COVERAGE}.md`|2026-12-19|Primary formal model docs|x86 model claims, 12 limits, A1–A49 assumption categories, Linux 6.18.66 testing, ELF `loadable` exclusions, demo runtimes.|5|
|S12|`https://github.com/anthropics/rattle/blob/main/rattle/examples/{exprc,zlib,ray_tracer}/README.md`|2026-12-19|Primary demo docs|Verified compiler theorem, 3 zlib variants + 500-line spec + AVX-512 `asm fn`, 3-layer ray tracer + Embree benchmark.|5|
|S13|`https://github.com/anthropics/rattle/blob/main/NOTICE`|2026-12-19|Primary legal notice|Copyright 2026 Anthropic PBC and all third-party notice pointers (`Intel XED`, `Lean 4`, `Cephes`, `Linux`, `SplitMix64`).|5|
|S14|Primary commit `3237c14` extracts (`derivation/README.md`, `docs/REFERENCE.md`, `docs/MACROS.md`, `docs/BY_HAND.md`, `logic/assembly`, `bazel/rules.bzl`, `library/` indexes, `tests/language/proved`, `tests/prover/facts.sh`, `backend/passes/atomics`)|2026-12-19|Primary repo commit `3237c14`|Goal/step naming, 8 macro prohibitions, `asm fn` syntax & instructions, `rattle_exports`/`rattle_join`, backend `quick`/`baseline`/`O3` architecture, stdlib module inventory & `unproved.rt` files.|5|
|S15|Modestas Valauskas, `https://modulovalue.com/blog/bugs-in-a-verified-parser/` (GitHub Issue `#53`)|2026-12-19|Technical bug report|Verified discovery of 3 parser spec bugs (hint before char/string/byte literal, `trait: spec {}`, `-> impl Copy for "x86-64-v3"`).|4|
|S16|`https://aq-score.com/blog/anthropic-rattle-install-requirements-errors-mac-windows` & GitHub Issue `#8`|2026-12-19|Empirical build audit & issues|Repo file counts (59,151 files, 41,131 `.antt`, 8,002 `.rt`), Rust pin `nightly-2026-08-15`, Issues `#8`, `#13`, `#18`/PR `#39`, `#19`/PR `#40` (CRLF `U+000D`), Bash 4.4+ `declare -A`.|4|
|S17|Hacker News (`https://news.ycombinator.com/item?id=50954454` & `50953345`)|2026-12-19|Author commentary|Confirmation of creators (Ben Driscoll, Rohan Yadav, `sujayakar`), design rationale vs. functional proof assistants, C-only FFI status.|4|
|S18|Secondary technical coverage (`mlq.ai`, `cellcog.ai`, `explainx.ai`, `tiandiren.tw`, `finance.sina.com.cn`)|2026-12-19|Secondary commentary|Attributed secondary figures (`230,852+` of `230,940` Mathlib theorems in ~6 min on 16 cores; Sujay Jayakar full name; Issue `#53` cross-check).|3|
|S19|Foundational & sibling verifier papers (`iris-project.org` RefinedRust OOPSLA 2026, Prusti OOPSLA 2019, Aeneas ICFP 2022, Verus guide, Creusot/Pearlite, Dafny/Why3)|2026-12-19|Peer-reviewed / official docs|Contrast tables in Appendix E and foundational lineage in Chapter 1.|5|

## Self-Audit (A6 Verification)

1. **Keywords and Punctuation (****`A6.1`****)**: **PASS.** All 44 keywords, 12 reserved words, and 18 contextual words from B4.1 appear in Chapter 3 (`RLS-3.7`–`RLS-3.10`) and Appendix A; all 48 punctuation tokens in longest-match order plus 7 macro-expansion fragment tokens from B4.3 appear with exact token kinds in `RLS-3.11`–`RLS-3.12` and Appendix A.
    
2. **AST Node Constructors (****`A6.2`****)**: **PASS.** All 24 AST sorts and every node constructor from B5.6 appear in Chapter 4 (`RLS-4.11`–`RLS-4.12`) and Appendix A, explicitly distinguishing `[G]` seed-verified field names from `[I]` grammar-inferred shapes and `[?]` undocumented sort constructors (`qualifier`, `attribute`, `visibility`).
    
3. **Contract Clauses and Marks (****`A6.3`****)**: **PASS.** Every contract clause and mark from B8 (`requires`, `ensures`, named clauses, `ghost`, `total_if`, `panics_only_if`, `canceled`, `requires io`/`always io`/`ensures io`, `requires*`/`ensures*`, `spec`, `spec rows`, `spec defaults`, `for "target"`, `#[total]`, `#[never_panics]`, `#[partial]`, `#[unconfined]`, `#![total]`, `#![never_panics]`, `#![total(derives)]`, `limited_to`, `Allows.antt`) appears in Chapter 15 (`RLS-15.3`–`RLS-15.11`) with triple desugaring.
    
4. **Bazel Attributes (****`A6.4`****)**: **PASS.** All 26 Bazel attributes from B3 plus `crate`/`image` (`rattle_exports`/`rattle_join`) appear in Chapter 18 (`RLS-18.2`–`RLS-18.3`) and Appendix A.
    
5. **Unknowns Register (****`A6.5`****)**: **PASS.** Every hole and open question from B15 and B16 is tracked in Chapter 24 (`UNK-01`–`UNK-13`) as Resolved, Substantially Resolved, Partially Resolved, Split, or Unresolved.
    
6. **Executable Honesty (****`A6.6`****)**: **PASS.** Zero examples are claimed to compile or verify; every example is tagged `[from-seed]`, `[from-external]`, or `[constructed — untested]`.
    
7. **Provenance Discipline (****`A6.7`****)**: **PASS.** Every normative rule (`RLS-0.1` through `RLS-26.1`), per-construct table, and appendix carries explicit `[G]`/`[D]`/`[E]`/`[I]`/`[?]` provenance tags and inline citations outside code blocks.
    
8. **Provisional Labeling (****`A6.8`****)**: **PASS.** Contract clause syntax (`RLS-15.1`, `RLS-15.3`–`RLS-15.7`), the `spec` form naming other clauses (`RLS-15.7`), `#[default_in_dyn]` (`RLS-9.7`), and macros emitting contracts/ghost members (`RLS-4.20`, `RLS-20.1`–`RLS-20.3`) are explicitly labeled `PROVISIONAL`.