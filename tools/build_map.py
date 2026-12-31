"""Bakes a mountain into maps/<id>.js + maps/<id>.webp from open data.

    python tools/build_map.py gore

Needs numpy and Pillow. Trails and lifts come from OpenStreetMap (ODbL), terrain from
the AWS "terrarium" elevation tiles and USGS laser heights. Downloads are kept in
tools/cache.
To add a mountain, add an entry to mountains.py, run this, and add a <script> tag for
the new maps/<id>.js in index.html.

    mountains.py   the settings for each mountain
    sources.py     downloads: trails, buildings, heights
    camera.py      finds where to look from, and does the perspective
    bend.py        matches the layout of the resort's map
    terrain.py     snow and rock
    art.py         trees, buildings and lifts
    widths.py      how wide each trail is, and where forest stands
"""
import json, math, random, sys
from collections import OrderedDict
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
import widths
from art import (BARE, CARS, GREEN, PAINTED, ROADS, ROADSIDE, ROAD_LIKE, STROKES, TERMINAL, WALLS, draw_building, draw_chair, draw_gondola_car, draw_portal, draw_station, draw_terminal, draw_tower, draw_tram_cabin,
                 draw_tram_tower, overlap, terminal_place, tree_sprites)
from bend import fit_bend, level_ridge, nudge, widen
from camera import Camera
from mountains import MOUNTAINS
import profiles
import stats
from sources import CACHE, FINE, ROOT, Dem, Laser, Taller, load_osm, load_scene, missing_links, split_ways
from terrain import bands, blur, patches, sculpt, steepness

FORWARD, LIFT = 0.56, 1.10     # oblique view: squash of ground depth, height exaggeration
WIDTH, MARGIN = 2800, 330
MS = 1 / 3.0                   # tree masks: pixels to a metre
LARGER = 1.1                   # how much larger than life buildings are drawn, to be seen
VERGE = 3                      # pixels beside a road where no tree stands; the tops of those beyond may lean over it
BEHIND = 35                    # metres of ground shown past the crest
HAZE = 148, 184, 216           # the air in front of what lies past a ridge, with `behind`
LEVEL = {"novice": "easy", "easy": "easy", "intermediate": "mid", "advanced": "hard",
         "expert": "expert", "freeride": "park"}


def straight(x, y, off, i=0, j=None):            # the points to keep so that straight lines between them stay within `off` of the rest
    j = len(x) - 1 if j is None else j
    if j - i < 2: return [i, j]
    dx, dy = x[j] - x[i], y[j] - y[i]
    far = abs(dx * (y[i:j+1] - y[i]) - dy * (x[i:j+1] - x[i])) / (math.hypot(dx, dy) or 1); k = i + int(far.argmax())
    return straight(x, y, off, i, k)[:-1] + straight(x, y, off, k, j) if far.max() > off else [i, j]


def finer(r, f, gap):                            # a line with extra points, at most `gap` apart
    R2, F2 = [r[0]], [f[0]]
    for k in range(1, len(r)):
        n = max(1, int(math.hypot(r[k]-r[k-1], f[k]-f[k-1]) / gap))
        for q in range(1, n + 1):
            R2.append(r[k-1] + (r[k]-r[k-1]) * q / n); F2.append(f[k-1] + (f[k]-f[k-1]) * q / n)
    return np.array(R2), np.array(F2)


