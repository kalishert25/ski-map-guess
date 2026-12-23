"""Bakes a mountain into maps/<id>.js + maps/<id>.webp from open data.

    python tools/build_map.py gore

Needs numpy and Pillow. Trails and lifts come from OpenStreetMap (ODbL), terrain from
the AWS "terrarium" elevation tiles. Downloads are kept in tools/cache.
To add a mountain, add an entry to MOUNTAINS, run this, and add a <script> tag for
the new maps/<id>.js in index.html.
"""
import json, math, random, sys, urllib.parse, urllib.request
from collections import OrderedDict
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

ROOT = Path(__file__).resolve().parent.parent
CACHE = ROOT / "tools" / "cache"
UA = {"User-Agent": "trail-game/1.0"}

MOUNTAINS = {
    "gore": {
        "name": "Gore Mountain",
        "place": "North Creek, New York",
        "bbox": (43.62, -74.08, 43.73, -73.94),   # south, west, north, east
        "bearing": 288,                            # compass direction you look, base to summit
        # OSM spellings to tidy; segments that end up with one name become one trail
        "rename": {
            "Double Barrel(Left Barrell)": "Double Barrel",
            "Double Barrell(Right Barrel)": "Double Barrel",
            "Chatimac Glades": "Chatiemac Glades",
            "Lower Sleighride(Park)": "Lower Sleighride",
            "Joes Run": "Joe's Run",
            "Half pipe": "Half Pipe",
            "Twisters Little Sister": "Twister's Little Sister",
            "Eagles Nest Crossover": "Eagle's Nest Crossover",
            "Straigh Brook Quad": "Straight Brook Quad",
        },
        "skip_ways": {1218301451},                 # stub line duplicating the Darby Woods area
        "glades": {"Darby Woods", "Forever Wild", "Double Barrel", "High Pines", "Birch Bark Alley",
                   "The Narrows", "Rabbit Run"},
    },
    "whiteface": {
        "name": "Whiteface Mountain",
        "place": "Wilmington, New York",
        "bbox": (44.33, -73.94, 44.42, -73.83),
        "bearing": 278,
        "view": (0.30, 0.68),                      # overrides FORWARD, LIFT for this mountain
        "backdrop": 500,                           # metres of terrain painted behind the top
        "foreground": 2200,                        # metres of terrain painted in front of the base
        "rename": {
            "U. Valley": "Upper Valley",
            "L. Valley": "Lower Valley",
            "Flying squirrel": "Flying Squirrel",
        },
        "skip_ways": set(),
        "glades": set(),
        # off-piste slides: played with the glades, always rated expert
        "slides": {f"Slide {n}" for n in range(1, 8)} | {"Slide Out"},
        "extras": "glades and slides",
    },
    "madriver": {
        "name": "Mad River Glen",
        "place": "Fayston, Vermont",
        "bbox": (44.187, -72.955, 44.215, -72.895),   # stops short of Sugarbush, just south
        "bearing": 228,
        "rename": {
            "Robin/Wren": ("Robin", "Wren"),       # shared stretch: counts as either
            "Slalom hill": "Slalom Hill",
            "Grass Hopper": "Grasshopper",
            "S-turn": "S-Turn",
            "Callie's Corner Handle Tow": "Handle Tow",
            "Practice Slope Double": "Practice Slope Chair",
            "Sunnyside Double": "Sunnyside Chair",
            "Birdland Double": "Birdland Chair",
            "Ben's Glade": "",                     # not on the resort's map
        },
        "skip_ways": set(),
        "glades": set(),
        # not glades, whatever the tags or name say: the resort's map shows them as plain trails
        "runs": {"Paradise", "Upper Glade", "Lower Glade", "Ferret", "Marten", "Gazelle Glades"},
        "levels": {"Gazelle Glades": "hard"},      # ratings OSM lacks
        # OSM ways with the wrong name: both are tagged Lark
        "ways": {1447285299: "Chipmunk Bowl", 1451774348: "Chipmunk Bowl"},
        # OSM way that is really two trails: (lat, lon) where the second starts, and its name.
        "split": {31478031: (44.19854, -72.92247, "Lower Lift Line")},   # at the Bunny crossing
        "margin": 260, "foreground": 900, "trees": (13, 1.25),
    },
    "plattekill": {
        "name": "Plattekill Mountain",
        "place": "Roxbury, New York",
        "bbox": (42.265, -74.685, 42.315, -74.625),
        "bearing": 270,
        "rename": {
            "I think I can": "I Think I Can",
            "Just do it": "Just Do It",
            "Wing it": "Wing It",
            "Shredded Mozzeralla": "Shredded Mozzarella",
        },
        "skip_ways": set(),
        "glades": set(),
        "margin": 200, "foreground": 700, "trees": (10, 1.5),
    },
}

