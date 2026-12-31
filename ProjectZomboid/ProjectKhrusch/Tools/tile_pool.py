"""The swimming pool: tiles of its bottom with the lines of the lanes, tiles of the deck, a starting block, a springboard,
ladders, a chair for whoever watched, a reel with the ropes of the lanes, and a lifebelt for the wall.

Floors go to khrusch_pool_01 (index() says which is which), things to khrusch_models_01 like all our furniture
(tile_models.MODELS), the lifebelt to khrusch_steel_01 (tile_steel.STEELWORK)."""
import math

import numpy as np
from PIL import Image

from tile_base import mix, noise, seeded, smooth
from tile_props import TEXELS

TILESET = "khrusch_pool_01"
WATER, LINE, DECK = (150, 186, 192), (44, 70, 96), (196, 198, 190)
FLOORS = ("bottom", "bottom, stained", "lane", "lane, west end", "lane, east end", "drain", "deck", "deck, stained", "edge N",
          "edge S", "edge W", "edge E")
PLAIN = "bottom", "bottom, stained", "deck", "deck, stained"       # floors; the others lie on one


def index():
    return {name: k for k, name in enumerate(FLOORS)}


def _tiles(name, colour, size, grout, spread):
    """Small tiles, no two quite alike. -> (TEXELS, TEXELS, 3), seen from above"""
    rng, n = seeded("pool/" + name), TEXELS // size
    tone = rng.normal(1, spread, (n, n))
    a = np.kron(tone, np.ones((size, size)))[:TEXELS, :TEXELS]
    a = np.pad(a, ((0, TEXELS - a.shape[0]), (0, TEXELS - a.shape[1])), mode="edge")
    out = np.ones((TEXELS, TEXELS, 3), np.float32) * np.array(colour, np.float32) * a[..., None]
    q = np.arange(TEXELS) % size
    joint = (q[:, None] < 1) | (q[None, :] < 1)
    out = np.where(joint[..., None], np.array(grout, np.float32), out)
    return out * (1 + 0.03 * noise(rng, 12, 12, (TEXELS, TEXELS), wrap_y=True))[..., None]


def floor(name):
    """-> (TEXELS, TEXELS, 3), y down, x to the right"""
    yy, xx = np.mgrid[0:TEXELS, 0:TEXELS].astype(np.float32) + 0.5
    if name.startswith("deck") or name.startswith("edge"):
        a = _tiles("deck", DECK, 8, (150, 150, 142), 0.03)
        if name.startswith("edge"):             # a darker band along the water, where feet found it
            far = {"N": yy, "S": TEXELS - yy, "W": xx, "E": TEXELS - xx}[name[-1]]
            band = far < 0.30 * TEXELS
            dark = _tiles("edge", (72, 104, 122), 8, (52, 74, 88), 0.05)
            a = np.where(band[..., None], dark, a)
    else:
        a = _tiles("bottom", WATER, 8, (196, 208, 206), 0.035)
        middle = np.abs(yy - TEXELS / 2) < 0.13 * TEXELS
        line = _tiles("line", LINE, 8, (80, 104, 124), 0.05)
        if name == "lane":
            a = np.where(middle[..., None], line, a)
        elif name.endswith("end"):              # the line ends in a bar across
            along = xx if name.startswith("lane, west") else TEXELS - xx
            bar = np.abs(along - 0.5 * TEXELS) < 0.13 * TEXELS
            a = np.where(((middle & (along > 0.5 * TEXELS)) | bar)[..., None], line, a)
        elif name == "drain":
            r = np.maximum(np.abs(xx - TEXELS / 2), np.abs(yy - TEXELS / 2)) / TEXELS
            slot = np.sin(xx * 2 * np.pi / 8) > 0.1
            a = np.where((r < 0.32)[..., None], np.where(slot[..., None], (38, 42, 44), (120, 126, 126)), a)
            a = np.where(((r >= 0.32) & (r < 0.37))[..., None], (96, 102, 102), a)
    if name.endswith("stained"):                # what the water left when it went
        rng = seeded("pool/" + name)
        stain = smooth(noise(rng, 14, 14, a.shape[:2], True) + 0.4 * noise(rng, 4, 4, a.shape[:2], True), 0.2, 1.3)
        y, x = np.arange(TEXELS), np.arange(TEXELS)
        rim = smooth(np.minimum(np.minimum(y, TEXELS - 1 - y)[:, None], np.minimum(x, TEXELS - 1 - x)[None, :]), 2, 20)
        a = mix(a, (104, 104, 78), stain * rim * 0.55)
    return np.clip(a, 0, 255)


def lifebelt(span, tall):
    """On a wall. -> (tall, span, 4), top down"""
    k = 4
    t, s = np.mgrid[0:tall * k, 0:span * k].astype(np.float32) + 0.5
    up, along = tall - t / k, s / k
    dx, dy = along - span / 2, up - 112
    r, turn = np.hypot(dx, dy), np.arctan2(dy, dx)
    ring = np.clip(1 - np.abs(r - 13) / 5.2, 0, 1)
    light = 0.72 + 0.28 * np.clip((dy - dx) / 18 + 0.4, 0, 1)
    red = np.abs(((turn + math.pi / 4) % (math.pi / 2)) - math.pi / 4) < 0.27
    rgb = np.where(red[..., None], np.array((176, 44, 34)), np.array((222, 216, 202))) * (light * (0.7 + 0.3 * ring ** 0.5))[..., None]
    hook = (np.abs(dx) < 1.2) & (dy > 13) & (dy < 22)
    rgb = np.where(hook[..., None], np.array((92, 94, 92)), rgb)
    a = np.dstack([rgb, 255.0 * ((ring > 0) | hook)]).reshape(tall, k, span, k, 4)
    alpha = a[..., 3:].sum((1, 3))
    return np.dstack([(a[..., :3] * a[..., 3:]).sum((1, 3)) / np.maximum(alpha, 1e-3), alpha / k ** 2])


