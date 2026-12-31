"""Helpers for adding a mountain. Run from anywhere; coordinates for crops are pixels.

    maptool.py survey  <id>                          list the OSM trails and lifts, suggest a bearing
    maptool.py near    <id> <way id> <way id>        where two ways meet, or come closest
    maptool.py label   <id> <out> [x0,y0,x1,y1 ...]  our map with every piece named -> <out>0.png ...
    maptool.py crop    <image> <out> x0,y0,x1,y1 ... enlarge parts of any image     -> <out>0.png ...
    maptool.py check   <id> <list.txt>               compare with the resort's names and ratings
    maptool.py landmarks <id> <points.txt>           list junctions and lift ends, to fill in from the resort's map
    maptool.py layout  <id> <points.txt>             turn the filled-in list into tools/layouts/<id>.json
    maptool.py angle   <id>                          which bearing needs the least bending to match that layout
    maptool.py compare <id> <image> <out.png>        the resort's map above ours with its trails drawn on
    maptool.py cliffs  <id>                          how much ground is cliff-steep, and the trails beside it
    maptool.py regress [<id to skip> ...]            rebuild the other mountains, confirm they're identical. Leaves out drafts
    maptool.py against <commit> [<id> ...]           build with that commit's builder and yours, confirm they're identical. Drafts only if named
"""
import filecmp, json, math, os, shutil, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(ROOT / "tools"))
import build_map as bm
import numpy as np
from mountains import FINISHED
from PIL import Image, ImageDraw, ImageFont

ORDER = ["triple", "expert", "hard", "park", "mid2", "mid", "easy", "none"]
COLORS = {"easy": "#1a9a40", "mid": "#1b67c9", "mid2": "#0bc", "hard": "#111", "expert": "#a0a", "triple": "#f0f", "park": "#e07a00", "none": "#888"}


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
        c = im.crop(b); print(f"in the original: x = {b[0]} + X * {c.width / 1500:.4f}, y = {b[1]} + Y * {c.width / 1500:.4f}")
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


def landmarks(mid, path):
    cfg, at = bm.MOUNTAINS[mid], {}
    if Path(path).exists(): sys.exit(f"{path} exists; delete it first if you want a new list")
    k = math.cos(math.radians(cfg["bbox"][0]))
    lines = ["# Fill in x, y: the pixel on the resort's map. Leave out what you can't place for certain.", "# lat, lon, x, y | what"]
    for w in osm(mid):
        t, g = w["tags"], [(p["lat"], p["lon"]) for p in w["geometry"]]
        name = t.get("name", "")
        name = cfg["rename"].get(name, name)
        if isinstance(name, tuple): name = " + ".join(name)      # trails sharing one line
        if w["id"] in cfg["skip_ways"] or not name: continue
        if t.get("aerialway"):
            if len(g) > 1 and t["aerialway"] not in ("station", "pylon"):
                lines += [f"{a:.5f}, {b:.5f}, , | lift {name} | {n} end" for n, (a, b) in (("first", g[0]), ("last", g[-1]))]
        elif "piste:type" in t:
            for p in g: at.setdefault(p, set()).add(name)
    apart = lambda p, q: math.hypot(p[0] - q[0], (p[1] - q[1]) * k) * 111320
    outer = {}                                       # the outermost bends hold the edges in place
    for turn in range(0, 360, 20):
        n, e = math.cos(math.radians(turn)), math.sin(math.radians(turn)) * k
        p = max(at, key=lambda p: p[0] * n + p[1] * e)
        if all(apart(p, q) > 150 for q in outer): outer[p] = at[p]
    lines += [f"{a:.5f}, {b:.5f}, , | {' / '.join(sorted(names))}: outermost point" for (a, b), names in outer.items()]
    kept = list(outer)
    for p, names in sorted(at.items(), key=lambda i: (-len(i[1]), i[0])):
        if len(names) < 2: break
        if all(apart(p, q) > 60 for q in kept):
            kept.append(p); lines.append(f"{p[0]:.5f}, {p[1]:.5f}, , | {' / '.join(sorted(names))}")
    Path(path).write_text("\n".join(lines) + "\n", "utf8")
    print(f"{len(lines) - 2} possible landmarks in {path}")


