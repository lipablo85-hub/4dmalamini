"""Picture sheets for the dream pages. Run locally after changing tools/dream_topics.py, then commit dream_img/.
(CI has no Pillow, so the sheets are built here and committed, like sprites_tpk/.)

    python3 tools/dream_img.py

Each topic's pictures are cut from the dictionary sheets and packed into AVIF sheets of up to 30 tiles
(6 columns x 176 px), so a dream page loads one small image per 30 numbers instead of one 180 KB
sheet per number. dream_img/index.json records where every tile is.
"""
import json, re, sys
from pathlib import Path
from PIL import Image

sys.path.insert(0, str(Path(__file__).parent))
import dream_topics as DT

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "dream_img"
TILE, COLS, PER = 176, 6, 30
_cache = {}


def tile(kind: str, n: str, size: int) -> Image.Image:
    o = int(n)
    path = ROOT / "sprites" / "400" / f"{o // 25:03d}.avif" if kind == "4d" else ROOT / f"sprites_{kind}" / f"{o // 25:02d}.avif"
    if path not in _cache:
        if len(_cache) > 40: _cache.clear()
        _cache[path] = Image.open(path).convert("RGB")
    im = _cache[path]; w = im.width // 5; c = o % 25
    return im.crop((c % 5 * w, c // 5 * w, c % 5 * w + w, c // 5 * w + w)).resize((size, size), Image.LANCZOS)


def sheet(items: list, size: int, cols: int, name: str) -> tuple:
    cols = min(cols, len(items)); rows = -(-len(items) // cols)
    big = Image.new("RGB", (cols * size, rows * size), (23, 42, 77))
    for i, (kind, n) in enumerate(items):
        big.paste(tile(kind, n, size), (i % cols * size, i // cols * size))
    big.save(OUT / name, "AVIF", quality=48, speed=4)
    return cols, rows


HUB_PER = 45   # topics per hub sheet (9 x 5): the hub page preloads only the first, the rest load as they are needed


def hub_sheets(m: dict) -> dict:
    """Hub tiles in the order the hub page shows them (by category), in sheets of HUB_PER."""
    cats = list(DT.CATS)
    ts = sorted(DT.TOPICS, key=lambda t: cats.index(t[0]))   # stable: keeps the order inside a category
    for f in OUT.glob("hub*.avif"): f.unlink()
    sheets = []
    for s0 in range(0, len(ts), HUB_PER):
        part = [("4d", (DT.LEAD.get(t[1]) or m[t[1]])[0]) for t in ts[s0:s0 + HUB_PER]]
        name = f"hub-{s0 // HUB_PER}.avif"
        cols, rows = sheet(part, 120, 9, name)
        sheets.append([name, cols, rows])
    return {"sheets": sheets, "per": HUB_PER, "order": [t[1] for t in ts]}


def main() -> None:
    OUT.mkdir(exist_ok=True)
    for f in OUT.glob("*.avif"): f.unlink()
    zh = DT.load_zh(ROOT)
    m = DT.match(zh)
    books = {k: {x[0]: x for x in json.loads((ROOT / "dict_books" / f"{k}.json").read_text())} for k in ("tpk", "gy")}
    index, total = {}, 0
    for _, slug, _, _, _, _, inc, exc in DT.TOPICS:
        i, x = re.compile(inc), re.compile(exc) if exc else None
        items = [("4d", n) for n in m[slug]]
        for k in ("tpk", "gy"):
            items += [(k, n) for n, e in sorted(books[k].items()) if i.search(e[1]) and not (x and x.search(e[1]))]
        sheets, tiles = [], {}
        for s in range(0, len(items), PER):
            part = items[s:s + PER]; name = f"{slug}-{s // PER}.avif"
            cols, rows = sheet(part, TILE, COLS, name)
            sheets.append([name, cols, rows])
            for j, (kind, n) in enumerate(part): tiles[f"{kind}:{n}"] = [s // PER, j]
            total += (OUT / name).stat().st_size
        index[slug] = {"sheets": sheets, "tiles": tiles}
    index["_hub"] = hub_sheets(m)
    (OUT / "index.json").write_text(json.dumps(index, separators=(",", ":")))
    n = len(list(OUT.glob("*.avif")))
    print(f"{n} sheets, {(total + sum(f.stat().st_size for f in OUT.glob('hub*.avif'))) / 1048576:.2f} MB; largest {max(f.stat().st_size for f in OUT.glob('*.avif')) // 1024} KB")


if __name__ == "__main__":
    import sys
    if "--hub" in sys.argv:   # only the hub sheets (after changing LEAD or the topic order); seconds, not minutes
        idx = json.loads((OUT / "index.json").read_text())
        idx["_hub"] = hub_sheets(DT.match(DT.load_zh(ROOT)))
        (OUT / "index.json").write_text(json.dumps(idx, separators=(",", ":")))
        print("hub:", [(n, (OUT / n).stat().st_size // 1024) for n, _, _ in idx["_hub"]["sheets"]])
    else:
        main()
