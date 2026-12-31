"""Downloads: trails, lifts and buildings from OpenStreetMap, and ground heights. All kept in tools/cache."""
import io, json, math, struct, time, urllib.error, urllib.parse, urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import numpy as np
from PIL import Image
from mountains import MOUNTAINS


ROOT = Path(__file__).resolve().parent.parent
CACHE = ROOT / "tools" / "cache"
UA = {"User-Agent": "trail-game/1.0"}
Z = 13                                           # zoom of the elevation tiles
FINE = 15                                        # elevation tiles 4x as detailed, for how steep trails are where there's no laser data


def fetch(url, path, data=None):
    if not path.exists():
        req = urllib.request.Request(url, data=data, headers=UA)
        path.write_bytes(urllib.request.urlopen(req, timeout=120).read())
    return path


def load_osm(mid, bbox):
    b = ",".join(map(str, bbox))
    parks = f'way["piste:type"="snow_park"]({b});' if MOUNTAINS[mid].get("parks") else ""
    q = f'[out:json][timeout:90];(way["piste:type"="downhill"]({b});{parks}way["aerialway"]({b}););out geom;'
    p = fetch("https://overpass-api.de/api/interpreter", CACHE / f"{mid}.osm.json",
              urllib.parse.urlencode({"data": q}).encode())
    return [e for e in json.loads(p.read_text("utf8"))["elements"] if e["type"] == "way"]


def load_scene(mid, bbox):
    """Buildings, roads, parking, ponds and lift towers, for mountains with "village" set."""
    b = ",".join(map(str, bbox))
    q = "".join(f'way["{k}"{v}]({b});' for k, v in (("building", ""), ("highway", ""), ("amenity", '="parking"'),
                                                   ("natural", '="water"'), ("leisure", '="golf_course"')))
    q = f'[out:json][timeout:90];({q}node["aerialway"="pylon"]({b}););out geom;'
    p = fetch("https://overpass-api.de/api/interpreter", CACHE / f"{mid}.scene.json",
              urllib.parse.urlencode({"data": q}).encode())
    return json.loads(p.read_text("utf8"))["elements"]


def missing_links(scene, is_road):
    """The parts of tracks and driveways, not drawn otherwise, that join roads with no other connection."""
    ways = [e for e in scene if e["type"] == "way" and "highway" in e.get("tags", {})]
    up = {}
    def group(p):
        while up[p] != p: p = up[p]
        return p
    def join(points):
        for p in points: up.setdefault(p, p)
        for p in points: up[group(p)] = group(points[0])
    line = lambda e: [(p["lat"], p["lon"]) for p in e["geometry"]]
    for e in ways:
        if is_road(e["tags"]): join(line(e))
    roads, links = set(up), []
    for e in sorted(ways, key=lambda e: np.hypot(*np.diff(line(e), axis=0).T).sum()):       # the shortest way round first
        if is_road(e["tags"]) or e["tags"]["highway"] not in ("track", "service"): continue
        on = [k for k, p in enumerate(line(e)) if p in roads]
        if len({group(line(e)[k]) for k in on}) > 1:
            join([line(e)[k] for k in on])
            links.append({"type": "way", "tags": {"highway": "service"}, "geometry": e["geometry"][on[0]:on[-1] + 1]})
    return links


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


def tile_xy(lat, lon, zoom=Z):
    n = 2 ** zoom
    return ((lon + 180) / 360 * n,
            (1 - np.arcsinh(np.tan(np.radians(lat))) / math.pi) / 2 * n)


class Dem:
    def __init__(self, zoom=Z):
        self.tiles, self.zoom = {}, zoom          # tiles at different zooms never share a file name, since their numbers differ

    def tile(self, x, y):
        if (x, y) not in self.tiles:
            p = fetch(f"https://s3.amazonaws.com/elevation-tiles-prod/terrarium/{self.zoom}/{x}/{y}.png",
                      CACHE / f"{x}-{y}.png")
            a = np.asarray(Image.open(p).convert("RGB")).astype(float)
            self.tiles[x, y] = a[..., 0] * 256 + a[..., 1] + a[..., 2] / 256 - 32768
        return self.tiles[x, y]

    def at(self, lat, lon):
        fx, fy = tile_xy(np.asarray(lat, float), np.asarray(lon, float), self.zoom)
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


class Taller:
    """Heights drawn larger than life, for a low hill whose shape hardly shows: `times` as far above or below `foot` metres as they
    are. Only the picture uses it. Steepness, profiles and distances are read from the real ground."""
    def __init__(self, dem, times, foot): self.dem, self.times, self.foot = dem, times, foot
    def at(self, lat, lon): return self.foot + (self.dem.at(lat, lon) - self.foot) * self.times


