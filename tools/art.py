"""Everything that stands on the snow: trees, buildings, lift towers, chairs and terminals."""
import math
import numpy as np
from PIL import Image, ImageChops, ImageDraw


# tree colours: crown, lit side of the crown, trunk
TREES = {
    "slim":  ((172, 176, 116), (198, 200, 146), (128, 116, 84)),    # pale olive, tall and narrow
    "olive": ((110, 117, 80), (142, 148, 106), (84, 76, 58)),       # dark olive, rounded
    "brown": ((122, 106, 78), (156, 138, 104), (86, 72, 54)),       # bare hardwoods
    "fir":   ((58, 92, 74), (98, 132, 104), (74, 62, 50)),          # evergreens
    "far":   ((122, 168, 166), (150, 192, 188), (122, 160, 160)),   # evergreens on distant hills
}
# for `painted`: hardwoods that change with height, as in James Niehues' trail maps; each has the shape of one above
PAINTED = {
    "rust":  ("olive", (158, 106, 78), (194, 146, 112), (92, 66, 56)),        # autumn leaves at the bottom
    "gold":  ("brown", (164, 136, 94), (194, 172, 130), (98, 76, 60)),
    "mauve": ("brown", (142, 130, 156), (192, 184, 208), (84, 70, 96)),      # bare, halfway up
    "plum":  ("slim",  (122, 114, 146), (172, 166, 196), (78, 64, 90)),
    "frost": ("olive", (134, 160, 200), (222, 232, 246), (76, 92, 130)),     # white with frost at the top
    "ice":   ("slim",  (110, 136, 180), (200, 214, 236), (72, 86, 126)),
    "pine":  ("fir",   (42, 82, 66), (84, 122, 92), (62, 54, 46)),
    "cold":  ("fir",   (62, 88, 122), (138, 160, 192), (62, 68, 92)),        # evergreens at the top
}
# for `bare`: winter woods without leaves, in upright dabs of paint like a hand-painted trail map: middle, lit side, shaded side
BARE = {
    "tan":   ("dabs", (164, 154, 146), (226, 217, 205), (104, 110, 130)),      # hardwoods, each a different mix of the same few paints
    "umber": ("dabs", (138, 126, 118), (206, 192, 176), (86, 90, 110)),
    "slate": ("dabs", (142, 154, 174), (212, 218, 228), (90, 106, 138)),
    "rime":  ("dabs", (176, 186, 208), (238, 241, 247), (120, 136, 170)),    # white with frost
    "pine":  ("spire", (66, 104, 96), (126, 156, 122), (42, 72, 88)),        # evergreens
    "snowy": ("spire", (92, 134, 156), (200, 218, 232), (50, 88, 122)),      # evergreens under frost
}
# for `green`: the same woods mostly in soft greens, with cool frost on top
GREEN = {
    "pine": ("spire", (75, 110, 94), (119, 149, 120), (57, 86, 81)),      # evergreens
    "snowy": ("spire", (100, 138, 154), (184, 208, 222), (76, 108, 132)),      # evergreens under frost
    "tan": ("dabs", (128, 136, 104), (163, 169, 134), (97, 106, 89)),      # hardwoods, close to the evergreens so the runs stand out more than the trees do
    "umber": ("dabs", (122, 118, 98), (156, 150, 126), (93, 92, 84)),
    "slate": ("dabs", (110, 125, 100), (146, 158, 126), (84, 98, 86)),
    "rime": ("dabs", (136, 164, 186), (206, 222, 236), (103, 128, 160)),      # white with frost
}
# for `strokes`: the colors of `painted` in the brush strokes of `bare`. The third paint is the shaded side, not the trunk
STROKES = {}
for name, (kind, body, lit, _) in PAINTED.items():
    if kind == "fir": body = tuple((a + b) // 2 for a, b in zip(body, lit))      # strokes overlap more here than the plain shape
    STROKES[name] = "spire" if kind == "fir" else "dabs", body, lit, tuple(round(c * s) for c, s in zip(body, (.80, .80, .86)))
SHADES = (.80, .90, 1.0, 1.08)


WALLS = [(118, 82, 58), (134, 98, 70), (104, 78, 64), (126, 66, 52), (112, 110, 104)]    # timber, a red one, stone
ROADS = {"motorway": 15, "secondary": 14, "tertiary": 11, "residential": 8, "lane": 8, "service": 7}     # metres, drawn wide to be seen
ROADSIDE = {"motorway": 15, "secondary": 17, "tertiary": 13, "residential": 10, "lane": 13, "service": 8}      # how wide a strip trees keep off. Changing it moves every tree
ROAD_LIKE = {"motorway_link": "tertiary", "trunk": "secondary", "primary": "secondary", "unclassified": "lane"}     # OSM's other road types, drawn as these
CARS = [(178, 52, 44), (52, 84, 132), (60, 64, 70), (226, 228, 230), (120, 126, 132), (70, 104, 88)]


TERMINAL = {"hood": (-.22, .78, .17), "wheel": (-.2, .56, .2), "post": (-.14, .14, .14),
            "tram": (-.62, .22, .30),      # from, to along the lift; half width
            "enclosed": (-.25, .75, .17), "open": (-.3, .7, .3), "tow": (-.2, .2, .2), "hall": (-.75, .25, .31)}      # with "true_lifts"


def tree_sprites(size, rnd, bright=1, variants=14, colors=None):
    """Small antialiased trees, {(kind, shade): [(image, foot x, foot y)]}, drawn large and shrunk."""
    q, out = 6, {}
    for name, (kind, *tones) in (colors or {k: (k, *t) for k, t in TREES.items()}).items():
        for v in range(variants):
            hgt = size * rnd.uniform(.72, 1.28) * {"slim": 1.2, "olive": 1.05, "brown": 1.0, "fir": 1.2, "far": .85, "dabs": 1.1, "spire": 1.25}[kind]
            wide = hgt * {"slim": rnd.uniform(.26, .40), "olive": rnd.uniform(.46, .66), "brown": rnd.uniform(.38, .60),
                          "fir": rnd.uniform(.38, .52), "far": rnd.uniform(.40, .55), "dabs": .46, "spire": .44}[kind]
            W, T = int(hgt * 1.5) + 4, int(hgt * 1.25) + 4
            fx, fy = W // 2, T - 3
            lean = rnd.uniform(-.05, .05) * hgt
            lobes = [(rnd.uniform(-.24, .24), rnd.uniform(-.8, .8), rnd.uniform(.62, .86)) for _ in range(4)]
            if kind in ("dabs", "spire"):                # only here, as more random numbers would change the other mountains' trees
                wide *= rnd.uniform(.85, 1.2)            # strokes, back to front: how far across, where they start and end, how wide, which paint
                paints = [2, 2, 0, 2, 0, 1, 0, 1] if kind == "dabs" else [2, 2, 0, 0, 1, 0, 1]      # every tree gets light and dark ones
                n_ = len(paints)
                dabs = [((k + .5) / n_ - .5 + rnd.uniform(-.05, .05), rnd.uniform(0, .3), rnd.uniform(.74, 1.06), rnd.uniform(.8, 1.25), paints[k]) for k in range(n_)]
                rnd.shuffle(dabs)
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
                               P(-.42 * hgt, .22 * hgt), P(.05 * hgt, .04 * hgt)], fill=(84, 130, 186, 78) if kind in ("dabs", "spire") else (88, 108, 138, 62))
                tw = max(.55, hgt * .035)
                d.polygon([P(-tw, 0), P(tw, 0), P(lean + tw * .6, hgt * .6), P(lean - tw * .6, hgt * .6)], fill=trunk + (255,))
                if kind in ("fir", "far"):
                    for lo, hi, w in ((.10, .56, 1), (.32, .78, .76), (.54, 1, .52)):
                        w *= wide / 2
                        d.polygon([P(-w, lo * hgt), P(lean * hi, hi * hgt), P(w, lo * hgt)], fill=body + (255,))
                        d.polygon([P(w * .1, lo * hgt), P(lean * hi, hi * hgt), P(w, lo * hgt)], fill=lit + (255,))
                elif kind in ("dabs", "spire"):          # upright strokes over a pixel wide: finer ones only blur together when zoomed in
                    for x, low, high, w, paint in dabs:
                        out_, x = abs(x), x * wide
                        if kind == "dabs": low, top, a = hgt * (.10 + low + .3 * out_), hgt * high * (1 - .5 * out_), .115 * w * wide
                        else: low, top, a = hgt * (.05 + .3 * low), hgt * high * (1 - 1.3 * out_), .15 * w * wide
                        mid = low + (top - low) * (.55 if kind == "dabs" else .2)
                        d.polygon([P(x, low), P(x - a, mid), P(x - a * .35, top), P(x + a * .35, top), P(x + a, mid)], fill=(body, lit, trunk)[paint] + (255,))
                else:
                    base = {"slim": .26, "olive": .34, "brown": .30}[kind]
                    cy, ry = hgt * (1 + base) / 2, hgt * (1 - base) / 2
                    for a, b, c in lobes:
                        oval(lean + a * wide, cy + b * ry * .42, wide / 2 * c, ry * c * .80, body + (255,))
                    oval(lean, cy, wide * .40, ry, body + (255,))
                    for a, b, c in lobes[:2]:            # light from the upper right
                        oval(lean + wide * (.12 + a * .4), cy + ry * (.26 + b * .2), wide * .22 * c, ry * .42 * c, lit + (255,))
                out.setdefault((name, n), []).append((im.resize((W, T), Image.BOX), fx, fy))
    return out


