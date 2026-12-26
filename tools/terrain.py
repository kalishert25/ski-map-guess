"""The ground: how steep a trail is, and what color the snow and rock are."""
import math
from concurrent.futures import ThreadPoolExecutor
import numpy as np
from PIL import Image


def bands(work, count, size=64):
    """Runs work(first, end) on that many rows in bands, several at a time: quicker than all at once, even on one processor."""
    with ThreadPoolExecutor(4) as pool: return list(pool.map(lambda a: work(a, min(count, a + size)), range(0, count, size)))


def blur(a, r):
    n = 2 * r + 1
    for ax in (0, 1):                            # an even average, twice each way, from running totals
        for _ in range(2):
            edge = [(r + 1, r) if i == ax else (0, 0) for i in (0, 1)]
            t = np.cumsum(np.pad(a, edge, "edge"), axis=ax)
            a = (t[n:] - t[:-n] if ax == 0 else t[:, n:] - t[:, :-n]) / n
    return a


def shadows(H, step, light):
    """How far each spot is in the shadow of higher ground toward the light, 0 to 1. Done in bands of rows, several at a time."""
    dark, flat, (rows, cols) = np.zeros(H.shape), math.hypot(light[0], light[1]), H.shape
    looks = []
    for k in range(1, 90):
        far = (k + k * k / 60) * step
        looks.append((round(far * light[1] / flat / step), round(far * light[0] / flat / step), far * light[2] / flat, 1.5 + far * .06))

    def band(top, end):
        room = np.empty((end - top, cols))
        for i, j, rise, soft in looks:
            a0, a1, b0, b1 = max(top, -i), min(end, rows - i), max(0, -j), min(cols, cols - j)
            if a0 >= a1 or b0 >= b1: continue
            t = np.subtract(H[a0 + i:a1 + i, b0 + j:b1 + j], H[a0:a1, b0:b1], out=room[:a1 - a0, :b1 - b0])
            t -= rise; t /= soft; d = dark[a0:a1, b0:b1]; np.maximum(d, t, out=d)
    bands(band, rows)
    return np.minimum(dark, 1, out=dark)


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


def cloud(rng, x, y, wide, tall):
    """Smooth noise, 0 to 1, in patches of that size, for a grid with these columns and rows. Gives a function for some of the rows."""
    u, v = x / wide, y / tall
    g = rng.random((int(v.max()) + 3, int(u.max()) + 3)); i, j = v.astype(int), u.astype(int); u, v = u - j, v - i
    u, v = u * u * (3 - 2 * u), v * v * (3 - 2 * v)
    def rows(part):
        a = g[i[part]] * (1 - v[part])[:, None] + g[i[part] + 1] * v[part][:, None]
        return a[:, j] * (1 - u) + a[:, j + 1] * u
    return rows


def sculpt(H, step, light, runs, rocky=0, dusted=0, stone=None):
    """Colors bare ground by its real shape, from fine laser heights: rock where it's steep, snow lying in the hollows between ribs, lit
    from one side with the shadows that ridges and ribs throw. `runs` is 1 along the trails, which stay snow; `rocky` is how many degrees less steep
    ground can be and still show rock, and `dusted` (0 to 1)
    is how much snow lies over the rock, leaving lighter, broken bits. `stone` is the rock's color in the shade and in the sun, if it isn't
    blue-gray. Gives a color for each spot."""
    soft = lambda a, m: blur(a, max(1, round(m / step)))
    ease = lambda a, lo, hi: (lambda k: k * k * (3 - 2 * k))(np.clip((a - lo) / (hi - lo), 0, 1))
    slopes, nears, wides = np.gradient(H, step), H - soft(H, 7), H - soft(H, 22)      # above 0 on a rib, below 0 in a gully
    dark = soft(shadows(H, step, light), 2)
    rng = np.random.default_rng(7); y, x = (np.arange(n) * float(step) for n in H.shape); out = np.empty(H.shape + (3,))
    clouds = [cloud(rng, x, y, *size) for size in ((9, 9), (4.5, 4.5), (30, 30), (60, 60), (14, 14), (38, 38), (3.2, 3.2), (7, 7),
                                                   *(((45, 12), (12, 5)) if stone else ()), *(((11, 6), (4, 3)) if dusted else ()))]
    deep, mid, high = np.array([112, 143, 194.]), np.array([190, 210, 232.]), np.array([253, 254, 254.])       # snow, from shade to sun

    def band(first, end):
        part = slice(first, end); (gy, gx), near, wide = (g[part] for g in slopes), nears[part], wides[part]
        noise = iter([c(part) for c in clouds]); more = lambda *much: sum(k * next(noise) for k in much)       # some of each, in order
        steep = np.degrees(np.arctan(np.hypot(gx, gy))); up_ = np.sqrt(gx**2 + gy**2 + 1)
        facing = lambda v: (-gx * v[0] - gy * v[1] + v[2]) / up_ / np.linalg.norm(v)
        sun = np.clip(facing(light), 0, 1) * (1 - dark[part] * .9)
        side = np.clip(facing((-.75, -.45, .38)), 0, 1)          # the sky's light, low from the left, shows the ribs inside a shadow
        hollow = np.clip(-near / 2.2, 0, 1) * .45 + np.clip(-wide / 9, 0, 1) * .55; rib = np.clip(near / 2.2, 0, 1) * .5 + np.clip(wide / 9, 0, 1) * .5
        grain = more(.5, .3, .2)
        rock = ease(steep + 14 * rib - 15 * hollow + (grain - .5) * 15 + rocky, 40, 48) * (1 - ease(runs[part], .15, .7))
        shelf = np.abs(((H[part] + more(5, 2)) / 13) % 1 - .5) * 2       # level beds, with snow lying along some of them
        rock = rock * (1 - .75 * ease(shelf, .80, .97) * ease(more(1), .42, .62))
        tilt = np.clip(near / 1.6, -1, 1) * .5 + np.clip(wide / 8, -1, 1) * .5
        snow = np.clip(.02 + .72 * sun ** 1.25 + .30 * side + .20 * tilt - .16 * hollow, 0, 1)[..., None]
        snow = np.where(snow < .5, deep + (mid - deep) * snow * 2, mid + (high - mid) * (snow * 2 - 1))
        streak = more(.6, .4)                                    # cracks and faces too small for the laser
        lit = np.clip(-.10 + .42 * sun + .50 * side ** 1.6 + .30 * tilt + (streak - .5) * .55, 0, 1)[..., None]
        if stone:                                                # beds and patches of it are rustier or grayer than others
            rust = (more(.6, .4) - .5)[..., None] * np.array([18, 2, -13.])
            face = np.array(stone[0], float) * (1 - lit) + np.array(stone[1], float) * lit + rust * (.4 + .6 * lit)
        else: face = np.array([22, 35, 70.]) * (1 - lit) + np.array([138, 152, 182.]) * lit
        if dusted:
            face = face + (np.array([168, 178, 196.]) + 60 * (lit - .5) - face) * dusted * .7
            rock = rock * (1 - dusted * (1 - ease(more(.6, .4), .50, .60)))       # only the highest bits stick out
        rock = (rock * .95)[..., None]
        out[part] = snow * (1 - rock) + face * rock
    bands(band, len(H))
    return out
