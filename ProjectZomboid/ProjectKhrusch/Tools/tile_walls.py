"""Walls of our own, redrawn from vanilla ones: concrete panels, corridor paint, faded wallpaper."""
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

from tile_base import DIRTY, WALL_FACES, mix, noise, seeded, smooth
from tile_ruins import burnt_wall

# Corridors and stair halls: dark oil paint below, bare concrete above with whatever ran down it.
# One colour, a leaf green with a hint of blue, in three batches that didn't quite match. Each with
# the coat under it, seen where the paint has come off. The others tell places from flats: "sky" for
# schools, "mint" for hospitals, "ochre", "slate" for the police, "brown"
PAINTS = {"leaf": ((58, 96, 74), (106, 122, 102)), "pine": ((50, 87, 72), (100, 116, 104)),
          "washed": ((67, 101, 81), (114, 126, 107)),
          "sky": ((82, 97, 108), (120, 126, 124)), "mint": ((120, 137, 125), (146, 150, 138)),
          "ochre": ((134, 111, 74), (150, 138, 112)), "slate": ((64, 69, 75), (102, 104, 103)),
          "brown": ((96, 68, 56), (130, 112, 98))}
CONCRETE = (146, 147, 136)
STREAK = (72, 74, 66)
LIME = (178, 178, 165)                  # what is left of the whitewash
PLASTER = (134, 131, 122)
PAINT_SPLIT = 81                        # px over the floor
SPAN, TALL = 64, 200                    # one square of wall as a texture: s across, t up
WEAR = ("plain", "plain", "peeling", "leak", "crack", "scrawl")      # variants of a wall piece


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


def _joined(name, variant, scale_t, scale_s):
    """Noise for one variant of a wall square. All variants share their first and last columns, so
    any two can stand side by side."""
    edge = noise(seeded(f"{name}/edge/{scale_t}/{scale_s}"), scale_t, scale_s, (TALL, SPAN))
    if scale_s >= 8:                    # broad shades would draw a stripe at every joint
        edge = edge * 0.25
    own = noise(seeded(f"{name}/{variant}/{scale_t}/{scale_s}"), scale_t, scale_s, (TALL, SPAN))
    s = np.arange(SPAN)
    w = smooth(np.minimum(s, SPAN - 1 - s), 2, 12)[None, :]
    return edge * np.sqrt(1 - w) + own * np.sqrt(w)


def _patch(name, centre, radius, t, s, rough):
    """Above 0 inside an irregular patch, below 0 outside it."""
    rng = seeded(name)
    n = sum(k * noise(rng, q, q, (TALL, SPAN)) for k, q in ((1, 7), (0.7, 3), (0.45, 1.4)))
    return 1 - ((s - centre[0]) / radius[0]) ** 2 - ((t - centre[1]) / radius[1]) ** 2 + rough * n


def _broken(a, field, colour):
    """Take the paint off down to `colour` where field > 0, with a shaded and a lit rim."""
    m = field > 0
    a = np.where(m[..., None], np.array(colour, np.float32), a)
    a = np.where((m & ~np.roll(m, -1, 0))[..., None], a * 0.62, a)
    return np.where((m & ~np.roll(m, 1, 0))[..., None], np.minimum(a * 1.18, 255), a)


