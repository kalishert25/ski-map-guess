"""Downloads: trails, lifts and buildings from OpenStreetMap, and ground heights. All kept in tools/cache."""
import io, json, math, time, urllib.error, urllib.parse, urllib.request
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


class Laser:
    """Ground heights measured by laser, about every 2 m, for how steep the trails are. The elevation tiles smooth short headwalls
    away. The USGS covers most of the United States, and north of 49 degrees Natural Resources Canada covers much of Canada
    (HRDEM); anywhere else, the heights come from `other`."""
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

    def canada(self, i, j):                      # a tile from Canada's laser heights, which come in blocks of big-endian numbers that Pillow misreads
        side, edge = self.SIDE, self.EDGE
        box = ",".join(f"{v:.5f}" for v in (i * side - edge, j * side - edge, (i+1) * side + edge, (j+1) * side + edge))
        req = urllib.request.Request("https://datacube.services.geo.ca/wrapper/ogc/elevation-hrdem-mosaic?service=WCS&version=1.1.1&request=GetCoverage"
                                     f"&identifier=dtm&format=image/geotiff&boundingbox={box},urn:ogc:def:crs:EPSG::4326", headers=UA)
        data = urllib.request.urlopen(req, timeout=60).read(); im = Image.open(io.BytesIO(data)); t = im.tag_v2
        kind, (w, h) = (">f4" if data[:2] == b"MM" else "<f4"), im.size; wide, tall = t.get(322, w), t.get(323, h); across = -(-w // wide)
        a = np.full((-(-h // tall) * tall, across * wide), np.nan, "f4")
        for k, (at, size) in enumerate(zip(t.get(324) or t[273], t.get(325) or t[279])):
            y, x = k // across * tall, k % across * wide; block = np.frombuffer(data, kind, size // 4, at).reshape(-1, wide); a[y:y+len(block), x:x+wide] = block
        a = a[:h, :w]; a[~(a > -1000)] = np.nan
        return Image.fromarray(a).resize((self.PX, self.PX), Image.BILINEAR)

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