def sketch(im, box, paint, q=5):
    """Lets `paint(draw, to_patch)` draw smoothly on a small part of the image."""
    x0, y0 = math.floor(box[0]) - 2, math.floor(box[1]) - 2
    w, h = math.ceil(box[2]) + 3 - x0, math.ceil(box[3]) + 3 - y0
    patch = im.crop((x0, y0, x0 + w, y0 + h)).resize((w * q, h * q), Image.BICUBIC)
    paint(ImageDraw.Draw(patch, "RGBA"), lambda pts: [((x - x0) * q, (y - y0) * q) for x, y in pts])
    im.paste(patch.resize((w, h), Image.BOX), (x0, y0))


def draw_building(im, foot, high, wall, windows, flat):
    """A snow-roofed building. `foot` is its outline on screen, clockwise as seen, `high` its wall height; both in pixels.
    `flat` is how much the view squashes the ground."""
    cx, cy = (sum(p[i] for p in foot) / len(foot) for i in (0, 1))
    up = lambda pts, h: [(x, y - h) for x, y in pts]
    # the box that fits it closest, to tell a plain oblong, which gets a ridge, from anything more involved
    def fit(a):
        c, d = math.cos(a), math.sin(a)
        u, v = [x * c + y / flat * d for x, y in foot], [y / flat * c - x * d for x, y in foot]
        return (max(u) - min(u)) * (max(v) - min(v)), a, min(u), max(u), min(v), max(v)
    size, a, u0, u1, v0, v1 = min(fit(math.atan2((q[1] - p[1]) / flat, q[0] - p[0])) for p, q in zip(foot, foot[1:] + foot[:1]) if p != q)
    area = abs(sum(p[0] * q[1] - q[0] * p[1] for p, q in zip(foot, foot[1:] + foot[:1]))) / 2 / flat
    oblong = area > .8 * size and min(u1 - u0, v1 - v0) < high * (1.2 if windows else 2)          # wide ones get a flat roof
    if oblong:
        if u1 - u0 < v1 - v0:
            a, u0, u1, v0, v1 = a + math.pi / 2, v0, v1, -u1, -u0
        roof = min(high * .75, (v1 - v0) * .36)                  # or a narrow one gets a spike
        at = lambda u, v: (u * math.cos(a) - v * math.sin(a), (u * math.sin(a) + v * math.cos(a)) * flat)
        foot = [at(u0, v0), at(u1, v0), at(u1, v1), at(u0, v1)]
        ridge = up([at(u0, (v0 + v1) / 2), at(u1, (v0 + v1) / 2)], high + roof)
    tone = lambda c, k: tuple(int(min(255, x * k)) for x in c) + (255,)
    turn = 1 if sum(p[0] * q[1] - q[0] * p[1] for p, q in zip(foot, foot[1:] + foot[:1])) > 0 else -1

    def paint(d, T):
        d.polygon(T([(x - high * .8, y + high * .28) for x, y in foot]), fill=(70, 92, 124, 80))        # shadow
        for p, q in sorted(zip(foot, foot[1:] + foot[:1]), key=lambda e: e[0][1] + e[1][1]):
            if (q[0] - p[0]) * turn >= 0: continue       # faces away
            k = .82 + .34 * max(-1, min(1, ((p[0] + q[0]) / 2 - cx) / (abs(p[0] - q[0]) + abs(p[1] - q[1]) + 1)))
            d.polygon(T([p, q, *up([q, p], high)]), fill=tone(wall, k))
            across = abs(p[0] - q[0]); n = int(math.dist(p, q) / 2.6) if windows and across > 2 else 0
            for i in range(n):
                if min(i + .5, n - i - .5) / n * across < .9: continue            # it would stick out past the corner
                for row in ([.34, .70] if high > 7 else [.5]):
                    x, y = (p[j] + (q[j] - p[j]) * (i + .5) / n for j in (0, 1))
                    d.rectangle(T([(x - .55, y - high * row - .6), (x + .55, y - high * row + .6)]), fill=(255, 214, 130, 235))
        snow, shade, edge = (247, 250, 252, 255), (198, 212, 226, 255), (92, 76, 66, 255)
        if oblong:
            e = up(foot, high)
            slopes = [([e[0], e[1], ridge[1], ridge[0]], snow), ([e[2], e[3], ridge[0], ridge[1]], snow)]
            slopes = [(pts, snow if sum(x for x, _ in pts[:2]) / 2 > cx else shade) for pts, _ in slopes]
            for side in ([e[1], e[2], ridge[1]], [e[3], e[0], ridge[0]]):
                if (side[0][1] + side[1][1]) / 2 > cy - high: d.polygon(T(side), fill=tone(wall, .95))
            for pts, c in sorted(slopes, key=lambda z: z[0][0][1] + z[0][1][1]):
                d.polygon(T(pts), fill=c); d.line(T(pts[:2]), fill=edge, width=3)
        else:
            e = up(foot, high)                   # slopes in from the eaves all round, lit from the upper right
            mask = Image.new("L", d.im.size); ImageDraw.Draw(mask).polygon(T(e), fill=255)
            d.bitmap((0, 0), mask, fill=snow)
            for wide, c in ((min(high * .5, 5) * 5, shade), (min(high * .18, 2) * 5, (172, 190, 208, 255))):
                moved = ImageChops.offset(mask, int(wide), -int(wide * .8))
                d.bitmap((0, 0), ImageChops.subtract(mask, moved), fill=c)
            d.line(T(e + e[:1]), fill=edge, width=3)
    xs, ys = [p[0] for p in foot], [p[1] for p in foot]
    sketch(im, (min(xs) - high, min(ys) - high * 2, max(xs) + 1, max(ys) + high * .4), paint)