def worn_paint(paint, variant, dirt=DIRTY):
    """One square of corridor wall, (TALL, SPAN, 3), t up from the floor. variant: see WEAR.
    dirt: how much of the streaks, stains and grime (0-1)."""
    if paint == "burnt":
        return burnt_wall(variant, _joined)
    lower, older = PAINTS[paint]
    name = f"worn/{paint}"
    t, s = (g.astype(np.float32) for g in np.mgrid[0:TALL, 0:SPAN])

    def n(scale_t, scale_s):
        return _joined(name, variant, scale_t, scale_s)

    # The dark paint was brushed over the whitewash up to about the same height, with no line between
    # them: a wavering edge that thins out over the last few px, bristle marks in it, a few runs
    edge = PAINT_SPLIT + 1.5 * n(40, 9) + 0.9 * n(40, 3)
    cover = smooth(edge - t + 1.8 * n(1.0, 6), -1.5, 3.0)
    cover *= 1 - 0.5 * smooth(t, edge - 13, edge) * smooth(n(0.9, 9), 0.0, 1.0)

    def by_paint(on_paint, on_wall):
        return on_wall + (on_paint - on_wall) * cover

    a = mix(np.full((TALL, SPAN, 3), CONCRETE, np.float32), lower, cover)
    huge, big, mid = n(30, 22), n(16, 13), n(5, 5)
    # Brush strokes run along the oil paint, the marks of the shuttering up the concrete
    a *= (1 + (0.4 + 0.6 * dirt) * (0.075 * huge + 0.06 * big + 0.045 * mid)
          + by_paint(0.085 * n(0.9, 13), 0.03 * n(26, 1.2) + 0.03 * n(1.6, 1.6)))[..., None]
    # Water has run down the concrete for years: dark streaks, pale ones where the lime came out,
    # most of them from the ceiling and some of them over the paint
    tall = n(90, 1.3) + 0.55 * n(60, 3.2) + 0.35 * n(120, 7)
    fade = 0.45 + 0.55 * smooth(t, PAINT_SPLIT - 30 + 26 * n(70, 2.2), 175)
    dark = smooth(tall, 0.05, 1.25) * fade * by_paint(0.46, 0.66)
    a = mix(a, STREAK, dark * dirt)
    pale = smooth(-n(80, 1.7) - 0.3 * n(30, 6), 0.45, 1.3) * smooth(t, 60, 150)
    a = mix(a, LIME, pale * by_paint(0.10, 0.42))
    a = mix(a, older, 0.34 * dirt * cover * smooth(huge - 0.4 * big, 0.25, 1.4))
    a *= (1 - (0.1 + 0.16 * dirt) * smooth(t, 158 + 10 * big, 200))[..., None]
    # A greasy band where shoulders and hands touch the wall
    band = np.exp(-((t - (PAINT_SPLIT + 6 + 3 * big)) / 15.0) ** 2) * (1 - cover) * (0.17 + 0.07 * mid)
    a *= 1 - dirt * band[..., None] * np.array([0.9, 1.0, 1.12], np.float32)
    # Chipped specks, mop water and boots along the floor
    a = mix(a, older, ((n(1.4, 1.4) > 1.05) & (cover > 0.7) & (t > 6)) * 0.6 * dirt)
    a = mix(a, STREAK, ((n(1.5, 1.5) > 1.15) & (cover < 0.3)) * 0.45 * dirt)
    low = np.clip(1 - t / (20 + 6 * n(60, 8) + 3 * n(60, 3)), 0, 1) ** 0.7
    a = mix(a * (1 - 0.50 * dirt * low)[..., None], (42, 40, 36), 0.22 * dirt * low)
    a = _damage(a, name, WEAR[variant], variant, t, s, older)
    a += seeded(f"{name}/{variant}/grain").normal(0, 3.0, (TALL, SPAN, 1))
    return np.clip(a, 0, 255)


