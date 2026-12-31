"""Finds the Street View photos for Ski-o-Guessr and lists them in tools/views/<id>.json.

    python tools/find_views.py loveland stowe
    python tools/find_views.py                  every mountain but the drafts
    python tools/find_views.py --coverage okemo only the share of its runs with a photo, for the menus (coverage.js)

Asks Google which photo is nearest to points all along the runs. Build the mountain again afterwards.
Needs lookup-key.txt in the project folder: a Google key limited to the Street View Static API. Keep it private.
Only the free lookup is used, never the paid pictures. Google's terms let us keep a photo's id, but not its position or
date, so what's saved is the nearest point on our own trail.
"""
import json, math, re, sys, time, urllib.error, urllib.parse, urllib.request
from concurrent.futures import ThreadPoolExecutor
import numpy as np
from build_map import Build, finer
from mountains import FINISHED
from sources import ROOT, Dem

LOOKUP = "https://maps.googleapis.com/maps/api/streetview/metadata"
STEP, REACH = 20, 25           # metres between lookups along a run, and how far from each to look
OFF = 15                       # a photo further than this from the run was taken somewhere else
APART, SUMMER = 50, 150        # metres between photos, and how far a summer one must be from any in winter
WINTER = {"12", "01", "02", "03", "04"}
FEWEST = 5                     # one round of the game
COVERAGE = "// The share of each mountain's runs with a Street View photo beside them, in percent, for the menus. Written by tools/find_views.py.\n"
SKIP = {"CAoSHENJQUJJaEFTRi1Gc3hibWNRVExuZXowV3cwSUU.",    # a hotel room at Smugglers' Notch
        "CAoSF0NJSE0wb2dLRUlDQWdJQzQxNXVBMEFF"}   # inside a gondola cabin at Revelstoke
LATE = {"alta": "Ken Draper", "bigsky": "Ken Draper", "revelstoke": "Ken Draper"}  # his positions run about half a minute behind his pictures, so up to 400 m uphill. The rows marked
                               # "moved" were put right by hand: they're kept, and no more of his photos are added


def runs(b):   # points every few metres along each run: across, away, and the way down
    dem, r, f, way = Dem(), [], [], []
    for t in b.trails.values():
        if t["estimated"]: continue              # not sure enough where it is
        for area, la, lo in t["parts"]:
            if area or len(la) < 2: continue
            a, c = finer(*b.ground(la, lo), 5)
            if len(a) < 5: continue
            h = dem.at(*b.unground(a, c))
            i = np.arange(len(a)); up, down = np.maximum(i - 6, 0), np.minimum(i + 6, len(a) - 1)
            turn = np.where(h[down] <= h[up], 1, -1)
            r.append(a); f.append(c)
            way.append((np.degrees(np.arctan2(turn * (a[down] - a[up]), turn * (c[down] - c[up]))) + (math.degrees(b.th) if b.camera else b.cfg["bearing"])) % 360)
    return np.concatenate(r), np.concatenate(f), np.concatenate(way)


def ask(lat, lon, key):
    url = LOOKUP + "?" + urllib.parse.urlencode({"location": f"{lat:.6f},{lon:.6f}", "radius": REACH, "source": "outdoor", "key": key})
    for wait in (1, 3, 8, None):
        try:
            with urllib.request.urlopen(url, timeout=30) as reply: got = json.load(reply)
        except (urllib.error.URLError, TimeoutError, ValueError):        # never print the error: it can hold the key
            got = {"status": "no answer"}
        if got["status"] in ("OK", "ZERO_RESULTS", "NOT_FOUND"): return got
        if got["status"] == "REQUEST_DENIED": sys.exit("Google refused the key: " + got.get("error_message", "").replace(key, "(key)"))
        if wait is None and got["status"] == "UNKNOWN_ERROR": return got            # a few places always give this
        if wait is None: sys.exit(f"Google stopped answering ({got['status']}). Try again later.")
        time.sleep(wait)


def thin(xy, gap, taken=()):   # which to keep so that none are closer than this
    keep, spots = [], list(taken)
    for i, p in enumerate(xy):
        if not spots or np.hypot(*(np.array(spots) - p).T).min() >= gap: keep.append(i); spots.append(p)
    return keep, spots


