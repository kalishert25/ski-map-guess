"""The ground: how steep a trail is, and what color the snow and rock are."""
import math
import numpy as np
from PIL import Image, ImageDraw, ImageFilter


def blur(a, r):
    k = np.ones(2 * r + 1) / (2 * r + 1)
    for ax in (0, 1):
        for _ in range(2):
            a = np.apply_along_axis(lambda s: np.convolve(np.pad(s, r, "edge"), k, "valid"), ax, a)
    return a


def steepness(parts, dem, over=50):
    """The angle, in degrees, of a trail's steepest stretch of `over` metres (all of it, if it's shorter), measured on the ground."""
    lines, ky = [], 111320.0
    kx = ky * math.cos(math.radians(parts[0][1][0]))
    for area, la, lo in parts:                   # pieces drawn end to end are one line
        line = [*zip(la, lo)]
        for other in lines if not area else []:
            if other[-1] == line[0]: other += line[1:]
            elif other[-1] == line[-1]: other += line[-2::-1]
            elif other[0] == line[-1]: other[:0] = line[:-1]
            elif other[0] == line[0]: other[:0] = line[:0:-1]
            else: continue
            break
        else:
            if not area: lines.append(line)
    best = [(0, 0)]                              # (long enough to trust, slope)
    for line in lines + [[*zip(la, lo)] for area, la, lo in parts if not area]:
        la, lo = np.array(line).T
        d = np.r_[0, np.cumsum(np.hypot(np.diff(la) * ky, np.diff(lo) * kx))]
        if d[-1] < 1: continue
        at = np.linspace(0, d[-1], max(2, int(d[-1] / 5) + 1)); h = dem.at(np.interp(at, d, la), np.interp(at, d, lo))
        n = min(len(at) - 1, round(over / at[1]))
        best.append((over if at[n] > over * .9 else at[n], np.abs(h[n:] - h[:-n]).max() / at[n]))
    for area, la, lo in parts:                   # a region, like some glades: a typical way down, not its steepest corner
        if not area: continue
        y, x = (la - la[0]) * ky, (lo - lo[0]) * kx
        X, Y = map(np.ravel, np.meshgrid(np.arange(x.min(), x.max(), 5), np.arange(y.min(), y.max(), 5)))
        def inside(px, py):
            hit = np.zeros(px.shape, bool)
            for ax, ay, bx, by in zip(x, y, x[1:], y[1:]):
                if ay != by: hit ^= ((ay > py) != (by > py)) & (px < ax + (py - ay) * (bx - ax) / (by - ay))
            return hit
        height = lambda px, py: dem.at(la[0] + py / ky, lo[0] + px / kx)
        ok = inside(X, Y); X, Y = X[ok], Y[ok]
        if len(X) < 3: continue
        gx, gy, _ = np.linalg.lstsq(np.c_[X, Y, np.ones(len(X))], height(X, Y), rcond=None)[0]
        dx, dy = -np.array([gx, gy]) / max(math.hypot(gx, gy), 1e-9)      # downhill, over the whole region
        along, across = x * dx + y * dy, y * dx - x * dy
        at = np.arange(along.min(), along.max(), 5.)
        for far in (over, over / 2):             # the steepest stretch of each of the runs side by side, 10 m apart
            n, runs = round(far / 5), []
            for c in np.arange(across.min() + 5, across.max(), 10):
                px, py = at * dx - c * dy, at * dy + c * dx
                ok = inside(px, py); h = height(px, py)
                drops = [(h[i] - h[i + n]) / far for i in range(len(at) - n) if ok[i:i + n + 1].all()]
                if drops: runs.append(max(0, *drops))
            if runs: best.append((far, float(np.median(runs)))); break
    longest = max(b[0] for b in best)            # short scraps count only when there's nothing longer
    return round(math.degrees(math.atan(max(slope for size, slope in best if size == longest))), 2)