FORWARD, LIFT = 0.56, 1.10     # oblique view: squash of ground depth, height exaggeration
WIDTH, MARGIN, Z = 2800, 330, 13
LEVEL = {"novice": "easy", "easy": "easy", "intermediate": "mid", "advanced": "hard",
         "expert": "expert", "freeride": "park"}


def fetch(url, path, data=None):
    if not path.exists():
        req = urllib.request.Request(url, data=data, headers=UA)
        path.write_bytes(urllib.request.urlopen(req, timeout=120).read())
    return path


def load_osm(mid, bbox):
    b = ",".join(map(str, bbox))
    q = f'[out:json][timeout:90];(way["piste:type"="downhill"]({b});way["aerialway"]({b}););out geom;'
    p = fetch("https://overpass-api.de/api/interpreter", CACHE / f"{mid}.osm.json",
              urllib.parse.urlencode({"data": q}).encode())
    return [e for e in json.loads(p.read_text("utf8"))["elements"] if e["type"] == "way"]


def split_ways(ways, splits):
    """Cuts a way in two at the point on it nearest to the given spot."""
    for w in ways:
        if w["id"] not in splits:
            yield w; continue
        lat, lon, name = splits[w["id"]]
        g, k = w["geometry"], math.cos(math.radians(lat))
        best = None
        for i in range(len(g) - 1):
            ax, ay, bx, by = g[i]["lon"] * k, g[i]["lat"], g[i+1]["lon"] * k, g[i+1]["lat"]
            u = ((lon * k - ax) * (bx - ax) + (lat - ay) * (by - ay)) / ((bx - ax) ** 2 + (by - ay) ** 2)
            u = max(0, min(1, u))
            d = math.hypot(ax + u * (bx - ax) - lon * k, ay + u * (by - ay) - lat)
            if best is None or d < best[0]:
                best = d, i, {c: g[i][c] + u * (g[i+1][c] - g[i][c]) for c in ("lat", "lon")}
        _, i, cut = best
        yield {**w, "geometry": g[:i+1] + [cut]}
        yield {**w, "geometry": [cut] + g[i+1:], "tags": {**w["tags"], "name": name}}


def tile_xy(lat, lon):
    n = 2 ** Z
    return ((lon + 180) / 360 * n,
            (1 - np.arcsinh(np.tan(np.radians(lat))) / math.pi) / 2 * n)


class Dem:
    def __init__(self):
        self.tiles = {}

    def tile(self, x, y):
        if (x, y) not in self.tiles:
            p = fetch(f"https://s3.amazonaws.com/elevation-tiles-prod/terrarium/{Z}/{x}/{y}.png",
                      CACHE / f"{x}-{y}.png")
            a = np.asarray(Image.open(p).convert("RGB")).astype(float)
            self.tiles[x, y] = a[..., 0] * 256 + a[..., 1] + a[..., 2] / 256 - 32768
        return self.tiles[x, y]

    def at(self, lat, lon):
        fx, fy = tile_xy(np.asarray(lat, float), np.asarray(lon, float))
        px, py = fx * 256 - .5, fy * 256 - .5
        x0, y0 = np.floor(px).astype(int), np.floor(py).astype(int)
        u, v = px - x0, py - y0
        tx0, ty0 = x0.min() // 256, y0.min() // 256
        tx1, ty1 = (x0.max() + 1) // 256, (y0.max() + 1) // 256
        m = np.vstack([np.hstack([self.tile(x, y) for x in range(tx0, tx1 + 1)])
                       for y in range(ty0, ty1 + 1)])
        x0 -= tx0 * 256; y0 -= ty0 * 256
        return (m[y0, x0] * (1-u) * (1-v) + m[y0, x0+1] * u * (1-v)
                + m[y0+1, x0] * (1-u) * v + m[y0+1, x0+1] * u * v)


def blur(a, r):
    k = np.ones(2 * r + 1) / (2 * r + 1)
    for ax in (0, 1):
        for _ in range(2):
            a = np.apply_along_axis(lambda s: np.convolve(np.pad(s, r, "edge"), k, "valid"), ax, a)
    return a