def find(mid, key, ask=ask):
    b = Build(mid); b.read_trails()
    r, f, way = runs(b); line = np.c_[r, f]
    first, _ = thin(line, STEP)                  # runs share stretches: ask about each place once
    lat, lon = b.unground(r[first], f[first])
    with ThreadPoolExecutor(12) as pool: got = list(pool.map(lambda p: ask(*p, key), zip(lat, lon)))
    failed = sum(g["status"] == "UNKNOWN_ERROR" for g in got)
    if failed > len(got) / 50: sys.exit(f"{mid}: Google failed on {failed} of {len(got)} places. Try again later.")
    photos = {g["pano_id"]: g for g in got if g["status"] == "OK"}
    google = {p: g for p, g in photos.items() if re.fullmatch(r"\W*(\d{4} )?Google", g.get("copyright", ""))}
    file = ROOT / "tools" / "views" / f"{mid}.json"
    old = json.loads(file.read_text("utf8")) if file.exists() else []
    moved = [v for v in old if v.get("moved")]
    winter, summer, others = [], [], []
    for pano, g in photos.items():
        spot = np.array(b.ground(g["location"]["lat"], g["location"]["lng"]))
        d = np.hypot(*(line - spot).T); k = int(d.argmin())
        cold = g.get("date", "")[5:7] in WINTER
        if d[k] > OFF or pano in SKIP or (mid in LATE and LATE[mid] in g.get("copyright", "")): continue
        if pano in google: (winter if cold else summer).append((float(d[k]), pano, k))
        else: others.append((not cold, float(d[k]), pano, k))
    winter.sort(); summer.sort()                 # the closest to the run first
    keep, spots = thin([line[k] for *_, k in winter], APART)
    chosen = [winter[i] for i in keep]
    open_ = [s for s in summer if not spots or np.hypot(*(np.array(spots) - line[s[2]]).T).min() >= SUMMER]
    chosen += [open_[i] for i in thin([line[k] for *_, k in open_], APART)[0]]
    own = len(chosen)
    if own < FEWEST:                             # other people's can be taken down, and their labels can name the place
        others.sort(); chosen += [others[i][1:] for i in thin([line[k] for *_, k in others], APART, [line[k] for *_, k in chosen] + [np.array(b.ground(v["lat"], v["lon"])) for v in moved])[0]]
    print(f"{mid}: {len(first)} places, {len(photos)} photos, {len(google)} Google's own, {len(winter)} in winter by a run; kept {len(keep)} winter and {own - len(keep)} summer, {len(chosen) - own} by other people" + (f", and {len(moved)} moved by hand" if moved else "") + (f" ({failed} places failed)" if failed else ""), flush=True)
    if len(chosen) + len(moved) < FEWEST: print(f"  too few for a round{', so the old list stays' if file.exists() else ''}"); return
    named = {v["pano"]: v.get("named", False) for v in old}   # keeps edits made by hand
    snowy, rows = {p for _, p, _ in winter}, [(v["pano"], json.dumps(v)) for v in moved]
    for _, pano, k in chosen:
        la, lo = b.unground(r[k], f[k])
        rows.append((pano, json.dumps({"pano": pano, "lat": round(float(la), 6), "lon": round(float(lo), 6), "heading": int(way[k]),
                                **({"named": True} if named.get(pano, pano not in snowy) else {})})))
    file.parent.mkdir(exist_ok=True)
    file.write_text("[\n  " + ",\n  ".join(row for _, row in sorted(rows)) + "\n]\n", "utf8", newline="\n")


def coverage(mid, key, ask=ask):   # the share of the runs with anyone's photo beside them, in percent, from 300 places
    b = Build(mid); b.read_trails()
    parts = [p for t in b.trails.values() if not t["estimated"] for p in t["parts"]]
    line = np.concatenate([np.c_[finer(*b.ground(la, lo), STEP)] for area, la, lo in parts if not area and len(la) > 1])
    places = line[thin(line, STEP)[0]]           # runs share stretches: count each place once
    places = places[np.linspace(0, len(places) - 1, min(len(places), 300)).astype(int)]
    with ThreadPoolExecutor(12) as pool: got = list(pool.map(lambda p: ask(*p, key), zip(*b.unground(*places.T))))
    beside = lambda g: np.hypot(*(line - np.array(b.ground(g["location"]["lat"], g["location"]["lng"]))).T).min() <= OFF
    share = round(100 * np.mean([g["status"] == "OK" and beside(g) for g in got]))
    file = ROOT / "coverage.js"; rows = {}
    if file.exists(): rows = json.loads(file.read_text("utf8").split("window.COVERAGE = ")[1].rstrip().rstrip(";"))
    rows[mid] = share
    file.write_text(COVERAGE + "window.COVERAGE = {\n" + ",\n".join(f'  "{k}": {v}' for k, v in sorted(rows.items(), key=lambda r: (-r[1], r[0]))) + "\n};\n", "utf8", newline="\n")
    print(f"{mid}: Street View on {share}% of the runs", flush=True)


if __name__ == "__main__":
    file = ROOT / "lookup-key.txt"
    key = file.read_text("utf-8-sig").strip() if file.exists() else ""
    if not key: sys.exit("Put a Google key for the Street View Static API in lookup-key.txt first.")
    which = sys.argv[1:]; only = "--coverage" in which
    for mid in [w for w in which if w != "--coverage"] or FINISHED:
        if not only: find(mid, key)
        coverage(mid, key)