def patches(rng, shape, cell):
    """Smooth noise from 0 to 1, evenly spread, varying over about `cell` pixels."""
    a = rng.random((shape[0] // cell + 3, shape[1] // cell + 3))
    a = Image.fromarray((a * 255).astype("uint8")).resize((shape[1], shape[0]), Image.BICUBIC)
    a = np.asarray(a).astype(int)
    return (np.cumsum(np.bincount(a.ravel(), minlength=256)) / a.size)[a]


def cloud(rng, X, Y, wide, tall, slant=0.):
    """Smooth noise, 0 to 1, in patches of that size; slant leans them to the right going down."""
    u, v = (X - slant * Y) / wide, Y / tall; u = u - u.min()
    g = rng.random((int(v.max()) + 3, int(u.max()) + 3)); i, j = v.astype(int), u.astype(int); u, v = u - j, v - i
    u, v = u * u * (3 - 2 * u), v * v * (3 - 2 * v)
    return g[i, j] * (1-u) * (1-v) + g[i, j+1] * u * (1-v) + g[i+1, j] * (1-u) * v + g[i+1, j+1] * u * v


def sculpt(H, step, light, runs, rocky=0):
    """Colors bare ground by its real shape, from fine laser heights: rock where it's steep, snow lying in the hollows between ribs, lit
    from one side with the shadows that ridges and ribs throw. `runs` is 1 along the trails, which stay snow; `rocky` is how many degrees less steep
    ground can be and still show rock. Gives a color for each spot."""
    soft = lambda a, m: blur(a, max(1, round(m / step)))
    ease = lambda a, lo, hi: (lambda k: k * k * (3 - 2 * k))(np.clip((a - lo) / (hi - lo), 0, 1))
    gy, gx = np.gradient(H, step); steep = np.degrees(np.arctan(np.hypot(gx, gy))); up_ = np.sqrt(gx**2 + gy**2 + 1)
    facing = lambda v: (-gx * v[0] - gy * v[1] + v[2]) / up_ / np.linalg.norm(v)
    near, wide = H - soft(H, 7), H - soft(H, 22)                 # above 0 on a rib, below 0 in a gully
    dark = np.zeros(H.shape); flat = math.hypot(light[0], light[1])
    for k in range(1, 90):                                       # is there higher ground toward the light?
        far = (k + k * k / 60) * step; i, j = round(far * light[1] / flat / step), round(far * light[0] / flat / step)
        edge = np.full(H.shape, -1e9)
        a, b = np.s_[max(0, -i):H.shape[0] - max(0, i)], np.s_[max(0, -j):H.shape[1] - max(0, j)]
        edge[a, b] = H[max(0, i):H.shape[0] - max(0, -i), max(0, j):H.shape[1] - max(0, -j)]
        dark = np.maximum(dark, np.clip((edge - H - far * light[2] / flat) / (1.5 + far * .06), 0, 1))
    sun = np.clip(facing(light), 0, 1) * (1 - soft(dark, 2) * .9)
    side = np.clip(facing((-.75, -.45, .38)), 0, 1)              # the sky's light, low from the left, shows the ribs inside a shadow
    hollow = np.clip(-near / 2.2, 0, 1) * .45 + np.clip(-wide / 9, 0, 1) * .55; rib = np.clip(near / 2.2, 0, 1) * .5 + np.clip(wide / 9, 0, 1) * .5

    rng = np.random.default_rng(7); Y, X = np.mgrid[0:H.shape[0], 0:H.shape[1]].astype(float) * step; noise = lambda *size: cloud(rng, X, Y, *size)
    grain = .5 * noise(9, 9) + .3 * noise(4.5, 4.5) + .2 * noise(30, 30)
    rock = ease(steep + 14 * rib - 15 * hollow + (grain - .5) * 15 + rocky, 40, 48) * (1 - ease(runs, .15, .7))
    shelf = np.abs(((H + 5 * noise(60, 60) + 2 * noise(14, 14)) / 13) % 1 - .5) * 2      # level beds, with snow lying along some of them
    rock = rock * (1 - .75 * ease(shelf, .80, .97) * ease(noise(38, 38), .42, .62))
    tilt = np.clip(near / 1.6, -1, 1) * .5 + np.clip(wide / 8, -1, 1) * .5
    snow = np.clip(.02 + .72 * sun ** 1.25 + .30 * side + .20 * tilt - .16 * hollow, 0, 1)[..., None]
    snow = np.where(snow < .5, np.array([112, 143, 194.]) + (np.array([190, 210, 232.]) - np.array([112, 143, 194.])) * snow * 2,
                    np.array([190, 210, 232.]) + (np.array([253, 254, 254.]) - np.array([190, 210, 232.])) * (snow * 2 - 1))
    streak = .6 * noise(3.2, 3.2) + .4 * noise(7, 7)              # cracks and faces too small for the laser
    lit = np.clip(-.10 + .42 * sun + .50 * side ** 1.6 + .30 * tilt + (streak - .5) * .55, 0, 1)[..., None]
    stone = np.array([22, 35, 70.]) * (1 - lit) + np.array([138, 152, 182.]) * lit
    rock = (rock * .95)[..., None]
    return snow * (1 - rock) + stone * rock

# Rock painted by hand, only for Jay Peak. Remove these two when it moves to "relief".
def paint_cliffs(im, outline, bands, seed):
    """Paints a rocky face onto the slope, before any trees: cool shade under a bright lip, and bare rock along `bands`
    (half its width, line), broken up by snow and by chutes running down through it. All in pixels of the picture. Gives where
    trees are scarce: the corner, and how bare each pixel is."""
    rng = np.random.default_rng(seed); pad = 30
    x0, y0 = (int(v) - pad for v in np.min(outline, 0)); x1, y1 = (int(v) + pad for v in np.max(outline, 0))
    Y, X = np.mgrid[0:y1 - y0, 0:x1 - x0].astype(float); shape = X.shape
    noise = lambda *size: cloud(rng, X, Y, *size)
    def mask(draw, soft):
        m = Image.new("L", shape[::-1]); draw(ImageDraw.Draw(m))
        return np.asarray(m.filter(ImageFilter.GaussianBlur(soft))) / 255.
    spot = [(float(x - x0), float(y - y0)) for x, y in outline]
    ragged = (noise(26, 40) - .5) * 9 + (noise(7, 12) - .5) * 5                      # the lip isn't a straight line
    inside = mask(lambda d: d.polygon(spot, fill=255), 1)
    inside = inside[np.clip(Y + ragged, 0, shape[0] - 1).astype(int), X.astype(int)]
    def lifted(d):                               # the same outline drawn upwards too, so only the sides and foot fade out
        for up in range(0, 90, 6): d.polygon([(x, y - up) for x, y in spot], fill=255)
    face = inside * np.clip(mask(lifted, 15) * 2 - .9, 0, 1)

    chute = np.clip((.36 - noise(21, 170, .6)) / .09, 0, 1) * (.6 + .4 * noise(9, 60, .6))        # snow running down
    rock = np.zeros(shape)
    for half, line in bands:
        line = np.array(line, float) - (x0, y0); a, d = line[:-1], np.diff(line, axis=0); far = np.full(shape, 1e9)
        for (ax, ay), (dx, dy) in zip(a, d):
            k = np.clip(((X - ax) * dx + (Y - ay) * dy) / max(dx * dx + dy * dy, 1e-9), 0, 1)
            far = np.minimum(far, np.hypot(X - ax - k * dx, Y - ay - k * dy))
        rock = np.maximum(rock, 1.15 - far / (half * (.30 + 1.35 * noise(34, 26))))
    grain = .42 * noise(11, 13, .25) + .33 * noise(4, 9, .35) + .25 * noise(2.2, 4.5, .35)          # broken along the fall line
    ledge = noise(16, 3.2, -1.2)                                                      # snow lying on small ledges
    cover = np.clip((np.clip(rock, 0, 1) * .95 + (grain - .5) * 1.5 - .27 - .30 * (ledge > .68)) / .14, 0, 1) * face * (1 - chute)
    relief = np.gradient(grain, axis=1) * 3.2 - np.gradient(grain, axis=0) * 1.5     # lit from the upper left, only slightly
    tone = np.clip(.5 + relief + (noise(5, 8, .35) - .5) * .7, 0, 1)[..., None]

    img = np.asarray(im.crop((x0, y0, x1, y1)).convert("RGB")).astype(float)
    shade = (face * (.92 - .6 * chute) * (.8 + .2 * noise(40, 50, .5)))[..., None]
    img = img * (1 - shade * (1 - np.array([.80, .87, .955])))
    stone = np.array([62, 74, 94.]) * (1 - tone) + np.array([140, 152, 170.]) * tone
    img = img * (1 - cover[..., None] * .9) + stone * cover[..., None] * .9
    im.paste(Image.fromarray(np.clip(img, 0, 255).astype("uint8")), (x0, y0))
    return x0, y0, np.maximum(chute * 1.0, np.clip(rock * 1.6, 0, 1) * .62) * face


def paint_scrub(im, outline, way, seed):
    """Paints an open, windblown face onto the slope: brush poking through the snow, and small ledges of rock. Gives where trees
    are scarce, as paint_cliffs does: they stand in clumps, away from the line `way`. All in pixels of the picture."""
    rng = np.random.default_rng(seed); pad = 12
    x0, y0 = (int(v) - pad for v in np.min(outline, 0)); x1, y1 = (int(v) + pad for v in np.max(outline, 0))
    Y, X = np.mgrid[0:y1 - y0, 0:x1 - x0].astype(float)
    noise = lambda *size: cloud(rng, X, Y, *size)
    m = Image.new("L", X.shape[::-1]); ImageDraw.Draw(m).polygon([(float(x - x0), float(y - y0)) for x, y in outline], fill=255)
    face = np.asarray(m.filter(ImageFilter.GaussianBlur(4))) / 255.
    far = np.min([np.hypot(X - x + x0, Y - y + y0) for x, y in way], 0)
    clump = np.clip((noise(20, 30, -.15) * .7 + noise(8, 11) * .3 - .41) / .10, 0, 1) * np.clip((far - 6) / 5, 0, 1)
    brush = np.clip((noise(2.6, 2.2) - .58) / .25, 0, 1) * np.clip((noise(15, 18) - .52) / .2 + clump * .5, 0, 1) * .42
    ledge = np.clip((noise(15, 4.2, -.5) - .66) / .07, 0, 1) * np.clip((noise(30, 24) - .44) / .10, 0, 1) * (.45 + .55 * noise(2.2, 3))
    img = np.asarray(im.crop((x0, y0, x1, y1)).convert("RGB")).astype(float)
    img *= 1 - (face * .10 * noise(11, 60, -.15))[..., None] * np.array([1.3, 1, .6])                # faint furrows downhill
    for cover, c in ((brush, (104, 116, 112)), (ledge, (74, 82, 97))):
        cover = (cover * face)[..., None]; img = img * (1 - cover) + np.array(c, float) * cover
    im.paste(Image.fromarray(np.clip(img, 0, 255).astype("uint8")), (x0, y0))
    return x0, y0, 1 - clump * .92
