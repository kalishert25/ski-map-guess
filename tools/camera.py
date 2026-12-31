"""Finds where to look at a mountain from, so its map needs little or no bending.

    python tools/camera.py alta                 search, print the best few and draw them
    python tools/camera.py alta seen=8 resort=0 change how much each part of the score counts, just for now
    python tools/camera.py alta out.png --save  also put the best in tools/layouts/<id>.json, or the 2nd with --save 2

A camera is seven numbers: where it stands (latitude, longitude, height in metres), which way it's turned (bearing, pitch
down, roll, in degrees), and its lens (the focal length, in picture widths). One far away with a long lens gives a flat view
like most trail maps; a nearer one gives more perspective.

What makes a view good is in `Search.TASTE`. A mountain can have its own in mountains.py: "camera": {"seen": 8, "resort": 0}.
"""
import json, math, os, re, sys
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")      # it runs several searches side by side
import numpy as np

SIZE = 2800, 1785


class Camera:
    """Works in the builder's metres: `r` right across the view, `f` away from the viewer, `h` up. A picture from any camera is one
    from a level camera at the same place, seen at a slant. In the level one every column is a straight line over the ground, which
    is what the painter needs, so it paints that, and `bent` and `unbent` go from there to the real one and back."""

    def __init__(self, r, f, h, pitch, roll, lens, size, turn=0.0):      # `turn`: degrees right of straight along `f`
        self.r, self.f, self.h, self.size, self.zoom, self.turn = r, f, h, size, lens * size[0], math.radians(turn)
        p, q = math.radians(pitch), math.radians(roll)
        z = self.zoom; cx, cy = size[0] / 2, size[1] / 2
        tilt = np.array([[1, 0, 0], [0, math.cos(p), math.sin(p)], [0, -math.sin(p), math.cos(p)]])       # of (across, up, 1)
        spin = np.array([[math.cos(q), math.sin(q), 0], [-math.sin(q), math.cos(q), 0], [0, 0, 1]])
        self.lens = np.array([[z, 0, cx], [0, -z, cy], [0, 0, 1]]) @ spin @ tilt
        self.back = np.linalg.inv(self.lens)

    @staticmethod
    def through(m, a, b):
        a, b = np.asarray(a, float), np.asarray(b, float); w = m[2, 0] * a + m[2, 1] * b + m[2, 2]
        return (m[0, 0] * a + m[0, 1] * b + m[0, 2]) / w, (m[1, 0] * a + m[1, 1] * b + m[1, 2]) / w

    def level(self, r, f, h):                    # how far across and up a spot is, for each metre away
        a, d = np.asarray(r, float) - self.r, np.asarray(f, float) - self.f
        if self.turn: a, d = a * math.cos(self.turn) - d * math.sin(self.turn), a * math.sin(self.turn) + d * math.cos(self.turn)
        return a / d, (np.asarray(h, float) - self.h) / d, d

    def see(self, r, f, h): return self.through(self.lens, *self.level(r, f, h)[:2])       # where it is in the picture

    def flat(self, r, f, h):                     # where it is in the level picture, which `aim` sets up
        a, u, _ = self.level(r, f, h); return (a - self.left) * self.unit, (self.top - u) * self.unit

    def aim(self, r, f, h):
        """Sets up the level picture: `unit` pixels for one metre across a metre away, starting at `left` and `top`. (r, f, h) is
        the middle of the mountain, where both pictures have the same scale."""
        w, t = self.size
        x, y = np.meshgrid(np.linspace(-20, w + 20, 40), np.linspace(-20, t + 20, 40)); a, u = self.through(self.back, x, y)
        ma, mu, away = self.level(r, f, h)
        self.unit = self.zoom / float(self.lens[2] @ [ma, mu, 1])
        self.left, self.right, self.top, self.bottom = a.min(), a.max(), u.max(), u.min()
        self.wide, self.tall = math.ceil((self.right - self.left) * self.unit), math.ceil((self.top - self.bottom) * self.unit)
        self.scale, self.angle = self.unit / float(away), math.atan2(self.h - h, float(away))       # pixels to a metre, and how steeply it looks down

    def across(self, x, f): return self.r + (self.left + np.asarray(x) / self.unit) * (np.asarray(f) - self.f)      # metres, for a column of the level picture
    def bent(self, x, y): return self.through(self.lens, self.left + np.asarray(x) / self.unit, self.top - np.asarray(y) / self.unit)
    def unbent(self, x, y):
        a, u = self.through(self.back, x, y); return (a - self.left) * self.unit, (self.top - u) * self.unit


