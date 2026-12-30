"""Check a finished build: python3 tools/check_numbers.py dist
Every 4D number has exactly one place, every link to a number lands on it, no old /4d/NNNN/ address is left, and the
win lists hold the same wins as the results CSV. Prints one line per check; exit code 1 if any fails."""
import csv
import html
import json
import re
import sys
from collections import Counter
from pathlib import Path

import build as B
import number_groups as NG

root = Path(__file__).resolve().parent.parent
out = Path(sys.argv[1] if len(sys.argv) > 1 else root / "dist")
bad = 0


def say(ok, what):
    global bad
    bad += not ok
    print(("ok    " if ok else "FAIL  ") + what)


js = re.search(r"PER = (\d+)", (root / "lib/numhref.js").read_text(encoding="utf-8"))[1]
home = "".join(p.read_text(encoding="utf-8") for p in (out / "assets").glob("app.*.js"))
tpl = set(re.findall(r"Math\.floor\(\+n/(\d+)\)\*(\d+)", home))
say(js == str(NG.PER) and tpl == {(js, js)}, f"numbers per page is {NG.PER} in the build, the redirects ({js}) and the home page script")

place, groups = {}, sorted(p for p in (out / "4d").iterdir() if p.is_dir())
row = re.compile(r'<li id="(\d{4})">(.*?)</li>', re.S)
shown = {}
for g in groups:
    for n, inner in row.findall((g / "index.html").read_text(encoding="utf-8")):
        place.setdefault(n, []).append(f"4d/{g.name}/")
        shown[n] = inner
say(sorted(place) == [f"{i:04d}" for i in range(10000)] and all(len(v) == 1 for v in place.values()), f"{len(place):,} numbers on {len(groups)} pages, each once")
say(all(NG.path(n) == v[0] + "#" + n for n, v in place.items()), "every number is on the page its address names")

wins = {f"{i:04d}": [] for i in range(10000)}
order = [f"{i:02d}" for i in range(23)]
for r in csv.DictReader(open(root / "malaysia_4d_draws_2021-2026.csv", encoding="utf-8-sig")):
    k, d = B.OPS[r["operator"].strip()], r["date"].replace("-", "")
    for t, cols in ((1, ["first"]), (2, ["second"]), (3, ["third"]), (4, [f"special_{i}" for i in range(1, 11)]), (5, [f"consolation_{i}" for i in range(1, 11)])):
        for c in cols:
            v = r[c].strip().zfill(4)
            if v in wins:
                wins[v].append(f"{d}{k}{t}")
got = {f"{k:02d}{j:02d}": re.findall(".{10}", s) for k in range(100) for j, s in enumerate(json.loads((out / f"4dh/{k:02d}.json").read_text()))}
say(all(Counter(wins[n]) == Counter(got[n]) for n in wins), f"win lists hold the same {sum(map(len, wins.values())):,} wins as the CSV")
say(all(got[n] == sorted(got[n], key=lambda x: x[:8], reverse=True) for n in got), "newest win first")
say(all((f"Menang {len(wins[n])}×" in shown[n]) if wins[n] else ("Belum menang" in shown[n]) for n in wins), "the count shown for every number matches")

old = re.compile(r'(?:href="|url":"|<loc>)(?:https://www\.4dmalamini\.com)?/?4d/(?:\d{4}|\d000-\d999)/')
lnk = re.compile(r'(?:https://www\.4dmalamini\.com)?/?(4d/\d{4}-\d{4}/)(#[^"&]*)?$')
nlinks, wrong, olds, missing = 0, [], [], []
ok = {v[0] + "#" + n for n, v in place.items()}
for p in out.rglob("*.html"):
    t = p.read_text(encoding="utf-8")
    if old.search(t):
        olds.append(str(p.relative_to(out)))
    for h in re.findall(r'\bhref="([^"]*4d/\d{4}[^"]*)"', t):
        m = lnk.match(html.unescape(h))
        if not m:
            if "/keputusan/" not in h: wrong.append(h)
            continue
        if m[2]:
            nlinks += 1
            if m[1] + m[2] not in ok: wrong.append(h)
        elif not (out / m[1] / "index.html").exists():
            missing.append(h)
say(not olds, f"no page links to an old number address {olds[:3]}")
say(not wrong and not missing, f"{nlinks:,} links to numbers all land on the right number {(wrong + missing)[:3]}")
sm = "".join(p.read_text(encoding="utf-8") for p in out.glob("sitemap*.xml"))
say(not old.search(sm) and all(f"/4d/{g.name}/</loc>" in sm for g in groups), f"sitemaps list the {len(groups)} pages and no old address; {len(re.findall('<url>', sm)):,} addresses in all")
sys.exit(1 if bad else 0)
