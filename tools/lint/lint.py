#!/usr/bin/env python3
"""AEGIS-RT static linter for Rattle (.rt), AnTT (.antt) and BUILD.bazel files.

Purpose: Mode D (no Rattle toolchain). It encodes the LLM Failure Atlas
(RLS-25) and the prompt's rules. It does NOT prove anything and is no
substitute for `bazel build`. Heuristics are marked (heuristic).

Usage: lint.py [--selftest] [ROOT]   exit 0 = no errors, 1 = errors.
"""
import os
import re
import sys

from rules_text import TEXT_RULES  # noqa: E402  (same directory)

HERE = os.path.dirname(os.path.abspath(__file__))
SKIP_DIRS = {".git", ".cache", "checkpoints", "fixtures", "ICD", "__pycache__"}
KEYWORDS = {"fn", "let", "mod", "use", "struct", "enum", "trait", "impl", "type",
            "match", "if", "else", "loop", "while", "for", "return", "self", "crate", "super"}
RESERVED_CRATES = {"alloc", "os", "access", "heap", "global"}
LINEAR = {"BudgetCoin", "ActionPermit", "ActuatorToken"}
CORE_NO_AVX512 = re.compile(r"avx512|zmm\d|x86-64-v4|vpbroadcast|vmovdqu64", re.I)


class Finding:
    def __init__(self, rule, sev, path, line, msg):
        self.rule, self.sev, self.path, self.line, self.msg = rule, sev, path, line, msg

    def __str__(self):
        return f"{self.path}:{self.line}: {self.sev} {self.rule}: {self.msg}"


def line_of(text, pos):
    return text.count("\n", 0, pos) + 1


def strip_comments_rt(text):
    """Blank out // comments and string contents is NOT done: spec text lives in bodies."""
    return re.sub(r"//[^\n]*", lambda m: " " * len(m.group(0)), text)


def clauses(text):
    """Yield (kind, body, pos) for requires/ensures/canceled/... { body } (brace matched)."""
    for m in re.finditer(r"\b(requires|ensures|canceled|total_if|panics_only_if)\b(\s+io)?(\s+\w+)?\s*\{", text):
        depth, i = 1, m.end()
        while i < len(text) and depth:
            depth += {"{": 1, "}": -1}.get(text[i], 0)
            i += 1
        yield m.group(1), text[m.end():i - 1], m.start()


