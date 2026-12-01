"""Parsing shared by the replay and the keyword check."""
import gzip
import html
import re


def read(path):
    raw = open(path, "rb").read()
    if raw[:2] == b"\x1f\x8b":
        try:
            raw = gzip.decompress(raw)
        except Exception:
            pass
    return raw


# ---------------------------------------------------------------- robots.txt (RFC 9309)
def parse_robots(txt):
    groups, cur, last_ua = [], None, False
    for raw in txt.splitlines():
        line = raw.split("#", 1)[0].strip()
        if not line or ":" not in line:
            continue
        k, v = [x.strip() for x in line.split(":", 1)]
        k = k.lower()
        if k == "user-agent":
            if not last_ua:
                cur = {"ua": [], "rules": []}
                groups.append(cur)
            cur["ua"].append(v.lower())
            last_ua = True
        elif k in ("allow", "disallow") and cur is not None:
            cur["rules"].append((k, v))
            last_ua = False
        else:
            last_ua = False
    return groups


def _rule_re(p):
    end = p.endswith("$")
    p = p[:-1] if end else p
    return re.compile("^" + re.escape(p).replace(r"\*", ".*") + ("$" if end else ""))


def allowed(groups, path, ua="*"):
    """Longest match wins; on a tie, allow wins."""
    best = None
    for k, v in (r for g in groups if ua in g["ua"] for r in g["rules"]):
        if v and _rule_re(v).match(path):
            if best is None or len(v) > best[0] or (len(v) == best[0] and k == "allow"):
                best = (len(v), k)
    return best is None or best[1] == "allow"


def comments(txt):
    return " ".join(l.strip("# ").strip() for l in txt.splitlines() if l.strip().startswith("#"))


# ---------------------------------------------------------------- terms
def text_of(raw):
    t = raw.decode("utf-8", "ignore")
    t = re.sub(r"(?is)<(script|style|noscript)[^>]*>.*?</\1>", " ", t)
    t = re.sub(r"(?s)<[^>]+>", " ", t)
    return re.sub(r"\s+", " ", html.unescape(t)).strip()


def clause(t, pattern, width=420):
    """Normalised set of the sentences around each keyword hit that contain a keyword."""
    sents = set()
    for m in re.finditer(pattern, t):
        window = t[max(0, m.start() - 200):m.start() + width]
        for s in re.split(r"(?<=[.;])\s", window):
            if re.search(pattern, s):
                sents.add(re.sub(r"\W+", " ", s).strip().lower())
    return " | ".join(sorted(sents))