def draw_portal(im, mouths, wide, back):
    """Where a highway goes into a hill: a concrete front with a dark opening `wide` pixels across at each of `mouths`, from left
    to right. `back` is the way into the hill on screen."""
    high, side, deep = wide * 1.75, wide * 1.15, wide * 1.5
    (ax, ay), (bx, by) = mouths[0], mouths[-1]
    lean = (by - ay) / (bx - ax) if bx > ax else 0
    lean = max(-.35, min(.35, lean)); level = lambda x: ay + (x - ax) * lean
    x0, x1 = ax - side, bx + side; n = math.hypot(*back) or 1; gx, gy = back[0] / n * deep, back[1] / n * deep
    front = [(x0, level(x0)), (x1, level(x1))]

    def paint(d, T):
        (p, q), up = front, lambda pt, h: (pt[0], pt[1] - h)
        far = lambda pt: (pt[0] + gx, pt[1] + gy)
        d.polygon(T([(p[0] - wide * .7, p[1] + wide * .2), (q[0] - wide * .2, q[1] + wide * .2), q, p]), fill=(70, 92, 124, 70))      # shadow
        e = q if gx > 0 else p
        d.polygon(T([e, far(e), up(far(e), high), up(e, high)]), fill=(134, 138, 142, 255))
        d.polygon(T([up(p, high), up(q, high), up(far(q), high), up(far(p), high)]), fill=(247, 250, 252, 255))
        d.polygon(T([p, q, up(q, high), up(p, high)]), fill=(186, 184, 176, 255))
        d.polygon(T([up(p, high * .8), up(q, high * .8), up(q, high), up(p, high)]), fill=(158, 156, 150, 255))
        d.line(T([up(p, high), up(q, high)]), fill=(250, 252, 253, 255), width=5)
        for x, _ in mouths:
            y, half = level(x), wide / 2
            for grow, c in ((.7, (222, 220, 212, 255)), (0, (34, 38, 46, 255))):
                r = half + grow
                arch = [(x + r * math.cos(a * math.pi / 12), y - wide * .55 - r * .8 * math.sin(a * math.pi / 12)) for a in range(13)]
                d.polygon(T([(x + r, y + r * lean), *arch, (x - r, y - r * lean)]), fill=c)
    xs = [x0, x1, x0 + gx, x1 + gx]; ys = [p[1] for p in front]
    sketch(im, (min(xs) - wide, min(ys) - high - deep - 2, max(xs) + 2, max(ys) + wide * .4), paint)