def layout(mid, path):
    points, ends = [], {}
    for line in Path(path).read_text("utf-8-sig").splitlines():
        spot, *what = [c.strip() for c in line.split("#")[0].split("|")]
        spot = [c.strip() for c in spot.split(",")]
        if len(spot) != 4 or not all(spot): continue
        p = [float(c) for c in spot]; points.append(p)
        if len(what) == 2: ends.setdefault(what[0], []).append(p)
    if len(points) < 12: sys.exit(f"only {len(points)} filled in; a dozen is the least that can work, 40 or more is better")
    for e in ends.values():                          # lifts are straight on both maps, so points along them count too
        if len(e) == 2: points += [[a + (b - a) * u for a, b in zip(*e)] for u in (1 / 3, 2 / 3)]
    points = [[round(a, 5), round(b, 5), round(x), round(y)] for a, b, x, y in points]
    out = ROOT / "tools" / "layouts" / f"{mid}.json"; out.parent.mkdir(exist_ok=True)
    if out.exists():
        d = json.loads(out.read_text("utf8")); d["points"] = points
        print("kept the other settings already there")
    else:
        xs, ys = [p[2] for p in points], [p[3] for p in points]
        wide, left, top, below, W = max(xs) - min(xs), 250, 330, 280, 2800
        kx = (W - 2 * left) / wide
        ky = min(kx * 1.3, max(kx, (1860 - top - below) / (max(ys) - min(ys))))      # wide maps get some height
        shift = [round(left - min(xs) * kx), round(top - min(ys) * ky)]
        spots = [(x * kx + shift[0], y * ky + shift[1]) for x, y in zip(xs, ys)]
        ridge = []
        for x in range(0, W + 1, 350):
            around = [q for q in spots if abs(q[0] - x) < 700] or [min(spots, key=lambda q: abs(q[0] - x))]
            start = min(q[1] for q in around) - 40
            ridge.append([x, round(max(120, start - 180)), round(start)])
        d = {"about": "Where trail junctions and lift ends sit on the resort's map: latitude, longitude, x, y. "
                      "ridge: x, height of the ridge line, and where the trails begin below it, in our picture.",
             "size": [W, round(top + below + (max(ys) - min(ys)) * ky)], "scale": [round(kx, 3), round(ky, 3)],
             "shift": shift, "ridge": ridge, "points": points}
    rows = ",\n".join("    " + json.dumps(p) for p in d["points"])
    head = ",\n".join(f"  {json.dumps(k)}: {json.dumps(v)}" for k, v in d.items() if k != "points")
    out.write_text(f'{{\n{head},\n  "points": [\n{rows}\n  ]\n}}\n', "utf8")
    print(len(points), "points in", out)


def angle(mid):
    d = json.loads((ROOT / "tools" / "layouts" / f"{mid}.json").read_text("utf8"))
    la, lo, x, y = np.array(d["points"]).T
    there = np.c_[x, y] * d.get("scale", (1, 1)); there -= there.mean(0); wide = np.ptp(there[:, 0])
    b = bm.Build(mid); h = bm.Dem().at(la, lo); off = {}
    for bearing in range(360):                       # how far the landmarks are from the resort's places, before any bending
        b.th = math.radians(bearing); r, f = b.ground(la, lo)
        here = np.c_[r, -b.up(f, h)]; here -= here.mean(0)
        size = (here * there).sum() / (here ** 2).sum()
        off[bearing] = np.hypot(*(here * max(size, 0) - there).T).mean() / wide * 100
    best, now = min(off, key=off.get), round(b.cfg["bearing"]) % 360
    print(f"landmarks off before bending, in % of the map's width: {off[now]:.1f} at {now} (yours), {off[best]:.1f} at {best} (best)")
    print("  " + ", ".join(f"{q % 360}: {off[q % 360]:.1f}" for q in range(best - 40, best + 41, 10)))


def compare(mid, image, out):
    d = baked(mid)
    ours = Image.open(ROOT / d["image"]).convert("RGB"); g = ImageDraw.Draw(ours)
    for l in d["lifts"]: g.line([tuple(p) for p in l["pts"]], fill="#b3261e", width=4)
    for t in d["trails"]:
        for p in t["parts"]:
            pts = [tuple(q) for q in p["pts"]]
            g.line(pts, fill="white", width=12); g.line(pts, fill=COLORS[p.get("level", t["level"])], width=6)
    both = [im.resize((1500, round(im.height * 1500 / im.width)), Image.LANCZOS) for im in (Image.open(image).convert("RGB"), ours)]
    page = Image.new("RGB", (1500, both[0].height + both[1].height + 10), "white")
    page.paste(both[0], (0, 0)); page.paste(both[1], (0, both[0].height + 10)); page.save(out); print(out)


def cliffs(mid):
    laser, skip = bm.Laser(bm.Dem(bm.FINE)), bm.MOUNTAINS[mid]["skip_ways"]
    ways = [w for w in osm(mid) if "piste:type" in w["tags"] and w["id"] not in skip]
    spots = [(p["lat"], p["lon"]) for w in ways for p in w["geometry"]]
    (s, w0), (n, e) = np.min(spots, 0) - .001, np.max(spots, 0) + .001
    ky, kx, step = 111320, 111320 * math.cos(math.radians((s + n) / 2)), 5
    lon, lat = np.meshgrid(np.arange(w0, e, step / kx), np.arange(s, n, step / ky))
    down, over = np.gradient(laser.at(lat, lon), step); steep = np.degrees(np.arctan(np.hypot(down, over)))
    if laser.missing: print("no laser heights for part of this: treat the numbers as low")
    print(f"{(steep > 45).mean():.1%} of the ground around the trails is steeper than 45 degrees, {(steep > 55).mean():.1%} steeper than 55")
    near = {}
    for w in ways:
        line = np.array([(p["lat"], p["lon"]) for p in w["geometry"]])
        line = np.concatenate([np.linspace(a, b, 12) for a, b in zip(line, line[1:])])
        rock = []
        for la, lo in line:
            i, j = int((la - s) * ky / step), int((lo - w0) * kx / step)
            rock.append((steep[max(0, i - 8):i + 9, max(0, j - 8):j + 9] > 45).mean())        # within 40 m
        name = w["tags"].get("name", "(no name)"); near[name] = max(near.get(name, 0), float(np.mean(rock)))
    for name, much in sorted(near.items(), key=lambda q: -q[1]):
        if much > .08: print(f"  {much:4.0%} of the ground beside {name}")