def lint_rt(path, text, rel, out):
    code = strip_comments_rt(text)
    base = os.path.basename(path)
    if base in ("lib.rt", "main.rt") and not re.match(r'\s*(//[^\n]*\n\s*)*#!\[targets\("x86_64-linux"\)\]', text):
        out.append(Finding("L016", "error", rel, 1, 'crate root must start with #![targets("x86_64-linux")] (RLS-5.6)'))
    for m in re.finditer(r"\.lock\(\)\s*\.unwrap\(\)|\.join\(\)\s*\.unwrap\(\)", code):
        out.append(Finding("L007", "error", rel, line_of(code, m.start()), "no .unwrap() on lock()/join() (RLS-13.1/13.2, Atlas 69/70)"))
    for m in re.finditer(r'\bextern\s+"(C|system)"', code):
        out.append(Finding("L008", "error", rel, line_of(code, m.start()), 'extern "C" is forbidden (zero-FFI, RLS-14.6)'))
    for m in re.finditer(r"#\[[^\]\n]*\]\s*(b'|'(?:\\.|[^'\\\n])'|b?\")", code):
        out.append(Finding("L002", "error", rel, line_of(code, m.start()), "parser bug #1: attribute before char/string/byte literal (RLS-4.10)"))
    for m in re.finditer(r"\btrait\s+\w+(<[^>{]*>)?\s*:[^{;]*\b(spec|requires|ensures|total_if|panics_only_if|canceled|ghost)\s*\{", code):
        out.append(Finding("L003", "error", rel, line_of(code, m.start()), "parser bug #2: supertrait named like a clause keyword before '{' (RLS-4.10)"))
    for m in re.finditer(r'->\s*impl\s+[^{;]*?\bfor\s+"', code):
        out.append(Finding("L004", "error", rel, line_of(code, m.start()), 'parser bug #3: for "target" right after -> impl Trait (RLS-4.10)'))
    for m in re.finditer(r"\bstatic\s+mut\b|\bunion\s+\w+\s*\{|\basm!\s*\(|\bcatch_unwind\b|#\[repr\((packed|C)[^\]]*\)\]\s*(pub\s+)?enum", code):
        out.append(Finding("L018", "error", rel, line_of(code, m.start()), "unsupported construct (RLS-3.7/4.15/4.17, Atlas 31/32/67)"))
    for m in re.finditer(r"\br#(requires|ensures|ghost|self|crate|super|Self)\b", code):
        out.append(Finding("L024", "error", rel, line_of(code, m.start()), "raw identifier not allowed (RLS-3.9, Atlas 29/30)"))
    for m in re.finditer(r"\basync\s*\|", code):
        out.append(Finding("L032", "error", rel, line_of(code, m.start()), "async closures do not exist (RLS-13.5, Atlas 74)"))
    for m in re.finditer(r"&pin\s+(?!mut\b|const\b)", code):
        out.append(Finding("L033", "error", rel, line_of(code, m.start()), "&pin needs mut or const (RLS-6.5, Atlas 33)"))
    for m in re.finditer(r"\b[a-z_]\w*\s<\s[a-z_0-9]\w*\s<\s[a-z_0-9]\w*", code):
        out.append(Finding("L019", "warn", rel, line_of(code, m.start()), "chained comparison a < b < c is a parse error (RLS-4.3) (heuristic)"))
    if re.search(r"\bprintln!", code) and "#[unconfined]" not in code:
        out.append(Finding("L031", "error", rel, 1, "println! requires #[unconfined] (RLS-15.9, Atlas 56)"))
    for m in re.finditer(r"#\[derive\(([^)]*)\)\]\s*(pub\s+)?(struct|enum)\s+(\w+)", code):
        derives = {d.strip() for d in m.group(1).split(",")}
        if m.group(4) in LINEAR and ({"Drop", "Copy", "Clone"} & derives):
            out.append(Finding("L013", "error", rel, line_of(code, m.start()), f"{m.group(4)} must stay linear: no Drop/Copy/Clone (RLS-7.1)"))
    for m in re.finditer(r"\bimpl\s+(Drop|Copy|Clone)\s+for\s+(\w+)", code):
        if m.group(2) in LINEAR:
            out.append(Finding("L013", "error", rel, line_of(code, m.start()), f"{m.group(2)} must stay linear (RLS-7.1)"))
    if CORE_NO_AVX512.search(code) and "crates/aegis_scan/" not in rel.replace("\\", "/"):
        m = CORE_NO_AVX512.search(code)
        out.append(Finding("L034", "error", rel, line_of(code, m.start()), "AVX-512 only allowed inside crates/aegis_scan (KD-07)"))
    signed = {}
    for fm in re.finditer(r"\bfn\s+(\w+)\s*(<[^>]*>)?\s*\(([^)]*)\)", code):
        for pm in re.finditer(r"\b(\w+)\s*:\s*(i8|i16|i32|i64|isize)\b", fm.group(3)):
            signed.setdefault(fm.group(1), set()).add(pm.group(1))
        for bad in ("deriving", "tt", "length"):
            if re.search(rf"\b{bad}\s*:", fm.group(3)) and re.search(r"\b(requires|ensures)\b", code[fm.end():fm.end() + 600]):
                out.append(Finding("L029", "error", rel, line_of(code, fm.start()), f"parameter named '{bad}' with clauses (RLS-15.13, Atlas 54/55)"))
    for kind, body, pos in clauses(code):
        ln = line_of(code, pos)
        b = body.strip()
        if kind == "requires" and re.search(r"\.new\b", body):
            out.append(Finding("L030", "error", rel, ln, ".new in requires makes the contract vacuous (RLS-15.3, Atlas 47)"))
        if b == "⊥" and kind == "requires":
            out.append(Finding("L010", "error", rel, ln, "requires { ⊥ } makes the function uncallable/vacuous"))
        if re.fullmatch(r"!?[A-Za-z_][\w.]*", b) and b not in ("⊤", "⊥") and kind in ("requires", "ensures"):
            out.append(Finding("L011", "error", rel, ln, f"bare bool/identifier clause '{b}': write 'x ≡ true' (RLS-6.4, Atlas 40)"))
        if re.search(r"\b(elim\s+\w[\w.]*\s*\[|\|)\s*Some\s+[A-Z][A-Z0-9_]+\s*↦", body) or re.search(r"Some\s+[A-Z][A-Z0-9_]{2,}\s*↦", body):
            out.append(Finding("L009", "error", rel, ln, "unqualified name in AnTT pattern binds fresh var: use result ≡ Some types.X (RLS-15.13, Atlas 48)"))
        if re.search(r"\b(?:std\.\w+\.\w+)", body) and "ghost" not in body:
            out.append(Finding("L035", "warn", rel, ln, "unimported full AnTT path in clause (RLS-15.13, Atlas 50)"))
        for sig_name, names in signed.items():
            for n in names:
                if re.search(rf"\b{n}\s*(<|≤|\+|-|\*)(?!ℤ)\s", body) and "ℤ" not in body:
                    out.append(Finding("L012", "warn", rel, ln, f"signed value '{n}' used with ℕ operator, use +ℤ/<ℤ/≤ℤ and pos (RLS-6.2) (heuristic)"))
    for m in re.finditer(r"\bprove!\s*\{", code):
        depth, i = 1, m.end()
        while i < len(code) and depth:
            depth += {"{": 1, "}": -1}.get(code[i], 0)
            i += 1
        blk = code[m.end():i - 1]
        if depth or blk.count('"') % 2:
            out.append(Finding("L014", "error", rel, line_of(code, m.start()), "unbalanced {} or \" inside AnTT body text (RLS-2.4, Atlas 38)"))
    if len(text.splitlines()) > 300:
        out.append(Finding("L027", "warn", rel, 1, "file longer than 300 lines (split it)"))


