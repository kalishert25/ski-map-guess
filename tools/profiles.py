"""The heights along each named trail, for the Trail profiles game: heights/<id>.js. The builder writes it with the map; to do only this:

    python tools/profiles.py <id> ...      (or no ids, for every mountain)

A trail is a list of lines, the longest first, each running downhill through one or more of the trail's pieces:
    p  the pieces, by their place in the map file, end to end; ~n for piece n taken backwards
    d  metres from each point of those pieces to the next (0 or a short gap where two pieces meet)
    h  heights in decimetres, three for each of those steps after the first one, each as the change from the last
    s  the steepest 50 m: its angle in degrees, and where it starts, in metres from the top"""
import json, math, sys
import numpy as np
from sources import FINE, ROOT, Dem, Laser

STEPS, OVER, JOIN, FLAT = 3, 50, 40, 3          # heights for each step; in metres: the steepest stretch, the widest gap in a line, and a climb too small to matter


def chains(lines, ends):
    """Pieces that meet end to end on the way down, as lists of (place in `lines`, backwards), from the top. Each line is an array of
    spots in metres, and `ends` has the heights of its two ends. Pieces that share only a top or a bottom are different ways down."""
    left, out = sorted(range(len(lines)), key=lambda i: -size(lines[i])), []
    top = lambda i, back: lines[i][-1 if back else 0]
    foot = lambda i, back: lines[i][0 if back else -1]
    def ways(i):                                 # which ways round it runs downhill; both, if it's nearly flat
        drop = ends[i][0] - ends[i][1]
        return [back for back in (False, True) if (-drop if back else drop) > -FLAT]
    while left:
        i = left.pop(0); row = [(i, ends[i][0] < ends[i][1])]
        for below in (True, False):
            while left:
                here = foot(*row[-1]) if below else top(*row[0])
                near = [(math.dist(here, (top if below else foot)(j, back)), j, back) for j in left for back in ways(j)]
                near = [n for n in near if n[0] < JOIN]
                if not near: break
                _, j, back = min(near, key=lambda n: (n[0] > 1, -size(lines[n[1]]) if n[0] <= 1 else n[0]))        # ones that touch first, then the longest
                left.remove(j); row.insert(len(row) if below else 0, (j, back))
        out.append(row)
    return out


def size(p): return float(np.hypot(*np.diff(p, axis=0).T).sum())


def profile(row, lines, spots, dem):
    """One line of a trail. `lines` has its pieces in metres and `spots` the same points as latitude and longitude."""
    turn = lambda a, back: a[::-1] if back else a
    p, q = (np.concatenate([turn(a[i], back) for i, back in row]) for a in (lines, spots))
    if len(p) < 2 or size(p) < 20: return None
    if np.diff(dem.at(*q[[0, -1]].T))[0] > 0: p, q, row = p[::-1], q[::-1], [(i, not back) for i, back in row[::-1]]        # from the top
    d = np.hypot(*np.diff(p, axis=0).T); far = np.r_[0, np.cumsum(d)]
    t = np.linspace(0, len(d), len(d) * STEPS + 1); point = np.arange(len(d) + 1)
    h = np.round(dem.at(*(np.interp(t, point, c) for c in q.T)) * 10).astype(int)
    at = np.linspace(0, far[-1], max(2, int(far[-1] / 5) + 1)); fine = dem.at(*(np.interp(at, far, c) for c in q.T))        # as terrain.steepness does
    n = min(len(at) - 1, round(OVER / at[1])); rise = np.abs(fine[n:] - fine[:-n]) / at[n]; k = int(rise.argmax())
    return {"p": [~i if back else i for i, back in row], "d": [round(float(v), 1) for v in d], "h": [int(h[0]), *np.diff(h).tolist()],
            "s": [round(math.degrees(math.atan(rise[k])), 1), round(float(at[k]))]}


def save(mid, views, drawn):
    """`views` are the builders of the main view and any inset, and `drawn` the trails as they are in the map file."""
    from build_map import finer
    dem, out = Laser(Dem(FINE)), {}
    for name in [t["name"] for t in drawn if t["name"]]:
        lines, spots, sets, seen = [], [], [[], []], set()
        for view in views:
            for t in view.trails.values():
                if t["name"] != name: continue
                for key, (area, la, lo) in zip(t["part_keys"], t["parts"]):
                    r, f = finer(*view.ground(la, lo), 30)              # the points it has in the map file
                    lines.append(np.c_[r, f]); spots.append(np.c_[view.unground(r, f)])
                    if not area and len(r) > 1: sets[key in seen].append(len(lines) - 1)       # a piece drawn in both views has a line in each
                seen |= set(t["part_keys"]) if view is views[0] else set()
        parts = next(t for t in drawn if t["name"] == name)["parts"]
        if [len(p["pts"]) for p in parts] != [len(p) for p in lines]: raise SystemExit(f"{mid}: {name} isn't the same as in its map file. Build the map again.")
        # each view measures from its own middle, so only join pieces in one frame
        flat = [np.c_[(s[:, 0] - spots[0][0, 0]) * 111320, (s[:, 1] - spots[0][0, 1]) * 111320 * math.cos(math.radians(spots[0][0, 0]))] for s in spots]
        found = []
        for some in sets:
            for row in chains([flat[i] for i in some], [dem.at(*spots[i][[0, -1]].T) for i in some]):
                one = profile([(some[i], back) for i, back in row], flat, spots, dem)
                if one: found.append(one)
        if found: out[name] = sorted(found, key=lambda c: -sum(c["d"]))
    (ROOT / "heights").mkdir(exist_ok=True)
    js = f"(window.TRAIL_HEIGHTS = window.TRAIL_HEIGHTS || {{}})[{json.dumps(mid)}] = " + json.dumps(out, separators=(",", ":"), ensure_ascii=False) + ";\n"
    (ROOT / "heights" / f"{mid}.js").write_text(js, "utf8")
    print(f"profiles: {len(out)} of {len({t['name'] for t in drawn if t['name']})} named trails, {len(js) // 1024} KB")


if __name__ == "__main__":
    import build_map
    from mountains import FINISHED
    for mid in sys.argv[1:] or FINISHED:
        text = (ROOT / "maps" / f"{mid}.js").read_text("utf8"); drawn = json.loads(text[text.index("push(") + 5:text.rindex(")")])["trails"]
        views = [build_map.Build(mid)]
        if "inset" in views[0].cfg: views[0].part = "main"; views.append(build_map.Build(mid, "inset"))
        for v in views: v.place_trails()
        print(mid, end=" "); save(mid, views, drawn)