def _damage(a, name, what, variant, t, s, older):
    """What sets one variant apart. It stays clear of the square's ends, so squares still join."""
    name = f"{name}/{variant}"
    inside = np.clip((np.minimum(s, SPAN - 1 - s) - 4) / 5, 0, 1)

    def drawn(draw, colour, strength, blur=0.0):
        """Blend in lines drawn by draw(ImageDraw, point) at four times the size."""
        img = Image.new("L", (SPAN * 4, TALL * 4), 0)
        draw(ImageDraw.Draw(img), lambda x, y: (x * 4, (TALL - 1 - y) * 4))
        if blur:
            img = img.filter(ImageFilter.GaussianBlur(blur))
        m = np.asarray(img.resize((SPAN, TALL), Image.BOX))[::-1].astype(np.float32) / 255
        return mix(a, colour, np.clip(m * strength, 0, 0.9)), m

    if what == "peeling":                       # the oil paint is off down to the plaster
        f = _patch(name + "/a", (31, 46), (15, 21), t, s, 0.75) * inside + (inside - 1) * 3
        f = np.where(t < PAINT_SPLIT + 1, f, f - 0.5)
        a = _broken(_broken(a, f + 0.5, older), f, PLASTER)
        spots = noise(seeded(name + "/spots"), 3, 3, (TALL, SPAN))
        a = mix(a, (120, 112, 100), (f > 0) * np.clip(spots * 0.5, 0, 0.4))
    elif what == "leak":                        # water came through the ceiling
        f = _patch(name + "/a", (31, 202), (21, 66), t, s, 0.42)
        f = f - 3 * (1 - np.clip((np.minimum(s, SPAN - 1 - s) - 2) / 5, 0, 1))
        wet, rim = smooth(f, 0.0, 0.25), np.exp(-((f - 0.06) / 0.085) ** 2)
        a = a * (1 - wet[..., None] * np.array([0.10, 0.17, 0.30], np.float32))
        a = a * (1 - rim[..., None] * np.array([0.22, 0.30, 0.42], np.float32))
        rng = seeded(name + "/runs")
        for _ in range(5):
            at, end, w = rng.uniform(16, 47), rng.uniform(20, 95), rng.uniform(0.8, 1.8)
            run = np.exp(-((s - at - 0.6 * np.sin(t / 17 + at)) / w) ** 2)
            run *= smooth(t, end, end + 45) * (1 - smooth(t, 140, 185))
            a = a * (1 - run[..., None] * np.array([0.16, 0.22, 0.30], np.float32))
    elif what == "crack":                       # a crack from the ceiling, some plaster gone by it
        rng = seeded(name + "/crack")
        trunk = []

        def crack(d, p, at, drift, steps, width):
            points = [at]
            for _ in range(steps):
                x, y = points[-1]
                points.append((min(max(x + rng.uniform(-3.2, 3.2) + drift, 6), 57),
                               y - rng.uniform(4, 9)))
            d.line([p(*q) for q in points], fill=255, width=width)
            return points

        def draw(d, p):
            trunk.extend(crack(d, p, (20, 192), 1.6, 15, 5))
            crack(d, p, trunk[5], -1.8, 5, 3)
            crack(d, p, trunk[9], 2.4, 4, 3)
        a, m = drawn(draw, (62, 56, 50), 1.5)
        a = np.where((np.roll(m, 1, 1) > 0.35)[..., None], np.minimum(a * 1.08, 255), a)
        x, y = trunk[4]
        a = _broken(a, _patch(name + "/a", (x + 6, y - 4), (10, 15), t, s, 0.8) + (inside - 1) * 3,
                    (120, 118, 110))
    elif what == "scrawl":                      # scuffs, scratches and somebody's signature
        rng = seeded(name + "/marks")

        def scuffs(d, p):
            for _ in range(9):
                x, y, w = rng.uniform(6, 40), rng.uniform(9, 40), rng.uniform(6, 17)
                d.line([p(x, y), p(x + w, y + rng.uniform(-2, 2))], fill=255,
                       width=int(rng.integers(4, 9)))

        def scratches(d, p):
            for _ in range(8):
                x, y, w = rng.uniform(8, 46), rng.uniform(28, 74), rng.uniform(4, 13)
                d.line([p(x, y), p(min(x + w, 58), y + w * rng.uniform(-0.7, 0.7))], fill=255, width=3)

        def signature(d, p):
            loops = []
            for i in range(46):
                u = i / 45
                loops.append(p(12 + 38 * u + 3.4 * np.sin(i * 1.05),
                               109 + 5.2 * np.cos(i * 1.05 + 0.6) * (0.65 + 0.5 * np.sin(i * 0.31)) + 2 * u))
            d.line(loops, fill=255, width=4)
            d.line([p(12, 101), p(53, 104)], fill=255, width=3)
        for draw, colour, strength in ((scuffs, (30, 27, 24), 0.55), (scratches, older, 0.75),
                                       (signature, (44, 48, 66), 0.72)):
            a, _ = drawn(draw, colour, strength, blur=1.2)
    return a


