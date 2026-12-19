#!/usr/bin/env python3
"""Verify a consolidated review ledger against the per-reviewer findings files and the reviewed text.

Usage: python3 scripts/verify_review.py --ledger LEDGER.md --findings DIR_OR_FILE [...] [--target DOC.md]
Checks: required sections, finding IDs the ledger cites exist, no finding is left out of the ledger,
cluster severity tallies and the counts-by-reviewer table match the findings, no duplicate cluster rows,
and (with --target) evidence quotes appear in the reviewed text. Exit 1 on any problem."""
import argparse, collections, os, re, sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "evals"))
import score  # read_rows, check_ledger, quote_check

ID = re.compile(r"\b([A-Z][A-Z0-9]*)-(\d+)\b")
SEV = ["Blocker", "Major", "Minor", "Critical", "High", "Medium", "Low"]
LETTERS = {"B": "Blocker", "M": "Major", "m": "Minor"}
TALLY = re.compile(r"\b(" + "|".join(SEV) + r")\s*[x\u00d7]\s*(\d+)", re.I)


def cells_of(row):
    return [c.strip() for c in row.strip().strip("|").split("|")]


def expand(paths):
    files = []
    for p in paths:
        if os.path.isdir(p):
            for dirpath, _, names in os.walk(p):
                files += [os.path.join(dirpath, n) for n in sorted(names) if n.endswith((".md", ".txt"))]
        else:
            files.append(p)
    return files


def parse_findings(paths):
    """Return ({finding id: severity}, {finding id: source file name without extension})."""
    found, source = {}, {}
    for f in expand(paths):
        for row in score.read_rows([f]):
            cells = cells_of(row)
            if not ID.fullmatch(cells[0]):
                continue
            plain = [re.sub(r"\s*\(.*\)\s*$", "", c).title() for c in cells[1:6]]  # "Major (likely)" counts as Major
            found[cells[0]] = next((c for c in plain if c in SEV), None)
            source[cells[0]] = os.path.splitext(os.path.basename(f))[0].lower()
    return found, source


def sections(text):
    """Split a ledger into {lower-case heading: body}."""
    out, name, buf = {}, "", []
    for line in text.splitlines():
        h = re.match(r"^#+\s+(.*)", line)
        if h:
            out[name] = "\n".join(buf)
            name, buf = h.group(1).strip().lower(), []
        else:
            buf.append(line)
    out[name] = "\n".join(buf)
    return out


def table_rows(body):
    rows = []
    for line in body.splitlines():
        line = line.strip()
        if line.startswith("|") and not re.fullmatch(r"[|\s:-]+", line):
            rows.append(cells_of(line))
    return rows


def parse_tally(cell):
    """'Blocker x2, Major x5' or 'B, B, M' -> Counter, else None."""
    t = TALLY.findall(cell)
    if t:
        return collections.Counter({k.title(): int(v) for k, v in t})
    parts = [p.strip() for p in cell.split(",")]
    if parts and all(p in LETTERS for p in parts):
        return collections.Counter(LETTERS[p] for p in parts)
    return None