def built(folder, mid):
    """Builds a mountain with the builder in `folder`, using this project's downloads. Gives the two files, or None if it failed, and its warnings."""
    code = ("import sys, pathlib; sys.path.insert(0, sys.argv[1]); import sources; sources.CACHE = pathlib.Path(sys.argv[2]); "
            "import build_map; build_map.Build(sys.argv[3]).run()")
    run = subprocess.run([sys.executable, "-B", "-c", code, str(folder / "tools"), str(ROOT / "tools" / "cache"), mid],
                         stdout=subprocess.PIPE, encoding="utf8", env={**os.environ, "PYTHONIOENCODING": "utf8"})
    files = None if run.returncode else [folder / "maps" / f"{mid}.{end}" for end in ("js", "webp")]
    return files, [line for line in run.stdout.splitlines() if line.startswith("check:")]


def copy_builder(folder):
    shutil.copytree(ROOT / "tools", folder / "tools", ignore=shutil.ignore_patterns("cache", "__pycache__"))
    (folder / "maps").mkdir(); (folder / "tools" / "cache").mkdir()


def alike(one, two):
    """Says how two builds differ. A new version of the arithmetic can round differently, which nobody can see."""
    if all(filecmp.cmp(a, b, shallow=False) for a, b in zip(one, two)): return "identical"
    trails = "trails identical" if filecmp.cmp(one[0], two[0], shallow=False) else "trails CHANGED"
    a, b = (np.asarray(Image.open(f[1]).convert("RGB")).astype(int) for f in (one, two))
    if a.shape != b.shape: return f"{trails}, picture CHANGED size"
    off = (abs(a - b).max(2) > 40).mean()
    return f"{trails}, picture " + (f"CHANGED: {off:.2%} of it clearly" if off > .0001 else "the same to the eye")


def compare_all(ids, job):
    """Three mountains at a time: more would run out of memory. The builder's warnings go under each one, and don't count as a change."""
    bad, warned = False, 0
    sys.stdout.reconfigure(errors="replace")     # a name the console can't show mustn't end a long run
    with ThreadPoolExecutor(3) as pool:
        for mid, (said, warnings) in zip(ids, pool.map(job, ids)):
            print(mid, said, *(f"\n    {w}" for w in warnings), flush=True); bad |= "CHANGED" in said or "not checked" in said; warned += sum(not w.endswith("(gone)") for w in warnings)
    print(f"warnings: {warned}")
    return bad


def against(commit, *ids):
    """The same downloads for both, so only the builder can make a difference."""
    with tempfile.TemporaryDirectory() as tmp:
        old, new = Path(tmp) / "old", Path(tmp) / "new"; copy_builder(old); copy_builder(new)
        for f in (old / "tools").glob("*.py"): f.unlink()
        for f in subprocess.check_output(["git", "ls-tree", "--name-only", commit, "tools/"], cwd=ROOT, text=True).split():
            if f.endswith(".py"): (old / f).write_bytes(subprocess.check_output(["git", "show", f"{commit}:{f}"], cwd=ROOT))

        def job(mid):
            (one, before), (two, now) = built(old, mid), built(new, mid)
            said = alike(one, two) if one and two else f"not checked: {'your' if one else 'the old'} builder failed, or a download did"
            return said, [w if w in before else f"{w} (new)" for w in now] + ([f"{w} (gone)" for w in before if w not in now] if two else [])
        return compare_all(ids or FINISHED, job)


def regress(*skip):
    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp); copy_builder(tmp)

        def job(mid):
            now, warnings = built(tmp, mid)
            return alike([ROOT / "maps" / f.name for f in now], now) if now else "not checked: the build failed", warnings
        return compare_all([m for m in FINISHED if m not in skip], job)


if __name__ == "__main__":
    commands = {f.__name__: f for f in (survey, near, label, crop, check, landmarks, layout, angle, compare, cliffs, regress, against)}
    if len(sys.argv) < 2 or sys.argv[1] not in commands: sys.exit(__doc__)
    sys.exit(commands[sys.argv[1]](*sys.argv[2:]))
