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
        "trees": (14, 1.1), "forest": (.82, .92), "snow": .35,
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
        # OSM ways that stop short: points to add to the end
        "extend": {1138455067: [(43.6759984, -74.0078775)]},   # Sagamore Glades, to the top of The Gully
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
        "trees": (10.5, 1.1), "forest": (.82, .87),
        "rename": {
            "U. Valley": "Upper Valley",
            "L. Valley": "Lower Valley",
            "Flying squirrel": "Flying Squirrel",
            "1,900 Road": "1900 Road",
            "2,200 Road": "2200 Road",
            "Bobcat Shoot": "Bobcat Chute",
            "Connector": "Victoria Connector",
            "Round-A-Bout": "Round-a-bout",
            "Lookout Mountain Triple": "Lookout Mountain",
            **{f"Slide {n}": "The Slides" for n in range(1, 6)},   # one name on the resort's map
        },
        "skip_ways": {205297074, 205297077},       # Slides 6 and 7: over the back, not on the resort's map
        "split": {1155877290: (44.3609702, -73.884194, "High Country Road")},   # at Lower Empire
        # on the resort's map but not in OSM: ends sit on real junctions, the line between is an estimate
        "add": [
            ("Pipe Dream", "advanced", [(44.35647, -73.89208), (44.35657, -73.89165), (44.35675, -73.89120),
                                        (44.35695, -73.89080)]),
            ("Toll House", "intermediate", [(44.35666, -73.87332), (44.35640, -73.87290), (44.35612, -73.87259)]),
            ("Fox Island", "easy", [(44.35609, -73.86808), (44.35583, -73.86740), (44.35542, -73.86650),
                                    (44.35505, -73.86565), (44.35460, -73.86485), (44.35410, -73.86420),
                                    (44.35365, -73.86362), (44.35320, -73.86279)]),
        ],
        # the resort's ratings, where OSM differs
        "levels": {
            **dict.fromkeys(["Ausable Run", "Wolf", "Wolf Run", "Brookside", "Danny's Bridge", "Valvehouse Road"], "easy"),
            **dict.fromkeys(["2200 Road", "On Ramp", "Lower Mackenzie", "Broadway", "Off Broadway"], "mid"),
            **dict.fromkeys(["Blazer's Bluff", "Lookout Below"], "expert"),
        },
        "glades": set(),
        # off-piste slides: played with the glades, always rated expert
        "slides": {"The Slides", "Slide Out"},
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
        "margin": 260, "foreground": 900, "trees": (9, 1.35), "evergreens": (.10, .45), "forest": (.91, .96), "snow": .2,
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
        "ways": {882156013: "Switchback"},      # its second entrance, from the top of Blockbuster
        "split": {
            827925421: (42.28507, -74.66150, "Overlook", "Express Lane"),   # at Northface
            827924012: (42.29347, -74.65511, "Lower Powder Puff"),          # at Crossover
            882156020: (42.29100, -74.65981, "Rocket"),                     # at Bail Out
        },
        # on the resort's map but not in OSM: ends sit on real trails, the line between is an estimate
        "add": [
            ("Drop In", "intermediate", [(42.28513, -74.65819), (42.28555, -74.65808), (42.28597, -74.65787)]),
            ("Whiskey's Way", "intermediate", [(42.29265, -74.65650), (42.29235, -74.65600), (42.29205, -74.65555),
                                               (42.29178, -74.65500), (42.29155, -74.65455), (42.29118, -74.65425),
                                               (42.29084, -74.65386)]),
            ("Rascal's Flats", "easy", [(42.29344, -74.65549), (42.29315, -74.65500), (42.29293, -74.65420),
                                        (42.29283, -74.65330), (42.29280, -74.65240), (42.29282, -74.65150),
                                        (42.29287, -74.65090), (42.29294, -74.65053)]),
        ],
        "levels": {"Home Run": "mid"},
        "skip_ways": set(),
        "glades": set(),
        "margin": 200, "foreground": 700, "trees": (10, 1.5), "evergreens": (0, .04),
    },
    "belleayre": {
        "name": "Belleayre Mountain",
        "place": "Highmount, New York",
        "bbox": (42.11, -74.54, 42.16, -74.475),
        "bearing": 230,
        "rename": {
            "Winisook": "Winnisook",
            "Winnisook Glade": "Winnisook Glades",
            "Chippewa Glade": "Chippewa Glades",
            "Lift Line Glade": "Lift Line Glades",
            "Dreamcatcher Glade": "Dreamcatcher Glades",
            "Deer Run Lower": "Lower Deer Run",
            # not named as trails on the resort's map
            **dict.fromkeys(["Connector", "Skier Bridge", "Easy Out", "Papoose Landing Learning Area",
                             "Teepee Flats Learning Area"], ""),
        },
        # Highmount, the closed ski area next door, and the link to it
        "skip_ways": {*range(1362769392, 1362769419), 158017195},
        "split": {
            158022260: (42.12774, -74.50986, "Onteora"),        # at Howes Highway
            158022248: (42.12563, -74.51076, "Wanatuska"),      # at the cross trail below the ridge
        },
        # many trails here start black and finish blue, so each piece keeps its own rating
        "mixed": True,
        "way_levels": {
            158022260: ("expert", "mid"), 158022248: ("hard", "mid"),
            158089779: "hard",                                  # Cathedral Brook
            385864860: "easy",                                  # Chinook
        },
        # on the resort's map but not in OSM: the position is an estimate
        "add": [("Area 15", "intermediate", [(42.13274, -74.50338), (42.13325, -74.50303), (42.13380, -74.50258),
                                             (42.13418, -74.50219)])],
        "glades": set(),
        "trees": (10.5, 1.2), "evergreens": (.15, .50), "forest": (.86, .93), "snow": .3,
    },
    "hunter": {
        "name": "Hunter Mountain",
        "place": "Hunter, New York",
        "bbox": (42.165, -74.265, 42.225, -74.185),
        "bearing": 214, "view": (.80, 1.0), "backdrop": 250,
        "rename": {
            "Colonel's Alternate": "The Colonel's Alternative",
            "Gun-Hill Road": "Gun Hill Road",
            "Heuga Express": "Jimmy Huega",
            "Woodstock": "Woodstock Glades",
            "Broadway": "",                        # short link, not named on the resort's map
            "Both Taylor's": ("Upper Taylor's Run", "Taylor's Run"),    # see "split"
            "Otis": "Otis Quad",
            "20th Century Quad": "20th Century Limited",
            "PL Pony Lift": "",
        },
        "ways": {
            48386088: "Upper East Side Drive",
            1353840928: "Belt Parkway Bypass",
        },
        "split": {
            47793902: (42.20022, -74.22564, "Milky Way", "Lower East Side Drive"),              # where it meets the F Lift
            774855218: (42.20942, -74.23343, "Lower Sleepy Hollow", "Upper Sleepy Hollow"),     # at Overlook
            386023555: (42.20247, -74.20769, "Madison Square"),                                 # at Briar Patch
            386023561: (42.20352, -74.20849, "Gramercy Park"),                                  # at Grand Concourse
            # OSM's Central Park is the run beside the Otis lift: Macombs. The real one is added below
            386023558: (42.19757, -74.21105, "Macombs", ""),
            386023554: (42.19724, -74.21048, "Rip Van Winkle"),                                 # at the top of the Otis
            # the resort's map runs the two names together between the crossings with Clair's Way
            547363341: [(42.20134, -74.23500, "Both Taylor's", "Upper Taylor's Run"), (42.20191, -74.23662, "Taylor's Run")],
            # its ends are links across the slope
            386023552: [(42.19797, -74.21027, "Rip Van Winkle", ""), (42.19955, -74.20980, "")],
        },
        # on the resort's map but not in OSM: traced from clearings in aerial photos, or estimated in open slopes and woods
        "add": [
            ("Central Park", "intermediate", [(42.19742, -74.21131), (42.19801, -74.21136), (42.19851, -74.21125),
                                              (42.19883, -74.21117), (42.19922, -74.21103), (42.19960, -74.21091),
                                              (42.19985, -74.21079), (42.20013, -74.21082), (42.20045, -74.21076),
                                              (42.20069, -74.21065), (42.20093, -74.21028), (42.20126, -74.21012)]),
            ("Mad Box", "advanced", [(42.20206, -74.22934), (42.20218, -74.22917), (42.20231, -74.22896),
                                     (42.20242, -74.22872), (42.20250, -74.22851), (42.20253, -74.22839)]),
            ("The Milky Glades", "advanced", [(42.20016, -74.22500), (42.19980, -74.22431), (42.19961, -74.22329),
                                              (42.19953, -74.22243), (42.19945, -74.22186)]),
            ("Park Avenue", "advanced", [(42.19971, -74.21603), (42.20003, -74.21566), (42.20041, -74.21514),
                                         (42.20094, -74.21457), (42.20143, -74.21400), (42.20193, -74.21343),
                                         (42.20234, -74.21297), (42.20276, -74.21246), (42.20323, -74.21194),
                                         (42.20359, -74.21166)]),
            ("Park Avenue West", "advanced", [(42.20193, -74.21403), (42.20236, -74.21371), (42.20274, -74.21331),
                                              (42.20304, -74.21280), (42.20329, -74.21223)]),
            ("KMC Drive", "easy", [(42.20352, -74.21589), (42.20389, -74.21619), (42.20410, -74.21589),
                                   (42.20412, -74.21511), (42.20429, -74.21447), (42.20448, -74.21383),
                                   (42.20448, -74.21325), (42.20448, -74.21277)]),
            ("Bucky's Run", "easy", [(42.20356, -74.21083), (42.20385, -74.21025), (42.20402, -74.20979),
                                     (42.20412, -74.20936), (42.20425, -74.20886)]),
        ],
        "levels": {"Grand Concourse": "easy", "Which Way Glades": "hard"},
        "skip_ways": set(),
        "glades": set(),
        "runs": {"Empire Trail"},                  # tagged gladed, a plain trail on the resort's map
        "margin": 220, "trees": (8, 1.5), "evergreens": (.40, .10), "forest": (.94, .84), "snow": .4,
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
    """Cuts a way in two at the point on it nearest to the given spot, naming the second part
    (and the first too, if a second name is given). A list of spots, in order, cuts it into more parts."""
    for w in ways:
        cuts = splits.get(w["id"], [])
        for lat, lon, name, *first in cuts if isinstance(cuts, list) else [cuts]:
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
            yield {**w, "geometry": g[:i+1] + [cut], "tags": {**w["tags"], **({"name": first[0]} if first else {})}}
            w = {**w, "half": w.get("half", 0) + 1, "geometry": [cut] + g[i+1:], "tags": {**w["tags"], "name": name}}
        yield w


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


# tree colours: crown, lit side of the crown, trunk
TREES = {
    "slim":  ((172, 176, 116), (198, 200, 146), (128, 116, 84)),    # pale olive, tall and narrow
    "olive": ((110, 117, 80), (142, 148, 106), (84, 76, 58)),       # dark olive, rounded
    "brown": ((122, 106, 78), (156, 138, 104), (86, 72, 54)),       # bare hardwoods
    "fir":   ((58, 92, 74), (98, 132, 104), (74, 62, 50)),          # evergreens
    "far":   ((122, 168, 166), (150, 192, 188), (122, 160, 160)),   # evergreens on distant hills
}
SHADES = (.80, .90, 1.0, 1.08)


def tree_sprites(size, rnd, bright=1, variants=14):
    """Small antialiased trees, {(kind, shade): [(image, foot x, foot y)]}, drawn large and shrunk."""
    q, out = 6, {}
    for kind, tones in TREES.items():
        for v in range(variants):
            hgt = size * rnd.uniform(.72, 1.28) * {"slim": 1.2, "olive": 1.05, "brown": 1.0, "fir": 1.2, "far": .85}[kind]
            wide = hgt * {"slim": rnd.uniform(.26, .40), "olive": rnd.uniform(.46, .66), "brown": rnd.uniform(.38, .60),
                          "fir": rnd.uniform(.38, .52), "far": rnd.uniform(.40, .55)}[kind]
            W, T = int(hgt * 1.5) + 4, int(hgt * 1.25) + 4
            fx, fy = W // 2, T - 3
            lean = rnd.uniform(-.05, .05) * hgt
            lobes = [(rnd.uniform(-.24, .24), rnd.uniform(-.8, .8), rnd.uniform(.62, .86)) for _ in range(4)]
            tone, warm = rnd.uniform(-9, 9), rnd.uniform(-6, 6)
            tint = tone + warm, tone, tone - warm
            for n, k in enumerate(SHADES):
                k *= bright if kind != "far" else 1
                im = Image.new("RGBA", (W * q, T * q), tuple(tones[0]) + (0,))
                d = ImageDraw.Draw(im)
                body, lit, trunk = [tuple(int(max(0, min(255, (c + e) * k))) for c, e in zip(t, tint)) for t in tones]
                P = lambda x, y: ((fx + x) * q, (fy - y) * q)
                oval = lambda x, y, a, b, c: d.ellipse([*P(x - a, y + b), *P(x + a, y - b)], fill=c)
                if kind != "far":                        # soft shadow, falling to the lower left
                    d.polygon([P(-.05 * hgt, 0), P(-.52 * hgt, .02 * hgt), P(-.60 * hgt, .16 * hgt),
                               P(-.42 * hgt, .22 * hgt), P(.05 * hgt, .04 * hgt)], fill=(88, 108, 138, 62))
                tw = max(.55, hgt * .035)
                d.polygon([P(-tw, 0), P(tw, 0), P(lean + tw * .6, hgt * .6), P(lean - tw * .6, hgt * .6)], fill=trunk + (255,))
                if kind in ("fir", "far"):
                    for lo, hi, w in ((.10, .56, 1), (.32, .78, .76), (.54, 1, .52)):
                        w *= wide / 2
                        d.polygon([P(-w, lo * hgt), P(lean * hi, hi * hgt), P(w, lo * hgt)], fill=body + (255,))
                        d.polygon([P(w * .1, lo * hgt), P(lean * hi, hi * hgt), P(w, lo * hgt)], fill=lit + (255,))
                else:
                    base = {"slim": .26, "olive": .34, "brown": .30}[kind]
                    cy, ry = hgt * (1 + base) / 2, hgt * (1 - base) / 2
                    for a, b, c in lobes:
                        oval(lean + a * wide, cy + b * ry * .42, wide / 2 * c, ry * c * .80, body + (255,))
                    oval(lean, cy, wide * .40, ry, body + (255,))
                    for a, b, c in lobes[:2]:            # light from the upper right
                        oval(lean + wide * (.12 + a * .4), cy + ry * (.26 + b * .2), wide * .22 * c, ry * .42 * c, lit + (255,))
                out.setdefault((kind, n), []).append((im.resize((W, T), Image.BOX), fx, fy))
    return out


def patches(rng, shape, cell):
    """Smooth noise from 0 to 1, evenly spread, varying over about `cell` pixels."""
    a = rng.random((shape[0] // cell + 3, shape[1] // cell + 3))
    a = Image.fromarray((a * 255).astype("uint8")).resize((shape[1], shape[0]), Image.BICUBIC)
    a = np.asarray(a).astype(int)
    return (np.cumsum(np.bincount(a.ravel(), minlength=256)) / a.size)[a]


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
    added = [{"id": f"added {name}", "geometry": [{"lat": la, "lon": lo} for la, lo in pts],
              "tags": {"name": name, "piste:type": "downhill", "piste:difficulty": level}}
             for name, level, pts in cfg.get("add", [])]
    for w in [*split_ways(load_osm(mid, cfg["bbox"]), cfg.get("split", {})), *added]:
        if w["id"] in cfg["skip_ways"]:
            continue
        t = w.get("tags", {})
        raw = " ".join((t.get("name") or t.get("piste:name", "")).split())
        names = cfg["rename"].get(raw, raw)
        names = cfg.get("ways", {}).get(w["id"], names)
        names = names if isinstance(names, tuple) else (names,)
        pts = [(p["lat"], p["lon"]) for p in w["geometry"]] + cfg.get("extend", {}).get(w["id"], [])
        lat, lon = np.array(pts).T
        if "aerialway" in t:
            if t["aerialway"] not in ("station", "pylon"):
                lifts.append((names[0], t["aerialway"], lat, lon))
            continue
        if t.get("piste:type") != "downhill":
            continue
        area = len(lat) > 3 and t.get("area") != "no" and lat[0] == lat[-1] and lon[0] == lon[-1]
        length = float(np.hypot(np.diff(lat) * ky, np.diff(lon) * kx).sum())
        for name in names:
            slide = name in cfg.get("slides", ())
            glade = name not in cfg.get("runs", ()) and (
                "Glade" in name or name in cfg["glades"] or t.get("gladed") == "yes")
            rec = trails.setdefault(name or f"_{w['id']}", {
                "name": name, "glade": glade or slide, "slide": slide, "parts": [], "part_levels": [], "levels": {}, "length": 0, "estimated": w in added})
            level = cfg.get("way_levels", {}).get(w["id"], LEVEL.get(t.get("piste:difficulty")))
            if isinstance(level, tuple):         # one for each half of a split way
                level = level[w.get("half", 0)]
            if slide: level = "expert"
            if level:
                rec["levels"][level] = rec["levels"].get(level, 0) + length
            rec["length"] += length / 2 if area else length      # an outline runs down and back up
            rec["parts"].append((area, lat, lon)); rec["part_levels"].append(level)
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

    # --- terrain: paint far-to-near so ridges hide what is behind them
    gy, gx = np.gradient(H, step)
    light = np.array([-.55, .25, .62]); light /= np.linalg.norm(light)
    shade = (-gx * light[0] - gy * light[1] + light[2]) / np.sqrt(gx**2 + gy**2 + 1)
    shade = np.clip((shade - .35) / .6, 0, 1)
    lo, hi = np.array([150, 180, 208.]), np.array([250, 252, 253.])
    lo = lo + (hi - lo) * cfg.get("snow", 0)     # 0 to 1: how much to brighten snow in the shade
    col = lo + (hi - lo) * shade[..., None]
    tone, floor = cfg.get("forest", (1, 1))      # brightness of the trees, and of the snow under them
    if floor != 1:
        open_ = Image.fromarray(cut).resize((H.shape[1], H.shape[0]), Image.BOX).filter(ImageFilter.GaussianBlur(1))
        near = np.clip((allf.max() + 320 - F) / 260, 0, 1)       # distant hills stay pale
        col = col * (1 - (1 - floor) * near * (1 - np.asarray(open_) / 255.))[..., None]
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

    rnd = random.Random(7)
    gap, big = cfg.get("trees", (19, 1))
    gap *= .88
    sprites = tree_sprites(13 * big, rnd, tone)
    rng = np.random.default_rng(7)
    stand, mix, clear = (patches(rng, cut.shape, int(m * ms)) for m in (190, 70, 120))
    h0, h1 = height(tr, tf).min(), height(tr, tf).max()
    low, high = cfg.get("evergreens", (.25, .75))        # share of evergreens at the base and at the top
    back = allf.max() + 60
    f = f1 - 5
    while f > f0:
        r = r0 + rnd.random() * 20
        while r < r1:
            a, c = r + rnd.uniform(-8, 8), f + rnd.uniform(-9, 9)
            i, j = int((c - f0) * ms), int((a - r0) * ms)
            r += gap
            if not (0 <= i < cut.shape[0] and 0 <= j < cut.shape[1]) or cut[i, j]: continue
            if rnd.random() < (.72 if thin[i, j] else .45 if clear[i, j] < .10 else .06): continue
            x, y = map(float, screen(a, c))
            sh = float(shade[min(int((c-f0)/step), H.shape[0]-1), min(int((a-r0)/step), H.shape[1]-1)])
            up_hill = min(1, max(0, (float(height(a, c)) - h0) / (h1 - h0)))
            z = stand[i, j] * .7 + mix[i, j] * .3 + rnd.uniform(-.16, .16)      # same kinds grow together
            if rnd.random() < (c - back) / 260: kind = "far"
            elif mix[i, j] * .6 + rnd.random() * .4 < low + (high - low) * up_hill: kind = "fir"
            else: kind = "slim" if z < .52 else "olive" if z < .80 else "brown"
            n = min(3, max(0, int(sh * 2.6 + rnd.uniform(0, 1.4))))
            sprite, fx, fy = rnd.choice(sprites[kind, n])
            im.paste(sprite, (round(x) - fx, round(y) - fy), sprite)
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
                       **({"estimated": True} if t["estimated"] else {}),
                       "parts": [{"area": bool(a), "pts": poly(la, lo),
                                  **({"level": lv} if cfg.get("mixed") and lv and lv != t["level"] else {})}
                                 for (a, la, lo), lv in zip(t["parts"], t["part_levels"])]}
                      for t in trails.values()],
           "lifts": [{"name": n, "pts": poly(la, lo)}
                     for n, kind, la, lo in lifts if kind != "magic_carpet"]}
    js = "(window.TRAIL_MAPS = window.TRAIL_MAPS || []).push(" + json.dumps(out, separators=(",", ":")) + ");\n"
    (ROOT / "maps" / f"{mid}.js").write_text(js, "utf8")
    named = [t for t in trails.values() if t["name"]]
    print(mid, WIDTH, HEIGHT, "named", len(named), "glades", sum(t["glade"] for t in named), "js", len(js))


if __name__ == "__main__":
    build(sys.argv[1] if len(sys.argv) > 1 else "gore")
