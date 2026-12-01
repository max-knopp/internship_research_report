"""Download the archived versions of the watch-list documents from the Internet Archive.

By default, the script downloads exactly the captures listed in data/captures.csv, so the replay runs on
the same versions as in the report. With --discover, it repeats the sampling instead: for each document,
the first successful capture of each month (robots.txt files) or quarter (terms with step 3), from
January 2021 to the cutoff, and rewrites data/captures.csv.

    python src/fetch.py                 # pinned captures -> data/wayback/<key>/<timestamp>.raw
    python src/fetch.py --only rp_terms
    python src/fetch.py --discover      # re-run the sampling (may differ if the archive changed)
"""
import argparse
import csv
import time
import urllib.parse
import urllib.request
from pathlib import Path

from config import CUTOFF, DOCUMENTS

ROOT = Path(__file__).resolve().parents[1]
CAPTURES = ROOT / "data" / "captures.csv"
HEADERS = {"User-Agent": "research-archive-fetch/1.0"}


def get(url, tries=4):
    for i in range(tries):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=HEADERS), timeout=90) as r:
                return r.read()
        except Exception:
            time.sleep(5 * (i + 1))
    return None


def sample(key, doc):
    """First successful capture per month, keeping only every step-th month (Jan/Apr/Jul/Oct for step 3)."""
    q = ("https://web.archive.org/cdx/search/cdx?url=" + urllib.parse.quote(doc["url"], safe="")
         + f"&from=2021&to={CUTOFF}&filter=statuscode:200&collapse=timestamp:6&fl=timestamp")
    data = get(q)
    if data is None:
        raise SystemExit(f"capture index not reachable for {key}")
    months = {}
    for ts in data.decode().split():
        months.setdefault(ts[:6], ts)
    keep = [m for m in sorted(months) if (int(m[4:6]) - 1) % doc["step"] == 0] or sorted(months)
    return [months[m] for m in keep]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=str(ROOT / "data" / "wayback"))
    ap.add_argument("--only", nargs="*", help="document keys (see src/config.py)")
    ap.add_argument("--discover", action="store_true", help="re-run the sampling and rewrite data/captures.csv")
    args = ap.parse_args()
    keys = args.only or list(DOCUMENTS)

    if args.discover:
        rows = [r for r in csv.DictReader(open(CAPTURES)) if r["doc"] not in keys] if CAPTURES.exists() else []
        for key in keys:
            url = DOCUMENTS[key]["url"]
            rows += [dict(doc=key, url=url, timestamp=ts, wayback_url=f"https://web.archive.org/web/{ts}/{url}", bytes="")
                     for ts in sample(key, DOCUMENTS[key])]
    else:
        rows = list(csv.DictReader(open(CAPTURES)))

    out = Path(args.out)
    for r in rows:
        if r["doc"] not in keys:
            continue
        path = out / r["doc"] / f"{r['timestamp']}.raw"
        if path.exists():
            continue
        body = get(f"https://web.archive.org/web/{r['timestamp']}id_/{r['url']}")
        if body is None:
            print("failed:", r["doc"], r["timestamp"])
            continue
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(body)
        if args.discover:
            r["bytes"] = str(len(body))
        elif r["bytes"] and int(r["bytes"]) != len(body):
            print(f"warning: {r['doc']} {r['timestamp']} has {len(body)} bytes, expected {r['bytes']}")
        time.sleep(1.5)

    if args.discover:
        order = {k: i for i, k in enumerate(DOCUMENTS)}
        rows.sort(key=lambda r: (order[r["doc"]], r["timestamp"]))
        with open(CAPTURES, "w", newline="") as f:
            w = csv.DictWriter(f, fieldnames=["doc", "url", "timestamp", "wayback_url", "bytes"])
            w.writeheader()
            w.writerows(rows)
    print("done")


if __name__ == "__main__":
    main()