def verify(ledger_text, findings, source, earlier=None):
    problems = []
    if earlier:
        unruled = sorted(set(earlier) - set(m.group(0) for m in ID.finditer(ledger_text)))
        if unruled:
            problems.append(f"{len(unruled)} findings from earlier passes have no ruling in this ledger: {', '.join(unruled[:12])}" + (" ..." if len(unruled) > 12 else ""))
    problems += [f"ledger: {p}" for p in score.check_ledger(ledger_text)]
    cited = set(m.group(0) for m in ID.finditer(ledger_text))
    for fid in sorted(cited - set(findings) - set(earlier or [])):
        problems.append(f"ledger cites {fid}, which is in no findings file")
    left_out = sorted(set(findings) - cited)
    if left_out:
        problems.append(f"{len(left_out)} findings are not in the ledger at all: {', '.join(left_out[:12])}" + (" ..." if len(left_out) > 12 else ""))
    secs = sections(ledger_text)

    clusters = next((b for n, b in secs.items() if "cluster" in n), "")
    seen = collections.Counter()
    for cells in table_rows(clusters):
        ids = ID.findall(cells[1]) if len(cells) > 1 else []
        if not ids:
            continue
        ids = [f"{a}-{b}" for a, b in ids]
        seen[cells[0]] += 1
        stated = next((t for t in (parse_tally(c) for c in cells[2:]) if t), None)
        if stated is not None:
            actual = collections.Counter(findings[i] for i in ids if i in findings and findings[i])
            if stated != actual:
                fmt = lambda c: ", ".join(f"{k} x{v}" for k, v in sorted(c.items())) or "none"
                problems.append(f"cluster '{cells[0][:50]}': ledger says {fmt(stated)}, findings say {fmt(actual)}")
    for name, n in seen.items():
        if n > 1:
            problems.append(f"cluster '{name[:50]}' appears {n} times")

    counts = next((b for n, b in secs.items() if "counts by reviewer" in n), "")
    rows = table_rows(counts)
    if rows:
        header = [c.lower() for c in rows[0]]
        cols = {k: header.index(k) for k in ("blocker", "major", "minor", "total") if k in header}
        by_prefix = collections.defaultdict(collections.Counter)
        for fid, sev in findings.items():
            p = fid.rsplit("-", 1)[0]
            by_prefix[p][sev] += 1
            by_prefix[p]["total"] += 1
        for cells in rows[1:]:
            label = cells[0].strip("* ").lower()
            if label == "total":
                actual = collections.Counter()
                for c in by_prefix.values():
                    actual.update(c)
            else:
                names = [label] + ([cells[1].strip().lower()] if len(cells) > 1 else [])
                prefix = next((p for p in by_prefix if p.lower() in names), None)
                if prefix is None:  # the row may name the reviewer instead of its prefix, as in the findings file name
                    prefix = next((fid.rsplit("-", 1)[0] for fid, stem in source.items() if label and (stem == label or stem.startswith(label))), None)
                if prefix is None:
                    problems.append(f"counts table row '{cells[0]}' matches no reviewer prefix in the findings")
                    continue
                actual = by_prefix[prefix]
            for key, idx in cols.items():
                try:
                    stated = int(cells[idx].strip("* "))
                except (ValueError, IndexError):
                    continue
                want = actual["total"] if key == "total" else actual[key.title()]
                if stated != want:
                    problems.append(f"counts table '{cells[0].strip('* ')}' {key}: ledger {stated}, findings {want}")
    elif counts or any("counts by reviewer" in n for n in secs):
        problems.append("counts by reviewer has no table")

    return problems


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--ledger", required=True)
    ap.add_argument("--findings", nargs="+", required=True)
    ap.add_argument("--earlier", nargs="+", help="findings files or folders from earlier passes; every ID in them must be ruled on in this ledger")
    ap.add_argument("--target", help="the reviewed document; evidence quotes are checked against it")
    ap.add_argument("--max-unverified-quotes", type=float, default=0.05)
    a = ap.parse_args(argv)
    with open(a.ledger, encoding="utf-8") as fh:
        ledger = fh.read()
    findings, source = parse_findings(a.findings)
    if not findings:
        print("no finding rows found in the findings files")
        return 1
    target = None
    if a.target:
        with open(a.target, encoding="utf-8") as fh:
            target = fh.read()
    earlier = list(parse_findings(a.earlier)[0]) if a.earlier else None
    problems = verify(ledger, findings, source, earlier)
    if target is not None:
        checked, bad = score.quote_check(score.read_rows(a.findings), target)
        rate = len(bad) / checked if checked else 0.0
        print(f"evidence quotes checked: {checked}, not found in the target: {len(bad)} ({rate:.0%})")
        for fid, q in bad[:10]:
            print(f"  not found in {fid}: {q[:100]}")
        if rate > a.max_unverified_quotes:
            problems.append(f"{len(bad)} of {checked} evidence quotes are not in the target")
    for p in problems:
        print("problem:", p)
    print(f"{len(findings)} findings checked; {len(problems)} problems")
    print("VERIFIED" if not problems else "NOT VERIFIED")
    return 0 if not problems else 1


if __name__ == "__main__":  # pragma: no cover
    sys.exit(main())
