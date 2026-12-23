"""Helpers for adding a mountain. Run from anywhere; coordinates for crops are pixels.

    maptool.py survey  <id>                          list the OSM trails and lifts, suggest a bearing
    maptool.py near    <id> <way id> <way id>        where two ways meet, or come closest
    maptool.py label   <id> <out> [x0,y0,x1,y1 ...]  our map with every piece named -> <out>0.png ...
    maptool.py crop    <image> <out> x0,y0,x1,y1 ... enlarge parts of any image     -> <out>0.png ...
    maptool.py check   <id> <list.txt>               compare with the resort's names and ratings
    maptool.py regress [<id to skip> ...]            rebuild the other mountains, confirm they're identical
"""
import filecmp, json, math, shutil, subprocess, sys, tempfile
from pathlib import Path

sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(ROOT / "tools"))
import build_map as bm
from PIL import Image, ImageDraw, ImageFont

ORDER = ["expert", "hard", "park", "mid", "easy", "none"]
COLORS = {"easy": "#1a9a40", "mid": "#1b67c9", "hard": "#111", "expert": "#a0a", "park": "#e07a00", "none": "#888"}


def osm(mid):
    return bm.load_osm(mid, bm.MOUNTAINS[mid]["bbox"])


def baked(mid):
    text = (ROOT / "maps" / f"{mid}.js").read_text("utf8")
    return json.loads(text.split(".push(", 1)[1].rsplit(")", 1)[0])


def boxes(args):
    return [tuple(map(int, a.split(","))) for a in args]


def survey(mid):
    dem, east, north, climbs = bm.Dem(), 0, 0, []
    ways = sorted(osm(mid), key=lambda w: ("aerialway" in w["tags"], w["tags"].get("name", "~")))
    print("id | name | rating | points | first point -> last point | other tags")
    for w in ways:
        t, g = w["tags"], w["geometry"]
        a, b = [(p["lat"], p["lon"]) for p in (g[0], g[-1])]
        kind = t.get("aerialway")
        other = {k: v for k, v in t.items() if k in ("gladed", "area", "abandoned") or k.startswith(("abandoned", "removed"))}
        print(w["id"], t.get("name", "(no name)"), f"LIFT {kind}" if kind else t.get("piste:difficulty", "unrated"),
              len(g), f"{a[0]:.5f},{a[1]:.5f} -> {b[0]:.5f},{b[1]:.5f}", other or "", sep=" | ")
        if kind and kind not in ("station", "pylon", "magic_carpet") and not any("abandon" in k or "removed" in k for k in t):
            ha, hb = (float(dem.at([p[0]], [p[1]])[0]) for p in (a, b))
            if hb < ha: a, b = b, a                          # point uphill
            n, e = b[0] - a[0], (b[1] - a[1]) * math.cos(math.radians(a[0]))
            north += n; east += e
            climbs.append((math.hypot(n, e) * 111320, math.degrees(math.atan2(e, n)) % 360, t.get("name", "(no name)")))
    named = {w["tags"]["name"] for w in ways if "piste:type" in w["tags"] and "name" in w["tags"]}
    print(f"\n{len(named)} different trail names")
    for length, way, name in sorted(climbs, reverse=True):
        print(f"  {name}: climbs toward {way:.0f}, {length:.0f} m")
    if north or east:
        print(f"bearing suggested by the lifts (average, longer ones count more): {math.degrees(math.atan2(east, north)) % 360:.0f}")


def near(mid, one, two):
    by = {w["id"]: w for w in osm(mid)}
    k = math.cos(math.radians(bm.MOUNTAINS[mid]["bbox"][0]))

    def dense(i):
        g = [(p["lat"], p["lon"]) for p in by[int(i)]["geometry"]]
        return [(a + (c - a) * u / 30, b + (d - b) * u / 30) for (a, b), (c, d) in zip(g, g[1:]) for u in range(31)]
    d, p = min((math.hypot(a[0] - b[0], (a[1] - b[1]) * k) * 111320, a) for a in dense(one) for b in dense(two))
    print(f"{by[int(one)]['tags'].get('name')} / {by[int(two)]['tags'].get('name')}: {d:.0f} m apart at {p[0]:.5f}, {p[1]:.5f}")