class Mosaic:
    """Canada's laser heights (HRDEM), 2 m a pixel, read straight from its open files: huge TIFFs of 500 km a side, cut into small
    blocks that can be fetched one by one. Their map projection is Canada Atlas Lambert (EPSG:3979)."""
    SIDE, PX = 512, 2.0                          # pixels a block, metres a pixel

    def __init__(self): self.files, self.blocks = [], {}

    @staticmethod
    def get(url, start=None, size=None):
        head = {**UA, **({"Range": f"bytes={start}-{start + size - 1}"} if size else {})}
        return urllib.request.urlopen(urllib.request.Request(url, headers=head), timeout=60).read()

    @staticmethod
    def project(lat, lon):                       # Lambert conformal conic, with parallels at 49 and 77 degrees, from 49 N, 95 W
        e = math.sqrt(.00669438002290); a = 6378137.0
        def t(p): return np.tan(math.pi / 4 - p / 2) / ((1 - e * np.sin(p)) / (1 + e * np.sin(p))) ** (e / 2)
        def m(p): return math.cos(p) / math.sqrt(1 - (e * math.sin(p)) ** 2)
        p1, p2 = math.radians(49), math.radians(77); n = (math.log(m(p1)) - math.log(m(p2))) / (math.log(t(p1)) - math.log(t(p2)))
        k = a * m(p1) / (n * t(p1) ** n); turn = n * np.radians(lon + 95); r = k * t(np.radians(lat)) ** n
        return r * np.sin(turn), k * t(p1) ** n - r * np.cos(turn)

    def open(self, lat, lon):                    # the files around there: for each, where it starts, and where in it each block is
        box = f"{lon - .01:.4f},{lat - .01:.4f},{lon + .01:.4f},{lat + .01:.4f}"
        for one in json.loads(self.get(f"https://datacube.services.geo.ca/stac/api/collections/hrdem-mosaic-2m/items?bbox={box}&limit=9"))["features"]:
            url = one["assets"]["dtm"]["href"]
            if any(url == f["url"] for f in self.files): continue
            head = self.get(url, 0, 4096); at, = struct.unpack("<Q", head[8:16]); tags = {}
            for k in range(struct.unpack("<Q", head[at:at+8])[0]):
                tag, kind, count, value = struct.unpack("<HHQQ", head[at+8+20*k:at+28+20*k]); tags[tag] = count, value
            east, north = struct.unpack("<2d", head[tags[33922][1]+24:tags[33922][1]+40])
            (n, starts), (_, sizes) = tags[324], tags[325]; table = self.get(url, starts, 8 * n), self.get(url, sizes, 4 * n)
            self.files.append({"url": url, "east": east, "north": north, "wide": tags[256][1], "tall": tags[257][1],
                               "starts": np.frombuffer(table[0], "<u8"), "sizes": np.frombuffer(table[1], "<u4")})

    def block(self, f, row, col):
        key = f["url"], row, col
        if key not in self.blocks:
            n = self.SIDE; k = row * -(-f["wide"] // n) + col; size = int(f["sizes"][k]); a = np.full((n, n), np.nan, "f4")
            if size:                             # wrapped up as a small TIFF of its own, which Pillow can unpack
                tags = [(256, 4, n), (257, 4, n), (258, 3, 32), (259, 3, 5), (262, 3, 1), (273, 4, 8 + 2 + 12 * 10 + 4), (277, 3, 1), (278, 4, n), (279, 4, size), (339, 3, 3)]
                head = b"II*\0" + struct.pack("<IH", 8, len(tags)) + b"".join(struct.pack("<HHII", t, kind, 1, v) for t, kind, v in tags) + b"\0" * 4
                a = np.array(Image.open(io.BytesIO(head + self.get(f["url"], int(f["starts"][k]), size)))); a[~(a > -1000)] = np.nan
            self.blocks[key] = a
        return self.blocks[key]

    def at(self, lat, lon):
        x, y = self.project(lat, lon); out = np.full(lat.shape, np.nan); n = self.SIDE
        self.open(float(lat.mean()), float(lon.mean()))
        for f in self.files:
            u, v = (x - f["east"]) / self.PX - .5, (f["north"] - y) / self.PX - .5; i, j = np.floor(v).astype(int), np.floor(u).astype(int)
            here = np.isnan(out) & (i >= 0) & (j >= 0) & (i < f["tall"] - 1) & (j < f["wide"] - 1)
            if not here.any(): continue
            i0, j0, i1, j1 = i[here].min() // n, j[here].min() // n, (i[here].max() + 1) // n, (j[here].max() + 1) // n
            with ThreadPoolExecutor(4) as pool: got = list(pool.map(lambda q: self.block(f, *q), [(a, b) for a in range(i0, i1 + 1) for b in range(j0, j1 + 1)]))
            wide = j1 - j0 + 1; m = np.vstack([np.hstack(got[k:k+wide]) for k in range(0, len(got), wide)])
            a, b, p, q = i[here] - i0 * n, j[here] - j0 * n, v[here] - i[here], u[here] - j[here]
            out[here] = m[a, b]*(1-p)*(1-q) + m[a+1, b]*p*(1-q) + m[a, b+1]*(1-p)*q + m[a+1, b+1]*p*q
        return out


class Laser:
    """Ground heights measured by laser, about every 2 m, for how steep the trails are. The elevation tiles smooth short headwalls
    away. The USGS covers most of the United States, and north of 49 degrees Natural Resources Canada covers much of Canada
    (HRDEM, see `Mosaic`); anywhere else, the heights come from `other`."""
    SIDE, PX, EDGE = .01, 512, .0001             # degrees a side, pixels a side, overlap

    def __init__(self, other): self.tiles, self.other, self.missing = {}, other, False

    def tile(self, i, j):
        if (i, j) not in self.tiles:
            p, side, edge = CACHE / f"laser_{i}_{j}.tif", self.SIDE, self.EDGE
            q = urllib.parse.urlencode({
                "bbox": ",".join(f"{v:.5f}" for v in (j * side - edge, i * side - edge, (j+1) * side + edge, (i+1) * side + edge)),
                "bboxSR": 4326, "imageSR": 4326, "size": f"{self.PX},{self.PX}", "format": "tiff", "pixelType": "F32",
                "interpolation": "RSP_BilinearInterpolation", "f": "image"})
            for again in range(5):               # the service is often busy
                if p.exists(): break
                try:
                    if i * side >= 49: self.canada(i, j).save(p); break
                    req = urllib.request.Request("https://elevation.nationalmap.gov/arcgis/rest/services/3DEPElevation/ImageServer/"
                                                 f"exportImage?{q}", headers=UA)
                    data = urllib.request.urlopen(req, timeout=60).read()
                    Image.open(io.BytesIO(data)).load()      # an error page isn't a picture
                    p.write_bytes(data)
                except OSError as e:
                    if again == 4: raise SystemExit(f"Couldn't download laser heights ({e}). Run this again later; what it has so far is kept.")
                    time.sleep(3 * (again + 1))
            a = np.asarray(Image.open(p)).astype(float)
            self.tiles[i, j] = np.where((a > -100) & (a < 9000), a, np.nan)
        return self.tiles[i, j]

    def canada(self, i, j):                      # a tile from Canada's laser heights
        side, edge, n = self.SIDE, self.EDGE, self.PX; step = (np.arange(n) + .5) / n * (side + 2 * edge) - edge
        lon, lat = np.meshgrid(j * side + step, (i + 1) * side - step)
        self.mosaic = getattr(self, "mosaic", None) or Mosaic()
        return Image.fromarray(self.mosaic.at(lat, lon).astype("f4"))

    def at(self, lat, lon):
        lat, lon = np.asarray(lat, float), np.asarray(lon, float)
        I, J = np.floor(lat / self.SIDE).astype(int), np.floor(lon / self.SIDE).astype(int)
        out = np.full(lat.size, np.nan); shape, lat, lon = lat.shape, lat.ravel(), lon.ravel()
        i0, j0, wide = I.min(), J.min(), J.max() - J.min() + 1
        which = ((I - i0) * wide + J - j0).ravel(); order = np.argsort(which, kind="stable")       # the spots, tile by tile
        groups = np.split(order, np.flatnonzero(np.diff(which[order])) + 1); px = self.PX / (self.SIDE + 2 * self.EDGE)
        tiles = [(int(which[on[0]] // wide + i0), int(which[on[0]] % wide + j0)) for on in groups]
        for spot in tiles: self.tile(*spot)      # any downloads, one at a time
        def read(on, spot):
            i, j = spot; a = self.tile(i, j)
            x, y = (lon[on] - j * self.SIDE + self.EDGE) * px - .5, ((i+1) * self.SIDE + self.EDGE - lat[on]) * px - .5
            x0, y0 = np.floor(x).astype(int), np.floor(y).astype(int); u, v = x - x0, y - y0
            out[on] = (a[y0, x0] * (1-u) * (1-v) + a[y0, x0+1] * u * (1-v) + a[y0+1, x0] * (1-u) * v + a[y0+1, x0+1] * u * v)
        if len(groups) < 5:
            for on, spot in zip(groups, tiles): read(on, spot)
        else:
            with ThreadPoolExecutor(4) as pool: list(pool.map(read, groups, tiles))
        if np.isnan(out).any(): self.missing = True; return self.other.at(lat, lon).reshape(shape)      # never mix the two along one trail
        return out.reshape(shape)