class Build:
    """One mountain on its way to a picture. Places are in metres on the ground, `r` right across the view and `f` away from the
    viewer, or in pixels, `x` and `y`. The steps in `run` go in order, and each leaves what the later ones need on `self`."""

    def __init__(self, mid, part=None):          # `part`: "main" or "inset", for a mountain with an inset; otherwise all of its trails
        self.mid, self.cfg, self.part, self.inset, self.detail, self.others = mid, MOUNTAINS[mid], part, None, 1, {}       # others: the other view's trails
        self.fast_lifts = set(self.cfg.get("fast_lifts", ()))       # high-speed chairs; names like "Flyer" can mislead
        self.file, self.wide = mid, WIDTH        # the name of its own files, and how wide the picture is before it's bent
        if part == "inset":
            self.cfg = {**self.cfg, **self.cfg["inset"]}
            self.detail = self.cfg.get("detail", 2.5)            # painted this much larger than its box, for when the game opens it
            self.file, self.wide = f"{mid}-{self.cfg['inset']['name']}", round(self.cfg["across"] * self.detail)
            gap, big = self.cfg["trees"]; self.cfg["trees"] = gap, big * self.detail
        south, west, north, east = self.cfg["bbox"]
        self.lat0, self.lon0 = (south + north) / 2, (west + east) / 2
        self.ky, self.kx = 111320.0, 111320.0 * math.cos(math.radians(self.lat0))
        self.th = math.radians(self.cfg["bearing"])
        self.forward, self.rise = self.cfg.get("view", (FORWARD, LIFT))
        self.camera = None                       # or a real one, which `camera.py` found
        if self.cfg.get("camera") and part != "inset":
            at, size = (saved := self.read_layout() or {}).get("camera"), saved.get("size")
            if at:
                self.th = math.radians(at["bearing"])
                self.camera = Camera(*map(float, self.ground(at["lat"], at["lon"])), at["height"], at["pitch"], at["roll"], at["lens"], size)

    def run(self):
        if "inset" in self.cfg: self.part = "main"
        self.paint()
        if self.part == "main":                  # the far side, seen from there: a picture of its own, which the game sets into this one's sky
            self.inset = Build(self.mid, "inset"); self.inset.paint()
            self.others, self.inset.others = self.inset.trails, self.trails
            (x, y), w, h = self.cfg["inset"]["at"], self.cfg["inset"]["across"], round(self.inset.tall / self.inset.detail)
            self.inset.box = [x, y, w, h]
            self.inset.im.save(ROOT / "maps" / f"{self.inset.file}.webp", quality=84, method=6)
        self.im.save(ROOT / "maps" / f"{self.mid}.webp", quality=84, method=6)
        self.save_trails()

    def paint(self):
        self.read_trails()
        self.shape_ground()
        self.bend_picture()
        if self.cfg.get("relief") and self.squeeze() > 3:            # cliffs would be smeared flat under the ridge
            print("ground behind the crest left out of the bend: it squeezed the cliffs")
            self.bend_picture(to_crest=True)
        if self.onward: self.run_on()
        self.keep_runs_under_lifts()
        self.clear_trees()
        if self.cfg.get("village"): self.village()
        self.cut, self.thin, self.gone = map(np.asarray, (self.cut, self.thin, self.gone))
        self.read_woods()
        self.paint_ground(self.color_ground())
        self.guests = self.lifts_from_beyond()
        if self.guests: self.paint_ground(self.color_ground())       # again, with their lines cut
        self.paint_roads()
        before = np.asarray(self.im).copy(); self.plant_trees()
        self.wooded = (np.asarray(self.im) != before).any(2)          # the pixels that trees cover

    # --- places

    def ground(self, lat, lon):      # metres: right across the view, and away from the viewer
        e, n = (np.asarray(lon) - self.lon0) * self.kx, (np.asarray(lat) - self.lat0) * self.ky
        return e * math.cos(self.th) - n * math.sin(self.th), e * math.sin(self.th) + n * math.cos(self.th)

    def unground(self, r, f):
        e = r * math.cos(self.th) + f * math.sin(self.th)
        n = -r * math.sin(self.th) + f * math.cos(self.th)
        return self.lat0 + n / self.ky, self.lon0 + e / self.kx

    def height(self, r, f):
        H, step = self.H, self.step
        i = np.clip((np.asarray(f) - self.f0) / step, 0, H.shape[0] - 1.01)
        j = np.clip((np.asarray(r) - self.r0) / step, 0, H.shape[1] - 1.01)
        a, b = i.astype(int), j.astype(int); u, v = i - a, j - b
        return H[a, b]*(1-u)*(1-v) + H[a+1, b]*u*(1-v) + H[a, b+1]*(1-u)*v + H[a+1, b+1]*u*v

    def read_layout(self):
        file = ROOT / "tools" / "layouts" / f"{self.file}.json"
        return json.loads(file.read_text("utf8")) if file.exists() else None

    def up(self, f, h): return f * self.forward + h * self.rise

    def plain(self, r, f):                       # where a spot is in the picture before it's bent
        if self.camera: return self.camera.flat(r, f, self.height(r, f))
        return (np.asarray(r) - self.r0) * self.s, (self.vtop - self.up(np.asarray(f), self.height(r, f))) * self.s

    def screen(self, r, f): return self.bent(*self.plain(r, f))

    def on_mask(self, r, f):                     # where it is on the tree masks
        return [(float(a - self.r0) * MS, float(c - self.f0) * MS) for a, c in zip(r, f)]

    def cable(self, r, f, name=""):   # lifts stay straight between their ends, whatever the bend does to the ground below
        layout = self.layout
        x, y = self.screen(r, f)
        if self.part == "inset":
            fixed = straight(x, y, 8 * self.detail); u = np.concatenate([[0], np.cumsum(np.hypot(np.diff(r), np.diff(f)))])
            return np.interp(u, u[fixed], x[fixed]), np.interp(u, u[fixed], y[fixed])
        if layout:
            def corners(i, j):                   # a few lifts really do turn partway: keep those points
                off = abs((r[j] - r[i]) * (f[i:j+1] - f[i]) - (f[j] - f[i]) * (r[i:j+1] - r[i])) / (math.hypot(r[j] - r[i], f[j] - f[i]) or 1)
                k = i + int(off.argmax())
                return corners(i, k)[:-1] + corners(k, j) if off.max() > 20 else [i, j]
            fixed = corners(0, len(r) - 1)
            if name in layout.get("turns", ()):  # drawn with one turn, as on the resort's map: where the ground bends most
                dx, dy = x[-1] - x[0], y[-1] - y[0]
                fixed = sorted({*fixed, int(abs(dx * (y - y[0]) - dy * (x - x[0])).argmax())})
            u = np.concatenate([[0], np.cumsum(np.hypot(np.diff(r), np.diff(f)))])
            x, y = np.interp(u, u[fixed], x[fixed]), np.interp(u, u[fixed], y[fixed])
        return x, y

    def ground_at(self, x, y, near):   # the ground seen at a spot in the picture; `near` is roughly how far away
        x, y = self.unbent(x, y); r, far = self.r0 + x / self.s, np.arange(self.f0, self.f1, self.step)
        if self.camera:
            r = self.camera.across(x[:, None], far[None]); high = self.camera.flat(r, far[None], self.height(r, far[None]))[1]
            best = (abs(high - y[:, None]) / self.s + .03 * abs(far - near[:, None])).argmin(1); return r[np.arange(len(r)), best], far[best]
        off = abs(self.vtop - self.up(far, self.height(r[:, None], far[None])) - y[:, None] / self.s) + .03 * abs(far - near[:, None])
        return r, far[off.argmin(1)]             # where a hill hides it, the spot nearest the real one

    def aside(self, name, r, f):                 # pixels a run is drawn below its real place, to part it from others on the same strip; none at its ends
        far = (self.layout or {}).get("aside", {}).get(name, 0)
        if not far or len(r) < 2: return 0
        u = np.concatenate([[0], np.cumsum(np.hypot(np.diff(r), np.diff(f)))]); k = np.clip(np.minimum(u, u[-1] - u) / (u[-1] * .2), 0, 1)
        return far * k * k * (3 - 2 * k)

    def place(self, r, f):   # where a trail goes in the picture
        x, y = map(np.asarray, self.screen(r, f))
        if not self.pulls: return x, y
        move = self.pull(x, y)
        return x + move[:, 0], y + move[:, 1]

    def pull(self, x, y):   # how far a trail there is moved, to stay under its lift
        move, total, most = np.zeros((len(x), 2)), np.full(len(x), 1e-9), np.zeros(len(x))
        for q, way, reach in self.pulls:              # in full close to the lift, fading out so neighbours keep their order
            d = np.hypot(x[:, None] - q[None, :, 0], y[:, None] - q[None, :, 1]); k = d.argmin(1); d = d.min(1)
            u = np.clip((d - 14) / reach, 0, 1); u = 1 - u * u * (3 - 2 * u)
            v = u / (d + 4) ** 2
            move += way[k] * v[:, None]; total += v; most = np.maximum(most, u)
        return move * (most / total)[:, None]

    # --- the steps

    def listed(self, which, key, names):         # by OSM id or by name
        those = self.cfg["inset"].get(which, ())
        return key in those or any(n and n in those for n in names)

    def read_trails(self):
        mid, cfg, kx, ky = self.mid, self.cfg, self.kx, self.ky
        trails, lifts, beyond = OrderedDict(), [], []        # beyond: the lifts of the other view
        self.onward = []                         # runs that carry on past what an inset is framed around
        added = [{"id": f"added {name}", "geometry": [{"lat": la, "lon": lo} for la, lo in pts],
                  "tags": {"name": name, "piste:type": "downhill", "piste:difficulty": level}}
                 for name, level, pts in cfg.get("add", [])]
        added += [{"id": f"added {name}", "geometry": [{"lat": la, "lon": lo} for la, lo in pts], "tags": {"name": name, "aerialway": kind}}
                  for name, kind, pts in cfg.get("add_lifts", [])]
        for w in [*split_ways(load_osm(mid, cfg["bbox"]), cfg.get("split", {})), *added]:
            t = w.get("tags", {})
            if w["id"] in cfg["skip_ways"]: continue
            raw = " ".join((t.get("name") or t.get("piste:name", "")).split())
            names = cfg["rename"].get(raw, raw)
            names = cfg.get("ways", {}).get(w["id"], names)
            names = names if isinstance(names, tuple) else (names,)
            both = self.part and self.listed("both", w["id"], names)       # drawn in both views; otherwise in the inset or on the main one
            other = self.part and not both and self.listed("only", w["id"], names) != (self.part == "inset")
            if other and "aerialway" not in t and not (self.part == "main" and self.listed("also", w["id"], names)): continue
            pts = [(p["lat"], p["lon"]) for p in w["geometry"]] + cfg.get("extend", {}).get(w["id"], [])
            if w["id"] in cfg.get("begin", {}):          # a different start, up to where it meets the way
                first = cfg["begin"][w["id"]]; end = np.array(first[-1])
                a, d = np.array(pts)[:-1], np.diff(pts, axis=0)
                k = np.clip(((end - a) * d).sum(1) / np.maximum((d ** 2).sum(1), 1e-18), 0, 1)
                pts = first + pts[np.hypot(*(a + k[:, None] * d - end).T).argmin() + 1:]
            lat, lon = np.array(pts).T
            edge = both and "aerialway" not in t and cfg["inset"].get("within" if self.part == "inset" else "beyond")
            whole = None
            if edge:                                 # an inset is framed around the part of these inside its box; on the main view they stop where the inset takes over
                lat, lon = finer(lat * ky, lon * kx, 10); lat, lon = lat / ky, lon / kx
                (south, west, north, east) = edge; inside = (lat > south) & (lat < north) & (lon > west) & (lon < east)
                if self.part == "main": inside = ~inside
                ends = np.flatnonzero(np.diff(np.concatenate([[0], inside, [0]]))); a, b = max([*zip(ends[::2], ends[1::2]), (0, 0)], key=lambda p: p[1] - p[0])
                if self.part == "inset": whole = lat, lon, a, b if b - a >= 5 else a
                elif b - a < 5: continue
                if b - a >= 5: lat, lon = lat[a:b], lon[a:b]
            if "aerialway" in t:
                if t["aerialway"] not in ("station", "pylon"):
                    (beyond if other else lifts).append((names[0], t["aerialway"], lat, lon))
                continue
            if t.get("piste:type") not in ("downhill", "snow_park"):       # parks are only downloaded with "parks"
                continue
            area = len(lat) > 3 and t.get("area") != "no" and lat[0] == lat[-1] and lon[0] == lon[-1]
            length = float(np.hypot(np.diff(lat) * ky, np.diff(lon) * kx).sum())
            for name in names:
                slide = name in cfg.get("slides", ())
                glade = name not in cfg.get("runs", ()) and (
                    "Glade" in name or name in cfg["glades"] or t.get("gladed") == "yes")
                rec = trails.setdefault(name or f"_{w['id']}", {
                    "name": name, "glade": glade or slide, "slide": slide, "parts": [], "part_levels": [], "part_keys": [], "levels": {}, "length": 0, "estimated": w in added})
                level = cfg.get("way_levels", {}).get(w["id"], LEVEL.get(t.get("piste:difficulty")))
                if isinstance(level, tuple):         # one for each half of a split way
                    level = level[w.get("half", 0)]
                if slide: level = "expert"
                if level:
                    rec["levels"][level] = rec["levels"].get(level, 0) + length
                if whole:
                    self.onward.append((rec, len(rec["parts"]), level, str(w["id"]) + (f"/{w['half']}" if "half" in w else ""), *whole))
                    if whole[2] == whole[3]: continue                  # all of it is past the box: `run_on` adds it if it's in sight
                rec["length"] += length / 2 if area else length      # an outline runs down and back up
                rec["parts"].append((area, lat, lon)); rec["part_levels"].append(level)
                rec["part_keys"].append(f"{w['id']}/{w['half']}" if "half" in w else str(w["id"]))
        for t in trails.values():        # rated by most of its length; "none" if OSM has no rating
            t["level"] = cfg.get("levels", {}).get(t["name"]) or (
                max(t["levels"], key=t["levels"].get) if t["levels"] else "none")
        self.trails, self.lifts, self.beyond = trails, lifts, beyond

    def run_on(self):                            # runs an inset is framed around carry on to its border, or to where a ridge hides them
        inside = lambda x, y: (x >= 0) & (x <= self.wide) & (y >= 0) & (y <= self.HEIGHT)
        def follow(r, f, i, way):                # on from point i, and the last point just at the border
            to = []
            while 0 <= i + way < len(r):
                a, b = np.array([r[i], f[i]]), np.array([r[i + way], f[i + way]]); i += way
                if self.hidden(*b): break
                if not inside(*self.screen(*b)):
                    lo, hi = 0., 1.
                    for _ in range(12): mid = (lo + hi) / 2; lo, hi = (mid, hi) if inside(*self.screen(*(a + (b - a) * mid))) else (lo, mid)
                    to.append(a + (b - a) * lo); break
                to.append(b)
            return to
        def metres(p): return float(np.hypot(*np.diff(p, axis=0).T).sum())
        ends, later = [], []
        for rec, k, level, key, lat, lon, a, b in self.onward:
            r, f = self.ground(lat, lon)
            if a == b: later.append((rec, level, key, r, f)); continue
            before, after = follow(r, f, a, -1)[::-1], follow(r, f, b - 1, 1)
            p = np.array([*before, *np.c_[r, f][a:b], *after]); ends += [p[0], p[-1]]
            rec["length"] += metres(p) - metres(np.c_[r, f][a:b]); rec["parts"][k] = (rec["parts"][k][0], *self.unground(*p.T))
        while True:                              # and pieces past the box that go on from one of those
            for one in later:
                rec, level, key, r, f = one; tips = [min([np.hypot(*(e - (r[i], f[i]))) for e in ends], default=99) < 15 for i in (0, -1)]
                if not any(tips): continue
                i, way = (0, 1) if tips[0] else (len(r) - 1, -1); p = np.array([(r[i], f[i]), *follow(r, f, i, way)])[::way]
                later.remove(one)
                if len(p) > 4 and inside(*self.screen(r[i], f[i])) and not self.hidden(r[i], f[i]):
                    rec["parts"].append((False, *self.unground(*p.T))); rec["part_levels"].append(level); rec["part_keys"].append(key)
                    rec["length"] += metres(p); ends += [p[0], p[-1]]
                break
            else: break
        for name in [n for n, t in self.trails.items() if not t["parts"]]: del self.trails[name]

    def hidden(self, r, f):                      # whether nearer ground hides this spot, by more than a few metres, or it's past the ground that's drawn
        if not (self.f0 < f < self.f0 + (len(self.H) - 1) * self.step): return True
        near = np.arange(self.f0, f - 20, 10.); at = self.height(np.full(len(near), r), near)
        return len(near) > 0 and (self.up(near, at)).max() > self.up(f, self.height(r, f)) + 4

    def place_trails(self):                      # the trails as they're drawn, without painting anything
        self.read_trails()
        if self.onward: self.shape_ground(); self.bend_picture(); self.run_on()

    def drawn_heights(self, dem): return Taller(dem, *self.cfg["taller"]) if self.cfg.get("taller") else dem

    def shape_ground(self):                      # a grid of heights, as far as the picture reaches
        cfg, dem = self.cfg, self.drawn_heights(Dem())
        allr, allf = zip(*[self.ground(la, lo) for t in self.trails.values() for _, la, lo in t["parts"]])
        allr, allf = np.concatenate(allr), np.concatenate(allf)
        margin = cfg.get("margin", MARGIN)
        r0, r1 = allr.min() - margin, allr.max() + margin
        f0, f1 = allf.min() - cfg.get("foreground", margin * 1.6), allf.max() + cfg.get("backdrop", margin * 3)
        if self.camera: r0, r1, f0, f1 = self.frame(dem, allr, allf, f0, f1)
        s = self.camera.scale if self.camera else self.wide / (r1 - r0)
        step = 6.0 if s < 1.15 else 3.0          # finer ground for smaller mountains
        if cfg.get("relief"): dem, step = self.drawn_heights(Laser(Dem())), 2.0            # fine enough that chutes and ribs are really there
        R, F = np.meshgrid(np.arange(r0, r1, step), np.arange(f0, f1, step))
        H = blur(dem.at(*self.unground(R, F)), 1 if cfg.get("relief") else int(12 / step))
        if cfg.get("near_side"): H = self.lower_near_side(R, F, H)
        self.allr, self.allf, self.r0, self.r1, self.f0, self.f1 = allr, allf, r0, r1, f0, f1
        self.s, self.step, self.F, self.H = s, step, F, H            # s: pixels to a metre

    def frame(self, dem, allr, allf, f0, f1):    # sets the camera up, and gives the ground its picture reaches, no farther than f0 to f1
        c = self.camera; h = dem.at(*self.unground(allr, allf))
        c.aim((allr.min() + allr.max()) / 2, (allf.min() + allf.max()) / 2, (h.min() + h.max()) / 2)
        self.wide, self.forward, self.rise = c.wide, math.sin(c.angle), math.cos(c.angle)
        edges = [float(c.across(x, f)) for x in (0, c.wide) for f in (f0, f1)]; r0, r1 = min(edges) - 30, max(edges) + 30
        R, F = np.meshgrid(np.arange(r0, r1, 25), np.arange(f0, f1, 25)); H = dem.at(*self.unground(R, F))
        if self.cfg.get("near_side"): H = self.lower_near_side(R, F, H)
        x, y = c.see(R, F, H); inside = F[(x > 0) & (x < c.size[0]) & (y < c.size[1])]
        return r0, r1, max(f0, inside.min() - 60), f1

    def lower_near_side(self, R, F, H):          # presses down the hill on the viewer's side of a valley, so it doesn't hide the base
        much, line = self.cfg["near_side"]
        r, f = self.ground(*np.array(line).T); order = np.argsort(r); r, f = r[order], f[order]
        across = R[0]; edge = np.interp(across, r, f)                    # where the valley floor ends, in each column
        i = np.clip(((edge - F[0, 0]) / (F[1, 0] - F[0, 0])).astype(int), 0, len(H) - 1)
        n = int(120 / (across[1] - across[0])) | 1
        floor = np.convolve(np.pad(H[i, np.arange(len(across))], n // 2, "edge"), np.ones(n) / n, "valid")
        on = np.clip((edge - F) / 60, 0, 1) * np.clip(1 - np.maximum(r[0] - across, across - r[-1]) / 500, 0, 1)      # eased in
        return H - on * (1 - much) * np.maximum(H - floor, 0)

    def bend_picture(self, to_crest=False):
        if self.camera: return self.look()
        cfg, allr, allf, s, step, F, H = self.cfg, self.allr, self.allf, self.s, self.step, self.F, self.H
        over, under = cfg.get("room", (170, 150))              # metres of sky above the ground, and of ground below the trails
        self.own_crest = self.part == "inset" and "crest" in self.cfg["inset"]       # an inset that ends at its ridge, as a layout does
        high = self.up(F, H)[F < self.crest()] if self.own_crest else self.up(F, H)
        self.vtop = vtop = high.max() + over
        vbot = self.up(allf, self.height(allr, allf)).min() - (1500 if cfg.get("layout") else under)      # a bend needs some to spare
        self.HEIGHT = int((vtop - vbot) * s)
        self.bent = self.unbent = lambda x, y: (x, y)
        layout = ROOT / "tools" / "layouts" / f"{self.file}.json"
        self.layout = layout = json.loads(layout.read_text("utf8")) if cfg.get("layout") else None
        if layout:                               # bend the picture so landmarks sit where the resort's map has them
            la, lo, x, y = np.array(layout["points"]).T
            (wider, taller), (dx, dy) = layout["scale"], layout["shift"]
            src, dst = np.c_[self.plain(*self.ground(la, lo))], np.c_[x * wider + dx, y * taller + dy]
            if "keep" in layout:                 # partway back to how the ground really lies, so slopes aren't stretched into streaks
                keep, a, b = layout["keep"], src - src.mean(0), dst - dst.mean(0)
                true = a * (a * b).sum() / (a * a).sum() + dst.mean(0)
                if isinstance(keep, list):       # different from left to right: [[x on the resort's map, how much], ...]
                    keep = np.interp(x, *np.array(keep, float).T)[:, None]
                    still = keep[:, 0] < keep.mean()                       # the least bent part stays where the resort's map has it
                    true = true + (dst - true)[still].mean(0)
                dst = keep * dst + (1 - keep) * true
            up = self.up(F, H)
            if to_crest or isinstance(cfg.get("crest"), list): up = np.where(F < self.crest(), up, -1e9)       # only what will be shown
            sky_y = (vtop - up.max(0)) * s
            bent, unbent = fit_bend(src, dst, layout["size"])
            off = np.hypot(*(np.c_[bent(*src.T)] - dst).T)
            print(f"landmarks: {off.mean():.0f} px off on average, the worst are")
            for i in np.argsort(-off)[:5]: print(f"  {off[i]:.0f} px: {la[i]}, {lo[i]} at {x[i]:.0f}, {y[i]:.0f} on the resort's map")
            crest = np.linspace(0, self.wide, 200)
            if layout["ridge"]:                  # else the ridge stays where it falls
                bent, unbent = level_ridge(bent, unbent, (crest, np.interp(crest, np.arange(len(sky_y)) * step * s, sky_y)),
                                           layout["ridge"], layout["size"])
            self.bent, self.unbent = bent, unbent

    def look(self):                              # with a camera there's nothing to bend, but for small nudges toward the resort's map
        self.layout = layout = {"ridge": [], **self.read_layout()}; self.own_crest, c = False, self.camera
        self.HEIGHT, self.bent, self.unbent = c.tall, c.bent, c.unbent
        for a, b, reach, times in layout.get("widen", []):           # a small stretch across one crowded spot, below the skyline
            if a is layout["widen"][0][0]:
                j = slice(None, None, max(1, round(6 / self.step))); r, f = np.broadcast_to(self.r0 + np.arange(self.H.shape[1]) * self.step, self.H.shape)[j, j], self.F[j, j]
                ok = f < self.crest()[None, j]; x, y = self.bent(*c.flat(r[ok], f[ok], self.H[j, j][ok])); edge = np.arange(0, c.size[0], 8)
                sky = np.full(len(edge), np.inf); on = (x >= 0) & (x < c.size[0]); np.minimum.at(sky, (x[on] / 8).astype(int), y[on])
                sky = np.min([np.roll(sky, q) for q in (-1, 0, 1)], 0); ridge = edge[np.isfinite(sky)] + 4, sky[np.isfinite(sky)]
            (x0, x1), (y0, y1) = self.screen(*self.ground(*np.array([a, b]).T)); there, back = widen((x0, y0), (x1, y1), reach, times, ridge)
            self.bent = lambda x, y, old=self.bent, to=there: to(*old(x, y)); self.unbent = lambda x, y, old=self.unbent, to=back: old(*to(x, y))
        if layout.get("pull"):                   # the ridge toward the resort's map: the runs and lifts stay where they are
            x, y = self.screen(np.r_[self.allr, *[self.ground(la, lo)[0] for _, _, la, lo in self.lifts]], np.r_[self.allf, *[self.ground(la, lo)[1] for _, _, la, lo in self.lifts]])
            _, i = np.unique(np.c_[x // 60, y // 60], axis=0, return_index=True); runs = np.c_[x, y][i]; pull = np.array(layout["pull"], float)
            edge = np.array([(u * c.size[0], v * c.size[1]) for u, v in ((-.1, .3), (-.1, 1.1), (.5, 1.1), (1.1, 1.1), (1.1, .4), (-.1, -.1), (1.1, -.1))])
            bent, unbent = fit_bend(np.r_[runs, edge, pull[:, :2]], np.r_[runs, edge, pull[:, 2:]], c.size, .0002)
            old, was = self.bent, self.unbent; self.bent = lambda x, y: bent(*old(x, y)); self.unbent = lambda x, y: was(*unbent(x, y))
        if not layout.get("points"): return
        la, lo, x, y = np.array(layout["points"], float).T; here = np.c_[self.screen(*self.ground(la, lo))]
        a, b = here - here.mean(0), np.c_[x, y] - np.mean(np.c_[x, y], 0); there = b * (a * b).sum() / (b * b).sum() + here.mean(0)
        print(f"landmarks: {np.hypot(*(here - there).T).mean():.0f} px on average from where the resort's map has them")
        if layout.get("nudge"):                  # how much of the way there, and the most pixels
            bent, unbent = nudge(here, there, *layout["nudge"], layout["size"])
            old, was = self.bent, self.unbent; self.bent = lambda x, y: bent(*old(x, y)); self.unbent = lambda x, y: was(*unbent(x, y))

    def squeeze(self):                           # how many times flatter the layout presses the ground between the trails and the ridge
        if not self.layout or not self.layout["ridge"]: return 1
        x, ridge, start = np.array(self.layout["ridge"], float).T
        tops = self.screen(self.allr, self.allf)[0]
        at = np.linspace(tops.min(), tops.max(), 40); a, b = np.interp(at, x, ridge), np.interp(at, x, start)
        at, a, b = np.array([at, a, b])[:, ~np.isnan(a)]                      # not where the ridge is left alone
        return float(np.median(np.hypot(*np.subtract(self.unbent(at, a), self.unbent(at, b))) / (b - a)))

    def keep_runs_under_lifts(self):
        trails, lifts, layout = self.trails, self.lifts, self.layout
        # Lifts are drawn straight but the ground bends, so a run that really lies under a lift would drift away from it.
        # `pulls` holds, for each such lift, places along its real line, the way from there to the drawn line, and how
        # much of that to apply (0 where no run follows the lift).
        self.pulls = pulls = []
        if layout:
            lines = [finer(*self.ground(la, lo), 10) for t in trails.values() for area, la, lo in t["parts"] if not area and len(la) > 1]
            spots_ = np.concatenate([np.c_[r, f] for r, f in lines])
            ways = np.concatenate([np.c_[np.gradient(r), np.gradient(f)] for r, f in lines])
            ways /= np.maximum(np.hypot(*ways.T), 1e-9)[:, None]
            for name, kind, la, lo in lifts:
                r, f = self.ground(la, lo)
                if kind == "magic_carpet" or name in layout.get("over", ()) or math.hypot(r[-1] - r[0], f[-1] - f[0]) < 150: continue
                p = np.c_[finer(r, f, 10)]; way = np.gradient(p, axis=0); way /= np.maximum(np.hypot(*way.T), 1e-9)[:, None]
                along = (np.hypot(*(p[:, None] - spots_[None]).T).T < 30) & (abs(way @ ways.T) > .92)
                under = np.convolve(np.pad(along.any(1), 6, "edge"), np.ones(13), "valid") >= 9      # most of 130 m
                if not under.any(): continue
                much = np.convolve(np.pad(under.astype(float), 12, "edge"), np.hanning(27)[1:-1] / 13, "valid")
                much = np.minimum(1, much * 1.6)
                q, (cx, cy) = np.c_[self.screen(*p.T)], self.cable(r, f, name)
                best, way = np.full(len(q), np.inf), np.zeros_like(q)
                for k in range(len(cx) - 1):         # from each place to the nearest one on the drawn line
                    a, d = np.array([cx[k], cy[k]]), np.array([cx[k+1] - cx[k], cy[k+1] - cy[k]])
                    to = a + np.clip((q - a) @ d / max(d @ d, 1e-9), 0, 1)[:, None] * d - q
                    far = np.hypot(*to.T); way[far < best] = to[far < best]; best = np.minimum(best, far)
                pulls.append((q, way * much[:, None], max(30, 3 * (best * much).max())))
                print(f"runs under {name or 'a lift'}: moved up to {(best * much).max():.0f} px to stay under it")

    def clear_trees(self):
        cfg, trails, lifts, layout, r0, r1, f0, f1 = self.cfg, self.trails, self.lifts, self.layout, self.r0, self.r1, self.f0, self.f1
        size = (int((r1 - r0) * MS), int((f1 - f0) * MS))
        # masks on the ground plane: no trees on runs, thin trees in glades; `gone`: trees taken out without changing the others
        cut, thin, gone = (Image.new("L", size) for _ in range(3))
        dc, dt, dg = map(ImageDraw.Draw, (cut, thin, gone))
        pulls = self.pulls
        wide = {k: (t["name"], la, lo) for t in trails.values() if not t["glade"]
                for k, (area, la, lo) in zip(t["part_keys"], t["parts"]) if not area} if cfg.get("widths") else {}
        if wide:
            r, f = map(np.concatenate, zip(*[self.ground(la, lo) for _, la, lo in wide.values()]))
            least = 17 / np.median(np.abs(self.screen(r + 5, f)[0] - self.screen(r - 5, f)[0]) / 10)   # metres that make 17 px, to stay in sight
            wide = widths.load(self.mid, cfg["bbox"], ROOT, CACHE, wide, self.ground, self.unground, cfg.get("heights", 1), cfg.get("tree_shift", (0, 0)))
        for t in trails.values():
            for key, (area, la, lo) in zip(t["part_keys"], t["parts"]):
                d, (r, f) = dt if t["glade"] else dc, self.ground(la, lo)
                if key in wide:
                    r, f = finer(r, f, 5); left, right = widths.sides(wide[key], r, f, self.ground)
                    more = np.maximum(least - left - right, 0) / 2; left, right = left + more, right + more
                if pulls or t["name"] in (layout or {}).get("aside", {}):
                    R2, F2 = finer(r, f, 15); (x, y), (x0, y0) = self.place(R2, F2), self.screen(R2, F2); y = y + self.aside(t["name"], R2, F2)
                    moved = np.hypot(x - x0, y - y0) > .5
                    if moved.any():                  # clear the ground where it's drawn
                        r, f = R2, F2; r[moved], f[moved] = self.ground_at(x[moved], y[moved], f[moved])
                p = self.on_mask(r, f)
                if key in wide:                      # its own width at every point
                    ahead = np.gradient(np.c_[r, f], axis=0); ahead /= np.maximum(np.hypot(*ahead.T), 1e-9)[:, None]
                    edges = [((np.c_[r, f] + np.c_[-ahead[:, 1], ahead[:, 0]] * w[:, None] - (r0, f0)) * MS) for w in (left, -right)]
                    for k in range(len(r) - 1):
                        d.polygon([tuple(map(float, e)) for e in (edges[0][k], edges[0][k+1], edges[1][k+1], edges[1][k])], fill=255)
                elif area: d.polygon(p, fill=255)
                else: d.line(p, fill=255, width=int((70 if t["glade"] else 46) * MS), joint="curve")
        for name, _, la, lo in lifts:                # the strip cleared under each lift
            r, f = self.ground(la, lo)
            if layout or self.part == "inset":
                x, y = self.cable(r, f, name)
                u = np.concatenate([[0], np.cumsum(np.hypot(np.diff(x), np.diff(y)))])
                t = np.union1d(np.linspace(0, u[-1], max(2, int(u[-1] / 6))), u)
                r, f = self.ground_at(np.interp(t, u, x), np.interp(t, u, y), np.interp(t, u, f))
            self.cut_strip(dc, r, f, 45 if self.part == "inset" else 0)        # an inset looks low across the slope

        for wide_, spot in cfg.get("cuts", []):       # strips cut through the woods that aren't trails: seen, never asked
            r, f = finer(*self.ground(*np.array(spot).T), 5)
            if layout: x, y = self.place(r, f); r, f = self.ground_at(x, y, f)
            dc.line(self.on_mask(r, f), fill=255, width=int(wide_ * MS), joint="curve")
        for what, fill in (("clear", 255), ("clumps", 0)):       # open snow that isn't part of a trail; trees standing in the open
            for spot in cfg.get(what, []):
                r, f = self.ground(*np.array(spot).T)
                dc.polygon(self.on_mask(r, f), fill=fill)

        self.pines = None
        if cfg.get("pines"):                         # stands of almost only evergreens
            pines = Image.new("L", size); d = ImageDraw.Draw(pines)
            for spot in cfg["pines"]: d.polygon(self.on_mask(*self.ground(*np.array(spot).T)), fill=255)
            self.pines = np.asarray(pines.filter(ImageFilter.GaussianBlur(12 * MS))) / 255.
        props, flat = [], []                         # props stand up and are drawn among the trees: (distance, draw)
        self.cut, self.thin, self.gone, self.dc, self.dt, self.dg = cut, thin, gone, dc, dt, dg
        self.open_ = np.asarray(thin) > 0            # the glades alone: `thin` gets more later
        self.props, self.flat = props, flat

    # --- the village: buildings, roads, parking, ponds and lifts, larger than life

    def village(self):
        self.dice = random.Random(11)
        self.count, self.known = 0, []
        self.narrowed = {}                       # what kind of road a street was, before it was drawn narrower
        self.houses = []                         # what `add_building` was given, and where it is in `props`
        self.drawn, self.moving = [], []         # outlines of the buildings drawn, and the lodges to move clear of a terminal
        self.find_terminals()
        self.read_scene()
        self.stand_lifts()
        self.shift_lodges()
        self.make_room()
        self.props.sort(key=lambda p: -p[0])
        print(f"village: {self.count + len(self.moving)} buildings, named ones:", ", ".join(self.known) or "none")

    @property
    def even(self): return self.layout or self.part == "inset"          # trees planted evenly over the picture, not over the ground

    def stand(self, f, y, draw): self.props.append((-y if self.even else f, draw))

    def raised(self, pts, h): return [pts, [(x, y - h) for x, y in pts]] + [[p, q, (q[0], q[1] - h), (p[0], p[1] - h)] for p, q in zip(pts, pts[1:] + pts[:1])]

    def clear(self, r, f, wide, area=False, draw=None):   # no trees here, nor just in front, where they'd hide it
        draw = draw or self.dc
        for near in (0, 12, 24):
            p = [((a - self.r0) * MS, (c - near - self.f0) * MS) for a, c in zip(r, f)]
            if area: draw.polygon(p, fill=255)
            draw.line(p, fill=255, width=max(1, int(wide * MS)))

    def footprint(self, r, f, mid=None):   # stands level, at the height of its middle, or of its group's; drawn larger than life
        forward, s = self.forward, self.s; a, c = mid if mid is not None else (r.mean(), f.mean())
        x, y = map(float, self.plain(a, c))
        if self.layout:                           # moved and turned by the bend, but stretched only partly
            at = np.c_[self.bent(np.array([x, x + 6, x]), np.array([y, y, y + 6]))]
            turn = np.c_[at[1] - at[0], at[2] - at[0]] / 6 * (1, forward) / [[1], [forward]]             # as if from straight above
            u, size, v = np.linalg.svd(turn)
            foot = at[0] + np.c_[r - a, c - f] @ (u * (size / math.sqrt(size[0] * size[1])) ** .5 @ v).T * (1, forward) * s * LARGER * math.sqrt(size[0] * size[1]) ** .3
            return [tuple(p) for p in foot.tolist()]
        foot = np.c_[x + (r - a) * s * LARGER, y - (f - c) * s * LARGER * forward]
        return [tuple(p) for p in foot.tolist()]

    def add_building(self, r, f, foot, tall, wall, lit, group=None):
        self.houses.append((len(self.props), r, f, foot, tall, wall, lit, group))
        self.stand(f.mean() - np.ptp(f) / 2, max(p[1] for p in foot), lambda im: draw_building(im, foot, tall * self.s, wall, lit, self.forward))

    def find_terminals(self):
        cfg, lifts = self.cfg, self.lifts
        fast_lifts = set(cfg.get("fast_lifts", ()))
        if fast_lifts - {l[0] for l in lifts}: raise SystemExit(f"fast_lifts not found: {fast_lifts - {l[0] for l in lifts}}")
        self.ends = ends = []                              # the terminals: name, x, y, way the cable leaves, length, kind, distance
        for name, kind, la, lo in lifts:
            if kind == "magic_carpet": continue
            r, f = self.ground(la, lo); x, y = self.cable(r, f, name)
            size, style = self.terminal(name, kind)
            for i, j in ((0, 1), (-1, -2)):
                ends.append((name, x[i], y[i], (x[j] - x[i], y[j] - y[i]), size, style, f[i]))
        for hall in [e for e in ends if e[5] == "hall"]:           # a lift that ends in a tram's hall needs no terminal of its own
            ends[:] = [e for e in ends if e is hall or not self.shares(hall, e)]

    def shares(self, hall, end):
        boxes = []
        for _, x, y, way, size, style, _ in (hall, end):
            at = terminal_place(x, y, way, size, style)[0]; u0, u1, v = TERMINAL[style]
            boxes.append([at(u, w) for u, w in ((u0, -v), (u1, -v), (u1, v), (u0, v))])
        return overlap(boxes[:1], boxes[1:])[1] > .3

    def terminal(self, name, kind):              # its length in pixels, and its kind
        s, fast = self.s / self.detail, kind == "gondola" or name in self.fast_lifts
        if self.cfg.get("true_lifts"):           # real lengths, a little larger than life like the houses, but never too small to make out
            style, long, least = ("hall", 26, 20) if kind == "cable_car" else ("enclosed", 24, 15) if fast else ("open", 11, 10) if kind == "chair_lift" else ("tow", 6, 7)
            return max(least, long * s * 1.35) * self.detail, style
        style = "tram" if kind == "cable_car" else "hood" if fast else "wheel" if kind == "chair_lift" else "post"
        return (min(50, max(28, 46 * s)) if fast or style == "tram" else min(42, max(24, 42 * s)) if style == "wheel" else 22) * self.detail, style

    def on_terminal(self, foot, high):   # the terminal a building gets in the way of, and if it stands right on it
        for end in self.ends:
            name, x, y, way, size, style, _ = end
            if not (min(p[0] for p in foot) - 80 < x < max(p[0] for p in foot) + 80 and
                    min(p[1] for p in foot) - 80 < y < max(p[1] for p in foot) + 80): continue
            at = terminal_place(x, y, way, size, style)[0]; u0, u1, v = TERMINAL[style]
            box = [at(u, w) for u, w in ((u0, -v), (u1, -v), (u1, v), (u0, v))]
            ground_ = max(overlap([foot], [box]))
            seen_ = max(overlap(self.raised(foot, high * 1.4), self.raised(box, size * (.42 if style == "hood" else .45))))
            if ground_ > .12 or seen_ > .08: return end, ground_ > .12
        return None, False

    def read_scene(self):   # buildings, roads and the rest from OpenStreetMap
        cfg, layout, allf, r0, r1, f0, f1, s = self.cfg, self.layout, self.allf, self.r0, self.r1, self.f0, self.f1, self.s
        cut, flat = self.cut, self.flat
        area = cfg["village"]                    # True for everything, or (south, west, north, east) for just that part, or a list of those
        areas = area if isinstance(area, list) else [area]
        runs = np.asarray(cut) > 0
        scene = load_scene(self.mid, cfg["bbox"])
        is_road = lambda t: (ROAD_LIKE.get(t.get("highway"), t.get("highway")) in ROADS and t.get("service") not in ("driveway", "parking_aisle")
                             and not (t["highway"].startswith("motorway") and "tunnel" in t))
        spot_of = lambda p: (p["lat"], p["lon"])
        scene = scene + missing_links(scene, is_road)
        scene += [{"type": "way", "tags": {"amenity": "parking"}, "geometry": [{"lat": la, "lon": lo} for la, lo in [*lot, lot[0]]]}
                  for lot in cfg.get("parking", [])]
        meets = {}                               # how many roads pass each point
        for e in scene:
            if e["type"] == "way" and is_road(e.get("tags", {})):
                for at in {spot_of(p) for p in e["geometry"]}: meets[at] = meets.get(at, 0) + 1
        groups = self.joined(scene)
        mouths = []                              # where highways go underground, and which way
        for e in scene:
            t = e.get("tags", {})
            if e["type"] == "node":
                continue
            la, lo = np.array([(p["lat"], p["lon"]) for p in e["geometry"]]).T
            if area is not True and not any(a[0] < la.mean() < a[2] and a[1] < lo.mean() < a[3] for a in areas):
                continue
            r, f = self.ground(la, lo)
            if f.min() > allf.max() + 250: continue       # lost in the hills behind
            if t.get("highway", "").startswith("motorway") and "tunnel" in t:
                for k, n in ((0, 1), (-1, -2)):
                    if spot_of(e["geometry"][k]) in meets and r0 + 20 < r[k] < r1 - 20 and f0 + 20 < f[k] < f1 - 20: mouths.append((r[k], f[k], r[n] - r[k], f[n] - f[k]))
                continue
            if is_road(t):
                if e.get("id") in cfg.get("skip_roads", ()): continue
                road = ROAD_LIKE.get(t["highway"], t["highway"])
                joined = [meets[spot_of(e["geometry"][k])] > 1 for k in (0, -1)]
                u = np.concatenate([[0], np.cumsum(np.hypot(np.diff(r), np.diff(f)))])
                every = np.union1d(u, np.arange(0, u[-1], 10)); r, f = np.interp(every, u, r), np.interp(every, u, f)
                keep = (r > r0 + 5) & (r < r1 - 5) & (f > f0 + 5) & (f < min(f1 - 5, allf.max() + 250))
                if road == "service" and e.get("id") not in cfg.get("whole_roads", ()):     # a road along a run would look like a trail; one that just crosses it is fine
                    seen = keep.copy()
                    keep[keep] = ~runs[((f[keep] - f0) * MS).astype(int), ((r[keep] - r0) * MS).astype(int)]
                    for gap in np.split(np.arange(len(r)), np.flatnonzero(np.diff(keep.astype(int))) + 1)[1:-1]:
                        if seen[gap].all() and every[gap[-1]] - every[gap[0]] < 100: keep[gap] = True
                for some in np.split(np.arange(len(r)), np.flatnonzero(np.diff(keep.astype(int))) + 1):
                    # no scraps, but a short piece that joins other roads stays: OSM splits roads at bridges
                    tied = [j for j, k, n in zip(joined, (0, -1), (0, len(r) - 1)) if some[k] == n]
                    if keep[some[0]] and len(some) > 1 and (every[some[-1]] - every[some[0]] > 40 or tied and all(tied)):
                        flat.append((road, r[some], f[some]))
            elif not (r.min() > r0 + 20 and r.max() < r1 - 20 and f.min() > f0 + 20 and f.max() < f1 - 20) and not (
                    self.camera and t.get("natural") == "water" and r.max() > r0 and r.min() < r1 and f.max() > f0):      # a lake may run off the side
                continue
            elif "building" in t:
                size = abs(np.dot(r[:-1], f[1:]) - np.dot(r[1:], f[:-1])) / 2
                if size < 60: continue
                self.clear(r, f, 22, True); wall = self.dice.choice(WALLS)
                group, mid = groups.get(e.get("id"), (None, None))
                foot, tall = self.footprint(r[:-1], f[:-1], mid), 11 if size < 350 else 15 if size < 1200 else 20
                taken, under = self.on_terminal(foot, tall * s)
                lodge = size > 1000 or (size > 350 and not under) or ("name" in t and "terminal" not in t["name"].lower())
                if size > 2500:                  # too big to move; a terminal inside it isn't seen
                    if under: self.ends.remove(taken)
                elif taken and lodge and layout:
                    self.moving.append((t.get("name", f"a building ({size:.0f} m2)"), r[:-1], f[:-1], foot, tall, wall, size > 350)); continue
                elif taken:                      # most often the shed its chairs are kept in
                    print(f"left out {t.get('name', 'a building')} ({size:.0f} m2): in the way of a terminal of {taken[0] or 'a lift'}"); continue
                self.count += 1
                if "name" in t: self.known.append(t["name"])
                self.drawn.append(self.raised(foot, tall * s * 1.75))
                self.add_building(r[:-1], f[:-1], foot, tall, wall, size > 350, group)
            elif t.get("amenity") == "parking":
                flat.append(("parking", r, f)); self.clear(r, f, 12, True)
            elif t.get("natural") == "water":
                flat.append(("water", r, f)); self.clear(r, f, 14, True)
            elif t.get("leisure") == "golf_course":
                self.dt.polygon([((a - r0) * MS, (c - f0) * MS) for a, c in zip(r, f)], fill=255)
        self.stand_tunnels(mouths)

    def stand_tunnels(self, mouths):   # one front for tubes side by side
        while mouths:
            first = mouths[0]
            both = [m for m in mouths if math.hypot(m[0] - first[0], m[1] - first[1]) < 70 and m[2] * first[2] + m[3] * first[3] > 0]
            mouths = [m for m in mouths if m not in both]
            r, f, dr, df = np.array(both).T; n = np.hypot(dr, df)
            x, y = self.screen(r, f); x2, y2 = self.screen(r + dr / n * 40, f + df / n * 40)
            back = float((x2 - x).mean()), float((y2 - y).mean())
            if back[1] >= 0: continue            # it opens away from the viewer, behind its own hill
            spots = sorted(zip(x.tolist(), y.tolist()))
            self.clear(np.r_[r, r + dr / n * 40], np.r_[f, f + df / n * 40], 60)
            self.stand(f.mean(), max(b for _, b in spots), lambda im, a=(spots, ROADS["motorway"] * self.s * 1.3, back): draw_portal(im, *a))

    def stand_lifts(self):   # towers, chairs, cabins and terminals
        for name, kind, la, lo in self.lifts:
            if kind == "magic_carpet": continue
            r, f = self.ground(la, lo)
            self.equip(kind, *self.cable(r, f, name), f)
            for i in (0, -1):
                self.clear(np.array([r[i] - 14, r[i] + 14]), np.array([f[i], f[i]]), 24)
        for _, x, y, way, size, style, far in self.ends:
            self.stand_terminal(x, y, way, size, style, far)
            if self.cfg.get("true_lifts"):       # small enough for trees to hide: none on it, nor close in front
                at = terminal_place(x, y, way, size, style)[0]; u0, u1, v = TERMINAL[style]
                a, b = zip(*(at(u, w) for u in (u0, u1) for w in (-v, v))); low = max(b) + 10 * self.detail
                a, b = np.array([min(a), max(a), max(a), min(a)]), np.clip([min(b), min(b), low, low], 0, self.HEIGHT - 1)
                self.clear(*self.ground_at(a, b, np.full(4, far)), 6, True)

    def stand_terminal(self, x, y, way, size, style, far):
        self.stand(far - 10, y + size * .4, lambda im, a=(x, y, way, size, style): (draw_station if self.cfg.get("true_lifts") else draw_terminal)(im, *a))

    def equip(self, kind, x, y, f, first=False, last=False):   # a lift's towers, and what hangs from it. OSM has a point for each tower
        big, true = self.detail, self.cfg.get("true_lifts"); mast = (max(20, 30 * self.s / big * 1.35) if true else 34) * big
        run = np.concatenate([[0], np.cumsum(np.hypot(np.diff(x), np.diff(y)))])
        for i in range(0 if first else 1, len(x) - (0 if last else 1)):        # `first`, `last`: that end is a tower too
            if kind == "cable_car":
                self.stand(f[i] - 34, y[i] + mast, lambda im, a=(x[i], y[i], mast): draw_tram_tower(im, *a)); continue
            p, q = max(0, i - 1), min(len(x) - 1, i + 1)
            dx, dy = x[q] - x[p], y[q] - y[p]; k = 3.4 * big / (math.hypot(dx, dy) or 1)
            self.stand(f[i] - 8, y[i] + 9 * big, lambda im, a=(x[i], y[i], 9 * big, (-dy * k, dx * k * .6)): draw_tower(im, *a))
        spaced = (run[-1] * .3, run[-1] * .7) if kind == "cable_car" else np.arange(14 * big, run[-1] - 10 * big, 24 * big)    # a tram has two cabins
        for far in spaced:
            a, b, c = np.interp(far, run, x), np.interp(far, run, y), np.interp(far, run, f)
            if kind == "cable_car":
                if true: self.stand(c - 24, b + 24 * big, lambda im, a=(a, b, max(8, 8 * self.s / big * 1.35) * big): draw_gondola_car(im, *a))
                else: self.stand(c - 24, b + 24 * big, lambda im, a=(a, b, 17 * big): draw_tram_cabin(im, *a))
                continue
            self.stand(c - 9, b + 9 * big, lambda im, a=(a, b, 2.2 * big, kind == "gondola"): draw_chair(im, *a))

    def shift_lodges(self):
        trails, lifts, flat, s = self.trails, self.lifts, self.flat, self.s
        full = Image.new("L", (self.wide, self.HEIGHT)); d = ImageDraw.Draw(full)     # what a moved lodge mustn't hide
        line = lambda x, y, wide: d.line([*zip(map(float, x), map(float, y))], fill=1, width=wide, joint="curve")
        for t in trails.values():
            for area_, la, lo in t["parts"]:
                if not t["glade"]: line(*self.place(*finer(*self.ground(la, lo), 15)), 12)
        for name, _, la, lo in lifts: line(*self.cable(*self.ground(la, lo), name), 12)
        for kind, r, f in flat:
            x, y = self.screen(r, f)
            if kind in ("parking", "water"): d.polygon([*zip(map(float, x), map(float, y))], fill=1)
            else: line(x, y, 14)
        for _, x, y, way, size, style, _ in self.ends:
            at = terminal_place(x, y, way, size, style)[0]; u0, u1, _ = TERMINAL[style]
            for pts in self.raised([at(u, v) for u, v in ((u0, -.4), (u1, -.4), (u1, .4), (u0, .4))], size * .45): d.polygon(pts, fill=1)
        for shapes in self.drawn:
            for pts in shapes: d.polygon(pts, fill=1)
        spots = sorted((math.hypot(dx, 1.4 * dy), dx, dy) for dx in range(-150, 151, 3) for dy in range(-105, 106, 3))
        for name, r, f, foot, tall, wall, lit in self.moving:
            body = self.raised(foot, tall * s * 1.75); every = [p for pts in body for p in pts]
            x0, y0 = (int(min(p[i] for p in every)) - 3 for i in (0, 1))
            m = Image.new("L", tuple(int(max(p[i] for p in every)) + 4 - o for i, o in enumerate((x0, y0)))); e = ImageDraw.Draw(m)
            for pts in body:
                pts = [(x - x0, y - y0) for x, y in pts]; e.polygon(pts, fill=1); e.line(pts + pts[:1], fill=1, width=4)
            m, taken = np.asarray(m) > 0, np.asarray(full); h, w = m.shape
            for far, dx, dy in spots:
                x, y = x0 + dx, y0 + dy
                if x < 0 or y < 0 or x + w > self.wide or y + h > self.HEIGHT or taken[y:y+h, x:x+w][m].any(): continue
                foot = [(a + dx, b + dy) for a, b in foot]
                if far:
                    at = np.array(foot); r, f = self.ground_at(at[:, 0], at[:, 1], np.full(len(at), f.mean())); self.clear(r, f, 22, True, self.dg)
                    print(f"moved {name} {math.hypot(dx, dy):.0f} px, clear of a terminal")
                for pts in self.raised(foot, tall * s * 1.75): d.polygon(pts, fill=1)
                self.add_building(r, f, foot, tall, wall, lit); break
            else: print(f"left out {name}: no clear spot near its terminal")

    def make_room(self):
        """Roads and buildings are both drawn larger than life, so on a tight street they meet. Such a building goes back towards its real
        size, and a few pixels away from the road and its neighbors. Joined buildings stay together. A street that's still too tight is
        drawn as narrow as a lane."""
        s, big, size = self.s, self.detail, (self.wide, self.HEIGHT); ROOM = 3 * big              # pixels of snow between a road and a wall
        lines = [[tuple(map(float, p)) for p in np.c_[tuple(self.screen(*finer(r, f, 4)))]] if k in ROADS else None for k, r, f in self.flat]
        if not self.houses: return
        def draw_roads(some):
            im = Image.new("L", size); d = ImageDraw.Draw(im)
            for n in some:
                if lines[n]: d.line(lines[n], fill=1, width=max(1, round(ROADS[self.flat[n][0]] * s + 2 * ROOM)), joint="curve")
            return np.asarray(im) > 0
        def mask(shapes, grow=0):                # those pixels of the picture, as rows and columns
            every = [p for pts in shapes for p in pts]; x0, y0 = (int(min(p[i] for p in every)) - 3 for i in (0, 1))
            im = Image.new("L", tuple(int(max(p[i] for p in every)) + 4 - o for i, o in enumerate((x0, y0)))); d = ImageDraw.Draw(im)
            for pts in shapes:
                pts = [(x - x0, y - y0) for x, y in pts]; d.polygon(pts, fill=1)
                if grow: d.line(pts + pts[:1], fill=1, width=1 + 2 * grow)
            y, x = np.nonzero(np.asarray(im)); return y + y0, x + x0
        def inside(at):
            y, x = at; ok = (x >= 0) & (y >= 0) & (x < size[0]) & (y < size[1]); return y[ok], x[ok]
        count = lambda where, at, dx=0, dy=0: int(where[inside((at[0] + dy, at[1] + dx))].sum())
        runs = Image.new("L", size); d = ImageDraw.Draw(runs)            # a building that moves mustn't hide more of these
        for t in self.trails.values():
            for _, la, lo in t["parts"]:
                if not t["glade"]: d.line([*zip(*(map(float, a) for a in self.place(*finer(*self.ground(la, lo), 15))))], fill=1, width=round(8 * big))
        runs, taken = np.asarray(runs) > 0, np.zeros(size[::-1], "u1")       # and how many buildings stand on each pixel
        units = {}
        for n, h in enumerate(self.houses): units.setdefault(("group", h[7]) if h[7] is not None else n, []).append(n)
        units = sorted(units.values(), key=lambda u: -sum(np.ptp(self.houses[n][1]) * np.ptp(self.houses[n][2]) for n in u))      # big ones first
        first = [[self.houses[n][3] for n in u] for u in units]; feet = [list(shapes) for shapes in first]
        for shapes in feet: taken[inside(mask(shapes))] += 1
        spots = sorted(((math.hypot(dx, dy), dx, dy) for dx in range(-24, 25) for dy in range(-24, 25) if math.hypot(dx, dy) <= 24), key=lambda z: z[0])
        spots = [(far, round(dx * big), round(dy * big)) for far, dx, dy in spots]
        few = 4 * big * big                      # pixels nobody would notice
        on_lift = lambda u, shapes: any(self.on_terminal(foot, self.houses[n][4] * s)[0] for n, foot in zip(u, shapes))
        body = lambda u, shapes: mask([p for n, foot in zip(u, shapes) for p in self.raised(foot, self.houses[n][4] * s)])
        def crowded(n, roads): return count(roads, mask(feet[n])), count(taken, mask(feet[n], 1)) - len(inside(mask(feet[n]))[0])
        def settle(n, roads, reach):
            if max(crowded(n, roads)) <= few: return
            u, now = units[n], first[n]; taken[inside(mask(feet[n]))] -= 1
            mid = [sum(p[i] for pts in now for p in pts) / sum(map(len, now)) for i in (0, 1)]
            hides, blocked, best = count(runs, body(u, now)), on_lift(u, now), None
            for k in np.linspace(1, 1 / LARGER, 4).tolist() if LARGER > 1 else (1,):         # down to its real size
                shapes = [[tuple(c + (v - c) * k for v, c in zip(p, mid)) for p in pts] for pts in now]; low, near, whole = mask(shapes), mask(shapes, 1), body(u, shapes)
                for far, dx, dy in spots:
                    cost = far + (1 - k) * 40
                    if far > reach or best and cost >= best[0]: break
                    cost += sum(max(0, c - few) for c in (count(roads, low, dx, dy), count(taken, near, dx, dy))) * .6 / big / big
                    if best and cost >= best[0] or (dx or dy) and count(runs, whole, dx, dy) > hides: continue
                    there = [[(x + dx, y + dy) for x, y in pts] for pts in shapes]
                    if blocked or not on_lift(u, there): best = cost, there
            if best: feet[n] = best[1]
            taken[inside(mask(feet[n]))] += 1
        roads, narrow = draw_roads(range(len(lines))), 0
        for n in range(len(units)): settle(n, roads, 14)
        tight = [mask(feet[n]) for n in range(len(units)) if crowded(n, roads)[0] > few]
        for i, (k, r, f) in enumerate(self.flat):
            if tight and k in ("tertiary", "lane", "residential"):
                mine = draw_roads([i])
                if any(count(mine, at) > few for at in tight): self.flat[i] = ("service", r, f); self.narrowed[id(r)] = k; narrow += 1
        roads = draw_roads(range(len(lines)))
        for reach in (14, 24):                   # again, as their neighbors may have moved
            for n in range(len(units)): settle(n, roads, reach)
        moved = 0
        for u, old, new in zip(units, first, feet):
            if old == new: continue
            for n, foot in zip(u, new):
                i, r, f, _, tall, wall, lit, group = self.houses[n]; props, houses = self.props, self.houses; self.props, self.houses = [], []
                self.add_building(r, f, foot, tall, wall, lit); props[i], self.props, self.houses = self.props[0], props, houses
                self.houses[n] = i, r, f, foot, tall, wall, lit, group; moved += 1
        still = [(max(c), np.mean([p for pts in feet[n] for p in pts], 0)) for n in range(len(units)) if max(c := crowded(n, roads)) > 6 * few and (np.mean([p for pts in feet[n] for p in pts], 0) < size).all()]
        if moved: print(f"made room around {moved} buildings" + (f", with {narrow} streets drawn narrower" if narrow else "")
                        + ("; still tight at " + "; ".join("{:.0f}, {:.0f}".format(*at) for _, at in still) if still else ""))

    def joined(self, scene):   # buildings that share a wall: which group each is in, by its id in OSM, and the middle of that group
        shapes = {}
        for e in scene:
            if e["type"] == "way" and "building" in e.get("tags", {}):
                r, f = self.ground(*np.array([(p["lat"], p["lon"]) for p in e["geometry"]]).T)
                if abs(np.dot(r[:-1], f[1:]) - np.dot(r[1:], f[:-1])) / 2 >= 60: shapes[e["id"]] = np.c_[r, f]
        ids, group = list(shapes), {i: i for i in shapes}
        low, high = (np.array([do(shapes[i], 0) for i in ids]) if ids else np.zeros((0, 2)) for do in (np.min, np.max))
        def gap(a, b):                           # from the corners of one to the walls of the other
            p, d = b[:-1], np.diff(b, axis=0); t = np.clip(((a[:, None] - p) * d).sum(2) / np.maximum((d * d).sum(1), 1e-9), 0, 1)
            return np.hypot(*np.moveaxis(a[:, None] - p - t[..., None] * d, 2, 0)).min()
        for n, i in enumerate(ids):
            for m in np.flatnonzero((low[n] - 1 < high).all(1) & (high[n] + 1 > low).all(1)):
                j = ids[m]
                if m > n and group[i] != group[j] and min(gap(shapes[i], shapes[j]), gap(shapes[j], shapes[i])) < .6:
                    old, new = group[j], group[i]; group = {k: new if g == old else g for k, g in group.items()}
        whole = {}
        for i, g in group.items(): whole.setdefault(g, []).append(shapes[i][:-1])
        return {i: (g, np.concatenate(whole[g]).mean(0)) for i, g in group.items() if len(whole[g]) > 1}

    # --- painting

    def woods_from(self, shape, gap=4):   # how far away, in metres, the trees at each spot really stand: they move with the runs
        f, r = np.mgrid[0:shape[0]:gap, 0:shape[1]:gap]; r, f, grid = self.r0 + r.ravel() / MS, self.f0 + f.ravel() / MS, r.shape
        far = np.zeros((2, len(r)))
        for i in range(0, len(r), 4000):
            a, c = r[i:i+4000], f[i:i+4000]; x, y = map(np.asarray, self.screen(a, c)); u, v = x, y
            for _ in range(25):                      # the spot that is moved to this one
                move = self.pull(u, v); u, v = .4 * u + .6 * (x - move[:, 0]), .4 * v + .6 * (y - move[:, 1])
            go = np.hypot(u - x, v - y) > .3
            if go.any(): far[:, np.flatnonzero(go) + i] = np.subtract(self.ground_at(u[go], v[go], c[go]), self.ground_at(x[go], y[go], c[go]))
        whole = lambda a: np.asarray(Image.fromarray(a.reshape(grid).astype("f4")).resize((grid[1] * gap, grid[0] * gap), Image.BILINEAR))[:shape[0], :shape[1]]
        return whole(far[0]), whole(far[1])

    def read_woods(self):   # where the forest really stands
        cfg, r0, f0, step, H, cut = self.cfg, self.r0, self.f0, self.step, self.H, self.cut
        gy, gx = np.gradient(H, step)
        alpine = None                                # with "alpine": 1 where trees are short and frosted, near a summit
        f, r = np.mgrid[0:cut.shape[0], 0:cut.shape[1]]
        dr, df = self.woods_from(cut.shape) if cfg.get("shift_woods") and self.pulls else (0, 0)
        share = widths.cover(CACHE / f"{self.file}.cover.png", *self.unground(r0 + r / MS + dr, f0 + f / MS + df), cfg.get("tree_shift", (0, 0)))
        fit = lambda a: np.asarray(Image.fromarray(a.astype("f4")).resize(cut.shape[::-1], Image.BILINEAR))
        bare_rock = np.clip((np.degrees(np.arctan(np.hypot(fit(gx), fit(gy)))) - 40) / 8, 0, 1)      # shaded cliffs pass for trees
        woods = np.clip((share - .03) / (cfg.get("woods", .5) - .03), 0, 1) * (1 - bare_rock)        # how thick the forest is, 0 to 1, on the same grid as `cut`
        def within(spot, soft):                      # 1 inside an outline, 0 outside
            m = Image.new("L", cut.shape[::-1]); ImageDraw.Draw(m).polygon(self.on_mask(*self.ground(*np.array(spot).T)), fill=255)
            return np.asarray(m.filter(ImageFilter.GaussianBlur(soft))) / 255.
        for thick, spot in cfg.get("woods_fix", []):
            m = within(spot, 6); woods = woods * (1 - m) + thick * m
        if cfg.get("mend"): woods = self.mend(woods)
        if cfg.get("alpine"): alpine = within(cfg["alpine"], 9)
        self.gx, self.gy, self.alpine, self.woods = gx, gy, alpine, woods

    def mend(self, woods):   # lifts are drawn straight, off the clearing they really have in bent ground: grows that one over
        old = Image.new("L", self.cut.shape[::-1]); d = ImageDraw.Draw(old)
        for name, kind, la, lo in self.lifts:
            if kind != "magic_carpet": d.line(self.on_mask(*self.ground(la, lo)), fill=255, width=int(64 * MS))
        old = np.asarray(old) > 0
        soft = lambda a: np.asarray(Image.fromarray((a * 255).astype("u1")).filter(ImageFilter.GaussianBlur(45 * MS))) / 255.
        around = soft(woods * ~old) / np.maximum(soft(~old * 1.), .02)     # as thick as the woods beside it, so open slopes stay open
        return np.where(old, np.maximum(woods, np.clip(around, 0, 1)), woods)

    def color_ground(self):   # a color for each spot on the grid
        cfg, trails, r0, f0, step, H, F, gx = self.cfg, self.trails, self.r0, self.f0, self.step, self.H, self.F, self.gx
        gy = self.gy
        light = np.array([-.55, .25, .62]); light /= np.linalg.norm(light)
        shade = (-gx * light[0] - gy * light[1] + light[2]) / np.sqrt(gx**2 + gy**2 + 1)
        self.shade = shade = np.clip((shade - .35) / .6, 0, 1)
        lo, hi = np.array([150, 180, 208.]), np.array([250, 252, 253.])
        lo = lo + (hi - lo) * cfg.get("snow", 0)     # 0 to 1: how much to brighten snow in the shade
        if not cfg.get("relief"): col = lo + (hi - lo) * shade[..., None]
        else:
            runs = Image.new("L", H.shape[::-1]); d = ImageDraw.Draw(runs)       # snow stays on every trail
            for t in trails.values():
                for area, la, lo in t["parts"]:
                    if not area: d.line([(float((a - r0) / step), float((c - f0) / step)) for a, c in zip(*self.ground(la, lo))], fill=255, width=round(16 / step), joint="curve")
            col = sculpt(H, step, light, np.asarray(runs.filter(ImageFilter.GaussianBlur(6 / step))) / 255., cfg.get("rocky", 0), cfg.get("dusted", 0), cfg.get("stone"))
        self.tone, floor = cfg.get("forest", (1, 1))      # brightness of the trees, and of the snow under them
        if floor != 1:
            light_ = np.maximum(self.cut, (255 * (1 - self.woods)).astype("u1"))
            if "glade" in cfg: light_ = np.maximum(light_, self.open_ * np.uint8(215))       # glades nearly as light as a run
            bare_ = Image.fromarray(light_).resize((H.shape[1], H.shape[0]), Image.BOX).filter(ImageFilter.GaussianBlur(1))
            near = np.clip((self.allf.max() + 320 - F) / 260, 0, 1)       # distant hills stay pale
            col = col * (1 - (1 - floor) * near * (1 - np.asarray(bare_) / 255.))[..., None]
        return col

    def crest(self):   # how far away the mountain's top is in each column of the grid: past it the back side drops away, out of sight
        H, step = self.H, self.step; across = self.r0 + np.arange(H.shape[1]) * step
        if self.cfg.get("skyline") and self.part != "inset":         # traced by hand
            x, y = self.ground(*np.array(self.cfg["skyline"]).T)
            if (np.diff(x) > 0).all(): return np.interp(across, x, y) + BEHIND             # else it's seen from another side, as when camera.py starts its search
        some, away = np.arange(across[0], across[-1], 20.), np.arange(self.f0, self.f0 + (H.shape[0] - 1) * step, 10.)
        runs = np.array([(self.allf - .8 * abs(self.allr - x)).max() for x in some])         # never in front of a trail
        high = H[((away - self.f0) / step).astype(int)][:, ((some - self.r0) / step).astype(int)].T
        high = np.where(away < runs[:, None], -1e6, high - .05 * (away - runs[:, None]))     # of two ridges, rather the nearer
        if self.cfg.get("crest"):                # no farther back than this, falling away on both sides: a peak beyond isn't the resort's
            most = np.array([(self.allf - .45 * abs(self.allr - x)).max() for x in some])
            past = self.cfg["crest"]
            if isinstance(past, list):           # different from left to right
                x, past = zip(*sorted((float(self.ground(*spot)[0]), m) for spot, m in past)); past = np.interp(some, x, past)
            most = most + past
            high = np.where(away > np.maximum(most, runs + 20)[:, None], -1e5 - away, high)
        best, came = high[0], []                 # the highest line across that never jumps from one ridge to another
        for row in high[1:]:
            ways = np.stack([np.pad(best, 3, constant_values=-1e9)[3 + k:3 + k + len(best)] - 3 * abs(k) for k in range(-3, 4)])
            came.append(ways.argmax(0) - 3); best = ways.max(0) + row
        at = [int(best.argmax())]
        for k in came[::-1]: at.append(at[-1] + int(k[at[-1]]))
        far = np.convolve(np.pad(np.maximum(away[at[::-1]], runs), 12, "edge"), np.hanning(27)[1:-1] / np.hanning(27).sum(), "valid")
        return np.interp(across, some, np.maximum(far, runs)) + BEHIND

    def paint_ground(self, col):   # far to near, so ridges hide what is behind them
        cfg, layout, r0, f0, s, step, H = self.cfg, self.layout, self.r0, self.f0, self.s, self.step, self.H
        fine = cfg.get("fine", 1) if layout else 1            # painted this much larger, then averaged down: crisper rock
        s, width, tall = s * fine, self.wide * fine, self.HEIGHT * fine
        sky = np.linspace(0, 1, tall)[:, None, None] * 3
        img = np.array([126, 172, 208.]) + (np.array([226, 238, 245.]) - np.array([126, 172, 208.])) * np.clip(sky, 0, 1)
        img = np.repeat(img if fine == 1 else img.astype("f4"), width, 1)
        xs = np.arange(width); camera = self.camera
        def column(x, i):                        # which columns of the grid are seen there, for row `i` of it
            cj = np.clip((camera.across(x / fine, f0 + i * step) - r0) / step if camera else x / s / step, 0, H.shape[1] - 1.01)
            return cj.astype(int), cj - cj.astype(int)
        b, v = column(xs, 0)
        deep = cfg.get("deep", 20 if cfg.get("relief") else 8) * fine       # pixels painted for each row, to reach the next one; steep faces need more
        tops = self.crest() if camera else None
        end = self.crest()[b] if layout or self.own_crest else np.full(width, np.inf)      # a layout puts the top trails at the skyline
        none = H.shape[0]; row = np.full((deep + tall, width), none)       # the nearest row of ground in each pixel, starting above the picture
        for i in range(none - 1, -1, -1):
            away = f0 + i * step
            if camera:
                b, v = column(xs, i); end = tops[b]
                y = np.floor(camera.flat(camera.r, away, H[i, b] * (1 - v) + H[i, b + 1] * v)[1] * fine).astype(int) + deep
            else: y = np.floor((self.vtop - self.up(away, H[i, b] * (1 - v) + H[i, b + 1] * v)) * s).astype(int) + deep
            ok = (away < end) & (y >= 0) & (y < deep + tall)
            row[y[ok], xs[ok]] = i
        reach = 1
        while reach < deep:                      # each reaches `deep` pixels down
            more = min(reach, deep - reach); row[more:] = np.minimum(row[more:], row[:-more]); reach += more
        row = row[deep:]; there = row < none
        def color(first, end):
            on = there[first:end]; at, k = row[first:end][on], np.nonzero(on)[1]
            j, w = column(k, at) if camera else (b[k], v[k])
            img[first:end][on] = col[at, j] * (1 - w)[:, None] + col[at, j + 1] * w[:, None]
        bands(color, tall)
        seen = np.where(there, f0 + row * step, np.nan)       # how far away the ground in each pixel is
        if layout:
            width, tall = layout["size"]; s = self.s
            blue = lambda y: np.array([126, 172, 208.]) + np.array([100, 66, 37.]) * np.clip(y / tall * 1.8, 0, 1)[..., None]
            plain, far, img, seen, self.across = img, seen, np.empty((tall, width, 3)), np.empty((tall, width)), np.empty((tall, width))
            def bend(first, end):
                x, y = self.unbent(*np.meshgrid(np.arange(width), np.arange(first, end)))
                x, y = np.clip(x, 0, self.wide - 1.01), np.clip(y, 0, self.HEIGHT - 1.01)
                i, j = y.astype(int), x.astype(int); u, v = (x - j)[..., None], (y - i)[..., None]
                img[first:end] = plain[i, j] * (1-u) * (1-v) + plain[i, j+1] * u * (1-v) + plain[i+1, j] * (1-u) * v + plain[i+1, j+1] * u * v
                seen[first:end] = far[i, j]; self.across[first:end] = camera.across(x, seen[first:end]) if camera else r0 + x / s
            def bend_fine(first, end):           # each pixel is the average of fine x fine spots in it
                size, total = (self.wide * fine, self.HEIGHT * fine), 0
                for up, over in np.ndindex(fine, fine):
                    X, Y = np.meshgrid(np.arange(width) + (over + .5) / fine - .5, np.arange(first, end) + (up + .5) / fine - .5)
                    x, y = self.unbent(X, Y); x, y = np.clip(x * fine, 0, size[0] - 1.01), np.clip(y * fine, 0, size[1] - 1.01)
                    i, j = y.astype(int), x.astype(int); u, v = (x - j)[..., None], (y - i)[..., None]
                    z = plain[i, j] * (1-u) * (1-v) + plain[i, j+1] * u * (1-v) + plain[i+1, j] * (1-u) * v + plain[i+1, j+1] * u * v
                    total = total + np.where(np.isnan(far[i, j])[..., None], blue(Y), z)
                img[first:end] = total / fine ** 2
                x, y = self.unbent(*np.meshgrid(np.arange(width), np.arange(first, end)))
                x, y = np.clip(x, 0, self.wide - 1.01), np.clip(y, 0, self.HEIGHT - 1.01)
                seen[first:end] = far[(y * fine).astype(int), (x * fine).astype(int)]
                self.across[first:end] = camera.across(x, seen[first:end]) if camera else r0 + x / s
            bands(bend if fine == 1 else bend_fine, tall)
            sky = np.clip(np.arange(tall) / tall * 1.8, 0, 1)[:, None, None]
            if fine == 1: img = np.where(np.isnan(seen)[..., None], np.array([126, 172, 208.]) + np.array([100, 66, 37.]) * sky, img)
        if cfg.get("haze"): img = self.haze(img, seen, cfg["haze"])
        if cfg.get("behind") and self.part != "inset":
            thick = np.nan_to_num(self.past_ridge(self.across if layout else r0 + xs / s, seen))[..., None]; img = img * (1 - thick) + np.array(HAZE) * thick
        im = Image.fromarray(np.clip(img, 0, 255).astype("uint8"))
        if fine == 1: im = im.filter(ImageFilter.GaussianBlur(1))
        crisp = round(min(110, (.75 - s) * 453)) if cfg.get("relief") else 0
        if crisp > 0: im = im.filter(ImageFilter.UnsharpMask(2.2 if fine == 1 else 1.2, crisp, 0))         # small ribs get lost on a big mountain
        if self.part == "inset": self.across = np.repeat((r0 + np.arange(width) / s)[None], tall, 0)
        self.im, self.seen, self.width, self.tall = im, seen, width, tall
        if camera and np.isnan(seen[-1]).any(): print(f"no ground along {np.isnan(seen[-1]).mean():.0%} of the bottom edge: raise foreground")

    def past_ridge(self, r, f):                  # how hazy it is there: blue air over all that lies past a ridge traced by hand
        much, line = self.cfg["behind"]; x, y = self.ground(*np.array(line).T)
        return much * np.clip((f - np.interp(r, x, y)) / 40, 0, 1)

    def haze(self, img, seen, much):   # blue air over ground that rises from behind a nearer ridge, so the two don't run together
        tall, width = seen.shape; size = self.detail if self.part == "inset" else 1; rows = np.arange(tall)[:, None]
        away = np.where(np.isnan(seen), -np.inf, seen)
        near = np.maximum.accumulate(away[::-1], 0)[::-1]                     # the farthest ground at or below each pixel
        jump = np.zeros(seen.shape); jump[:-1] = np.where(np.isfinite(away[:-1]) & np.isfinite(near[1:]), away[:-1] - near[1:], 0)
        below = np.cumsum(np.where(jump > 90, jump, 0)[::-1], 0)[::-1]; below[:-1] = below[1:]
        jump = np.clip(jump, 0, 200) * np.exp(-below / 150)      # metres of ground hidden there; of two ridges, rather the nearer
        best, came = jump[:, 0], []                       # the ridge: the line across that hides the most
        for x in range(1, width):
            ways = np.stack([np.pad(best, 1, constant_values=-1e9)[1 + k:1 + k + tall] - 45 * abs(k) for k in range(-1, 2)])
            came.append(ways.argmax(0) - 1); best = ways.max(0) + jump[:, x]
        at = [int(best.argmax())]
        for k in came[::-1]: at.append(at[-1] + int(k[at[-1]]))
        ridge = np.array(at[::-1])
        n = round(11 * size); even = lambda v, n: np.convolve(np.pad(v, n, "edge"), np.hanning(2 * n + 3)[1:-1] / np.hanning(2 * n + 3).sum(), "valid")
        breaks = np.flatnonzero(even((jump[ridge, np.arange(width)] < 30).astype(float), 5) > .7)      # where the line hops to another ridge, or none is there
        gone = np.abs(np.arange(width)[:, None] - np.r_[breaks, -9999][None]).min(1)
        hides = even(np.clip((gone - n * .3) / n, 0, 1), n // 2)             # it thins out on the way there
        thick = np.where(rows <= ridge, hides * (.5 + .5 * np.exp((rows - ridge) / (9 * size))), 0)[..., None] * much      # thickest just above the ridge
        return np.where(np.isnan(seen)[..., None], img, img * (1 - thick) + np.array([104, 146, 190.]) * thick)

    def paint_roads(self):   # what lies on the ground: roads, parking, ponds
        cfg, flat, s, seen, width, tall = self.cfg, self.flat, self.s, self.seen, self.width, self.tall
        self.verge = np.zeros((tall, width), bool)            # no trunks here: the roads as they show in the picture, and a little beside them
        if not flat: return
        large = self.im.resize((width * 2, tall * 2), Image.BICUBIC); d = ImageDraw.Draw(large)
        def trace(r, f):                         # with extra points, to follow the ground
            u = np.concatenate([[0], np.cumsum(np.hypot(np.diff(r), np.diff(f)))])
            t = np.union1d(np.linspace(0, u[-1], max(2, int(u[-1] / 15))), u)
            x, y = self.screen(np.interp(t, u, r), np.interp(t, u, f))
            return [(float(a) * 2, float(c) * 2) for a, c in zip(x, y)]
        def in_sight(r, f):                      # the pieces of a road that no nearer hill hides
            if not cfg.get("near_side"): return [(r, f)]      # finished mountains keep the picture they have
            whole = [(r, f)]; r, f = finer(r, f, 5); x, y = self.screen(r, f)
            j, i = np.clip(x, 0, width - 1).astype(int), np.clip(y, 0, tall - 1).astype(int)
            ok = ~(seen[i, j] < f - 60)
            if ok.all(): return whole
            return [(r[k], f[k]) for k in np.split(np.arange(len(r)), np.flatnonzero(np.diff(ok.astype(int))) + 1) if ok[k[0]] and len(k) > 1]
        order = {"water": 0, "parking": 1, "service": 2, "residential": 3, "lane": 3.5, "tertiary": 4, "secondary": 5, "motorway": 6}
        was = lambda k, r: self.narrowed.get(id(r), k)            # a street drawn narrower keeps its trees where they were
        roadside = [(was(k, r), trace(*piece)) for k, r, f in flat if k in ROADS for piece in in_sight(r, f)]
        flat.sort(key=lambda z: order[z[0]])
        for kind, r, f in flat:
            p = trace(r, f)
            if kind == "water":
                d.polygon(p, fill=(176, 206, 224)); d.line(p, fill=(238, 245, 249), width=4)
            elif kind == "parking":
                d.polygon(p, fill=(158, 166, 174)); d.line(p, fill=(240, 245, 249), width=4)
        roads = [(k, trace(*piece)) for k, r, f in flat if k in ROADS for piece in in_sight(r, f)]
        drawn, whole = (sum(np.hypot(np.diff(r), np.diff(f)).sum() for r, f in some) for some in (
            [piece for k, r, f in flat if k in ROADS for piece in in_sight(r, f)], [(r, f) for k, r, f in flat if k in ROADS]))
        if whole - drawn > 30: print(f"roads: {whole - drawn:.0f} m of {whole:.0f} m hidden behind nearer hills")
        for grow, c in ((5, (240, 245, 249)), (0, (134, 142, 150))):         # snowbanks first
            if not grow:                         # traced lots open onto the road they touch, with no snowbank between
                for lot in cfg.get("parking", []): d.polygon(trace(*self.ground(*np.array([*lot, lot[0]]).T)), fill=(158, 166, 174))
            for k, p in roads:
                wide = max(2, round(ROADS[k] * s * 2)) + grow; d.line(p, fill=c, width=wide, joint="curve")
                for x, y in p: d.ellipse((x - wide / 2, y - wide / 2, x + wide / 2, y + wide / 2), fill=c)     # no cracks at bends or joins
        verge = Image.new("L", large.size); dv = ImageDraw.Draw(verge)
        for k, p in roadside: dv.line(p, fill=255, width=max(2, round(ROADSIDE[k] * s * 2)) + 4 * VERGE, joint="curve")
        self.verge = np.asarray(verge)[::2, ::2] > 0
        for k, p in roads:
            if k == "secondary": d.line(p, fill=(214, 200, 140), width=1)
        for kind, r, f in flat:
            if kind != "parking": continue
            spot = Image.new("L", (int(np.ptp(r)) + 1, int(np.ptp(f)) + 1))
            ImageDraw.Draw(spot).polygon([(a - r.min(), c - f.min()) for a, c in zip(r, f)], fill=255)
            spot = np.asarray(spot)
            for c in np.arange(8, spot.shape[0] - 8, 13):
                for a in np.arange(6, spot.shape[1] - 6, 6.5):
                    if spot[int(c), int(a)] and spot[int(c) - 5, int(a)] and self.dice.random() < .62:
                        x, y = map(float, self.screen(r.min() + a, f.min() + c))
                        d.rectangle([x * 2 - 2, y * 2 - 3, x * 2 + 1, y * 2 + 2], fill=self.dice.choice(CARS))
        im = large.resize((width, tall), Image.BOX)
        if self.layout: im.paste(self.im, mask=Image.fromarray(np.isnan(seen)))              # roads end where they go over the top
        self.im = im

    def plant_trees(self):
        cfg, layout, im, props, r0, r1, f0, f1 = self.cfg, self.layout, self.im, self.props, self.r0, self.r1, self.f0, self.f1
        s, step, H, cut, thin, gone = self.s, self.step, self.H, self.cut, self.thin, self.gone
        woods, alpine, shade, seen, width, tall = self.woods, self.alpine, self.shade, self.seen, self.width, self.tall
        rnd = random.Random(7)
        gap, big = cfg.get("trees", (19, 1))
        gap *= .88
        painted, bare, pines, verge = cfg.get("painted"), cfg.get("bare"), self.pines, self.verge
        colors = (STROKES if cfg.get("strokes") else PAINTED) if painted else (GREEN if cfg.get("green") else BARE) if bare else None
        if cfg.get("paints"): colors = {k: (kind, *cfg["paints"].get(k, own)) for k, (kind, *own) in colors.items()}
        sprites = tree_sprites(13 * big, rnd, self.tone, colors=colors)
        rng = np.random.default_rng(7)
        stand, mix = (patches(rng, cut.shape, int(m * MS)) for m in (190, 70))
        def height(r, f):                            # as self.height, but quick for a single spot
            i, j = min(max((f - f0) / step, 0), H.shape[0] - 1.01), min(max((r - r0) / step, 0), H.shape[1] - 1.01)
            a, b = int(i), int(j); u, v = i - a, j - b
            return float(H[a, b])*(1-u)*(1-v) + float(H[a+1, b])*u*(1-v) + float(H[a, b+1])*(1-u)*v + float(H[a+1, b+1])*u*v
        h0, h1 = self.height(self.allr, self.allf).min(), self.height(self.allr, self.allf).max()
        low, high = cfg.get("evergreens", (.25, .75))        # share of evergreens at the base and at the top
        back = self.allf.max() + 60

        def spots():                                 # places for trees, far to near
            if self.even:                            # evenly over the picture
                y, px = -5.0, gap * s
                while y < tall + 20:
                    while props and props[0][0] > -y: props.pop(0)[1](im)
                    x = rnd.random() * px
                    while x < width:
                        a, c = x + rnd.uniform(-.4, .4) * px, y + rnd.uniform(-.45, .45) * px
                        i, j = min(tall - 1, max(0, int(c))), min(width - 1, max(0, int(a)))
                        x += px
                        if seen[i, j] == seen[i, j]: yield float(self.across[i, j]), float(seen[i, j]), a, c
                    y += px * .9
                return
            f = f1 - 5
            while f > f0:
                while props and props[0][0] > f: props.pop(0)[1](im)
                r = r0 + rnd.random() * 20
                while r < r1:
                    a, c = r + rnd.uniform(-8, 8), f + rnd.uniform(-9, 9)
                    r += gap
                    yield a, c, None, None
                f -= gap * 21 / 19

        front, few = cfg.get("front", 0) * self.detail if self.even else 0, cfg.get("glade", .45)
        def hides(x, y):                             # a tree this close in front of a run would stand in the way of it
            for up in (front / 2, front):
                row, col_ = min(tall - 1, max(0, int(y - up))), min(width - 1, max(0, int(x)))
                if seen[row, col_] != seen[row, col_]: continue
                i, j = int((seen[row, col_] - f0) * MS), int((self.across[row, col_] - r0) * MS)
                if 0 <= i < cut.shape[0] and 0 <= j < cut.shape[1] and cut[i, j]: return True

        lower, reach = cfg.get("frost_ridge", (0, 1)); top = self.crest() if lower else None     # frost comes lower down near the ridge
        short = next(k for k in ("snowy", "cold", "fir") if (k, 1) in sprites)               # the evergreens near a summit, in whichever paints
        rime = random.Random(5)
        if alpine is not None: clump = patches(np.random.default_rng(5), cut.shape, int(30 * MS)) * .6 + patches(np.random.default_rng(6), cut.shape, int(75 * MS)) * .4
        def scrub_tree(a, c, x, y):                  # a few short, squat trees white with frost, closer together than in the woods
            for _ in range(4):
                u, v = x + rime.uniform(-.7, .7) * gap * s, y + rime.uniform(-.7, .7) * gap * s
                row, col_ = min(tall - 1, max(0, int(v))), min(width - 1, max(0, int(u)))
                if seen[row, col_] != seen[row, col_]: continue
                i, j = int((seen[row, col_] - f0) * MS), int((self.across[row, col_] - r0) * MS)
                if not (0 <= i < cut.shape[0] and 0 <= j < cut.shape[1]) or cut[i, j] or gone[i, j] or verge[row, col_]: continue
                if rime.random() > woods[i, j] * (1 + float(alpine[i, j]) * (min(1.5, max(.12, 3.4 * clump[i, j] - .75)) - 1)): continue
                tree, fx, fy = rime.choice(sprites[short, rime.randrange(1, 4)]); e = float(alpine[i, j])
                k = (1 - .68 * e) * rime.uniform(.8, 1.2); w_ = k * (1 + .45 * e)
                tree = tree.resize((max(2, round(tree.width * w_)), max(2, round(tree.height * k))), Image.LANCZOS)
                white = Image.new("RGBA", tree.size, (214, 218, 226, 255)); white.putalpha(tree.getchannel("A"))
                tree = Image.blend(tree, white, e * e * rime.uniform(.12, .46))
                buried = cfg.get("buried", 0) * e * max(0, 1 - float(woods[i, j]) / .6)       # snow fills in where trees are sparse, up to the tips
                if buried > .1:
                    keep = max(3, round(tree.height * (1 - buried * rime.uniform(.75, 1.1))))
                    fy -= (tree.height - keep) / k; tree = tree.crop((0, 0, tree.width, keep))
                im.paste(tree, (round(u - fx * w_), round(v - fy * k)), tree)

        hazy, dimmed = cfg.get("behind") and self.part != "inset", {}
        for a, c, x, y in spots():
            i, j = int((c - f0) * MS), int((a - r0) * MS)
            if alpine is not None and x is not None and 0 <= i < cut.shape[0] and 0 <= j < cut.shape[1] and alpine[i, j] > .25:
                scrub_tree(a, c, x, y); continue
            if not (0 <= i < cut.shape[0] and 0 <= j < cut.shape[1]) or cut[i, j]: continue
            if x is None: x, y = map(float, self.screen(a, c))
            if verge[min(tall - 1, max(0, int(y))), min(width - 1, max(0, int(x)))]: continue
            if front and hides(x, y): continue
            if rnd.random() > woods[i, j] * (few if self.open_[i, j] else .45 if thin[i, j] else 1): continue
            sh = float(shade[min(int((c-f0)/step), H.shape[0]-1), min(int((a-r0)/step), H.shape[1]-1)])
            up_hill = min(1, max(0, (height(a, c) - h0) / (h1 - h0)))
            z = stand[i, j] * .7 + mix[i, j] * .3 + rnd.uniform(-.16, .16)      # same kinds grow together
            if rnd.random() < (c - back) / 260 and not self.even: kind = "far"
            elif up_hill > cfg.get("firs", 2) or mix[i, j] * .6 + rnd.random() * .4 < low + (high - low) * up_hill: kind = "fir"
            else: kind = "slim" if z < .52 else "olive" if z < .80 else "brown"
            if pines is not None and rnd.random() < .85 * pines[i, j]: kind = "fir"
            if painted:                              # rust below, then mauve, then frost, with uneven edges; only rust on hills in front of the base
                up = up_hill * (c > self.allf.min() - 60) + (stand[i, j] - .5) * .3 + (mix[i, j] - .5) * .2 + rnd.uniform(-.15, .15)
                band = 0 if up < painted[0] else 1 if up < painted[1] else 2
                if kind in ("fir", "far"): kind = "cold" if band == 2 else "pine"
                else: kind = (("rust", "gold"), ("mauve", "plum"), ("frost", "ice"))[band][int(mix[i, j] * .5 + rnd.random() * .5 > .5)]
            if bare:                                 # no leaves; frost begins at one height and covers all by another, with uneven edges
                cold = up_hill
                if lower: cold += lower * min(1, max(0, 1 - (float(top[min(int((a - r0) / step), len(top) - 1)]) - c) / reach))
                white = cold + (stand[i, j] - .5) * .2 + rnd.uniform(-.06, .06) > bare[0] + (bare[1] - bare[0]) * rnd.random()
                if kind in ("fir", "far"): kind = "snowy" if white else "pine"
                else: kind = "rime" if white else "tan" if z + rnd.uniform(-.25, .25) < .52 else "slate" if rnd.random() < .5 else "umber"
            n = min(3, max(0, int(sh * 2.6 + rnd.uniform(0, 1.4))))
            sprite, fx, fy = rnd.choice(sprites[kind, n])
            if hazy and (dim := round(float(self.past_ridge(a, c)) * 20) / 20):
                if (id(sprite), dim) not in dimmed:
                    air = Image.new("RGBA", sprite.size, (*HAZE, 255)); air.putalpha(sprite.getchannel("A")); dimmed[id(sprite), dim] = Image.blend(sprite, air, dim)
                sprite = dimmed[id(sprite), dim]
            if not gone[i, j]: im.paste(sprite, (round(x) - fx, round(y) - fy), sprite)

    def off_runs(self, lat, lon):                # metres from there to the nearest of these runs
        at = np.array(self.ground(lat, lon)); skip = self.cfg["inset"].get("also", ()) if self.part == "main" else ()       # photos of those go in the inset
        return min(np.hypot(*(np.c_[finer(*self.ground(la, lo), 5)] - at).T).min() for t in self.trails.values() if t["name"] not in skip for _, la, lo in t["parts"])

    def guessing(self, photos=None, main=None):   # for Ski-o-Guessr: where its photos were taken, and the real place behind each spot on the map
        file = ROOT / "tools" / "views" / f"{self.mid}.json"
        if not file.exists(): return {}
        photos = photos if main else json.loads(file.read_text("utf8"))
        there = []                               # those in the inset
        if self.inset: there = [v for v in photos if self.inset.off_runs(v["lat"], v["lon"]) < self.off_runs(v["lat"], v["lon"])]
        photos = [v for v in photos if v not in there]
        main = main or self                      # one measure of the ground for both, so distances are right from one to the other
        layout, seen = self.layout, self.seen
        across = self.across if layout else np.repeat((self.r0 + np.arange(self.width) / self.s)[None], self.tall, 0)
        def behind(x, y):                        # the ground at a pixel, in metres
            i, j = np.clip(np.rint(y), 0, self.tall - 1).astype(int), np.clip(np.rint(x), 0, self.width - 1).astype(int)
            return across[i, j], seen[i, j]
        gap = 40 if main is self else round(20 * self.detail)
        x, y = map(np.ravel, np.meshgrid(np.arange(0, self.width + gap, gap, float), np.arange(0, self.tall + gap, gap, float)))
        r, f = behind(x, y)
        if self.pulls:                           # runs beside a lift were moved over to it: undo that
            land = ~np.isnan(f); u, v = x[land], y[land]
            for _ in range(4):
                a, c = behind(u, v); ok = ~np.isnan(c)
                moved, plain = np.array(self.place(a[ok], c[ok])), np.array(self.screen(a[ok], c[ok]))
                u[ok], v[ok] = x[land][ok] - (moved - plain)[0], y[land][ok] - (moved - plain)[1]
            a, c = behind(u, v); ok = ~np.isnan(c); at = np.flatnonzero(land)[ok]
            r[at], f[at] = a[ok], c[ok]
        wide = int(self.width // gap + (self.width % gap > 0) + 1)
        def found(x, y):                         # the ground the game finds there, from the four grid points around it
            i, j = int(x // gap), int(y // gap); u, v = x / gap - i, y / gap - j
            p = np.array([j * wide + i, j * wide + i + 1, (j + 1) * wide + i, (j + 1) * wide + i + 1])
            w = np.array([(1 - u) * (1 - v), u * (1 - v), (1 - u) * v, u * v]) * ~np.isnan(f[p])
            return (np.nan_to_num(r[p]) @ w / w.sum(), np.nan_to_num(f[p]) @ w / w.sum()) if w.sum() else (np.inf, np.inf)
        views, hidden = [], 0
        for v in photos:
            a, c = self.ground(np.array([v["lat"]]), np.array([v["lon"]])); px, py = self.place(a, c)
            g = found(px[0], py[0])
            if math.hypot(g[0] - a[0], g[1] - c[0]) > 60: hidden += 1; continue      # behind a ridge: the right spot would score badly
            views.append({"pano": v["pano"], "near": [v["lat"], v["lon"]], "heading": v["heading"],
                          "at": [round(float(px[0]), 1), round(float(py[0]), 1)], "ground": [round(float(q)) for q in main.ground(v["lat"], v["lon"])],
                          **({"named": True} if v.get("named") else {})})
        print(f"photos: {len(views)}" + (f", left out {hidden} behind a ridge" if hidden else "") + (" in the inset" if main is not self else ""))
        if main is not self: r, f = main.ground(*self.unground(r, f))
        if self.inset:
            inner = self.inset.guessing(there, self); self.inset.behind = inner["ground"]; del self.inset.behind["size"]
            self.inset.behind["gap"] /= self.inset.detail
            views += [{**v, "at": self.inset.boxed(*v["at"])} for v in inner["views"]]
        return {"views": views, "ground": {"gap": gap, "wide": wide,
                "across": [None if np.isnan(d) else round(float(a)) for a, d in zip(r, f)],
                "away": [None if np.isnan(d) else round(float(d)) for d in f],
                "size": round(math.hypot(np.ptp(self.allr), np.ptp(self.allf)))}}

    def boxed(self, x, y):                       # a spot in the inset, where it is in the whole picture
        return [round(self.box[0] + x / self.detail, 1), round(self.box[1] + y / self.detail, 1)]

    def sees(self, r, f):                        # which of these spots on a lift aren't behind a ridge here
        x, y = self.screen(r, f); high = int(8 * self.rise * self.s)      # its cable hangs about 8 m above the ground
        def near(x, y, f):                       # how close the ground in the picture there is to the real spot
            if not (0 <= x < self.width - 1 and 0 <= y < self.tall - 1): return False
            far = abs(self.seen[max(0, int(y) - high):int(y) + 4, round(x)] - f)
            return bool((np.nan_to_num(far, nan=np.inf) < 25).any())
        return np.array([near(float(a), float(b), c) for a, b, c in zip(x, y, f)])

    def cut_strip(self, d, r, f, deep):          # the strip without trees under a lift; `deep`: this much wider in front, where trees would hide it
        for near in range(0, deep + 1, 9):
            d.line(self.on_mask(r, f - near), fill=255, width=int(24 * MS))

    def over_ridge(self, start, way, seen, f, over):   # a lift's line from its end in sight: straight to the ridge (at least `seen` long), then a short piece down along its outline
        size = math.hypot(*way) or 1; far = np.linspace(0, size + 3 * over, 120); p = start + far[:, None] * way / size; y = p[:, 1].copy()
        for j, x in enumerate(p[:, 0]):
            if not 0 <= x < self.width - 1: continue
            top = np.flatnonzero(np.nan_to_num(self.seen[:, round(x)], nan=np.inf) < f + 300)      # this ridge, not a hill behind it
            if len(top): y[j] = max(y[j], top[0] - 3 * self.detail)
        bent = np.flatnonzero((y > p[:, 1] + 1) & (far >= max(seen, over / 2)))
        if not len(bent): return np.array([start, start + way])
        i = bent[0]; j = min(len(y) - 1, np.searchsorted(far, far[i] + over)); turn = np.array([p[i, 0], y[i]]); tail = np.array([p[j, 0], y[j]]) - turn
        return np.array([start, turn, turn + tail * over / (math.hypot(*tail) or 1)])

    def lifts_from_beyond(self):   # the other view's lifts are drawn here too, as far as they can be seen, which shows how the two fit together
        guests, k, cut = [], self.detail, Image.fromarray(self.cut)
        draw = ImageDraw.Draw(cut)
        fade = 34 if self.part == "inset" else 55; over, off = fade * k, 24 * k               # how far one goes on past the ridge, fading out, so it doesn't look cut off; how straight it's drawn
        for name, kind, la, lo in self.beyond:
            if kind == "magic_carpet": continue
            r, f = map(np.asarray, finer(*self.ground(la, lo), 20)); on, last = self.sees(r, f), len(r) - 1
            top_only = self.part == "inset" and name in self.cfg["inset"].get("tops", ())
            edge, far = np.flatnonzero(np.diff(np.concatenate([[0], on, [0]]))), np.array(self.screen(r, f)).T
            for a, b in zip(edge[::2], edge[1::2] - 1):
                ends = a == 0, b == last
                if not any(ends): continue       # a loose stretch in the middle doesn't help
                def onward(i, to):               # on from the edge of what's in sight, the way the lift goes
                    way = far[min(last, max(0, to))] - far[i]
                    return far[i] + way * over / (math.hypot(*way) or 1)
                def runs_out(i): return not (0 <= far[i][0] <= self.width and 0 <= far[i][1] <= self.tall)      # at the side of the picture, not a ridge
                out, reach = (runs_out(max(0, a - 1)), runs_out(min(last, b + 1))), max(4, last // 5)
                before, after = [not (e or o) for e, o in zip(ends, out)]
                line = np.array([*([onward(a, a - reach)] if before else []), *far[a:b+1], *([onward(b, b + reach)] if after else [])])
                if before or after:
                    i, to, way = (a, min(last, a + reach), line[-1] - line[0]) if ends[0] else (b, max(0, b - reach), line[0] - line[-1])
                    seen = math.hypot(*(far[b] - far[a]))
                    if self.part == "inset":     # aimed as the lift really runs: extra height in the view would turn it
                        level = far + np.c_[0 * r, self.height(r, f) * (self.rise - math.sqrt(1 - self.forward ** 2)) * self.s]
                        way = level[to] - level[i]; way *= (seen + over) / (math.hypot(*way) or 1); seen = 0
                    line = self.over_ridge(far[i], way, seen, f[i], over)
                    if top_only: line = np.array([far[i], far[i] + way * k / (math.hypot(*way) or 1)])      # just its end
                    line = line[::1 if ends[0] else -1]
                    x, y = line.T
                else: x, y = line[straight(*line.T, off)].T
                u = np.concatenate([[0], np.cumsum(np.hypot(np.diff(x), np.diff(y)))]); v = np.linspace(over * before * .3, u[-1] - over * after * .3, 60)       # to where it has almost faded
                if v[-1] > v[0]:
                    for low in np.arange(0, 21, 4) * k:      # and in front, as far as a tree there would reach up to it
                        self.cut_strip(draw, *self.ground_at(np.interp(v, u, x), np.minimum(np.interp(v, u, y) + low, self.tall - 1), np.linspace(f[a], f[b], 60)), 0)
                if self.cfg.get("village"):      # its towers and terminals, as far as it's in sight
                    g = np.concatenate([[0], np.cumsum(np.hypot(np.diff(r), np.diff(f)))]); r1, f1 = self.ground(la, lo)
                    at = np.concatenate([[0], np.cumsum(np.hypot(np.diff(r1), np.diff(f1)))]) * g[-1] / max(1e-9, np.hypot(np.diff(r1), np.diff(f1)).sum())
                    at = at[(at >= g[a] - 1) & (at <= g[b] + 1)]
                    if len(at):
                        w = np.interp(at, [g[a], max(g[b], g[a] + 1)], [over * before, u[-1] - over * after])
                        self.equip(kind, np.interp(w, u, x), np.interp(w, u, y), np.interp(at, g, f), not ends[0], not ends[1])
                    for i, n, e in ((0, 1, ends[0]), (-1, -2, ends[1])):
                        if not e: continue
                        size, style = self.terminal(name, kind); end = name, x[i], y[i], (x[n] - x[i], y[n] - y[i]), size, style, f[i]
                        if not any(e[5] == "hall" and self.shares(e, end) for e in self.ends): self.stand_terminal(*end[1:])
                        self.clear(np.array([r[i] - 14, r[i] + 14]), np.array([f[i], f[i]]), 24, draw=draw)
                if top_only: x, y = (x[0] + [0, k], y[[0, 0]]) if ends[0] else (x[-1] - [k, 0], y[[-1, -1]])        # level, and so is its name
                guests.append((name, [0 if e else 1 if o else fade for e, o in zip(ends, out)], list(zip(x, y)), [(la[i], lo[i]) for i, e in zip((0, -1), ends) if e]))
        self.cut = np.asarray(cut); self.props.sort(key=lambda p: -p[0])
        return guests

    def shared_lifts(self):                      # those, for the game, and the stretch of ridge they share
        rounded = lambda x, y: [round(float(x), 1), round(float(y), 1)]
        pieces = [{"name": name, "fade": fade, "pts": [(rounded if view is self else view.boxed)(float(x), float(y)) for x, y in pts]}
                  for view in (self.inset, self) for name, fade, pts, _ in view.guests]
        shared = self.cfg["inset"].get("ridge") or [spot for view in (self.inset, self) for *_, ends in view.guests for spot in ends]
        spots = [rounded(*self.screen(*self.ground(*spot))) for spot in shared]
        print("lifts in both views:", ", ".join(dict.fromkeys(p["name"] for p in pieces)) or "none")
        return pieces, [min(spots), max(spots)] if spots else None

    def lines(self, fine):   # the trails and lifts to click, for the game
        cfg, trails, lifts, layout, width, tall = self.cfg, self.trails, self.lifts, self.layout, self.width, self.tall
        def own(t, lv):                          # a piece's rating, if it's drawn in its own
            mixed = cfg.get("mixed")
            return lv and lv != t["level"] and (mixed is True or bool(mixed) and t["name"] in mixed)
        def poly(la, lo, name=""):
            r, f = finer(*self.ground(la, lo), 30); x, y = self.place(r, f); y = y + self.aside(name, r, f)      # extra points so lines follow the terrain
            return [[round(float(a), 1), round(float(c), 1)] for a, c in zip(x, y)]
        def turned(la, lo, turns):             # a lift's line, turning only at the given places
            x, y = self.place(*self.ground(*np.array([(la[0], lo[0]), *turns, (la[-1], lo[-1])]).T))
            return [[round(float(a), 1), round(float(c), 1)] for a, c in zip(x, y)]

        out = {"trails": [{"name": t["name"], "level": t["level"], "glade": t["glade"],
                           "length": round(t["length"]),          # metres on the ground
                           **({"steep": steepness(t["parts"], fine)} if t["name"] else {}),       # for the steepest trails game
                           **({"slide": True} if t["slide"] else {}),
                           **({"estimated": True} if t["estimated"] else {}),
                           "parts": [{"area": bool(a), "pts": poly(la, lo, t["name"]),
                                      **({"level": lv} if own(t, lv) else {})}
                                     for (a, la, lo), lv in zip(t["parts"], t["part_levels"])]}
                          for t in trails.values()],
               "lifts": [{"name": n, "pts": [[round(float(a), 1), round(float(c), 1)] for a, c in zip(*self.cable(*self.ground(la, lo), n))]
                          if layout or self.part == "inset" else turned(la, lo, cfg["lift_turns"][n]) if n in cfg.get("lift_turns", {}) else poly(la, lo)}
                         for n, kind, la, lo in lifts if kind != "magic_carpet"]}
        going = {rec["name"] for rec, *_ in self.onward}
        lost = {t["name"] or "(no name)" for t in out["trails"] if t["name"] not in going for p in t["parts"] for x, y in p["pts"]
                if not (20 < x < width - 20 and 20 < y < tall - 20)}
        if lost: print("trails that run off the picture:", ", ".join(sorted(lost)))
        self.check_ends(out)
        if self.part == "inset":
            for p in [p for t in out["trails"] for p in t["parts"]] + out["lifts"]: p["pts"] = [self.boxed(*q) for q in p["pts"]]
        return out

    def check_ends(self, out):   # every trail should lead to the border, the skyline, a lift, open snow, a glade or another trail that does, with no woods in the way
        k, tall, width = self.detail, self.tall, self.width; close, reach = 8 * k, 150 * k
        lines, ends, allowed, known = [], [], set(map(str, self.cfg.get("stops", ()))), set()      # known: the pieces that really end there
        for t, own in zip(out["trails"], self.trails.values()):
            for p, (area, la, lo), key in zip(t["parts"], own["parts"], own["part_keys"]):
                q = np.array(p["pts"], float)
                if len(q) < 2: continue
                n = len(lines); lines.append((q, t["name"], p["area"]))
                if t["name"] in allowed or key.split("/")[0] in allowed: known.add(n)
                if not p["area"]: ends += [(n, q[i], (float(la[i]), float(lo[i]))) for i in (0, -1)]
        trails = len(lines)
        # only where a lift can be boarded or left: one passing overhead leads nowhere
        stops = [l["pts"][i] for l in out["lifts"] for i in (0, -1)] + [g[2][i] for g in self.guests for i in (0, -1) if g[1][i] == 0]
        lines += [(np.array([p, p], float), "", False) for p in stops]
        def nearest(at, q):
            a, v = q[:-1], np.diff(q, axis=0); t = np.clip(((at - a) * v).sum(1) / np.maximum((v * v).sum(1), 1e-9), 0, 1)
            spots = a + t[:, None] * v; far = np.hypot(*(spots - at).T); i = far.argmin(); return far[i], spots[i]
        def woods(a, b):                         # how much of the way between two spots trees cover
            u = np.linspace(0, 1, max(8, int(math.hypot(*(b - a))))); x, y = (a + (b - a) * u[:, None]).T
            return self.wooded[y.astype(int).clip(0, tall - 1), x.astype(int).clip(0, width - 1)].mean()
        def way_out(at):                         # the border or the skyline
            x, y = at
            if min(x, y, width - x, tall - y) < 12 * k: return True
            j = int(min(x, width - 1)); column = self.seen[max(0, int(y - 14 * k)):int(y) + 1, j]
            return bool(np.isnan(column).any() or (-np.diff(column) > 100).any())       # sky, or ground far behind a ridge
        def open_snow(at):                       # hardly any trees around it
            x, y = map(int, at); r = int(18 * k); return self.wooded[max(0, y - r):y + r, max(0, x - r):x + r].mean() < .35
        def in_glade(n, spot):                   # a glade's own end, or one inside another
            (i, j), = self.on_mask(*(np.atleast_1d(v) for v in self.ground(*spot))); high, wide = self.thin.shape
            return lines[n][1] in glades or 0 <= i < wide and 0 <= j < high and self.thin[int(j), int(i)] > 0
        glades = {t["name"] for t in out["trails"] if t["glade"] and t["name"]}
        links, good, stuck = [[] for _ in lines], set(range(trails, len(lines))), []
        for n, at, spot in ends:
            near = sorted((nearest(at, q)[0], m) for m, (q, _, area) in enumerate(lines) if m != n and not area)       # an area's edge isn't drawn
            to = [m for far, m in near if far < (close if m < trails else 4 * close) or far < reach and woods(at, nearest(at, lines[m][0])[1]) < .4]
            for m in to: links[n].append(m); links[m].append(n)
            if way_out(at) or open_snow(at) or in_glade(n, spot): good.add(n)
            elif not to: stuck.append((n, spot))
        todo = list(good)
        while todo:
            for m in links[todo.pop()]:
                if m not in good: good.add(m); todo.append(m)
        said = {}
        for n, spot in stuck:
            if n not in known: said.setdefault(lines[n][1], []).append(("stops in the woods", spot))
        for n, at, spot in ends:
            if n not in good and n not in known and (n, spot) not in stuck: said.setdefault(lines[n][1], []).append(("leads nowhere", spot))
        for name, what in said.items():
            for why, (la, lo) in what:
                here = np.array([la * self.ky, lo * self.kx]); shown = {t["name"] for t in self.trails.values()}
                joins = {t["name"] for t in self.others.values() if t["name"] and t["name"] not in shown
                         for _, a, o in t["parts"] if len(a) > 1 and nearest(here, np.c_[a * self.ky, o * self.kx])[0] < 15}
                print(f"check: {name or '(no name)'} {why} at {la:.5f}, {lo:.5f}" + (f"; joins {', '.join(sorted(joins))}, only in the other view" if joins else ""))

    def save_trails(self):
        cfg, fine = self.cfg, Laser(Dem(FINE))
        drawn = self.lines(fine)
        out = {"id": self.mid, "name": cfg["name"], "place": cfg["place"], "image": f"maps/{self.mid}.webp",
               "width": self.width, "height": self.tall, "extras": cfg.get("extras", "glades"), **drawn, **self.guessing()}
        if self.inset:
            twice = {t["name"]: t for t in out["trails"] if t["name"]}
            for t in (inner := self.inset.lines(fine))["trails"]:
                if t["name"] not in twice: out["trails"].append(t); continue
                has = twice[t["name"]]; has["parts"] += t["parts"]                 # one trail, seen in both views
                has["length"], has["steep"] = max(has["length"], t["length"]), max(has["steep"], t["steep"], key=lambda s: s or 0)
            out["lifts"] += inner["lifts"]
            pieces, spots = self.shared_lifts(); out["lifts"] += pieces
            out["inset"] = {"title": cfg["inset"]["title"], "image": f"maps/{self.inset.file}.webp", "box": self.inset.box, **({"ridge": spots} if spots and cfg["inset"].get("beam", True) else {}),
                            **({"ground": self.inset.behind} if "views" in out else {})}
        if fine.missing: print("no laser heights for some trails: their steepness comes from the elevation tiles")
        js = "(window.TRAIL_MAPS = window.TRAIL_MAPS || []).push(" + json.dumps(out, separators=(",", ":")) + ");\n"
        (ROOT / "maps" / f"{self.mid}.js").write_text(js, "utf8")
        named = [t for t in out["trails"] if t["name"]]
        print(self.mid, self.width, self.tall, "named", len(named), "glades", sum(t["glade"] for t in named), "js", len(js))
        profiles.save(self.mid, [self, self.inset] if self.inset else [self], out["trails"])       # the heights along each trail


if __name__ == "__main__":
    Build(sys.argv[1] if len(sys.argv) > 1 else "gore").run(); stats.save()
