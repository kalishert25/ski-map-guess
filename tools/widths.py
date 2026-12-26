"""How wide each trail is, point by point, measured from the gaps in the tree cover.

Used by build_map.py for mountains with "widths" set. The result is kept in tools/widths/<id>.json, where each piece of
trail lists points as [latitude, longitude, metres to the left, metres to the right], left and right as you move
through the list. Edit the numbers, or add and remove points, to change a trail: only pieces missing from the file are
measured, so edits stay. Delete a piece, or the file, to measure it again.

Tree heights: Meta and World Resources Institute, High Resolution Canopy Height Maps (CC BY 4.0), about 1 m a pixel.
"""
import json, math, struct, urllib.request, zlib
from concurrent.futures import ThreadPoolExecutor
import numpy as np
from PIL import Image

HEIGHTS = "https://dataforgood-fb-data.s3.amazonaws.com/forests/v1/alsgedi_global_v6_float/chm/{}.tif"
HEIGHTS2 = "https://dataforgood-fb-data.s3.amazonaws.com/forests/v2/global/dinov3_global_chm_v2_ml3/chm/{}.tif"
ZOOM, SIDE = 9, 65536          # one file per zoom 9 map tile, this many pixels a side
STEP, TREE, CLUMP = 10, 4, 5   # metres between points; metres tall that counts as trees; and how thick, to be an edge
LEAST, MOST, NEAR = 7, 60, 15  # metres each side: never less, never more; how far off its gap a trail may be traced
NONE = 10                      # each side, where the trees hide the trail


def pixel(lat, lon):
    n = 2 ** ZOOM * SIDE
    return (np.asarray(lon) + 180) / 360 * n, (1 - np.arcsinh(np.tan(np.radians(lat))) / math.pi) / 2 * n


def read(url, start, size):
    req = urllib.request.Request(url, headers={"User-Agent": "trail-game/1.0", "Range": f"bytes={start}-{start + size - 1}"})
    with urllib.request.urlopen(req, timeout=60) as r:
        if r.status != 206: raise SystemExit("tree heights: the server sent the whole file, not the part asked for")
        return r.read()


def rows(url, top, bottom, left, right):
    """Part of a BigTIFF that keeps each row as its own compressed strip, so only those rows are downloaded."""
    head = read(url, 0, 65536)
    if head[:4] != b"II\x2b\0": raise SystemExit("tree heights: not the kind of file expected")
    at = struct.unpack("<Q", head[8:16])[0]
    tags = {}
    for i in range(struct.unpack("<Q", head[at:at+8])[0]):
        tag, _, count, value = struct.unpack("<HHQQ", head[at+8+i*20:at+28+i*20]); tags[tag] = count, value
    if tags[278][1] & 0xffffffff != 1 or tags[273][0] != SIDE: raise SystemExit("tree heights: rows aren't stored one by one")
    where, size = (np.frombuffer(read(url, tags[t][1] + top * 8, (bottom - top) * 8), "<u8").astype(int) for t in (273, 279))
    first, last, chunk = int(where.min()), int((where + size).max()), 4_000_000
    with ThreadPoolExecutor(4) as pool:
        data = b"".join(pool.map(lambda a: read(url, a, min(chunk, last - a)), range(first, last, chunk)))
    return np.array([np.cumsum(np.frombuffer(zlib.decompress(data[a-first:a-first+n]), "u1"), dtype="u1")[left:right]
                     for a, n in zip(where, size)])