def draw_tower(im, x, y, tall, across):
    """A lift tower whose crossarm is at (x, y), where the game draws the cable. `across` is the arm, in pixels."""
    ax, ay = across
    sketch(im, (x - abs(ax) - 1, y - abs(ay) - 1, x + abs(ax) + 1, y + tall + 1), lambda d, T: (
        d.line(T([(x, y), (x, y + tall)]), fill=(74, 82, 90, 255), width=6),
        d.line(T([(x - ax, y - ay), (x + ax, y + ay)]), fill=(58, 66, 74, 255), width=6)))


def terminal_place(x, y, way, size, kind):
    """`at(along, across, height)` in the picture for a terminal, which way it points on the ground, and its cable's height."""
    flat = .6                                    # how much the oblique view squashes the ground
    gx, gy = way[0], way[1] / flat; k = math.hypot(gx, gy) or 1; gx, gy = gx / k, gy / k
    high = size * (.30 if kind in ("hood", "enclosed") else .36)             # from the ground up to the cable
    return (lambda u, v, z=0: (x + (u * gx - v * gy) * size, y + (u * gy + v * gx) * size * flat + high - z)), gx, gy, high


def overlap(a, b):
    """How much of `a` is covered by `b`, and of `b` by `a`; each is a list of outlines that make up one shape."""
    every = [p for shape in (*a, *b) for p in shape]; x0, y0 = (min(p[i] for p in every) for i in (0, 1))
    size, masks = tuple(int((max(p[i] for p in every) - o) * 2) + 2 for i, o in enumerate((x0, y0))), []
    for shapes in (a, b):
        m = Image.new("L", size); d = ImageDraw.Draw(m)
        for pts in shapes: d.polygon([((x - x0) * 2, (y - y0) * 2) for x, y in pts], fill=1)
        masks.append(np.asarray(m))
    both = (masks[0] & masks[1]).sum()
    return [both / max(1, m.sum()) for m in masks]