def build(mid):
    cfg, dem = MOUNTAINS[mid], Dem()
    south, west, north, east = cfg["bbox"]
    lat0, lon0 = (south + north) / 2, (west + east) / 2
    ky, kx = 111320.0, 111320.0 * math.cos(math.radians(lat0))
    th = math.radians(cfg["bearing"])
    forward, rise = cfg.get("view", (FORWARD, LIFT))

    def ground(lat, lon):            # metres: right across the view, and away from the viewer
        e, n = (np.asarray(lon) - lon0) * kx, (np.asarray(lat) - lat0) * ky
        return e * math.cos(th) - n * math.sin(th), e * math.sin(th) + n * math.cos(th)

    def unground(r, f):
        e = r * math.cos(th) + f * math.sin(th)
        n = -r * math.sin(th) + f * math.cos(th)
        return lat0 + n / ky, lon0 + e / kx

    trails, lifts = OrderedDict(), []
    for w in split_ways(load_osm(mid, cfg["bbox"]), cfg.get("split", {})):
        t = w.get("tags", {})
        raw = " ".join((t.get("name") or t.get("piste:name", "")).split())
        names = cfg["rename"].get(raw, raw)
        names = cfg.get("ways", {}).get(w["id"], names)
        names = names if isinstance(names, tuple) else (names,)
        lat = np.array([p["lat"] for p in w["geometry"]]); lon = np.array([p["lon"] for p in w["geometry"]])
        if "aerialway" in t:
            if t["aerialway"] not in ("station", "pylon"):
                lifts.append((names[0], t["aerialway"], lat, lon))
            continue
        if t.get("piste:type") != "downhill" or w["id"] in cfg["skip_ways"]:
            continue
        area = len(lat) > 3 and t.get("area") != "no" and lat[0] == lat[-1] and lon[0] == lon[-1]
        length = float(np.hypot(np.diff(lat) * ky, np.diff(lon) * kx).sum())
        for name in names:
            slide = name in cfg.get("slides", ())
            glade = name not in cfg.get("runs", ()) and (
                "Glade" in name or name in cfg["glades"] or t.get("gladed") == "yes")
            rec = trails.setdefault(name or f"_{w['id']}", {
                "name": name, "glade": glade or slide, "slide": slide, "parts": [], "levels": {}, "length": 0})
            level = "expert" if slide else LEVEL.get(t.get("piste:difficulty"))
            if level:
                rec["levels"][level] = rec["levels"].get(level, 0) + length
            rec["length"] += length / 2 if area else length      # an outline runs down and back up
            rec["parts"].append((area, lat, lon))
    for t in trails.values():        # rated by most of its length; "none" if OSM has no rating
        t["level"] = cfg.get("levels", {}).get(t["name"]) or (
            max(t["levels"], key=t["levels"].get) if t["levels"] else "none")

    allr, allf = zip(*[ground(la, lo) for t in trails.values() for _, la, lo in t["parts"]])
    allr, allf = np.concatenate(allr), np.concatenate(allf)
    margin = cfg.get("margin", MARGIN)
    r0, r1 = allr.min() - margin, allr.max() + margin
    f0, f1 = allf.min() - cfg.get("foreground", margin * 1.6), allf.max() + cfg.get("backdrop", margin * 3)
    s = WIDTH / (r1 - r0)
    step = 6.0 if s < 1.15 else 3.0          # finer ground for smaller mountains
    R, F = np.meshgrid(np.arange(r0, r1, step), np.arange(f0, f1, step))
    H = blur(dem.at(*unground(R, F)), int(12 / step))

    def height(r, f):
        i = np.clip((np.asarray(f) - f0) / step, 0, H.shape[0] - 1.01)
        j = np.clip((np.asarray(r) - r0) / step, 0, H.shape[1] - 1.01)
        a, b = i.astype(int), j.astype(int); u, v = i - a, j - b
        return H[a, b]*(1-u)*(1-v) + H[a+1, b]*u*(1-v) + H[a, b+1]*(1-u)*v + H[a+1, b+1]*u*v

    up = lambda f, h: f * forward + h * rise
    vtop = up(F, H).max() + 170
    tr, tf = allr, allf
    vbot = up(tf, height(tr, tf)).min() - 150
    HEIGHT = int((vtop - vbot) * s)
    screen = lambda r, f: ((np.asarray(r) - r0) * s, (vtop - up(np.asarray(f), height(r, f))) * s)

    # --- terrain: paint far-to-near so ridges hide what is behind them
    gy, gx = np.gradient(H, step)
    light = np.array([-.55, .25, .62]); light /= np.linalg.norm(light)
    shade = (-gx * light[0] - gy * light[1] + light[2]) / np.sqrt(gx**2 + gy**2 + 1)
    shade = np.clip((shade - .35) / .6, 0, 1)
    lo, hi = np.array([150, 180, 208.]), np.array([250, 252, 253.])
    col = lo + (hi - lo) * shade[..., None]
    sky = np.linspace(0, 1, HEIGHT)[:, None, None] * 3
    img = np.array([126, 172, 208.]) + (np.array([226, 238, 245.]) - np.array([126, 172, 208.])) * np.clip(sky, 0, 1)
    img = np.repeat(img, WIDTH, 1)
    xs = np.arange(WIDTH); cj = np.clip((xs / s / step), 0, H.shape[1] - 1.01)
    b = cj.astype(int); v = cj - b
    for i in range(H.shape[0] - 1, -1, -1):
        h = H[i, b] * (1 - v) + H[i, b + 1] * v
        y = (vtop - up(f0 + i * step, h)) * s
        c = col[i, b] * (1 - v)[:, None] + col[i, b + 1] * v[:, None]
        y = np.floor(y).astype(int)
        for k in range(8):
            ok = (y + k >= 0) & (y + k < HEIGHT)
            img[y[ok] + k, xs[ok]] = c[ok]
    im = Image.fromarray(np.clip(img, 0, 255).astype("uint8")).filter(ImageFilter.GaussianBlur(1))

    # --- cut mask on the ground plane: no trees on runs, thin trees in glades
    ms = 1 / 3.0
    size = (int((r1 - r0) * ms), int((f1 - f0) * ms))
    cut, thin = Image.new("L", size), Image.new("L", size)
    dc, dt = ImageDraw.Draw(cut), ImageDraw.Draw(thin)
    G = lambda la, lo: [(float(a), float(c)) for a, c in zip(*(lambda r, f: ((r-r0)*ms, (f-f0)*ms))(*ground(la, lo)))]
    for t in trails.values():
        for area, la, lo in t["parts"]:
            d = dt if t["glade"] else dc
            p = G(la, lo)
            if area: d.polygon(p, fill=255)
            else: d.line(p, fill=255, width=int((70 if t["glade"] else 46) * ms), joint="curve")
    for _, _, la, lo in lifts:
        dc.line(G(la, lo), fill=255, width=int(24 * ms))
    cut, thin = np.asarray(cut), np.asarray(thin)

    rnd = random.Random(7)
    gap, big = cfg.get("trees", (19, 1))
    dr = ImageDraw.Draw(im, "RGBA")
    f = f1 - 5
    while f > f0:
        r = r0 + rnd.random() * 20
        while r < r1:
            a, c = r + rnd.uniform(-8, 8), f + rnd.uniform(-9, 9)
            i, j = int((c - f0) * ms), int((a - r0) * ms)
            r += gap
            if not (0 <= i < cut.shape[0] and 0 <= j < cut.shape[1]) or cut[i, j]: continue
            if rnd.random() < (.72 if thin[i, j] else .10): continue
            x, y = map(float, screen(a, c))
            sh = float(shade[min(int((c-f0)/step), H.shape[0]-1), min(int((a-r0)/step), H.shape[1]-1)])
            t = rnd.uniform(.8, 1.25); hgt, w = 12.5 * t * big, 3.5 * t * big
            k = .72 + .4 * sh + rnd.uniform(-.07, .07)
            g = (int(62 * k), int(98 * k), int(98 * k))
            dr.polygon([(x - w, y), (x, y - hgt), (x + w, y)], fill=g + (255,))
            dr.polygon([(x - w, y), (x, y - hgt), (x - w * .15, y)], fill=(int(120*k), int(156*k), int(158*k), 255))
        f -= gap * 21 / 19
    im.save(ROOT / "maps" / f"{mid}.webp", quality=84, method=6)

    # --- vectors
    def poly(la, lo):
        r, f = ground(la, lo); R2, F2 = [r[0]], [f[0]]
        for k in range(1, len(r)):               # resample so lines follow the terrain
            n = max(1, int(math.hypot(r[k]-r[k-1], f[k]-f[k-1]) / 30))
            for q in range(1, n + 1):
                R2.append(r[k-1] + (r[k]-r[k-1]) * q / n); F2.append(f[k-1] + (f[k]-f[k-1]) * q / n)
        x, y = screen(np.array(R2), np.array(F2))
        return [[round(float(a), 1), round(float(c), 1)] for a, c in zip(x, y)]

    out = {"id": mid, "name": cfg["name"], "place": cfg["place"], "image": f"maps/{mid}.webp",
           "width": WIDTH, "height": HEIGHT,
           "extras": cfg.get("extras", "glades"),
           "trails": [{"name": t["name"], "level": t["level"], "glade": t["glade"],
                       "length": round(t["length"]),          # metres on the ground
                       **({"slide": True} if t["slide"] else {}),
                       "parts": [{"area": bool(a), "pts": poly(la, lo)} for a, la, lo in t["parts"]]}
                      for t in trails.values()],
           "lifts": [{"name": n, "pts": poly(la, lo)}
                     for n, kind, la, lo in lifts if kind != "magic_carpet"]}
    js = "(window.TRAIL_MAPS = window.TRAIL_MAPS || []).push(" + json.dumps(out, separators=(",", ":")) + ");\n"
    (ROOT / "maps" / f"{mid}.js").write_text(js, "utf8")
    named = [t for t in trails.values() if t["name"]]
    print(mid, WIDTH, HEIGHT, "named", len(named), "glades", sum(t["glade"] for t in named), "js", len(js))


if __name__ == "__main__":
    build(sys.argv[1] if len(sys.argv) > 1 else "gore")