def veneer():
    """One square of the corridor of a better floor, (TALL, SPAN, 3), t up from the floor: two veneered
    panels with a rail over them, olive paint above."""
    top, joint = PAINT_SPLIT + 8, 32
    t, s = (g.astype(np.float32) for g in np.mgrid[0:TALL, 0:SPAN])

    def n(name, scale_t, scale_s):
        return noise(seeded(f"veneer/{name}"), scale_t, scale_s, (TALL, SPAN))
    wood = np.full((TALL, SPAN, 3), (112, 72, 44), np.float32)
    waves = np.sin((s % joint + 5 * n("figure", 45, 9)) * 0.62) + 0.7 * n("grain", 34, 0.9)
    wood *= (1 + 0.075 * waves + 0.05 * n("tone", 60, 16))[..., None]
    wood *= np.where(s < joint, 1.0, 0.94)[..., None]               # the next panel is from another tree
    gap = np.minimum(s % joint, joint - s % joint)
    wood = mix(wood, (40, 24, 16), np.clip(1.3 - gap, 0, 1) * 0.9)
    wood = np.where(((gap > 1.3) & (gap < 2.4))[..., None], wood * 1.12, wood)
    paint = np.full((TALL, SPAN, 3), (124, 118, 88), np.float32)     # dark enough for white letters
    paint *= (1 + 0.03 * n("paint", 24, 18) + 0.015 * n("roller", 2, 2))[..., None]
    paint *= (1 - 0.14 * smooth(t, 150, 200))[..., None]
    a = np.where((t < top)[..., None], wood, paint)
    for lo, hi, colour in ((0, 10, (74, 46, 30)), (top - 6, top, (92, 58, 36))):    # skirting, rail
        band = (t >= lo) & (t < hi)
        a = np.where(band[..., None], np.array(colour, np.float32) * (1 + 0.05 * waves)[..., None], a)
        a = np.where((band & (t >= hi - 1.5))[..., None], a * 1.35, a)
        a = np.where((band & (t < lo + 1.2) & (lo > 0))[..., None], a * 0.55, a)
    a = np.where(((t >= top) & (t < top + 3))[..., None], a * 0.86, a)
    a += seeded("veneer/speck").normal(0, 2.0, (TALL, SPAN, 1))
    return np.clip(a, 0, 255)


def painted(paint, variant=0, dirt=DIRTY):
    """Repaint a plain vanilla wall piece with worn_paint, keeping its outline and its shading."""
    return covered(worn_paint(paint, variant, dirt))


def covered(tex):
    """Lay a texture (TALL, SPAN, 3) on a plain vanilla wall piece."""
    def paint_piece(img, geometry, off):
        top, bot = geometry
        a = np.asarray(img).astype(np.float32)
        lum = a[..., :3].mean(axis=2)
        vis = a[..., 3] > 0
        ref = np.median(lum[vis]) if vis.any() else 1.0
        shade = np.clip(lum / max(ref, 1.0), 0.55, 1.25)
        h, w = lum.shape
        x = np.arange(w)
        west = np.full(w, off in (0, 8, 10)) if off not in (2, 3) else x < 64
        s = np.clip(np.where(west, x - WALL_FACES["W"][0], x - WALL_FACES["N"][0]), 0, SPAN - 1)
        t = np.clip(bot[None, :] - np.arange(h)[:, None], 0, TALL - 1)
        light = np.where(west, 0.90, 1.0)[None, :]                  # west walls get less light
        colour = tex[t, np.broadcast_to(s, t.shape)] * (shade * light)[..., None]
        a[..., :3] = np.where(vis[..., None], np.clip(colour, 0, 255), a[..., :3])
        return Image.fromarray(a.astype(np.uint8), "RGBA")
    return paint_piece