def version2(x0, y0, x1, y1):
    """The same pixels from version 2 of the heights: files half as wide, in compressed tiles of 512 pixels."""
    side, tile = SIDE // 2, 512
    whole, jobs = np.zeros((y1 - y0, x1 - x0), "u1"), []
    for ty in range(y0 // side, (y1 - 1) // side + 1):
        for tx in range(x0 // side, (x1 - 1) // side + 1):
            url = HEIGHTS2.format("".join(str((tx >> b & 1) + 2 * (ty >> b & 1)) for b in range(ZOOM, -1, -1)))
            head = read(url, 0, 65536)
            if head[:4] != b"II*\0": raise SystemExit("tree heights: not the kind of file expected")
            at, = struct.unpack("<I", head[4:8]); tags = {}
            for i in range(struct.unpack("<H", head[at:at+2])[0]):
                tag, _, count, value = struct.unpack("<HHII", head[at+2+i*12:at+14+i*12]); tags[tag] = count, value
            across = side // tile
            if tags[322][1] != tile or tags[324][0] != across ** 2: raise SystemExit("tree heights: not the tiles expected")
            where, size = (np.frombuffer(head[tags[t][1]:tags[t][1] + 4 * tags[t][0]], "<u4").astype(int) for t in (324, 325))
            for k in range(across ** 2):
                x, y = tx * side + k % across * tile, ty * side + k // across * tile
                if x < x1 and x + tile > x0 and y < y1 and y + tile > y0: jobs.append((url, int(where[k]), int(size[k]), x, y))
    def fetch(job):
        url, where, size, x, y = job
        a = np.frombuffer(zlib.decompress(read(url, where, size)), "u1").reshape(tile, tile)
        t, b, l, r = max(y, y0), min(y + tile, y1), max(x, x0), min(x + tile, x1)
        whole[t-y0:b-y0, l-x0:r-x0] = a[t-y:b-y, l-x:r-x]
    with ThreadPoolExecutor(4) as pool: list(pool.map(fetch, jobs))
    return whole


def moved(lat, lon, shift):
    """Where the tree heights show a place, when the photo behind them lies `shift` metres (east, north) off the map."""
    return lat + shift[1] / 110540, lon + shift[0] / (111320 * np.cos(np.radians(lat)))


class Trees:
    """Tree heights over a mountain's bbox, kept in tools/cache/<id>.trees.png, or .trees2.png for version 2 (delete it
    after changing the bbox)."""
    def __init__(self, bbox, path, version=1, shift=(0, 0)):
        self.shift = shift
        south, west, north, east = bbox
        (x0, y0), (x1, y1) = (map(int, pixel(*p)) for p in ((north, west), (south, east)))
        self.x, self.y = x0, y0
        if not path.exists() and version == 2: Image.fromarray(version2(x0, y0, x1, y1)).save(path)
        elif not path.exists():
            whole = np.zeros((y1 - y0, x1 - x0), "u1")
            for ty in range(y0 // SIDE, (y1 - 1) // SIDE + 1):
                for tx in range(x0 // SIDE, (x1 - 1) // SIDE + 1):
                    key = "".join(str((tx >> b & 1) + 2 * (ty >> b & 1)) for b in range(ZOOM - 1, -1, -1))
                    a, b = max(y0, ty * SIDE), min(y1, (ty + 1) * SIDE)
                    c, d = max(x0, tx * SIDE), min(x1, (tx + 1) * SIDE)
                    whole[a-y0:b-y0, c-x0:d-x0] = rows(HEIGHTS.format(key), a - ty * SIDE, b - ty * SIDE, c - tx * SIDE, d - tx * SIDE)
            Image.fromarray(whole).save(path)
        Image.MAX_IMAGE_PIXELS = None                            # ours, and bigger than Pillow expects of a picture
        self.heights = np.asarray(Image.open(path))

    def at(self, lat, lon):
        x, y = pixel(*moved(lat, lon, self.shift))
        return self.heights[np.clip(y.astype(int) - self.y, 0, self.heights.shape[0] - 1),
                            np.clip(x.astype(int) - self.x, 0, self.heights.shape[1] - 1)]


def cover(path, lat, lon, shift=(0, 0)):
    """The share of the ground under trees at each place, 0 to 1, from cells of about 3 m. Kept in tools/cache/<id>.cover.png."""
    south, west, north, east = np.min(lat), np.min(lon), np.max(lat), np.max(lon); cell = 3
    (x0, y0), (x1, y1) = (map(int, pixel(*p)) for p in ((north, west), (south, east)))
    wide, tall = (x1 - x0) // cell + 1, (y1 - y0) // cell + 1
    Image.MAX_IMAGE_PIXELS = None                                # ours, and bigger than Pillow expects of a picture
    if not path.exists() or Image.open(path).size != (wide, tall):
        high = version2(x0, y0, x0 + wide * cell, y0 + tall * cell) > 3
        Image.fromarray((high.reshape(tall, cell, wide, cell).mean((1, 3)) * 255).round().astype("u1")).save(path)
    share = np.asarray(Image.open(path)) / 255.
    x, y = pixel(*moved(lat, lon, shift))
    return share[np.clip((y - y0) // cell, 0, tall - 1).astype(int), np.clip((x - x0) // cell, 0, wide - 1).astype(int)]


def distance(x, y):
    return np.concatenate([[0], np.cumsum(np.hypot(np.diff(x), np.diff(y)))])


def runs(flags):
    edges = np.flatnonzero(np.diff(np.r_[False, flags, False].astype(int)))
    return list(zip(edges[::2], edges[1::2]))


def measure(trees, lat, lon, ground, unground):
    """Walks the trail and, every STEP metres, looks left and right for the edge of the trees."""
    x, y = ground(lat, lon); u = distance(x, y)
    keep = np.r_[True, np.diff(u) > 0]; x, y, u = x[keep], y[keep], u[keep]
    t = np.linspace(0, u[-1], max(2, round(u[-1] / STEP) + 1))
    px, py = np.interp(t, u, x), np.interp(t, u, y)
    ahead = [np.interp(np.clip(t + 8, 0, u[-1]), u, v) - np.interp(np.clip(t - 8, 0, u[-1]), u, v) for v in (x, y)]
    ahead /= np.maximum(np.hypot(*ahead), 1e-9)
    side = np.arange(-MOST - CLUMP, MOST + CLUMP + 1)            # minus is right, plus is left
    tall = trees.at(*unground(px[:, None] - ahead[1][:, None] * side, py[:, None] + ahead[0][:, None] * side)) >= TREE
    reach = np.full((len(t), 2), float(NONE)); hidden = 0
    for k, row in enumerate(tall):
        row = row.copy()
        for a, b in runs(row):                                   # a lone tree on the slope isn't its edge
            if b - a < CLUMP and a > 0 and b < len(row): row[a:b] = False
        gaps = [(max(side[a], -side[b-1], 0), -side[a], side[b-1]) for a, b in runs(~row)]
        off, right, left = min(gaps, default=(NEAR + 1, 0, 0))
        if off <= NEAR: reach[k] = left, right
        else: hidden += 1
    reach = np.clip(reach, LEAST, MOST)
    pad = np.pad(reach, ((2, 2), (0, 0)), "edge")                # one odd reading, such as a side trail, doesn't count
    reach = np.median([pad[i:i+len(t)] for i in range(5)], axis=0)
    pad = np.pad(reach, ((1, 1), (0, 0)), "edge"); reach = (pad[:-2] + 2 * pad[1:-1] + pad[2:]) / 4
    la, lo = unground(px, py)
    return [[round(float(a), 6), round(float(b), 6), round(float(l)), round(float(r))] for a, b, (l, r) in zip(la, lo, reach)], hidden


def load(mid, bbox, root, cache, pieces, ground, unground, version=1, shift=(0, 0)):
    """Widths for `pieces`, {key: (name, lat, lon)}, measuring any that tools/widths/<id>.json doesn't have yet."""
    path = root / "tools" / "widths" / f"{mid}.json"
    known = json.loads(path.read_text("utf8"))["pieces"] if path.exists() else {}
    new = [k for k in pieces if k not in known]
    if new:
        trees = Trees(bbox, cache / (f"{mid}.trees2.png" if version == 2 else f"{mid}.trees.png"), version, shift)
        for key in new:
            name, lat, lon = pieces[key]
            points, hidden = measure(trees, lat, lon, ground, unground)
            known[key] = {"name": name, "points": points}
            if hidden > len(points) / 2: print(f"widths: {name or key} is mostly hidden by trees, so it gets {2 * NONE} m there")
        path.parent.mkdir(exist_ok=True)
        about = "Trail widths: latitude, longitude, metres cleared to the left and to the right, going down the list. See tools/widths.py."
        body = ",\n".join(f'    {json.dumps(k)}: {{"name": {json.dumps(v["name"])}, "points": [\n      ' +
                          ", ".join(map(json.dumps, v["points"])) + "]}" for k, v in known.items())
        path.write_text(f'{{\n  "about": {json.dumps(about)},\n  "pieces": {{\n{body}\n  }}\n}}\n', "utf8")
        print(f"widths: measured {len(new)} pieces of trail from the tree cover")
    return {k: np.array(known[k]["points"], float) for k in pieces}


def sides(points, x, y, ground):
    """Metres to the left and right at each place on the line x, y, evenly between the listed points."""
    u, at = distance(x, y), []
    a, d = np.c_[x, y][:-1], np.c_[np.diff(x), np.diff(y)]
    for p in np.c_[ground(points[:, 0], points[:, 1])]:          # how far along the line each listed point is
        k = np.clip(((p - a) * d).sum(1) / np.maximum((d ** 2).sum(1), 1e-9), 0, 1)
        i = np.hypot(*(a + k[:, None] * d - p).T).argmin(); at.append(u[i] + k[i] * (u[i+1] - u[i]))
    order = np.argsort(at, kind="stable")
    return [np.interp(u, np.array(at)[order], points[order, c]) for c in (2, 3)]