def lint_antt(path, text, rel, out):
    if "\r" in text:
        out.append(Finding("L001", "error", rel, line_of(text, text.index("\r")), "CR found: .antt must be LF-only (RLS-2.6, Atlas 96)"))
    code = re.sub(r"--[^\n]*", "", text)
    if code.strip() and not re.search(r"^\s*(pub\s+)?(from|use)\s", code, re.M):
        out.append(Finding("L005", "error", rel, 1, "no imports: AnTT needs explicit imports (RLS-17.3, Atlas 75)"))
    for m in re.finditer(r"from\s+std\.Nat\s+use", code):
        out.append(Finding("L005", "error", rel, line_of(code, m.start()), "use Prim.Native.Nat, not std.Nat (Atlas 76)"))
    norm = rel.replace("\\", "/")
    if norm.endswith("specs/Lib.antt") or os.path.basename(norm) == "Invariants.antt":
        for m in re.finditer(r"^pub\s+(?!mod\b|from\b|use\b|ruleset\b)[^\n]*:", code, re.M):
            out.append(Finding("L022", "error", rel, line_of(code, m.start()), "definitions are shut: use 'abbrev pub' (RLS-17.5, Atlas 77/78)"))
    if norm.endswith("proofs/Lib.antt") and re.search(r"pub\s+mod\s+Invariants", code):
        out.append(Finding("L026", "error", rel, 1, "no 'pub mod Invariants' in proofs/Lib.antt (Atlas 95)"))
    for m in re.finditer(r"\bsorry\b|\?[a-z_]+\b|\bfun\s+\w+\s*=>|=>|∀|\bby\s+(omega|grind|auto)\b", code):
        out.append(Finding("L023", "error", rel, line_of(code, m.start()), "Lean/Agda habit in AnTT (λ x. / (x : A) → / no sorry) (Atlas 80/81)"))
    for m in re.finditer(r"[A-Za-z0-9_)]\s*->\s*[A-Za-z(]", code):
        out.append(Finding("L028", "error", rel, line_of(code, m.start()), "use → not -> in AnTT (Atlas 81)"))
    if "/specs/" in norm:
        for m in re.finditer(r"^\w[\w-]*(?: _)+ = (⊤|true|\[\])\s*$", code, re.M):
            out.append(Finding("L040", "warn", rel, line_of(code, m.start()), "vacuous spec placeholder: contracts using it prove nothing (blocks R5)"))
    for m in re.finditer(r"\bf\s*\{ℕ\}", code):
        out.append(Finding("L023", "error", rel, line_of(code, m.start()), "f {ℕ} must be f {A = ℕ} (Atlas 83)"))
    if len(text.splitlines()) > 300:
        out.append(Finding("L027", "warn", rel, 1, "file longer than 300 lines (split it)"))