def label(mid, out, *args):
    d = baked(mid)
    font = ImageFont.load_default(19)
    for n, (x0, y0, x1, y1) in enumerate(boxes(args) or [(0, 0, d["width"], d["height"])]):
        k = 1500 / (x1 - x0)
        T = lambda p: ((p[0] - x0) * k, (p[1] - y0) * k)
        im = Image.new("RGB", (1500, int((y1 - y0) * k)), "white"); g = ImageDraw.Draw(im)
        for l in d["lifts"]: g.line([T(p) for p in l["pts"]], fill="#f99", width=3)
        pieces = [(t, p, [T(q) for q in p["pts"]]) for t in d["trails"] for p in t["parts"]]
        for t, p, pts in pieces:
            g.line(pts, fill=COLORS[p.get("level", t["level"])], width=5)
            for x, y in (pts[0], pts[-1]): g.ellipse([x - 5, y - 5, x + 5, y + 5], fill="#f80")
        for t, p, pts in pieces:
            at, text = pts[len(pts) // 2], t["name"] or "??"
            g.rectangle(g.textbbox(at, text, font=font, anchor="mm"), fill="#ffffc8")
            g.text(at, text, font=font, fill="#a00", anchor="mm")
        im.save(f"{out}{n}.png"); print(f"{out}{n}.png")
    print("full size", d["width"], "x", d["height"], "- purple is expert, orange dots are the ends of pieces")


def crop(image, out, *args):
    im = Image.open(image).convert("RGB"); print("full size", *im.size)
    for n, b in enumerate(boxes(args)):
        c = im.crop(b)
        c.resize((1500, round(c.height * 1500 / c.width)), Image.LANCZOS).save(f"{out}{n}.png"); print(f"{out}{n}.png")


def check(mid, path):
    theirs = {}
    for line in Path(path).read_text("utf-8-sig").splitlines():
        if ":" not in line: continue
        level, names = line.split(":", 1)
        level = "/".join(sorted((l.strip() for l in level.split("/")), key=ORDER.index))
        for name in filter(None, (n.strip() for n in names.split(","))):
            if name in theirs: print("listed twice:", name)
            theirs[name] = level
    ours = {t["name"]: "/".join(l for l in ORDER if any(p.get("level", t["level"]) == l for p in t["parts"]))
            for t in baked(mid)["trails"] if t["name"]}
    print(f"{len(theirs)} on the resort's list, {len(ours)} in ours")
    print("missing from ours:", sorted(theirs.keys() - ours.keys()) or "none")
    print("only in ours:", sorted(ours.keys() - theirs.keys()) or "none")
    wrong = [f"{n}: ours {ours[n]}, theirs {theirs[n]}" for n in sorted(ours.keys() & theirs.keys()) if ours[n] != theirs[n]]
    print("ratings that differ:", "; ".join(wrong) or "none")
    return bool(wrong or theirs.keys() ^ ours.keys())


def regress(*skip):
    bad = False
    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp); shutil.copytree(ROOT / "tools", tmp / "tools"); (tmp / "maps").mkdir()
        ids = [m for m in bm.MOUNTAINS if m not in skip]
        runs = [(m, subprocess.Popen([sys.executable, str(tmp / "tools" / "build_map.py"), m], stdout=subprocess.DEVNULL)) for m in ids]
        for m, run in runs:
            ok = run.wait() == 0 and all(filecmp.cmp(tmp / "maps" / f, ROOT / "maps" / f, shallow=False) for f in (f"{m}.js", f"{m}.webp"))
            print(m, "identical" if ok else "CHANGED"); bad |= not ok
    return bad


if __name__ == "__main__":
    commands = {f.__name__: f for f in (survey, near, label, crop, check, regress)}
    if len(sys.argv) < 2 or sys.argv[1] not in commands: sys.exit(__doc__)
    sys.exit(commands[sys.argv[1]](*sys.argv[2:]))
