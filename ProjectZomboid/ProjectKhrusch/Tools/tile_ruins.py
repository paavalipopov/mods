"""Tiles for the floors of the block that something has happened to (khrusch_odd.py): ground that lies inside a
house, walls black from a fire, doorways that were bricked up and holes that somebody knocked through walls.

The game treats a square of vanilla's grass or asphalt as one that is out of doors, with rain on it. Ours
are floors like any other."""
import numpy as np
from PIL import Image, ImageDraw

import tile_posters
from tile_base import mix, noise, seeded, smooth
from tile_props import TEXELS

SPAN, TALL = 64, 200                            # one square of wall as a texture: s across, t up from the floor
SIZE = TEXELS, TEXELS


def _joined(name, variant, scale):
    """Noise for one variant of a floor. All variants have the same rim, so that any two join."""
    q = np.arange(TEXELS)
    d = np.minimum(q, TEXELS - 1 - q)
    w = smooth(np.minimum(d[:, None], d[None, :]), 1, 12)
    rim = noise(seeded(f"{name}/rim/{scale}"), scale, scale, SIZE, wrap_y=True)
    own = noise(seeded(f"{name}/{variant}/{scale}"), scale, scale, SIZE, wrap_y=True)
    return rim * np.sqrt(1 - w) * (0.4 if scale > 8 else 1) + own * np.sqrt(w)


def _flat(colour):
    return np.ones(SIZE + (3,), np.float32) * np.array(colour, np.float32)


