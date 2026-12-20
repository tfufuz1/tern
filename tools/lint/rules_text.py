"""Text-level rules for prose/code: forbidden safety/certification claims (prompt section 13, KD-03).

A line is exempt if it contains a negation or an open-marker (see lint.lint_text).
(pattern, rule id, message)
"""
TEXT_RULES = [
    (r"\bverifiziert\b|\bbewiesen\b|\bformally verified\b|\bproved correct\b", "L020",
     "unconditional verification claim without verdict (prompt section 13)"),
    (r"\bSIL\s?[123]\b|\bPL\s?[de]\b|\bIEC 61508\b|\bzertifiziert\b|\bcertified\b|\bnormkonform\b", "L020",
     "safety-integrity/certification claim forbidden (KD-03)"),
    (r"\bsicher(e|er|es|en)?\b", "L020", "'sicher' claim forbidden; use 'Entwurf einer Sicherheits-Hüllkurve' (KD-03)"),
    (r"\bMrd\b|\bROI\b|\bMarktvolumen\b|\b\d+\s?(µs|us)\s+latency\b", "L036",
     "unverified economics/latency figure (KD-08)"),
]
