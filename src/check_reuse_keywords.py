"""Robustness check: would the replay fire further triggers if the keywords for the terms also covered the
clauses on storage and reuse? Re-runs the terms of Google, Kleinanzeigen and the Arbeitsagentur with the
original and with extended keywords and lists the additional triggers. The two Czech captures of Google's
terms (Oct 2022, Jan 2023) are skipped, because the English keywords cannot match them.

    python src/check_reuse_keywords.py [--final path/to/corpus]
"""
import argparse
import csv
import hashlib
from pathlib import Path

from common import clause, read, text_of
from config import DOCUMENTS

ROOT = Path(__file__).resolve().parents[1]
EXTRA = {  # storage and reuse clauses, taken from the versions of 20 Nov 2026
    "google_tos": r"|copy, modify, distribute|view, copy, and store|belongs to other people",
    "ka_terms": r"|vervielfältigen|bestimmungsgemäße Nutzung",
    "ba_terms": r"|heruntergeladen und gespeichert|Poolbildung|Weitergabe",
}
SERIES = {"google_tos": ["google_tos"], "ka_terms": ["ka_terms_old", "ka_terms"], "ba_terms": ["ba_terms"]}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--wayback", default=str(ROOT / "data" / "wayback"))
    ap.add_argument("--final", help="folder with the copies of 20 Nov 2026")
    args = ap.parse_args()
    captures = [r for r in csv.DictReader(open(ROOT / "data" / "captures.csv"))]

    for doc, keys in SERIES.items():
        files = [(r["timestamp"], Path(args.wayback) / r["doc"] / f"{r['timestamp']}.raw")
                 for k in keys for r in sorted(captures, key=lambda r: r["timestamp"]) if r["doc"] == k]
        if args.final:
            files.append(("20261120000000", Path(args.final) / DOCUMENTS[doc]["final"]))
        base = DOCUMENTS[doc]["keywords"]
        patterns = {"original": base, "extended": base[:-1] + EXTRA[doc] + ")"}
        prev = {m: (None, "") for m in patterns}
        trig = {m: [] for m in patterns}
        skipped = []
        for ts, path in files:
            t = text_of(read(path))
            if "Smluvní podmínky" in t:
                skipped.append(ts[:8])
                continue
            for mode, pat in patterns.items():
                cl = clause(t, pat)
                state = (hashlib.md5(cl.encode()).hexdigest()[:8], bool(cl))
                if prev[mode][0] is not None and state != prev[mode][0]:
                    old, new = set(prev[mode][1].split(" | ")), set(cl.split(" | "))
                    trig[mode].append((ts[:8], sorted(old - new), sorted(new - old)))
                prev[mode] = (state, cl)
        print(f"===== {doc}: {len(files) - len(skipped)} versions" + (f", skipped (Czech): {skipped}" if skipped else ""))
        for mode in patterns:
            print(f"  {mode} keywords, triggers:", [x[0] for x in trig[mode]])
        for ts, gone, added in trig["extended"]:
            if ts not in [x[0] for x in trig["original"]]:
                print(f"  additional trigger {ts}")
                for s in gone:
                    print("    removed:", s[:300])
                for s in added:
                    print("    added:  ", s[:300])


if __name__ == "__main__":
    main()
