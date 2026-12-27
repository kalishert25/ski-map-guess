"""Bends the picture so the mountain sits the way the resort's own map draws it."""
import numpy as np
from terrain import bands


def fit_bend(src, dst, size, slack=.004):
    """A smooth bend of the picture that carries the points `src` to `dst` (nearly: `slack` evens out odd ones).
    Returns both directions: `there` for places on the plain picture, `back` for pixels of the bent one."""
    unit, cell = float(size[0]), 10
    a, b = np.asarray(dst, float) / unit, np.asarray(src, float) / unit

    def kernel(p, q):
        d = (p[:, :1] - q[None, :, 0]) ** 2 + (p[:, 1:] - q[None, :, 1]) ** 2
        return np.where(d > 0, d * np.log(d + 1e-12), 0) / 2

    def spline(a, b):                        # thin-plate spline
        side = np.c_[np.ones(len(a)), a]
        m = np.block([[kernel(a, a) + slack * np.eye(len(a)), side], [side.T, np.zeros((3, 3))]])
        c = np.linalg.solve(m, np.r_[b, np.zeros((3, 2))])
        return lambda p: np.concatenate(bands(lambda i, j: np.c_[kernel(p[i:j], a), np.ones(j - i), p[i:j]] @ c, len(p), 1000)) \
            if len(p) > 1000 else np.c_[kernel(p, a), np.ones(len(p)), p] @ c
    exact, guess = spline(a, b), spline(b, a)
    # worked out on a grid reaching past the edges, then read off in between
    edge = 200
    gx, gy = np.arange(-edge, size[0] // cell + edge + 2), np.arange(-edge, size[1] // cell + edge + 2)
    X, Y = np.meshgrid(gx * cell / unit, gy * cell / unit)
    grid = exact(np.c_[X.ravel(), Y.ravel()]).reshape(*X.shape, 2) * unit
    right, down = np.diff(grid, axis=1)[:-1], np.diff(grid, axis=0)[:, :-1]
    turn = (right[..., 0] * down[..., 1] - right[..., 1] * down[..., 0])[edge:-edge, edge:-edge]
    print(f"bend: {(turn <= 0).mean():.1%} of the picture folded over")

    def back(x, y):
        u = np.clip(np.asarray(x, float) / cell + edge, 0, len(gx) - 1.01); v = np.clip(np.asarray(y, float) / cell + edge, 0, len(gy) - 1.01)
        i, j = v.astype(int), u.astype(int); u, v = (u - j)[..., None], (v - i)[..., None]
        g = grid[i, j] * (1-u) * (1-v) + grid[i, j+1] * u * (1-v) + grid[i+1, j] * (1-u) * v + grid[i+1, j+1] * u * v
        return g[..., 0], g[..., 1]

    def there(x, y):
        x, y = np.asarray(x, float), np.asarray(y, float); shape = x.shape
        goal = np.c_[x.ravel(), y.ravel()]; p = guess(goal / unit) * unit
        left = np.arange(len(p))             # those not there yet
        for _ in range(25):                  # Newton's method: step until `back` lands on the goal
            q = p[left]; f0, fx, fy = np.stack(back(q[:, 0] + [[0], [4], [0]], q[:, 1] + [[0], [0], [4]]), -1)
            e, a, b = goal[left] - f0, (fx - f0) / 4, (fy - f0) / 4
            det = a[:, 0] * b[:, 1] - a[:, 1] * b[:, 0]; det = np.where(abs(det) < .02, .02, det)
            move = np.c_[e[:, 0] * b[:, 1] - e[:, 1] * b[:, 0], a[:, 0] * e[:, 1] - a[:, 1] * e[:, 0]] / det[:, None]
            p[left] += np.clip(move, -40, 40)
            left = left[np.abs(move).max(1) > 1e-7]
            if not len(left): break
        return p[:, 0].reshape(shape), p[:, 1].reshape(shape)
    return there, back


def level_ridge(there, back, crest, aim, size):
    """Adds to a bend: moves the ridge line `crest` (points on the plain picture) to a chosen height by squeezing or
    stretching only what's above the trails. `aim` lists x, the ridge's height there (null: as it is), and where the trails begin."""
    pad = 600; xs = np.arange(-pad, size[0] + pad)
    even = lambda v: np.convolve(np.pad(v, 120, "edge"), np.ones(241) / 241, "valid")
    # today's ridge: going down each column of the bent picture, the first spot that isn't sky
    cols, rows = np.arange(-pad, size[0] + pad + 8, 8.), np.arange(-4500, size[1], 3.)
    px, py = back(*np.meshgrid(cols, rows))
    land = py >= np.interp(px, *crest)
    old = np.interp(xs, cols, np.where(land.any(0), rows[land.argmax(0)], rows[-1]))
    calm, real = even(old), np.convolve(np.pad(old, 10, "edge"), np.ones(21) / 21, "valid")
    old = calm + (old - calm) - np.clip(old - calm, -30, 30)     # keeps small bumps, removes cliffs
    x, new, start = np.array(aim, float).T
    if np.isnan(new).any():                  # no height given: the ridge stays as it is there, and elsewhere follows the line exactly
        given = ~np.isnan(new); much = np.interp(xs, x, given.astype(float))
        old = old + (real - old) * much
        new = old + (np.interp(xs, x[given], new[given]) - old) * much
    else: new = even(np.interp(xs, x, new))
    start = even(np.interp(xs, x, start))
    start = np.maximum(start, even(np.maximum(start, old + 80)))         # where today's ridge is lower than that
    tall = np.maximum(start - old, 20), np.maximum(start - new, 20)      # room above the trails, before and after

    def move(x, y, a, b):                    # a height d above the trails, out of a, becomes one out of b
        i = np.clip(np.asarray(x, float) + pad, 0, len(xs) - 1).astype(int)
        a, b, d = a[i], b[i], start[i] - np.asarray(y, float)
        u = np.clip(d / a, 0, 1); q = a / b
        return np.where(d <= 0, y, start[i] - np.where(d < a, b * q * u / (1 + (q - 1) * u), b + d - a))
    def there2(x, y):
        x, y = there(x, y); return x, move(x, y, *tall)
    return there2, lambda x, y: back(x, move(x, y, *tall[::-1]))
