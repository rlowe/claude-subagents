#!/usr/bin/env python3
"""Score reviewer findings against the planted flaws in evals/sample-policy/expected.json.

Usage: python3 evals/score.py [--expected FILE] [--min-recall 0.75] FINDINGS_FILE_OR_DIR ...
A finding is a Markdown table row. Exit 1 if recall is below --min-recall or no findings are found."""
import argparse, json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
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
        for line in open(f, encoding="utf-8", errors="replace"):
            line = line.strip()
            if not line.startswith("|") or re.fullmatch(r"[|\s:-]+", line):
                continue
            cells = [c.strip().lower() for c in line.strip("|").split("|")]
            if cells and cells[0] in ("id", "finding id"):
                continue
            rows.append(line)
    return rows


def score(rows, expected):
    flaws = expected["flaws"]
    results = []
    for fl in flaws:
        hits = [r for r in rows if any(re.search(p, r, re.I) for p in fl["patterns"])]
        results.append({"id": fl["id"], "title": fl["title"], "found": bool(hits), "hits": len(hits)})
    cite = re.compile(expected["invented_citation_pattern"], re.I)
    citations = [r for r in rows if cite.search(r)]
    found = sum(r["found"] for r in results)
    return {"results": results, "found": found, "total": len(flaws), "recall": found / len(flaws), "rows": len(rows), "citations": citations}


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("paths", nargs="+")
    ap.add_argument("--expected", default=DEFAULT_EXPECTED)
    ap.add_argument("--min-recall", type=float, default=0.75)
    a = ap.parse_args(argv)
    rows = read_rows(a.paths)
    if not rows:
        print("no finding rows found in the given files")
        return 1
    s = score(rows, json.load(open(a.expected)))
    for r in s["results"]:
        print(f"{'FOUND ' if r['found'] else 'MISSED'} {r['id']:<4} {r['title']} ({r['hits']} matching rows)")
    print(f"recall {s['found']}/{s['total']} = {s['recall']:.0%} over {s['rows']} finding rows")
    for c in s["citations"]:
        print("possible invented citation:", c[:140])
    ok = s["recall"] >= a.min_recall and not s["citations"]
    print("PASS" if ok else "FAIL")
    return 0 if ok else 1


if __name__ == "__main__":  # pragma: no cover
    sys.exit(main())