def lint_bazel(path, text, rel, out):
    for m in re.finditer(r'rattle_(?:binary|library)\(\s*name\s*=\s*"([^"]+)"', text):
        crate = m.group(1).split(".")[0]
        if crate in RESERVED_CRATES or crate in KEYWORDS:
            out.append(Finding("L006", "error", rel, line_of(text, m.start()), f"reserved crate name '{crate}' (RLS-5.2, Atlas 100)"))
    for m in re.finditer(r"proved\s*=\s*False|unproved\s*=|axioms\s*=\s*\[\s*[^\]\s]", text):
        out.append(Finding("L021", "error", rel, line_of(text, m.start()), "release target must not skip proofs or declare axioms"))
    if re.search(r"avx512|x86-64-v4", text, re.I) and "crates/aegis_scan/" not in rel.replace("\\", "/"):
        out.append(Finding("L034", "error", rel, 1, "AVX-512 processor profile only for aegis_scan accel variant (KD-07)"))


def lint_text(path, text, rel, out):
    norm = rel.replace("\\", "/")
    if norm.startswith("docs/ICD/") or norm.startswith("tools/lint/"):
        return
    for pat, rid, msg in TEXT_RULES:
        for m in re.finditer(pat, text, re.I):
            ls = text.rfind("\n", 0, m.start()) + 1
            le = text.find("\n", m.end())
            ctx = text[ls:le if le >= 0 else len(text)]
            if re.search(r"\b(nicht|kein\w*|ohne|not|no|never|unverified|unbewiesen|verboten|forbidden|\[\?\]|KD-0[1-8])\b", ctx, re.I):
                continue
            out.append(Finding(rid, "error", rel, line_of(text, m.start()), msg))


def walk(root):
    for d, dirs, files in os.walk(root):
        dirs[:] = [x for x in dirs if x not in SKIP_DIRS and not x.startswith("bazel-")]
        for f in files:
            yield os.path.join(d, f)


def run(root):
    out = []
    for p in walk(root):
        rel = os.path.relpath(p, root)
        try:
            with open(p, "r", encoding="utf-8", newline="") as fh:
                text = fh.read()
        except (UnicodeDecodeError, OSError):
            continue
        if p.endswith(".rt"):
            lint_rt(p, text, rel, out)
        elif p.endswith(".antt"):
            lint_antt(p, text, rel, out)
        elif os.path.basename(p) in ("BUILD.bazel", "MODULE.bazel"):
            lint_bazel(p, text, rel, out)
        elif p.endswith(".rs") and re.search(r"#!?\[(total|never_panics|partial)\]|\bghost\b", text):
            out.append(Finding("L015", "error", rel, 1, "contracts/marks in .rs file (RLS-19.2, Atlas 99)"))
        if p.endswith((".md", ".rt", ".antt", ".bazel", ".py", ".sh", ".txt")):
            lint_text(p, text, rel, out)
    return out


def selftest():
    """Every fixture tools/lint/fixtures/<RULE>_bad.* must trigger exactly its rule; *_ok.* none."""
    fx = os.path.join(HERE, "fixtures")
    bad = 0
    for f in sorted(os.listdir(fx)):
        rule = f.split("_")[0]
        want = "_bad" in f
        tmp = os.path.join(fx, ".run")
        os.makedirs(tmp, exist_ok=True)
        for old in os.listdir(tmp):
            os.remove(os.path.join(tmp, old))
        name = f.split("_", 2)[-1]
        with open(os.path.join(fx, f), "rb") as src, open(os.path.join(tmp, name), "wb") as dst:
            dst.write(src.read())
        found = [x for x in run(tmp) if x.rule == rule]
        ok = bool(found) == want
        print(("PASS" if ok else "FAIL"), f, "->", [x.rule for x in found])
        bad += (not ok)
    for old in os.listdir(os.path.join(fx, ".run")):
        os.remove(os.path.join(fx, ".run", old))
    os.rmdir(os.path.join(fx, ".run"))
    return bad


if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    if "--selftest" in sys.argv:
        sys.exit(1 if selftest() else 0)
    root = args[0] if args else os.path.join(HERE, "..", "..")
    findings = run(os.path.abspath(root))
    for f in sorted(findings, key=lambda x: (x.path, x.line)):
        print(f)
    errs = sum(1 for f in findings if f.sev == "error")
    print(f"lint: {errs} error(s), {len(findings) - errs} warning(s)")
    sys.exit(1 if errs else 0)