# ---------------------------------------------------------------------------------------
# Things that stand on the deck. Each gets the class Model and its colours from tile_models.py
# ---------------------------------------------------------------------------------------
CONCRETE, STEEL, WHITE, RED = (168, 166, 158), (140, 146, 146), (214, 212, 202), (158, 50, 40)


def starting_block(M):
    """Its back is where the swimmer climbs up; he jumps to the other side."""
    m = M.Model("starting block", stains=0.05)
    m.shadow(0.16, 0.10, 0.84, 1.0)
    m.box(0.20, 0.34, 0, 0.80, 0.94, 34, CONCRETE)
    m.face([(0.16, 0.30, 34), (0.84, 0.30, 34), (0.84, 0.99, 30), (0.16, 0.99, 30)], (96, 116, 124))
    m.box(0.16, 0.30, 30, 0.84, 0.34, 34, CONCRETE)
    m.box(0.26, 0.12, 0, 0.74, 0.34, 16, CONCRETE)
    for x in (0.22, 0.78):
        m.rod((x, 0.90, 24), (x, 1.0, 24), 1.4, STEEL)
    m.rod((0.22, 1.0, 24), (0.78, 1.0, 24), 1.4, STEEL)
    return m


def springboard(M):
    """Three squares long, with its back where one steps on. The last square is over the water."""
    m = M.Model("springboard", 1, 3, stains=0.04)
    m.shadow(0.2, 0.1, 0.85, 2.0)
    for y in (0.35, 1.30):                      # posts
        for x in (0.22, 0.72):
            m.rod((x, y, 0), (x, y, 62), 2.4, STEEL, 8)
        m.rod((0.22, y, 58), (0.72, y, 58), 2.0, STEEL, 8)
    for k in range(5):                          # steps
        m.box(0.26, 0.02 + 0.05 * k, 11 * k + 4, 0.70, 0.10 + 0.05 * k, 11 * k + 7, STEEL)
    m.box(0.27, 0.20, 62, 0.69, 2.92, 66, (120, 150, 160), (138, 168, 178))
    for x in (0.18, 0.78):                      # hand rails over the steps
        m.rod((x, 0.20, 62), (x, 0.20, 104), 1.5, STEEL)
        m.rod((x, 0.20, 104), (x, 1.40, 104), 1.5, STEEL)
        m.rod((x, 1.40, 104), (x, 1.40, 62), 1.5, STEEL)
    return m


def pool_ladder(M):
    """The rails of a ladder that goes down into the pool, beside its edge."""
    m = M.Model("pool ladder", stains=0.02)
    for x in (0.30, 0.70):
        m.rod((x, 0.62, 0), (x, 0.62, 40), 1.6, STEEL, 8)
        m.rod((x, 0.62, 40), (x, 0.80, 48), 1.6, STEEL, 8)
        m.rod((x, 0.80, 48), (x, 0.98, 40), 1.6, STEEL, 8)
        m.rod((x, 0.98, 40), (x, 0.98, 0), 1.6, STEEL, 8)
    return m


def guard_chair(M):
    m = M.Model("lifeguard's chair", stains=0.05)
    m.shadow(0.12, 0.12, 0.88, 0.92)
    for x, xx in ((0.16, 0.28), (0.84, 0.72)):
        for y, yy in ((0.16, 0.28), (0.86, 0.72)):
            m.rod((x, y, 0), (xx, yy, 84), 2.0, WHITE)
    for z, y in ((22, 0.80), (42, 0.775), (62, 0.75)):
        m.rod((0.20, y, z), (0.80, y, z), 1.6, WHITE)
    m.box(0.24, 0.26, 84, 0.76, 0.76, 88, RED)
    m.box(0.24, 0.24, 88, 0.76, 0.30, 122, RED)
    for x in (0.24, 0.72):
        m.box(x, 0.28, 98, x + 0.04, 0.74, 101, WHITE)
    return m


def reel(M):
    """The ropes of the lanes, with their floats, on a drum."""
    m = M.Model("reel with ropes", stains=0.04)
    m.shadow(0.08, 0.16, 0.92, 0.90)
    for x in (0.10, 0.90):
        m.rod((x, 0.24, 0), (x, 0.52, 40), 2.0, STEEL)
        m.rod((x, 0.82, 0), (x, 0.52, 40), 2.0, STEEL)
    colours = (RED, WHITE, (58, 92, 128), WHITE)
    for k in range(12):
        a = 0.16 + 0.057 * k
        m.rod((a, 0.52, 40), (a + 0.055, 0.52, 40), 20 - 1.2 * (k % 2), colours[k % 4], 14)
    m.rod((0.06, 0.52, 40), (0.94, 0.52, 40), 2.2, STEEL, 8)
    return m


THINGS = {"starting block": (starting_block, (1, 1)), "springboard": (springboard, (1, 3)), "pool ladder": (pool_ladder, (1, 1)),
          "lifeguard's chair": (guard_chair, (1, 1)), "reel with ropes": (reel, (1, 1))}