def draw_terminal(im, x, y, way, size, kind, hut=1):
    """The end of a lift. The cable ends at (x, y) and leaves along `way`, a direction in the picture; `size` is the
    length in pixels. `kind` is "hood" (a long enclosed one: gondolas and high-speed chairs), "tram" (a hall the cabins dock in), "wheel" (an open bullwheel
    under a drive housing: fixed chairs) or "post" (surface lifts). `hut` is the side the operator's hut is on, 1 or -1."""
    at, gx, gy, high = terminal_place(x, y, way, size, kind)
    mix = lambda a, b, k: tuple(int(p + (q - p) * k) for p, q in zip(a, b)) + (255,)

    def ring(u0, u1, wide, corner, z, n=5):      # a rounded oblong lying level, with the way each point faces
        out = []
        for cu, cv, a0 in ((u1, wide, 0), (u0, wide, 90), (u0, -wide, 180), (u1, -wide, 270)):
            cu += -corner if cu == u1 else corner; cv += -corner if cv > 0 else corner
            for i in range(n + 1):
                a = math.radians(a0 + 90 * i / n); c, e = math.cos(a), math.sin(a)
                out.append((at(cu + corner * c, cv + corner * e, z), c * gx - e * gy, c * gy + e * gx, c))
        return out

    def paint(d, T):
        q = 5
        def solid(u0, u1, wide, corner, z0, z1, look, snow=True):
            """Stacked level slices; `look(share of the height, how far it faces along the lift)` gives the colour."""
            n = max(4, int((z1 - z0) * q * .8))
            for i in range(n + 1):
                t = i / n; pull = wide * .42 * max(0, (t - .55) / .45) ** 2        # rounds the shoulders
                pts = ring(u0 + pull, u1 - pull, wide - pull, max(.01, corner - pull * .5), z0 + (z1 - z0) * t)
                for a, b in zip(pts, pts[1:] + pts[:1]):
                    lit = max(0, min(1, .5 + .42 * (a[1] + b[1]) / 2 - .12 * (a[2] + b[2]) / 2))
                    c = look(t, (a[3] + b[3]) / 2)
                    d.line(T([a[0], b[0]]), fill=mix([v * .68 for v in c], [min(255, v * 1.08) for v in c], lit), width=4)
                if i == n:
                    d.polygon(T([p[0] for p in pts]), fill=(246, 249, 252, 255) if snow else mix(look(1, 0), (255, 255, 255), .2))
        def leg(u, v, z, wide, c=(84, 92, 100, 255)):
            d.line(T([at(u, v), at(u, v, z)]), fill=c, width=int(wide * q))
        def cabin(u, v, a, b, tall):             # the operator's hut
            foot = [(u-a, v-b), (u+a, v-b), (u+a, v+b), (u-a, v+b)]
            d.polygon(T([(c[0] - tall * .5, c[1] + tall * .15) for c in (at(*p) for p in foot)]), fill=(70, 92, 124, 70))
            mid = at(u, v)[1]
            for (p, o) in zip(foot, foot[1:] + foot[:1]):
                P, O = at(*p), at(*o)
                if (P[1] + O[1]) / 2 < mid: continue
                c = (126, 84, 58) if (P[0] + O[0]) / 2 < at(u, v)[0] else (152, 106, 76)
                d.polygon(T([P, O, at(*o, tall), at(*p, tall)]), fill=c + (255,))
                m = lambda t, z: tuple(P[i] + (O[i] - P[i]) * t - (z if i else 0) for i in (0, 1))
                d.polygon(T([m(.22, tall * .45), m(.78, tall * .45), m(.78, tall * .8), m(.22, tall * .8)]), fill=(62, 84, 104, 255))
            e = 1.22
            d.polygon(T([at(u + (p - u) * e, v + (o - v) * e, tall) for p, o in foot]), fill=(176, 192, 208, 255))
            d.polygon(T([at(u + (p - u) * e, v + (o - v) * e, tall + 1) for p, o in foot]), fill=(248, 250, 252, 255))

        if kind == "tram":
            u0, u1, w = TERMINAL["tram"]; tall, peak, e = high * 1.25, high * 1.75, .06
            d.polygon(T([(p[0][0] - high * .8, p[0][1] + high * .25) for p in ring(u0, u1, w, .02, 0)]), fill=(70, 92, 124, 85))
            walls = [((u1, -w), (u1, w)), ((u0, w), (u0, -w)), ((u1, w), (u0, w)), ((u0, -w), (u1, -w))]
            mid = at((u0 + u1) / 2, 0)[1]
            for i, (p, o) in enumerate(walls):
                P, O = at(*p), at(*o)
                if (P[1] + O[1]) / 2 < mid: continue                     # faces away
                c = mix((112, 118, 126), (176, 182, 188), max(0, min(1, .5 + ((P[0] + O[0]) / 2 - at((u0 + u1) / 2, 0)[0]) / size)))
                top = [at((p[0] + o[0]) / 2, 0, peak)] if i < 2 else []
                d.polygon(T([P, O, at(*o, tall), *top, at(*p, tall)]), fill=c)
                m = lambda t, z: tuple(P[j] + (O[j] - P[j]) * t - (z if j else 0) for j in (0, 1))
                for a, b in ((.12, .45), (.55, .88)) if i < 2 else ((.12, .30), (.41, .59), (.70, .88)):
                    lo, hi = (tall * .22, tall * .92) if i == 0 else (tall * .5, tall * .74)         # docks in front, else windows
                    d.polygon(T([m(a, lo), m(b, lo), m(b, hi), m(a, hi)]), fill=(40, 48, 58, 255) if i == 0 else (62, 84, 104, 255))
            for v in sorted((-1, 1), key=lambda v: at(0, v)[1]):
                roof = [at(u0 - e, v * (w + e), tall * .96), at(u1 + e, v * (w + e), tall * .96), at(u1 + e, 0, peak), at(u0 - e, 0, peak)]
                d.polygon(T(roof), fill=(248, 250, 252, 255) if at(0, v)[0] >= at(0, 0)[0] else (204, 216, 228, 255))
                d.line(T(roof[:2]), fill=(92, 98, 108, 255), width=4)
            return
        side = .40 if kind == "hood" else .36
        shack = lambda: cabin(.34, side * hut, .085, .075, size * .13)
        behind = at(.3, side * hut)[1] < at(.3, 0)[1]
        if kind != "post" and behind: shack()
        if kind == "hood":
            d.polygon(T([(p[0][0] - high * .7, p[0][1] + high * .2) for p in ring(-.22, .78, .17, .13, 0)]), fill=(70, 92, 124, 85))
            for u in (.0, .55):
                d.polygon(T([p[0] for p in ring(u - .07, u + .07, .07, .02, 0)]), fill=(150, 160, 170, 255))      # footing
                leg(u, 0, high * .9, max(1.6, size * .075))
            def look(t, front):
                if front > .75 and t < .72: return (40, 48, 58)         # the open end the cable comes through
                if .30 < t < .62: return (58, 78, 98)                   # windows
                return (196, 204, 212) if t < .8 else (226, 232, 238)
            solid(-.22, .78, .17, .13, high * .62, high * .62 + size * .24, look)
        else:
            big = kind == "wheel"
            d.polygon(T([(p[0][0] - high * .6, p[0][1] + high * .2) for p in ring(-.2, .5 if big else .15, .15, .1, 0)]), fill=(70, 92, 124, 75))
            if big:
                leg(.42, -.09, high * .95, 1.3); leg(.42, .09, high * .95, 1.3)
            d.polygon(T([p[0] for p in ring(-.08, .08, .08, .03, 0)]), fill=(150, 160, 170, 255))
            leg(0, 0, high, max(1.6, size * .09))
            wide = .2 if big else .14
            wheel = [at(wide * math.cos(a), wide * math.sin(a), high) for a in np.linspace(0, 2 * math.pi, 40)]
            d.polygon(T(wheel), fill=(206, 216, 226, 255))
            for a in (0, 60, 120):
                a = math.radians(a); c, e = wide * math.cos(a), wide * math.sin(a)
                d.line(T([at(c, e, high), at(-c, -e, high)]), fill=(70, 78, 88, 255), width=3)
            d.line(T(wheel), fill=(44, 52, 62, 255), width=6, joint="curve")
            if big:
                solid(.04, .56, .085, .03, high * 1.02, high * 1.02 + size * .15,
                      lambda t, front: (54, 92, 78) if t < .75 else (70, 112, 96))
        if kind != "post" and not behind: shack()
    sketch(im, (x - size * 1.1, y - size * .9, x + size * 1.1, y + size * 1.1), paint)


