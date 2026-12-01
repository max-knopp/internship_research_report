"""Historical replay of the monitoring loop (report, sections 4.4, 4.5 and 6.2).

Goes through the versions of each watch-list document in date order and fires a trigger when the
evaluated state changes:
  robots.txt  whether the venture's route is admitted for all crawlers (RFC 9309 longest match), and whether
              a comment carries a notice on text and data mining or automated access;
  terms       the whole sentences that contain the document's keywords on automated access, storage and
              reuse (src/config.py). A capture in another language than the series is logged but not evaluated.
Any other change of the normalised document is logged as an edit. Whether a trigger changes a code is
decided by the assessor, not by this script.

    python src/replay.py                          # archived versions only
    python src/replay.py --final path/to/corpus   # plus the copies retrieved on 20 Nov 2026
"""
import argparse
import csv
import hashlib
import re
from collections import defaultdict
from pathlib import Path

from common import allowed, clause, comments, parse_robots, read, text_of
from config import CUTOFF, DOCUMENTS

ROOT = Path(__file__).resolve().parents[1]
FINAL_TS = CUTOFF + "000000"


def versions(key, doc, wayback, final_dir, captures, final_hashes):
    out = []
    for ts in sorted(captures.get(key, {})):
        path = wayback / key / f"{ts}.raw"
        if not path.exists():
            raise SystemExit(f"missing {path}: run python src/fetch.py first")
        out.append((ts, read(path), captures[key][ts]))
    if final_dir and doc.get("final"):
        raw = read(Path(final_dir) / doc["final"])
        if final_hashes.get(key) and hashlib.sha256(raw).hexdigest() != final_hashes[key]:
            print(f"warning: {doc['final']} differs from the copy used in the report")
        out.append((FINAL_TS, raw, "corpus 20 Nov 2026"))
    lo, hi = doc.get("from_"), doc.get("before")
    return [v for v in out if not (lo and v[0] < lo) and not (hi and v[0] >= hi)]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--wayback", default=str(ROOT / "data" / "wayback"))
    ap.add_argument("--final", help="folder with the copies of 20 Nov 2026 (see data/final_versions.csv)")
    ap.add_argument("--out", default=str(ROOT / "results" / "replay_log.csv"))
    args = ap.parse_args()

    captures = defaultdict(dict)
    for r in csv.DictReader(open(ROOT / "data" / "captures.csv")):
        captures[r["doc"]][r["timestamp"]] = r["wayback_url"]
    final_hashes = {r["doc"]: r["sha256"] for r in csv.DictReader(open(ROOT / "data" / "final_versions.csv"))}

    rows, carry = [], {}
    for key, doc in DOCUMENTS.items():
        series = doc.get("series", key)
        prev_norm, prev_state = carry.get(series, (None, None))
        for ts, raw, source in versions(key, doc, Path(args.wayback), args.final, captures, final_hashes):
            cl = ""
            if doc["kind"] == "robots":
                txt = raw.decode("utf-8", "ignore")
                if "<html" in txt[:500].lower():  # archive served a web page instead of the file
                    rows.append([key, ts, "not robots (html)", "", "", "", source])
                    continue
                groups = parse_robots(txt)
                route = tuple("allow" if allowed(groups, p) else "exclude" for p in doc["routes"])
                c = comments(txt)
                tdm = bool(re.search(r"44b|data min|text and data|Data-Mining", c, re.I))
                acc = bool(re.search(r"automated means|robots or other automated|prohibited", c, re.I))
                norm = "\n".join(l.strip() for l in txt.splitlines() if l.strip())
                state = (route, tdm, acc)
                desc = f"route={'/'.join(route)} tdm_notice={tdm} access_notice={acc} groups={len(groups)}"
            else:
                norm = text_of(raw)
                if doc.get("language") and not re.search(doc["language"], norm):
                    # the archive served a version in another language: logged, not evaluated or compared
                    rows.append([series, ts, "other language (not evaluated)", "", "", "", source])
                    continue
                cl = clause(norm, doc["keywords"])
                state = (hashlib.md5(cl.encode()).hexdigest()[:8], bool(cl))
                desc = f"clause_found={bool(cl)} clause_sig={state[0]} chars={len(norm)}"
            edit = prev_norm is not None and norm != prev_norm
            trigger = prev_state is not None and state != prev_state
            rows.append([series, ts, desc, "raw_change" if edit else "", "TRIGGER" if trigger else "",
                         cl[:600] if trigger else "", source])
            prev_norm, prev_state = norm, state
        carry[series] = (prev_norm, prev_state)

    with open(args.out, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["doc", "timestamp", "state", "raw_change", "trigger", "clause_if_trigger", "wayback_url"])
        w.writerows(rows)

    summary = defaultdict(lambda: [0, 0, 0, None, None])
    for r in rows:
        s = summary[r[0]]
        s[0] += 1; s[1] += bool(r[3]); s[2] += bool(r[4])
        s[3] = s[3] or r[1]; s[4] = r[1]
    for k, (n, edits, trig, first, last) in summary.items():
        print(f"{k:18s} versions={n:3d} edits={edits:3d} triggers={trig:2d} {first[:8]}..{last[:8]}")


if __name__ == "__main__":
    main()
