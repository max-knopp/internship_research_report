"""Support for the manual review of the replay (report, sections 4.5 and 6.2).

Lists every edit in results/replay_log.csv with what changed, so that each edit can be read and the
triggers checked for missed changes:
  robots.txt  the lines added and removed;
  terms       the sentences added and removed within the text of the terms, or 'menus and links only' when
              the change lies outside it (navigation, footer, cookie banner).
The start and end of the text of the terms are marked by the patterns in BODY.

    python src/review_edits.py --final path/to/copies             # full listing, quotes the documents
    python src/review_edits.py --final path/to/copies --summary   # one line per edit, no document text
"""
import argparse
import csv
import difflib
import re
from collections import Counter, defaultdict
from pathlib import Path

from common import read, sentences, text_of
from config import CUTOFF, DOCUMENTS

ROOT = Path(__file__).resolve().parents[1]
BODY = {  # start and end of the text of the terms within the archived page
    "google_tos": (r"Effective ", r"(Change language|close close|Google About Google)"),
    "rp_terms": (r"A\. Allgemeine Bedingungen", r"(Reise Schlagwörter|Beliebte Themen|www\.facebook\.com/rponline"
                 r"|Mediathek|Spiele Themen Services|Content Management)"),
    "ka_terms": (r"Allgemeine Nutzungsbedingungen für", r"(Tipps zum Verkaufen|Nach oben|Copyright ©)"),
    "ba_terms": (r"Änderungshistorie", r"Stand \d\d\.\d\d\.\d{4}"),
    "insol_faq": (r"Häufige Fragen Wir möchten", r"Startseite Impressum"),
}


def units(series, kind, raw):
    if kind == "robots":
        return [l.strip() for l in raw.decode("utf-8", "ignore").splitlines() if l.strip()]
    t = text_of(raw)
    start, end = BODY[series]
    m = re.search(start, t)
    s = m.start() if m else 0
    m = re.search(end, t[s:])
    return sentences(t[s:s + m.start()] if m else t[s:])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--wayback", default=str(ROOT / "data" / "wayback"))
    ap.add_argument("--final", help="folder with the copies of 20 Nov 2026")
    ap.add_argument("--summary", action="store_true", help="one line per edit, without the changed text")
    args = ap.parse_args()

    where = {}  # (series, timestamp) -> file
    for r in csv.DictReader(open(ROOT / "data" / "captures.csv")):
        series = DOCUMENTS[r["doc"]].get("series", r["doc"])
        where[(series, r["timestamp"])] = Path(args.wayback) / r["doc"] / f"{r['timestamp']}.raw"
    for key, doc in DOCUMENTS.items():
        if args.final and doc.get("final"):
            where[(doc.get("series", key), CUTOFF + "000000")] = Path(args.final) / doc["final"]

    prev, counts = {}, defaultdict(Counter)
    for r in csv.DictReader(open(ROOT / "results" / "replay_log.csv")):
        if r["state"].startswith(("not robots", "other language")):
            continue
        series = r["doc"]
        if (series, r["timestamp"]) not in where:  # copy of 20 Nov 2026 not supplied with --final
            print(f"--- {series} {r['timestamp'][:8]}: file not available, skipped")
            continue
        kind = "robots" if "robots" in series else "terms"
        cur = units(series, kind, read(where[(series, r["timestamp"])]))
        if r["raw_change"]:
            old_ts, old = prev[series]
            removed, added = [], []
            for op, a1, a2, b1, b2 in difflib.SequenceMatcher(None, old, cur, autojunk=False).get_opcodes():
                if op != "equal":
                    removed += old[a1:a2]
                    added += cur[b1:b2]
            label = "TRIGGER" if r["trigger"] else "no trigger"
            what = "menus and links only" if not (removed or added) else f"{len(removed)} removed, {len(added)} added"
            counts[series][(label, what == "menus and links only")] += 1
            print(f"=== {series} {old_ts[:8]} -> {r['timestamp'][:8]}  [{label}]  {what}")
            if not args.summary:
                for x in removed:
                    print("   -", x[:300])
                for x in added:
                    print("   +", x[:300])
        prev[series] = (r["timestamp"], cur)

    print("\nSUMMARY (edits by trigger and by whether only menus and links changed)")
    total = Counter()
    for series, c in counts.items():
        print(f"  {series:18s}", dict(c))
        total.update(c)
    print("  total", dict(total))


if __name__ == "__main__":
    main()