def evolve(cost, start, step, rounds, many, rng):
    """CMA-ES: tries `many` spots around the best guess, then moves and reshapes the cloud toward the better half. It suits a
    bumpy score like this one, where a run is either behind a ridge or not and there's no slope to follow."""
    n = len(start); half = many // 2
    w = np.log(half + .5) - np.log(np.arange(1, half + 1)); w /= w.sum(); mu = 1 / (w ** 2).sum()
    cc, cs = (4 + mu / n) / (n + 4 + 2 * mu / n), (mu + 2) / (n + mu + 5)
    c1 = 2 / ((n + 1.3) ** 2 + mu); cm = min(1 - c1, 2 * (mu - 2 + 1 / mu) / ((n + 2) ** 2 + mu)); damp = 1 + 2 * max(0, math.sqrt((mu - 1) / (n + 1)) - 1) + cs
    mean, C, pc, ps, usual = np.array(start, float), np.eye(n), np.zeros(n), np.zeros(n), math.sqrt(n) * (1 - 1 / (4 * n) + 1 / (21 * n * n))
    best = cost(mean), mean.copy()
    for k in range(rounds):
        D, B = np.linalg.eigh(C); D = np.sqrt(np.maximum(D, 1e-12))
        y = rng.normal(size=(many, n)) * D @ B.T; xs = mean + step * y
        c = np.array([cost(x) for x in xs]); order = np.argsort(c)
        if c[order[0]] < best[0]: best = c[order[0]], xs[order[0]].copy()
        good = y[order[:half]]; move = w @ good; mean = mean + step * move
        ps = (1 - cs) * ps + math.sqrt(cs * (2 - cs) * mu) * (B @ ((B.T @ move) / D))
        on = np.linalg.norm(ps) / math.sqrt(1 - (1 - cs) ** (2 * k + 2)) < (1.4 + 2 / (n + 1)) * usual
        pc = (1 - cc) * pc + on * math.sqrt(cc * (2 - cc) * mu) * move
        C = (1 - c1 - cm) * C + c1 * (np.outer(pc, pc) + (not on) * cc * (2 - cc) * C) + cm * (good.T * w) @ good
        step *= math.exp(cs / damp * (np.linalg.norm(ps) / usual - 1))
        if step * D.max() < 1e-3: break
    return best


