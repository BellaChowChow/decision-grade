#!/usr/bin/env python3
"""Check 1 of the decision-grade review: does the code do what the text says?

Lists each method or robustness check the manuscript names and whether anything
in the code directory looks like an implementation of it.

    python3 claims_vs_code.py MANUSCRIPT CODE_DIR

MANUSCRIPT may be .tex, .md, .txt or .pdf (PDF needs pdfplumber).
A pattern match is a lead. Open the file and confirm before reporting it.
"""
import os
import re
import sys

# name: (patterns that show the text CLAIMS it, patterns that show the code DOES it)
CHECKS = {
    "Wild cluster bootstrap": (
        [r"wild\s+(cluster\s+)?bootstrap"],
        [r"boottest", r"fwildclusterboot", r"wildboottest", r"wild_?bootstrap", r"wildcluster"],
    ),
    "Bootstrap (other)": (
        [r"(?<!wild cluster )(?<!wild )bootstrap"],
        [r"bootstrap", r"\bboot\(", r"\bbsample\b", r"resample"],
    ),
    "Rambachan-Roth sensitivity (HonestDiD)": (
        [r"rambachan", r"honest\s?did", r"\bM\s*=\s*0?\.\d+"],
        [r"honestdid", r"honest_did", r"createSensitivityResults", r"rambachan", r"relative_?magnitudes"],
    ),
    "Placebo test": (
        [r"placebo", r"falsification"],
        [r"placebo", r"falsif", r"fake_?(date|policy|treat)", r"pseudo"],
    ),
    "Event study": (
        [r"event[\s-]stud"],
        [r"event", r"sunab", r"rel_?(time|qtr|year)", r"\bleads?\b", r"\blags?\b", r"i\(\s*\w*(time|qtr|year|period)"],
    ),
    "Randomization or permutation inference": (
        [r"randomi[sz]ation inference", r"permutation (test|inference)"],
        [r"ritest", r"permut", r"randomi[sz]ation"],
    ),
    "Heterogeneity-robust DiD estimator": (
        [r"callaway", r"sun and abraham", r"de chaisemartin", r"borusyak", r"goodman-bacon"],
        [r"att_gt", r"\bcsdid\b", r"sunab", r"did_multiplegt", r"did_imputation", r"bacon"],
    ),
    "Synthetic control": (
        [r"synthetic control"],
        [r"synth", r"augsynth", r"scpi"],
    ),
    "Instrumental variables": (
        [r"instrumental variable", r"\b2sls\b", r"two-stage least"],
        [r"ivreg", r"iv_robust", r"IV2SLS", r"ivregress", r"feols\([^)]*\|[^)]*~"],
    ),
    "Regression discontinuity": (
        [r"regression discontinuity", r"\bbandwidth"],
        [r"rdrobust", r"rddensity", r"\brdd\b", r"rdplot"],
    ),
    "Multiple-testing correction": (
        [r"bonferroni", r"romano-wolf", r"benjamini", r"false discovery", r"multiple (hypothesis )?testing"],
        [r"p\.adjust", r"rwolf", r"romano", r"multipletests", r"qvalue"],
    ),
    "Oster bounds or coefficient stability": (
        [r"\boster\b", r"coefficient stability"],
        [r"psacalc", r"robomit", r"\boster\b"],
    ),
    "Leave-one-out": (
        [r"leave[\s-]one[\s-]out", r"jackknife", r"dropping (each|one) (state|unit|group)"],
        [r"leave_?one", r"jackknife", r"\bloo\b", r"drop_?(state|unit)"],
    ),
    "Alternative control or comparison group": (
        [r"alternative (control|comparison) group"],
        [r"alt_?(control|comparison)", r"control_?alt", r"comparison_?group"],
    ),
    "Matching or reweighting": (
        [r"propensity score", r"entropy balanc", r"\bmatching\b", r"inverse probability"],
        [r"matchit", r"ebal", r"psmatch", r"\bipw\b", r"weightit", r"teffects"],
    ),
}

CODE_EXT = {".r", ".rmd", ".qmd", ".py", ".do", ".ado", ".jl", ".m", ".sas", ".sql", ".ipynb", ".sh"}


def read_manuscript(path):
    if path.lower().endswith(".pdf"):
        try:
            import pdfplumber
        except ImportError:
            sys.exit("Reading a PDF needs pdfplumber. Install it or pass the .tex or .txt file.")
        out = []
        with pdfplumber.open(path) as pdf:
            for n, page in enumerate(pdf.pages, 1):
                for line in (page.extract_text() or "").split("\n"):
                    out.append((f"p.{n}", line))
        return out
    with open(path, encoding="utf-8", errors="ignore") as f:
        return [(f"line {n}", line.rstrip("\n")) for n, line in enumerate(f, 1)]


def read_code(code_dir):
    out = []
    for root, dirs, files in os.walk(code_dir):
        dirs[:] = [d for d in dirs if not d.startswith(".")]
        for name in sorted(files):
            if os.path.splitext(name)[1].lower() not in CODE_EXT:
                continue
            path = os.path.join(root, name)
            rel = os.path.relpath(path, code_dir)
            try:
                with open(path, encoding="utf-8", errors="ignore") as f:
                    for n, line in enumerate(f, 1):
                        out.append((rel, n, line.rstrip("\n")))
            except OSError:
                continue
    return out


def strip_comment(line):
    # A method named only in a comment is not an implementation.
    for mark in ("#", "//", "*", "%"):
        s = line.lstrip()
        if s.startswith(mark):
            return ""
    return line.split("#", 1)[0]


def main():
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    manuscript, code_dir = sys.argv[1], sys.argv[2]
    text = read_manuscript(manuscript)
    code = read_code(code_dir)
    files = sorted({rel for rel, _, _ in code})
    print(f"Manuscript: {manuscript} ({len(text)} lines)")
    print(f"Code: {code_dir} ({len(files)} files: {', '.join(files) or 'none'})\n")
    if not code:
        print("No code files found. Nothing in the manuscript can be verified against code.")
    print("| Check named in the text | Where the text says it | Code that looks like it | Status |")
    print("|---|---|---|---|")
    missing = 0
    for name, (claim_pats, code_pats) in CHECKS.items():
        claims = []
        for loc, line in text:
            for p in claim_pats:
                m = re.search(p, line, flags=re.I)
                if m:
                    # quote the words around the match, not the start of a long line
                    claims.append((loc, line[max(0, m.start() - 60):m.end() + 50].strip()))
                    break
        if not claims:
            continue
        hits = [(rel, n) for rel, n, line in code
                if any(re.search(p, strip_comment(line), flags=re.I) for p in code_pats)]
        loc, quote = claims[0]
        quote = re.sub(r"\s+", " ", quote)
        where = f'{loc}: "{quote}"' + (f" (+{len(claims) - 1} more)" if len(claims) > 1 else "")
        if hits:
            shown = ", ".join(f"{rel}:{n}" for rel, n in hits[:3]) + (f" (+{len(hits) - 3} more)" if len(hits) > 3 else "")
            status = "FOUND, confirm by reading"
        else:
            shown = "none"
            status = "CLAIMED, NO CODE"
            missing += 1
        print(f"| {name} | {where} | {shown} | {status} |")
    print(f"\n{missing} check(s) named in the text have no matching code. Search for each by hand before reporting it.")


if __name__ == "__main__":
    main()
