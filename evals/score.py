#!/usr/bin/env python3
"""Score reviewer findings against the planted flaws in evals/sample-policy/expected.json.

Usage: python3 evals/score.py [--expected FILE] [--min-recall 0.75] FINDINGS_FILE_OR_DIR ...
A finding is a Markdown table row. Exit 1 if recall is below --min-recall or no findings are found."""
import argparse, json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
REQUIRED_LEDGER = [("coverage", r"^\s*(#+\s*)?coverage"), ("clusters", r"^#+\s.*cluster"), ("counts by reviewer", r"^#+\s.*counts? by reviewer"),
                   ("document fixes", r"^#+\s.*document fix"), ("owner decisions", r"^#+\s.*owner decision"), ("counsel items", r"^#+\s.*counsel")]
DEFAULT_EXPECTED = os.path.join(HERE, "sample-policy", "expected.json")


def read_rows(paths):
    """Return finding rows (table rows that are not headers or separators) from files or folders."""
    files = []
    for p in paths:
        if os.path.isdir(p):
            for dirpath, _, names in os.walk(p):
                files += [os.path.join(dirpath, n) for n in sorted(names) if n.endswith((".md", ".txt"))]
        else:
            files.append(p)
    rows = []
    for f in files:
        with open(f, encoding="utf-8", errors="replace") as fh:
            lines = fh.read().splitlines()
        for line in lines:
            line = line.strip()
            if not line.startswith("|") or re.fullmatch(r"[|\s:-]+", line):
                continue
            cells = [c.strip().lower() for c in line.strip("|").split("|")]
            if cells and cells[0] in ("id", "finding id"):
                continue
            rows.append(line)
    return rows


def prefix_of(row):
    m = re.match(r"\|\s*([A-Z0-9]+)-\d+", row)
    return m.group(1) if m else None


def check_ledger(text):
    """Return what a consolidated ledger is missing. An empty list means it has every required section."""
    low = text.lower()
    problems = [f"missing section: {name}" for name, pat in REQUIRED_LEDGER if not re.search(pat, low, re.M)]
    if re.search(r"consolidation[\s\S]{0,60}not done|not consolidated", low):
        problems.append("says consolidation was not done")
    return problems


def norm_quote(q):
    return re.sub(r"\s+", " ", q.lower().strip(" .,;:\u2026\"'\u201c\u201d"))


def quote_check(rows, policy_text):
    """Check quoted evidence against the policy. Returns (quotes checked, unverified quotes).
    Only the Evidence cell (6th of 9) is read; quotes with no space are search terms and are skipped; an ellipsis splits a quote."""
    policy = re.sub(r"\s+", " ", policy_text.lower())
    checked, bad = 0, []
    for r in rows:
        cells = r.strip().strip("|").split("|")
        if len(cells) < 6:
            continue
        for q in re.findall(r"[\"\u201c](.+?)[\"\u201d]", cells[5]):
            if " " not in q.strip():
                continue
            for part in re.split(r"\.\.\.|\u2026", q):
                part = norm_quote(part)
                if len(part) < 8:
                    continue
                checked += 1
                if part not in policy:
                    bad.append((r.split("|")[1].strip(), part))
    return checked, bad


def decoy_hits(rows, expected):
    """Rows that claim a control the policy does state is missing."""
    hits = []
    for dc in expected.get("decoys", []):
        for r in rows:
            if any(re.search(p, r, re.I) for p in dc["false_claim_patterns"]):
                hits.append((dc["id"], r))
    return hits


def score(rows, expected):
    flaws = expected["flaws"]
    results = []
    for fl in flaws:
        hits = [r for r in rows if any(re.search(p, r, re.I) for p in fl["patterns"])]
        owned = [r for r in hits if prefix_of(r) in fl["owners"]]
        results.append({"id": fl["id"], "title": fl["title"], "found": bool(hits), "hits": len(hits), "owned": bool(owned)})
    cite = re.compile(expected["invented_citation_pattern"], re.I)
    citations = [r for r in rows if cite.search(r)]
    found = sum(r["found"] for r in results)
    owned = sum(r["owned"] for r in results)
    return {"results": results, "found": found, "total": len(flaws), "recall": found / len(flaws), "owned": owned,
            "owner_recall": owned / len(flaws), "rows": len(rows), "citations": citations}


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("paths", nargs="+")
    ap.add_argument("--expected", default=DEFAULT_EXPECTED)
    ap.add_argument("--min-recall", type=float, default=0.75)
    ap.add_argument("--min-owner-recall", type=float, default=0.75, help="share of flaws caught by the reviewer that owns them")
    ap.add_argument("--policy", help="the policy text the reviewers saw (default: policy.md next to the expected file)")
    ap.add_argument("--max-unverified-quotes", type=float, default=0.05, help="largest share of evidence quotes not found in the policy")
    ap.add_argument("--max-false-claims", type=int, default=0, help="most rows allowed that call a stated control missing")
    ap.add_argument("--ledger", help="the consolidated ledger file; fails if it lacks required sections")
    a = ap.parse_args(argv)
    rows = read_rows(a.paths)
    if not rows:
        print("no finding rows found in the given files")
        return 1
    with open(a.expected) as fh:
        expected = json.load(fh)
    s = score(rows, expected)
    policy_path = a.policy or os.path.join(os.path.dirname(os.path.abspath(a.expected)), "policy.md")
    checked, unverified = 0, []
    if os.path.exists(policy_path):
        with open(policy_path, encoding="utf-8") as fh:
            checked, unverified = quote_check(rows, fh.read())
    unverified_rate = len(unverified) / checked if checked else 0.0
    false_claims = decoy_hits(rows, expected)
    for r in s["results"]:
        tag = "MISSED" if not r["found"] else ("FOUND " if r["owned"] else "OFF-OWNER")
        print(f"{tag} {r['id']:<4} {r['title']} ({r['hits']} matching rows)")
    print(f"recall {s['found']}/{s['total']} = {s['recall']:.0%}; caught by the owning reviewer {s['owned']}/{s['total']} = {s['owner_recall']:.0%}; {s['rows']} finding rows")
    print(f"evidence quotes checked against the policy: {checked}, not found: {len(unverified)} ({unverified_rate:.0%})")
    for fid, q in unverified[:10]:
        print(f"  unverified quote in {fid}: {q[:100]}")
    for did, r in false_claims:
        print(f"possible false claim ({did}, a control the policy does state): {r[:140]}")
    ledger_problems = []
    if a.ledger:
        with open(a.ledger, encoding="utf-8") as fh:
            ledger_problems = check_ledger(fh.read())
    for p in ledger_problems:
        print("ledger:", p)
    for c in s["citations"]:
        print("possible invented citation:", c[:140])
    ok = (s["recall"] >= a.min_recall and s["owner_recall"] >= a.min_owner_recall and not s["citations"] and not ledger_problems
          and unverified_rate <= a.max_unverified_quotes and len(false_claims) <= a.max_false_claims)
    print("PASS" if ok else "FAIL")
    return 0 if ok else 1


if __name__ == "__main__":  # pragma: no cover
    sys.exit(main())