def draw_station(im, x, y, way, size, kind, hut=1):
    """As `draw_terminal`, but in better proportion to the houses and trees. `kind` is "enclosed" (gondolas and high-speed chairs), "hall" (the glass
    hall of a tram), "open" (a bullwheel in a steel frame: fixed chairs) or "tow" (surface lifts)."""
    at, gx, gy, high = terminal_place(x, y, way, size, kind)
    u0, u1, w = TERMINAL[kind]; q = 8
    snow, edge, steel, dark = (248, 251, 253), (70, 78, 88), (84, 93, 103), (38, 46, 56)

    def paint(d, T):
        def shadow(a, b, v, tall): d.polygon(T([(p[0] - tall * .75, p[1] + tall * .25) if n else p for n in (0, 1) for p in (at(a, -v), at(b, -v), at(b, v), at(a, v))][4:]), fill=(70, 92, 124, 85))
        def face(pts, c):                            # only if it's turned to the viewer; `pts` go round clockwise as seen from outside
            p = [at(*k) for k in pts]
            if sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(p, p[1:] + p[:1])) <= 0: return False
            d.polygon(T(p), fill=tuple(c) + (255,)); return True
        def lit(c, nx, ny): k = .84 + .2 * (nx * gx - ny * gy); return tuple(int(min(255, v * k)) for v in c)       # light from the right
        def bar(a, b, wide, c=steel): d.line(T([at(*a), at(*b)]), fill=c + (255,), width=max(1, int(wide * q)))
        def solid(side, v, wall, front, back, roof=snow, inner=None):
            """`side` is its outline seen from the side, as (along, height) from the back foot up and over to the front; `v` its half width."""
            for a, b in zip(side, side[1:] + side[:1]):
                rise, run = b[1] - a[1], (b[0] - a[0]) * size
                c = roof if run > abs(rise) * .9 else lit(back if rise > 0 else front, -1 if rise > 0 else 1, 0)
                face([(a[0], v, a[1]), (a[0], -v, a[1]), (b[0], -v, b[1]), (b[0], v, b[1])], c)
            for s in (-1, 1):
                pts = [(u, s * v, z) for u, z in side]
                if face(pts if s > 0 else pts[::-1], lit(wall, 0, s)) and inner: inner(s)
        def box(a, b, v0, v1, z0, z1, wall, roof=snow):
            for s, v in ((-1, v0), (1, v1)):
                pts = [(a, v, z0), (a, v, z1), (b, v, z1), (b, v, z0)]; face(pts if s > 0 else pts[::-1], lit(wall, 0, s))
            for s, u in ((-1, a), (1, b)):
                pts = [(u, v1, z0), (u, v0, z0), (u, v0, z1), (u, v1, z1)]; face(pts if s < 0 else pts[::-1], lit(wall, s, 0))
            face([(a, v1, z1), (a, v0, z1), (b, v0, z1), (b, v1, z1)], roof)
        def cabin(a, wide, off, tall):               # the operator's hut
            v = off * hut; shadow_ = [at(a + p * wide, v + o * wide) for p, o in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
            d.polygon(T([(p[0] - tall * .6, p[1] + tall * .2) for p in shadow_]), fill=(70, 92, 124, 80))
            box(a - wide, a + wide, v - wide, v + wide, 0, tall, (156, 108, 76))
            box(a - wide * 1.25, a + wide * 1.25, v - wide * 1.25, v + wide * 1.25, tall, tall * 1.22, (120, 134, 150))

        if kind == "hall":
            tall, over = size * .40, .05
            shadow(u0, u1, w, tall)
            glass = [(u0, 0), (u0, tall * .92), (u1, tall * 1.12), (u1, 0)]
            def panes(s):
                v = s * w; top = lambda u: tall * (.92 + .2 * (u - u0) / (u1 - u0))
                d.polygon(T([at(u0, v), at(u1, v), at(u1, v, tall * .2), at(u0, v, tall * .2)]), fill=lit((166, 166, 162), 0, s) + (255,))
                d.polygon(T([at(u0, v, top(u0)), at(u0 + .5, v, top(u0 + .5)), at(u0 + .25, v, tall * .2), at(u0, v, tall * .2)]), fill=(214, 232, 244, 70))
                for k in range(8): u = u0 + (u1 - u0) * k / 7; bar((u, v, tall * .2), (u, v, top(u)), size * .012, (206, 216, 226))
                bar((u0, v, tall * .58), (u1, v, tall * .62), size * .01, (206, 216, 226))
            solid(glass, w, (104, 142, 172), (120, 158, 186), (104, 142, 172), inner=panes)
            if gy > -.05:                            # the open end, with a bay for each cabin
                for s in (-1, 1):
                    a, b = s * w * .12, s * w * .88
                    d.polygon(T([at(u1, a, tall * .1), at(u1, b, tall * .1), at(u1, b, tall * .98), at(u1, a, tall * .98)]), fill=dark + (255,))
            else:
                for k in range(5): v = -w + 2 * w * k / 4; bar((u0, v, 0), (u0, v, tall * .92), size * .012, (206, 216, 226))
            e = [(u0 - over, tall * .92), (u0 - over, tall * 1.03), (u1 + over * 1.6, tall * 1.27), (u1 + over * 1.6, tall * 1.15)]
            solid(e, w + over, (120, 130, 142), (120, 130, 142), (120, 130, 142))
            return
        big = kind == "open"
        behind = at(.3, .4 * hut)[1] < at(.3, 0)[1]
        if kind == "enclosed":
            hut_ = lambda: cabin(.42, .07, .36, size * .15)
            shadow(u0, u1, w, high)
            if behind: hut_()
            for u in (-.02, .5):
                for v in (-.07, .07): bar((u, v, 0), (u, v, high * .8), size * .04)
            z = lambda k: size * k
            side = [(-.25, z(.21)), (-.25, z(.36)), (-.17, z(.45)), (.64, z(.45)), (.75, z(.37)), (.75, z(.24)), (.70, z(.21))]
            def band(s):
                v = s * w
                d.polygon(T([at(-.25, v, z(.27)), at(.75, v, z(.27)), at(.75, v, z(.365)), at(-.25, v, z(.355))]), fill=(56, 82, 108, 255))
                for u in (-.05, .15, .35, .55): bar((u, v, z(.27)), (u, v, z(.36)), size * .012, (176, 190, 204))
            solid(side, w, (222, 227, 232), dark, (196, 204, 212), inner=band)
            face([(-.25, w, z(.36)), (-.25, -w, z(.36)), (-.17, -w, z(.45)), (-.17, w, z(.45))], (232, 238, 244))
            face([(.64, w, z(.45)), (.64, -w, z(.45)), (.75, -w, z(.37)), (.75, w, z(.37))], (222, 230, 238))
            if not behind: hut_()
            return
        wide = .27 if big else .2
        hut_ = lambda: cabin(.3, .17, .62, size * .32)
        shadow(u0, u1 if big else .1, w * .8, high)
        if big and behind: hut_()
        bar((0, 0, 0), (0, 0, high), size * (.12 if big else .16))
        if big:
            for v in (-.13, .13): bar((.58, v, 0), (.58, v, high), size * .07)
        ring = [at(wide * math.cos(a), wide * math.sin(a), high) for a in np.linspace(0, 2 * math.pi, 40)]
        d.polygon(T(ring), fill=(214, 224, 234, 255))
        bar((-wide, 0, high), (wide, 0, high), size * .035); bar((0, -wide, high), (0, wide, high), size * .035)
        d.line(T(ring), fill=dark + (255,), width=max(3, int(size * .075 * q)), joint="curve")
        if big: box(-.02, .7, -.13, .13, high * 1.04, high * 1.04 + size * .17, (92, 108, 124))
        if big and not behind: hut_()
    sketch(im, (x - size * 1.15, y - size * .9, x + size * 1.15, y + size * 1.1), paint, q)


def draw_tram_tower(im, x, y, tall):
    """One of the few tall steel towers of a tram, spreading towards the ground; the cable crosses its top at (x, y)."""
    def paint(d, T):
        steel, half = (78, 86, 95, 255), lambda t: tall * (.045 + .13 * t)           # t is 0 at the top, 1 at the foot
        d.polygon(T([(x - tall * .5, y + tall * 1.05), (x + half(1), y + tall), (x - half(1), y + tall)]), fill=(70, 92, 124, 70))
        for side in (-1, 1): d.line(T([(x + side * half(0), y), (x + side * half(1), y + tall)]), fill=steel, width=6)
        steps = [0, .22, .46, .72, 1]
        for n, (a, b) in enumerate(zip(steps, steps[1:])):
            for k in (-1, 1): d.line(T([(x + k * half(a), y + a * tall), (x - k * half(b), y + b * tall)]), fill=steel, width=3)
        d.line(T([(x - tall * .24, y), (x + tall * .24, y)]), fill=(58, 66, 74, 255), width=8)
    sketch(im, (x - tall * .55, y - 2, x + tall * .55, y + tall * 1.1), paint)


def draw_tram_cabin(im, x, y, size):
    """A tram's large cabin, `size` pixels wide, hanging from the cable at (x, y)."""
    def paint(d, T):
        w, top, low = size / 2, y + size * .55, y + size * 1.2
        d.line(T([(x - w * .4, y), (x + w * .4, y)]), fill=(58, 66, 74, 255), width=6)
        d.line(T([(x, y), (x, top)]), fill=(58, 66, 74, 255), width=5)
        d.rectangle(T([(x - w, top), (x + w, low)]), fill=(168, 38, 40, 255))
        d.rectangle(T([(x + w * .55, top), (x + w, low)]), fill=(132, 30, 34, 255))
        for a in (-.86, -.38, .10, .62): d.rectangle(T([(x + a * w, top + size * .12), (x + (a + .32) * w, top + size * .36)]), fill=(196, 216, 230, 255))
        d.rectangle(T([(x - w, top - size * .07), (x + w, top)]), fill=(246, 249, 252, 255))
    sketch(im, (x - size * .6, y - 2, x + size * .6, y + size * 1.3), paint)


def draw_gondola_car(im, x, y, size):
    """A tram's cabin in better proportion than `draw_tram_cabin`: rounded, with a wide band of glass, on a slim arm from its carriage."""
    def paint(d, T):
        w, top, low = size / 2, y + size * .42, y + size * 1.02
        line = lambda a, b, wide, c=(58, 66, 74, 255): d.line(T([a, b]), fill=c, width=max(2, int(size * wide * 8)))
        line((x - w * .55, y), (x + w * .55, y), .07)
        line((x, y), (x, top), .06)
        body = lambda a, b, c, e, r, fill: d.rounded_rectangle([*T([(a, b)])[0], *T([(c, e)])[0]], radius=size * r * 8, fill=fill)
        body(x - w, top, x + w, low, .13, (176, 40, 42, 255))
        body(x - w * .94, top + size * .12, x + w * .94, top + size * .35, .05, (44, 62, 80, 255))
        for a in (-.5, 0, .5): line((x + a * w, top + size * .12), (x + a * w, top + size * .35), .03, (176, 40, 42, 255))
        body(x - w * .9, top - size * .06, x + w * .9, top + size * .05, .05, (248, 251, 253, 255))
    sketch(im, (x - size * .6, y - 2, x + size * .6, y + size * 1.15), paint, 8)


def draw_chair(im, x, y, size, cabin):
    sketch(im, (x - size, y, x + size, y + size * 2.4), lambda d, T: (
        d.line(T([(x, y), (x, y + size)]), fill=(70, 74, 80, 255), width=3),
        d.rectangle(T([(x - size * .7, y + size), (x + size * .7, y + size * (2.2 if cabin else 1.6))]),
                    fill=(168, 38, 40, 255) if cabin else (62, 66, 72, 255))))
