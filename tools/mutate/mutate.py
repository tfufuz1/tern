#!/usr/bin/env python3
"""Mutation suite ("plant a bug"). Each mutant must be REJECTED by the verifier.

  mutate.py --dry          check every mutant still applies to the sources (works without toolchain)
  mutate.py --run          copy workspace, apply each mutant, run tools/verify.sh R3; a mutant that
                           still builds = SURVIVOR = suite failed. Needs Mode V (bazel + rattle).
Mode D status: only --dry is meaningful. [constructed — untested for --run]
"""
import os, shutil, subprocess, sys, tempfile

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
MUTANTS = [
  ("M1-no-trifecta", "aegis_policy", "crates/aegis_policy/src/lib.rt",
   "if next_private && next_untrusted && tool.can_egress_external {",
   "if false && next_untrusted && tool.can_egress_external {"),
  ("M2-cap+1", "aegis_cbf", "crates/aegis_cbf/src/lib.rt",
   "pub const V_TCP_CAP_UM_S: u64 = 2000000;", "pub const V_TCP_CAP_UM_S: u64 = 2000001;"),
  ("M3-cancel-unsafe", "aegis_escrow", "crates/aegis_escrow/src/lib.rt",
   "    let mut staging = *committed_count;\n    YieldOnce { done: false }.await;",
   "    let mut staging = *committed_count;\n    *committed_count += 1;\n    YieldOnce { done: false }.await;"),
  ("M4-cbf-lower-sign", "aegis_cbf", "crates/aegis_cbf/src/lib.rt",
   "let lower_cbf = -((ALPHA_MILLI * h_lo) / 1000);", "let lower_cbf = (ALPHA_MILLI * h_lo) / 1000;"),
  ("M5-ssm-drop-human-brake-term", "aegis_cbf", "crates/aegis_cbf/src/lib.rt",
   "base + t1 + t2 + t3", "base + t2 + t3"),
  ("M6-watchdog-off", "aegis_cbf", "crates/aegis_cbf/src/lib.rt",
   "&& (frame.cycle_ts_us - frame.last_vla_ts_us) <= (frame.watchdog_limit_us as u64);",
   "&& true;"),
]

def apply(root, m):
    _, _, path, old, new = m
    p = os.path.join(root, path)
    s = open(p, encoding="utf-8").read()
    if s.count(old) != 1:
        return False
    open(p, "w", encoding="utf-8", newline="\n").write(s.replace(old, new))
    return True

def main():
    mode = sys.argv[1] if len(sys.argv) > 1 else "--dry"
    bad = 0
    for m in MUTANTS:
        if mode == "--dry":
            tmp = tempfile.mkdtemp()
            shutil.copytree(ROOT, tmp + "/w", ignore=shutil.ignore_patterns(".git", "checkpoints", ".cache"))
            ok = apply(tmp + "/w", m)
            shutil.rmtree(tmp)
            print(("APPLIES " if ok else "STALE   "), m[0]); bad += (not ok)
        else:
            tmp = tempfile.mkdtemp()
            shutil.copytree(ROOT, tmp + "/w", ignore=shutil.ignore_patterns(".git", "checkpoints", ".cache"))
            if not apply(tmp + "/w", m):
                print("STALE", m[0]); bad += 1; continue
            rc = subprocess.call([tmp + "/w/tools/verify.sh", m[1], "R3"])
            print(("KILLED  " if rc != 0 else "SURVIVED"), m[0]); bad += (rc == 0)
            shutil.rmtree(tmp)
    sys.exit(1 if bad else 0)

main()