def _strokes(name, count, colours, length, width, spread=0.55):
    """Blades of grass, twigs, cracks of paint: short strokes, all over a square and round its edges."""
    rng, k = seeded(name), 4
    img = Image.new("RGBA", (TEXELS * k, TEXELS * k), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    for _ in range(count):
        x, y = rng.uniform(0, TEXELS, 2)
        a = -np.pi / 4 + rng.normal(0, spread)              # on the map "up" is to the north-west
        l = rng.uniform(*length)
        dx, dy = l * np.sin(a), -l * np.cos(a)
        c = tuple(int(v) for v in np.array(colours[rng.integers(len(colours))]) * rng.uniform(0.8, 1.2))
        for ox in (-TEXELS, 0, TEXELS):
            for oy in (-TEXELS, 0, TEXELS):
                p = [((x + ox) * k, (y + oy) * k), ((x + ox + dx) * k, (y + oy + dy) * k)]
                if max(p[0][0], p[1][0]) >= 0 and max(p[0][1], p[1][1]) >= 0 and min(p[0][0], p[1][0]) < TEXELS * k:
                    d.line(p, fill=c + (255,), width=int(width * k))
    a = np.asarray(img.resize(SIZE, Image.BOX)).astype(np.float32)
    return a[..., :3], a[..., 3] / 255


def grass(v):
    a = _flat((62, 74, 40)) * (1 + 0.10 * _joined("grass", v, 14) + 0.10 * _joined("grass", v, 3))[..., None]
    a = mix(a, (74, 60, 40), smooth(_joined("grass/bare", v, 7), 0.9, 1.7) * 0.7)
    blades, m = _strokes(f"grass/{v}", 1500, [(66, 88, 40), (84, 104, 48), (52, 72, 34), (104, 112, 58), (92, 98, 52)],
                         (2.5, 6), 0.8)
    return a * (1 - 0.85 * m[..., None]) + blades * 0.85 * m[..., None]


def soil(v):
    a = _flat((84, 66, 48)) * (1 + 0.12 * _joined("soil", v, 9) + 0.12 * _joined("soil", v, 2.2))[..., None]
    a = np.where((_joined("soil/clods", v, 1.3) > 1.1)[..., None], a * 0.72, a)
    return np.where((_joined("soil/stones", v, 1.1) > 1.45)[..., None], np.array((128, 120, 106), np.float32), a)


def asphalt(v):
    a = _flat((86, 86, 86)) * (1 + 0.06 * _joined("asphalt", v, 16) + 0.05 * _joined("asphalt", v, 4))[..., None]
    grit = _joined("asphalt/grit", v, 0.8)
    a *= np.where(grit > 0.9, 1.24, np.where(grit < -1.0, 0.78, 1.0))[..., None]
    if v == 2:                                      # a crack with grass in it
        rng, img = seeded("asphalt/crack"), Image.new("L", (TEXELS * 4, TEXELS * 4), 0)
        x, y, pts = 6.0, 20.0, []
        while x < TEXELS - 6 and 5 < y < TEXELS - 5:
            pts.append((x * 4, y * 4))
            x, y = x + rng.uniform(4, 8), y + rng.uniform(-3, 7)
        ImageDraw.Draw(img).line(pts, fill=255, width=9)
        m = np.asarray(img.resize(SIZE, Image.BOX)).astype(np.float32) / 255
        a = mix(a, (44, 46, 38), np.clip(m * 1.3, 0, 0.9))
        a = mix(a, (74, 90, 46), m * (_joined("asphalt/weeds", v, 1.5) > 0.2) * 0.9)
    elif v == 3:                                    # patched with newer tar
        rag = sum(k * noise(seeded(f"asphalt/patch/{s}"), s, s, SIZE) for k, s in ((1, 9), (0.5, 3)))
        yy, xx = np.mgrid[0:TEXELS, 0:TEXELS]
        m = 1 - ((xx - 50) / 30) ** 2 - ((yy - 46) / 22) ** 2 + 0.25 * rag > 0
        a = np.where(m[..., None], a * 0.74, a)
    return a


def slabs(v):
    """Four concrete slabs to a square, with moss in the joints."""
    a = _flat((140, 136, 126)) * (1 + 0.05 * _joined("slabs", v, 12) + 0.04 * _joined("slabs", v, 2))[..., None]
    q, half = np.arange(TEXELS), TEXELS // 2
    rng = seeded(f"slabs/{v}")
    tone = np.kron(rng.uniform(0.92, 1.05, (2, 2)), np.ones((half, half)))
    a *= tone[..., None]
    gap = np.minimum(q % half, half - 1 - q % half)
    joint = np.minimum(gap[:, None], gap[None, :])
    a = np.where((joint < 1.5)[..., None], np.array((82, 80, 70), np.float32), a)
    a = mix(a, (78, 90, 52), (joint < 3) * smooth(_joined("slabs/moss", v, 5), 0.1, 0.9) * 0.8)
    if v == 1:
        k, r = np.mgrid[0:TEXELS, 0:TEXELS]
        a = np.where((np.abs(k - 20 - 0.55 * r - 3 * np.sin(r / 5)) < 0.9)[..., None] & (r < half)[..., None], a * 0.6, a)
    return a


def ash(v):
    """What a fire leaves of a floor."""
    a = _flat((98, 93, 88)) * (1 + 0.20 * _joined("ash", v, 13) + 0.14 * _joined("ash", v, 4)
                               + 0.08 * _joined("ash", v, 1))[..., None]
    a = mix(a, (160, 155, 148), smooth(_joined("ash/grey", v, 8) + 0.4 * _joined("ash/grey", v, 2), 0.5, 1.6) * 0.65)
    a = mix(a, (44, 41, 39), smooth(_joined("ash/black", v, 6), 0.5, 1.4) * 0.75)
    chips, m = _strokes(f"ash/{v}", 60, [(34, 31, 29), (60, 51, 45), (138, 132, 124)], (2, 7), 1.5, spread=3)
    return a * (1 - m[..., None]) + chips * m[..., None]


# name -> (how to draw a variant, how many, properties, how often each: kit.VARIANTS)
GROUND = {
    "grass": (grass, 4, {"FloorMaterial": "Grass_Dark"}, (1, 1, 1, 1)),
    "soil": (soil, 2, {"FloorMaterial": "Dirt"}, (1, 1)),
    "asphalt": (asphalt, 4, {"MaterialType": "Concrete"}, (8, 8, 2, 1)),
    "slabs": (slabs, 2, {"MaterialType": "Concrete"}, (6, 1)),
    "ash": (ash, 4, {"MaterialType": "Concrete"}, (1, 1, 1, 1)),
}


def ground_index():
    """{name: first tile} of khrusch_floors_02"""
    out, at = {}, 0
    for name, (_, count, *_) in GROUND.items():
        out[name] = at
        at += count
    return out


# ---------------------------------------------------------------------------------------
# A wall after a fire, (TALL, SPAN, 3), t up from the floor. Heat rises: near the floor some of the paint is
# left, blistered; higher up it is soot, with pale patches where even the soot has burned off. It is grey more
# than black: in the light that there is inside, black would be nothing at all
# ---------------------------------------------------------------------------------------
def burnt_wall(variant, joined):
    """joined: tile_walls._joined, noise that fits from square to square"""
    t = np.mgrid[0:TALL, 0:SPAN][0].astype(np.float32)

    def n(name, scale_t, scale_s):
        return joined(f"burnt/{name}", variant, scale_t, scale_s)
    a = np.full((TALL, SPAN, 3), (104, 99, 93), np.float32)
    a *= (1 + 0.16 * n("tone", 26, 20) + 0.12 * n("tone", 6, 6) + 0.05 * n("tone", 1.2, 1.2))[..., None]
    a = mix(a, (44, 42, 40), smooth(t + 26 * n("smoke", 30, 14), 95, 185) * 0.85)
    a = mix(a, (168, 162, 152), smooth(n("clean", 16, 12) + 0.35 * n("clean", 4, 4), 0.85, 1.5) * smooth(t, 40, 90) * 0.7)
    left = smooth(38 + 16 * n("left", 12, 8) - t, 0, 14) * smooth(n("flakes", 3.5, 3.5) + 0.2, 0, 0.5)
    a = mix(a, (90, 106, 85), left * 0.8)
    runs = smooth(n("runs", 70, 1.6), 0.5, 1.3) * smooth(t, 20, 80)
    a = mix(a, (40, 38, 37), runs * 0.55)                               # where water from the hoses ran down
    a *= (1 - 0.35 * np.clip(1 - t / 9, 0, 1))[..., None]
    a += seeded(f"burnt/{variant}/grain").normal(0, 3.0, (TALL, SPAN, 1))
    return np.clip(a, 0, 255)


def charred(piece, name):
    """What the fire left of a piece of furniture: the same shape, black, with a little ash on it."""
    a = np.asarray(piece).astype(np.float32)
    rng, size = seeded(f"charred/{name}"), a.shape[:2]
    light = a[..., :3].mean(axis=-1)
    light = light / max(1.0, np.percentile(light[a[..., 3] > 0], 90))               # white or brown, all the same now
    tone = 26 + 62 * np.clip(light, 0, 1.2) ** 1.4
    tone *= 1 + 0.22 * noise(rng, 14, 14, size) + 0.12 * noise(rng, 3, 3, size)
    rgb = tone[..., None] * (1.04, 0.99, 0.94)
    rgb = mix(rgb, (150, 145, 137), smooth(noise(rng, 7, 9, size), 1.0, 1.9) * 0.5)
    rgb = mix(rgb, (112, 70, 48), smooth(noise(rng, 9, 6, size), 1.2, 2.1) * 0.6)        # where iron has rusted since
    a[..., :3] = np.clip(rgb + rng.normal(0, 2.5, size + (1,)), 0, 255)
    return Image.fromarray(a.astype(np.uint8), "RGBA")


# ---------------------------------------------------------------------------------------
# On walls: pictures of one square, (TALL, SPAN, 4), t down as in tile_posters
# ---------------------------------------------------------------------------------------
DOORWAY = 7, 57, 153                            # the hole in vanilla's wall for a door: s from, to, and its top
ROW, BRICK, MORTAR = 8.4, 23.0, 1.7


def _bricks(name, grey=0.75):
    """Bricks all over a strip of wall, laid in a hurry. -> colours (TALL, SPAN, 3), t up"""
    rng = seeded(f"bricks/{name}")
    t, s = np.mgrid[0:TALL, 0:SPAN].astype(np.float32)
    wobble = 0.8 * noise(seeded(f"bricks/{name}/line"), 40, 12, (TALL, SPAN))
    row = np.floor((t + wobble) / ROW).astype(int)
    shift = rng.uniform(-3, 3, TALL)[np.clip(row, 0, TALL - 1)] + (row % 2) * BRICK / 2
    along = (s + shift + 40) / BRICK
    k = np.floor(along).astype(int)
    up, side = ((t + wobble) / ROW - row) * ROW, (along - k) * BRICK
    tone, kind = rng.uniform(0.86, 1.10, (64, 16)), rng.random((64, 16)) < grey
    pale = kind[np.clip(row, 0, 63), k % 16]
    a = np.where(pale[..., None], np.array((168, 166, 158), np.float32), np.array((140, 82, 64), np.float32))
    a = a * tone[np.clip(row, 0, 63), k % 16][..., None]
    a *= (1 + 0.07 * noise(rng, 1.2, 1.2, (TALL, SPAN)) + 0.05 * noise(rng, 5, 5, (TALL, SPAN)))[..., None]
    smear = 0.8 * noise(rng, 2.2, 3.5, (TALL, SPAN))             # mortar that was pressed out and never wiped off
    joint = (up < MORTAR + smear) | (side < MORTAR + 0.6 * smear)
    a = np.where(joint[..., None], np.array((122, 118, 108), np.float32) * (1 + 0.08 * smear[..., None]), a)
    return np.where(((up > ROW - 1.0) & ~joint)[..., None], a * 1.12, a)


def bricked_up(_):
    """A doorway filled with bricks, its steel frame still around it."""
    s0, s1, top = DOORWAY
    a = np.zeros((TALL, SPAN, 4), np.float32)
    t, s = np.mgrid[0:TALL, 0:SPAN].astype(np.float32)
    a[..., :3] = _bricks("doorway")
    a[..., :3] *= (1 - 0.45 * np.exp(-np.minimum(s - s0, s1 - s) / 3.0) - 0.35 * np.exp(-(top - t) / 5.0))[..., None]
    hole = (s >= s0) & (s <= s1) & (t <= top)
    frame = (s >= s0 - 4) & (s <= s1 + 3) & (t <= top + 4) & ~hole
    edge = (s < s0 - 3) | (t > top + 3)
    a[..., :3] = np.where(frame[..., None], np.array((62, 60, 56), np.float32) * np.where(edge, 1.35, 1)[..., None],
                          a[..., :3])
    a[..., :3] *= (1 - 0.35 * np.clip(1 - t / 16, 0, 1))[..., None]
    a[..., 3] = np.where(hole | frame, 255, 0)
    return a[::-1]


def knocked_through(_):
    """The ragged edge of a hole that goes with a doorway: broken bricks inside it, broken plaster around it."""
    s0, s1, top = DOORWAY
    a = np.zeros((TALL, SPAN, 4), np.float32)
    t, s = np.mgrid[0:TALL, 0:SPAN].astype(np.float32)
    rng = seeded("hole")
    inside = np.minimum(np.minimum(s - s0, s1 - s), top - t)        # how far into the opening, below 0 outside it
    steps = noise(rng, 7, 7, (TALL, SPAN)) * 3.6 + noise(rng, 2, 2, (TALL, SPAN)) * 1.4
    steps = np.round(steps / 2) * 2                                 # bricks break in steps
    stub = (inside >= 0) & (inside < 4.6 + steps - 2.5 * smooth(t, 40, 0))
    bare = (inside < 0) & (inside > -6.5 - 2.2 * noise(rng, 5, 5, (TALL, SPAN)))
    a[..., :3] = _bricks("hole", grey=0.25)
    a[..., :3] = np.where(stub[..., None], a[..., :3] * 0.72, a[..., :3])
    rim = bare & ~np.roll(bare | (inside >= 0), 2, 0)
    a[..., :3] = np.where(rim[..., None], np.array((196, 190, 176), np.float32), a[..., :3])
    a[..., 3] = np.where((stub | bare) & (t > 1), 255, 0)
    return a[::-1]


def soot(half):
    """Smoke that came out of a window, on the wall over it. half: of the wide window, or C, the narrow one."""
    left, right = {"A": (11, 64), "B": (0, 53), "C": (10, 54)}[half]

    def draw(_):
        a = np.zeros((TALL, SPAN, 4), np.float32)
        t, s = np.mgrid[0:TALL, 0:SPAN].astype(np.float32)
        x = s + (SPAN if half == "B" else 0)                        # one cloud over both halves
        shape = (TALL, 2 * SPAN)
        wild = (noise(seeded(f"soot/{'C' if half == 'C' else 'AB'}"), 14, 9, shape) * 0.30
                + noise(seeded("soot/fine"), 3, 3, shape) * 0.12)
        wild = wild[:, SPAN:] if half == "B" else wild[:, :SPAN]
        a0, b0 = (10, 54) if half == "C" else (11, 117)
        rise = np.clip((t - 146) / 54, 0, 1)
        off = np.maximum(np.maximum(a0 - 14 * rise - x, x - b0 - 14 * rise), 0)
        over = smooth(t, 128, 152) * (1 - 0.25 * rise) * np.exp(-(off / 9) ** 2)
        beside = np.exp(-(np.maximum(np.maximum(a0 - x, x - b0), 0) / 4) ** 2) * smooth(t, 52, 130) * 0.55
        a[..., 3] = np.clip(np.maximum(over, beside) + wild * np.maximum(over, beside), 0, 0.96) * 255
        a[(s >= left) & (s < right) & (t >= 60) & (t < 150), 3] = 0         # not in the window
        a[..., :3] = (20, 19, 18)
        return a[::-1]
    return draw


# In the order of khrusch_ruins_01, W and N of each
ON_WALLS = {"bricked up": bricked_up, "hole": knocked_through,
            **{f"soot {half}": soot(half) for half in "ABC"}}


def on_wall(flat, facing):
    """Lay such a picture on a W or N wall. -> a tile's picture"""
    return tile_posters.on_wall(np.clip(flat, 0, 255), facing)
