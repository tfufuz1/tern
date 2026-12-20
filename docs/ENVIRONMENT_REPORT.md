# ENVIRONMENT_REPORT (Phase 0)

Date: 2026-12-20. Probe command: `tools/env_probe.sh` plus the curl calls listed below. Tag `[T]` = real tool output.

| Item | Result | Tag |
|---|---|---|
| `uname -m` / `-r` | x86_64 / 6.18.44-fc-v3140 | [T] |
| CPU flags | avx2, avx512 (f, bw, cd, dq, ifma, vbmi, vl) | [T] |
| RAM / disk | 7 GiB total / 61 GiB free | [T] |
| bazel, bazelisk | MISSING | [T] |
| rattle, antt-core | MISSING | [T] |
| gcc, git, cargo, rustup, python3, zip, unzip, sha256sum, curl | present | [T] |
| `raw.githubusercontent.com` (pinned commit 3237c14) | HTTP 200; 9 docs and 5 further files read | [T] |
| `api.github.com`, `codeload.github.com`, `github.com` | HTTP 403 (blocked) | [T] |
| `gh` token | invalid (GH_TOKEN), GraphQL refused | [T] |

Documents read at the pinned commit: README.md, rattle/README.md, rattle/docs/GUIDE.md, rattle/docs/REFERENCE.md,
skills/rattle/SKILL.md, skills/rattle/references/{errors,lemmas,large}.md, skills/antt/SKILL.md, plus
rattle/tests/outside/{MODULE,BUILD}.bazel, rattle/tests/programs/cancel/src/main.rt,
rattle/library/std/specs/{Lib,System/Io}.antt.

## Mode: D (draft)

No runnable Rattle toolchain. The bootstrap needs 16-32 GiB RAM, 4-6 h, the x86 model checkout and Bazelisk
([T] rattle/README.md); this host has 7 GiB, a 300 s command limit, no Bazel, and `github.com` is blocked,
so a clone is impossible. The bootstrap was not attempted (as instructed).

Consequence: every `.rt`, `.antt` and `BUILD.bazel` file is `[constructed — untested]`. Highest reachable
maturity is R0. No verdict exists for any crate.
