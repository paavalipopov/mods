"""Walls of our own, redrawn from vanilla ones: concrete panels, corridor paint, faded wallpaper."""
import numpy as np
from PIL import Image

from tile_base import WALL_FACES, seeded

# Lower paint, upper whitewash, and the thin line between them (corridors, stair halls)
PAINTS = {"green": (70, 98, 78), "blue": (72, 92, 110), "brown": (112, 78, 62)}
WHITEWASH = (226, 223, 212)
PAINT_LINE = (60, 52, 48)
PAINT_SPLIT = 0.42          # share of the wall height under the line


def aggregate(img, name):
    """Concrete with small stones in it: light and dark specks, a few that glint."""
    a = np.asarray(img).astype(np.float32)
    alpha = a[..., 3] > 200
    rng = seeded(name)
    out = a.copy()
    h, w = alpha.shape
    n = int(alpha.sum() * 0.035)
    ys, xs = np.nonzero(alpha)
    pick = rng.choice(len(ys), size=n, replace=False)
    for k, i in enumerate(pick):
        y, x = ys[i], xs[i]
        r = rng.random()
        if r < 0.08:
            delta, size = 70, 1                     # glint
        elif r < 0.55:
            delta, size = rng.uniform(18, 38), rng.integers(1, 3)
        else:
            delta, size = -rng.uniform(18, 34), rng.integers(1, 3)
        y1, x1 = min(h, y + size), min(w, x + size)
        m = alpha[y:y1, x:x1]
        out[y:y1, x:x1, :3][m] = np.clip(out[y:y1, x:x1, :3][m] + delta, 0, 255)
    return Image.fromarray(out.astype(np.uint8), "RGBA")


GROOVE = (56, 66)            # vanilla's groove across the middle of this concrete, px over the floor
JOINT = (58, 56, 53)         # old mastic in the seams between panels
JOINT_W = 3.2                # half of the horizontal seam's width shows on each floor


def panel(img, name, geometry, seam=None):
    """Turn a concrete wall piece into part of a prefabricated panel one floor high.

    - Vanilla's groove across the middle goes; the seam runs along the floor line instead.
    - seam: "W" or "N" also draws the seam between two panels, on the piece's left edge."""
    _, bot = geometry
    a = np.asarray(img).astype(np.float32)
    h, w, _ = a.shape
    yy = np.arange(h)[:, None].repeat(w, axis=1)
    t = np.where(bot >= 0, bot[None, :] - yy, -1)                 # height over the floor line
    lo, hi = GROOVE
    span = hi - lo
    ys, xs = np.nonzero((t >= lo) & (t < hi) & (a[..., 3] > 0))
    a[ys, xs, :3] = a[np.minimum(ys + span + 2, h - 1), xs, :3]   # cover it with concrete below
    rng = seeded(name + "/seam")
    ripple = 0.5 * np.sin(np.arange(w) * 2 * np.pi / 32.0) + rng.normal(0, 0.25, w)
    depth = np.clip((JOINT_W + ripple[None, :] - t) / 1.2, 0, 1) * (t >= 0)
    grime = np.clip(1 - t / 14.0, 0, 1) * 0.12 * (t >= 0)         # dirt just over the seam
    if seam:
        x0 = WALL_FACES[seam][0]
        s = (np.arange(w) - x0)[None, :].repeat(h, axis=0)
        ripple = 0.5 * np.sin(yy * 2 * np.pi / 48.0) + rng.normal(0, 0.25, (h, 1))
        depth = np.maximum(depth, np.clip((JOINT_W + ripple - s) / 1.2, 0, 1) * (s >= -2))
        grime = np.maximum(grime, np.clip(1 - s / 10.0, 0, 1) * 0.10 * (s >= -2))
    # Leave the dark line along the very top of the wall as it is
    height = (bot - geometry[0])[None, :]
    keep = t > height - 4
    depth, grime = np.where(keep, 0, depth), np.where(keep, 0, grime)
    vis = a[..., 3] > 0
    dirt = np.array(JOINT, np.float32)
    rgb = a[..., :3] * (1 - grime[..., None])
    mix = (depth * rng.uniform(0.75, 0.95, (h, w)))[..., None]
    rgb = rgb * (1 - mix) + dirt * mix
    a[..., :3] = np.where(vis[..., None], np.clip(rgb, 0, 255), a[..., :3])
    return Image.fromarray(a.astype(np.uint8), "RGBA")


def faded(img, name):
    """The same wallpaper, washed out: less colour, less contrast, a little yellowed."""
    a = np.asarray(img).astype(np.float32)
    rgb = a[..., :3]
    grey = rgb.mean(axis=2, keepdims=True)
    rgb = grey + (rgb - grey) * 0.35
    rgb = rgb * 0.82 + 255 * 0.12
    rgb = rgb * 0.85 + np.array([205, 195, 170], np.float32) * 0.15
    a[..., :3] = np.clip(rgb, 0, 255)
    return Image.fromarray(a.astype(np.uint8), "RGBA")


def two_tone(lower):
    """Paint the lower part of a plain wall, whitewash above, a thin line between."""
    def paint(img, name, geometry):
        top, bot = geometry
        a = np.asarray(img).astype(np.float32)
        lum = a[..., :3].mean(axis=2)
        vis = a[..., 3] > 0
        ref = np.median(lum[vis]) if vis.any() else 1.0
        shade = np.clip(lum / max(ref, 1.0), 0.55, 1.25)[..., None]
        h, w = lum.shape
        yy = np.arange(h)[:, None].repeat(w, axis=1)
        height = np.where(bot >= 0, bot - top, 0)[None, :].repeat(h, axis=0)
        above = np.where(bot >= 0, bot[None, :] - yy, 0)
        under = above < height * PAINT_SPLIT
        line = np.abs(above - height * PAINT_SPLIT) < 1.6
        colour = np.where(under[..., None], np.array(lower, np.float32),
                          np.array(WHITEWASH, np.float32))
        colour = np.where(line[..., None], np.array(PAINT_LINE, np.float32), colour)
        rng = seeded(name)
        noise = rng.normal(0, 2.5, size=(h, w, 1)).astype(np.float32)
        a[..., :3] = np.where(vis[..., None], np.clip(colour * shade + noise, 0, 255), a[..., :3])
        return Image.fromarray(a.astype(np.uint8), "RGBA")
    return paint