class Search:
    TASTE = {
        "seen": 5,             # how much of the trails is in sight, not behind a ridge
        "apart": 2,            # how much of them is far enough from other trails to click the right one
        "long": 1.5,           # how much of their real length shows
        "down": 1.5,           # how much of what's downhill goes down the picture
        "lifts": 1.5,          # how much the lifts seem to climb, for those that really do
        "resort": 1,           # how close landmarks are to where the resort's map has them: only a nudge. Left out without a layout file
        "perspective": 1.1,    # the most times larger the nearest trails may be drawn than the farthest; 1 would be none
        "angle": (22, 34),     # how steeply it may look down, in degrees
    }

    def __init__(self, mid, **taste):
        from build_map import MOUNTAINS, ROOT, Build, Dem, finer
        self.b = b = Build(mid, "main" if "inset" in MOUNTAINS[mid] else None); self.mid = mid; own = b.cfg.get("camera")
        self.taste = {**self.TASTE, **(own if isinstance(own, dict) else {}), **taste}
        if set(self.taste) - set(self.TASTE): raise SystemExit(f"no such part of the score: {set(self.taste) - set(self.TASTE)}")
        b.th = math.radians(b.cfg["bearing"])
        b.read_trails(); b.cfg = {**b.cfg, "relief": False}; self.layout = b.read_layout() or {}
        self.size = tuple(self.layout.get("size", SIZE)); self.runs, spots = [], []
        for t in b.trails.values():
            if not t["name"]: continue
            for area, la, lo in t["parts"]:
                r, f = b.ground(la, lo)
                if len(r) < 2: continue
                r, f = finer(r, f, 50); self.runs.append((sum(map(len, spots)), sum(map(len, spots)) + len(r), t["level"], area)); spots.append(np.c_[r, f])
        self.p = p = np.concatenate(spots); self.lifts = [np.c_[b.ground(la, lo)] for _, k, la, lo in b.lifts if k != "magic_carpet"]
        # rough ground all around, as the builder will have it: what may stand in the way, and the ridge above the runs
        (r0, f0), (r1, f1) = p.min(0), p.max(0); self.gap = 20.0
        side = 2500; front, back = b.cfg.get("foreground", 1900), b.cfg.get("backdrop", 1500)
        R, F = np.meshgrid(np.arange(r0 - side, r1 + side, self.gap), np.arange(f0 - front, f1 + back, self.gap)); H = b.drawn_heights(Dem()).at(*b.unground(R, F))
        if b.cfg.get("near_side"): H = b.lower_near_side(R, F, H)
        self.at0, self.H = (R[0, 0], F[0, 0]), H
        self.h = self.height(*p.T); self.climbs = self.climbing(); self.mid_ = (p.min(0) + p.max(0)) / 2; self.mid_h = (self.h.min() + self.h.max()) / 2
        self.wide = np.hypot(*np.ptp(p, 0))
        b.H, b.step, b.r0, b.f0, b.allr, b.allf = H, self.gap, R[0, 0], F[0, 0], *p.T
        self.shown = F < b.crest()               # the builder leaves out what's behind the ridge
        near = (self.shown & (F > f0) & (R > r0 - 200) & (R < r1 + 200))[::3, ::3]
        self.ridge = np.c_[R[::3, ::3][near], F[::3, ::3][near], H[::3, ::3][near]]      # must fit in the picture, with sky above
        self.box = None
        if "inset" in b.cfg:                     # a corner of the sky to leave free: x, y, and how far right and down it reaches
            (x, y), wide = b.cfg["inset"]["at"], b.cfg["inset"]["across"]; file = ROOT / "maps" / f"{mid}.js"
            made = re.search(r'"box":\s*\[([^\]]*)\]', file.read_text("utf8")) if file.exists() else None
            tall = float(made[1].split(",")[3]) if made else wide * .6         # not known until it's built
            self.box = x, y, x + wide, y + tall
            hills = self.shown[::4, ::4] & (not b.cfg["inset"].get("low")); self.hills = np.c_[R[::4, ::4][hills], F[::4, ::4][hills], H[::4, ::4][hills] + 15]      # with their trees
        pick = np.arange(len(p))[::max(1, len(p) // 600)]; self.some = pick
        far = np.hypot(p[pick, None, 0] - p[None, pick, 0], p[pick, None, 1] - p[None, pick, 1]); self.other = far > 70
        pts = np.array(self.layout.get("points", [])); self.marks = None
        if len(pts) > 8:
            r, f = b.ground(pts[:, 0], pts[:, 1]); self.marks = r, f, self.height(r, f), pts[:, 2:]

    def height(self, r, f, out=None):
        i, j = (np.asarray(f) - self.at0[1]) / self.gap, (np.asarray(r) - self.at0[0]) / self.gap; H = self.H
        a, b = np.clip(i.astype(int), 0, H.shape[0] - 2), np.clip(j.astype(int), 0, H.shape[1] - 2); u, v = np.clip(i - a, 0, 1), np.clip(j - b, 0, 1)
        h = H[a, b]*(1-u)*(1-v) + H[a+1, b]*u*(1-v) + H[a, b+1]*(1-u)*v + H[a+1, b+1]*u*v
        return h if out is None else np.where((i < 0) | (j < 0) | (i > H.shape[0]) | (j > H.shape[1]), out, h)

    def climbing(self):                          # for each lift that climbs: its foot and top, how much it counts, and the angle it should show
        out, taller = [], (self.b.cfg.get("taller") or (1,))[0]
        for l in self.lifts:
            ends = l[[0, -1]]; h = self.height(*ends.T); up = np.argsort(h); rise = abs(h[1] - h[0]) / taller; real = math.degrees(math.atan2(rise, math.hypot(*(ends[1] - ends[0]))))
            (dr, df) = ends[up[1]] - ends[up[0]]
            if abs(math.degrees(math.atan2(dr, df))) > 120: continue            # up the far side, toward the viewer: no view from the front can show it climbing
            much = min(1, max(0, (real - 4) / 4), max(0, (rise - 20) / 30))      # none for a flat transfer tow or a tiny beginner lift
            if much > 0: out.append((ends[up], h[up], much, min(15, 1.5 * real)))       # a gentle one isn't asked to look steep
        return out

    # the seven numbers, each scaled so that one step matters about as much as another: the direction, slope and distance the
    # camera stands from the middle of the mountain; how far off the middle it's aimed, across and up; its roll; its lens
    def camera(self, x):
        turn, slope, away = x[0] * 10, math.radians(30 + x[1] * 5), self.wide * 6 * math.exp(x[2] * .3)
        t = math.radians(turn); flat = away * math.cos(slope)
        r, f = self.mid_ - flat * np.array([math.sin(t), math.cos(t)]); h = self.mid_h + away * math.sin(slope)
        lens = away / self.wide * .9 * math.exp(x[6] * .1)
        return Camera(r, f, h, math.degrees(slope) + math.degrees(x[4] * .05 / lens), x[5] * 2, lens, self.size, turn + math.degrees(x[3] * .05 / lens))

    def parts(self, x):
        c, (w, t) = self.camera(x), self.size; r, f = self.p.T; X, Y = c.see(r, f, self.h); out = {}
        _, _, d = c.level(r, f, self.h); flat = np.hypot(r - c.r, f - c.f); up = (c.h - self.h) / flat
        s = self.some; far = 30 * 1.16 ** np.arange(32); go = np.c_[(c.r - r) / flat, (c.f - f) / flat][s]
        ground = self.height(r[s, None] + go[:, :1] * far, f[s, None] + go[:, 1:] * far, -1e9)
        seen = (ground < self.h[s, None] + up[s, None] * far + 5).all(1)
        out["seen"] = seen.mean()
        gap = (X[s, None] - X[None, s]) ** 2 + (Y[s, None] - Y[None, s]) ** 2; gap[~self.other] = 1e9
        out["apart"] = np.minimum(gap.min(1) ** .5 / 45, 1).mean()       # 45 px: easy to click the one you mean
        long, down = [], []
        for a, b, _, area in self.runs:
            if area: continue
            dx, dy = np.diff(X[a:b]), np.diff(Y[a:b]); size = np.hypot(dx, dy).sum(); real = np.hypot(np.hypot(*np.diff(self.p[a:b], axis=0).T), np.diff(self.h[a:b])).sum()
            long.append(min(1, size / (real / self.wide * w * .9)))         # how much of its real length shows
            drop = -np.diff(self.h[a:b]); steep = abs(drop) > 8          # clearly downhill should be down the picture
            if steep.any(): down.append((np.sign(drop[steep]) * dy[steep] > 0).mean())
        out["long"], out["down"] = np.mean(long), np.mean(down)
        if self.climbs:
            good, count = [], []
            for ends, h, much, want in self.climbs:
                x, y = c.see(*ends.T, h); good.append(min(1, max(0, math.degrees(math.atan2(y[0] - y[1], abs(x[1] - x[0]))) / want))); count.append(much)
            good, count = np.array(good), np.array(count)       # half for the worst, so many good ones can't hide it; half for all, in case one can't be helped
            out["lifts"] = ((1 - count * (1 - good)).min() + (good * count).sum() / count.sum()) / 2
        if self.marks:
            r, f, h, there = self.marks; here = np.c_[c.see(r, f, h)]; here = here - here.mean(0); there = there - there.mean(0)
            size = max(0, (here * there).sum() / (here ** 2).sum())
            out["off"] = np.hypot(*(here * size - there).T).mean() / np.ptp(there[:, 0]); out["resort"] = 1 - min(1, out["off"] / .2)
        rx, ry = c.see(*self.ridge.T)
        over = lambda v: (np.maximum(0, v) ** 1).mean() * 6 + max(0, v.max())
        out["outside"] = sum(map(over, ((70 - X) / w, (X - w + 70) / w, (Y - t * .93) / t, (t * .08 - ry) / t)))
        if self.box:
            x0, y0, x1, y1 = self.box; into = lambda x, y, gap: np.clip(np.minimum(np.minimum(x1 + gap - x, x - x0 + gap), np.minimum(y1 + gap - y, y - y0 + gap)), 0, None).max() / w
            out["covered"] = into(X, Y, 40) * 4 + (into(*c.see(*self.hills.T), 0) if len(self.hills) else 0)       # how far trails, and the ridge, reach in behind it
        out["perspective"] = d.max() / d.min()          # how much larger the nearest runs are drawn than the farthest
        out["angle"] = math.degrees(math.atan2(c.h - self.mid_h, math.hypot(*(self.mid_ - (c.r, c.f)))))
        return out

    def cost(self, x):
        q, much = self.parts(x), self.taste; low, high = much["angle"]
        worth = sum(much[k] * q.get(k, 0) for k in ("seen", "apart", "long", "down", "lifts", "resort"))
        odd = 40 * max(0, q["perspective"] - much["perspective"]) + .15 * max(0, q["angle"] - high) + .15 * max(0, low - q["angle"]) + .12 * abs(x[5]) + .05 * (x[3] ** 2 + x[4] ** 2) ** .5
        return -worth + 12 * q["outside"] + 12 * q.get("covered", 0) + odd

    def framed(self, x):                         # aimed and zoomed so everything fits: a fair start
        x = np.array(x, float); w, t = self.size
        for _ in range(12):
            c = self.camera(x); X, Y = c.see(*self.p.T, self.h); _, ry = c.see(*self.ridge.T)
            left, right, top, low = X.min(), X.max(), ry.min(), Y.max()
            zoom = min((w - 200) / (right - left), t * .82 / (low - top)); lens = c.zoom
            x[3] += ((left + right) / 2 - w / 2) / lens * (lens / w) / .05; x[4] += ((top + low) / 2 - t * .52) / lens * (lens / w) / .05
            x[6] += math.log(zoom) / .1
        return x

    def saved(self, x):                          # as it's kept in the layout file
        c, b = self.camera(x), self.b; la, lo = b.unground(c.r, c.f)
        turn = math.degrees(c.turn)
        return {"lat": round(float(la), 5), "lon": round(float(lo), 5), "height": round(float(c.h)), "bearing": round((b.cfg["bearing"] + turn) % 360, 3),
                "pitch": round(math.degrees(math.atan2(-c.lens[2, 1], c.lens[2, 2])), 3), "roll": round(float(x[5]) * 2, 2) + 0.0, "lens": round(float(c.zoom / self.size[0]), 4)}


def one(job):                                    # one search, from one starting direction
    mid, turn, slope, seed, taste = job; s = Search(mid, **taste)
    c, x = evolve(s.cost, s.framed([turn, slope, 0, 0, 0, 0, 0]), .6, 60, 12, np.random.default_rng(seed)); return c, x


def draw(s, xs, out):
    from PIL import Image, ImageDraw
    w, t = s.size; page = Image.new("RGB", (1400, round(1400 * t / w) * len(xs)), "white")
    color = {"easy": "#2a9134", "mid": "#1c6dd0", "hard": "#222222", "expert": "#222222"}
    for k, x in enumerate(xs):
        im = Image.new("RGB", (w, t), "white"); d = ImageDraw.Draw(im); c = s.camera(x); X, Y = c.see(*s.p.T, s.h)
        rows = range(s.H.shape[0] - 1, -1, -6); r = s.at0[0] + np.arange(s.H.shape[1]) * s.gap
        for i in rows:                           # the ground as lines, far to near, each hiding what's behind it
            f = np.full(len(r), s.at0[1] + i * s.gap); u, v = c.see(r, f, np.where(s.shown[i], s.H[i], -3000)); line = [tuple(q) for q in np.c_[u, v].tolist()]
            d.polygon(line + [(line[-1][0], t * 3), (line[0][0], t * 3)], fill="#f4f7fa"); d.line(line, fill="#b9c8d6", width=3)
        for a, b, level, _ in s.runs: d.line([tuple(q) for q in np.c_[X[a:b], Y[a:b]].tolist()], fill=color.get(level, "#888888"), width=6)
        for l in s.lifts: d.line([tuple(q) for q in np.c_[c.see(*l.T, s.height(*l.T))].tolist()], fill="#c8102e", width=6)
        page.paste(im.resize((1400, round(1400 * t / w)), Image.LANCZOS), (0, k * round(1400 * t / w)))
    page.save(out)


def main(mid, out, keep, taste):
    from concurrent.futures import ProcessPoolExecutor
    s = Search(mid, **taste)
    jobs = [(mid, turn, slope, k, taste) for k, (turn, slope) in enumerate([(0, 0), (-3, 1), (3, 1), (0, -1)])]
    with ProcessPoolExecutor(4) as pool: got = sorted(pool.map(one, jobs), key=lambda g: g[0])
    best = []
    for c, x in got:                             # the best few that really differ
        if all(abs(x[0] - y[0]) > .3 or abs(x[1] - y[1]) > .4 for _, y in best): best.append((c, x))
    for k, (c, x) in enumerate(best[:4]):
        q = s.parts(x); print(f"{k + 1}: score {-c:.2f}  " + "  ".join(f"{n} {q[n]:.3f}" for n in ("seen", "apart", "long", "down", "lifts", "off", "outside", "covered", "perspective", "angle") if n in q)); print("  ", s.saved(x))
        c = s.camera(x); print(f"   clear space: {c.see(*s.ridge.T)[1].min():.0f} px over the ridge, {s.size[1] - c.see(*s.p.T, s.h)[1].max():.0f} under the trails; `size` in the layout file sets the shape")
    if out: draw(s, [x for _, x in best[:4]], out)
    if keep:
        from sources import ROOT
        file = ROOT / "tools" / "layouts" / f"{mid}.json"; have = json.loads(file.read_text("utf8")) if file.exists() else {"size": s.size}
        text = file.read_text("utf8") if file.exists() else ""
        new = json.dumps(s.saved(best[keep - 1][1]))
        have["camera"] = json.loads(new); points = have.pop("points", None)
        rows = [f'  "{k}": {json.dumps(v, ensure_ascii=False)}' for k, v in have.items()]
        if points is not None: rows.append('  "points": [\n' + ",\n".join("    " + json.dumps(p) for p in points) + "\n  ]")
        file.write_text("{\n" + ",\n".join(rows) + "\n}\n", "utf8", newline="\r\n" if "\r\n" in text else "\n"); print("saved in", file.name)


if __name__ == "__main__":
    words = [a for a in sys.argv[1:] if not a.startswith("--")]; at = sys.argv.index("--save") if "--save" in sys.argv else 0
    keep = int(sys.argv[at + 1]) if at and len(sys.argv) > at + 1 and sys.argv[at + 1].isdigit() else 1 if at else 0
    names = [w for w in words if not w.isdigit() and "=" not in w]
    main(names[0], names[1] if len(names) > 1 else None, keep, {k: float(v) for k, v in (w.split("=") for w in words if "=" in w)})
