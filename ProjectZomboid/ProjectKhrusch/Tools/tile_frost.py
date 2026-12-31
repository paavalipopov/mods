"""Cold corridor overlays. One four-square strip per height, single tiles at openings."""
import numpy as np
from PIL import Image, ImageFilter

from tile_base import noise, seeded, smooth
from tile_growth import FIELD, RUN, SPAN, TALL, on_floor
from tile_posters import on_wall
from tile_signs import sign_props

FLOOR, WALL = "khrusch_frost_01", "khrusch_frost_02"
DOWN = 5                                                            # our walls end that far below the top of on_wall


def index():
    """(kind, square, facing) -> (tileset, tile). Floor squares run east first."""
    walls = [(kind, q, side) for kind, count in (("thin", RUN), ("thick", RUN), ("door", 1),
             ("window A", 1), ("window B", 1), ("window C", 1), ("icicles", 2))
             for q in range(count) for side in "WN"]
    floors = [("ice", q, None) for q in range(FIELD**2)] + [("puddle", q, None) for q in range(2)]
    return {key: (ts, i) for ts, keys in ((FLOOR, floors), (WALL, walls)) for i, key in enumerate(keys)}


def relief(height, colour, alpha):
    """Upper-left light. Wrap both derivatives so a repeat has no raised seam."""
    dy, dx = (np.roll(height, -1, k) - np.roll(height, 1, k) for k in (0, 1))
    light = (.72 - .48*dx - .5*dy) / np.sqrt(1 + dx*dx + dy*dy)
    rgb = colour * (.62 + .56*light[..., None])
    return np.clip(np.dstack((rgb, alpha)), 0, 255).astype(np.uint8)


def rime(thick):
    rng = seeded("rime")
    shape = TALL, SPAN*RUN
    up = TALL - np.arange(TALL)[:, None]
    grain = noise(rng, .6, .6, shape)
    veins = noise(rng, 6, 1.3, shape)
    edge = noise(rng, 16, 10, shape) + .35*veins + .18*grain
    reach = (84 + 39*edge) if thick else (15 + 13*edge)
    cover = smooth(reach-up, -7, 12)
    frost = .8*grain + .6*veins + noise(rng, 3, 3, shape)
    alpha = cover * (215 + 40*frost - .5*up) + 45*smooth(16-up, 0, 10)
    return relief(cover*(2 + frost), np.array([229, 232, 228]), alpha)


def rim(hole, side):
    # Expand the opening outwards. Keep the whole reveal and the glass clear.
    mask = Image.fromarray(hole.astype(np.uint8)*255)
    distance = sum(np.asarray(mask.filter(ImageFilter.MaxFilter(k))) / 255 for k in (5, 11, 19, 31))
    wall = np.asarray(on_wall(np.full((TALL, SPAN, 4), 255, np.uint8), side))[..., 3] / 255
    rng = seeded("rim/" + side)
    crystals = noise(rng, .7, .7, hole.shape) + noise(rng, 4, 1, hole.shape)
    amount = smooth(distance + crystals, .5, 3.8) * (distance > 0) * wall * ~hole
    return Image.fromarray(relief(amount*(2 + crystals), np.array([209, 213, 209]), amount*246))


def icicles(q):
    rng = seeded(f"icicles/{q}")
    y, x = np.mgrid[:TALL, :SPAN]
    grain = noise(rng, .6, .7, y.shape)
    crust = np.maximum(0, 7 + 2*grain - y)
    height = crust.copy()
    for a in range(4, SPAN, 7 if q else 10):
        length = rng.uniform(14, 72 if q else 44)
        width = rng.uniform(2, 5) * np.maximum(0, 1-y/length)**.7
        d = x - a - .013*y - .16*grain
        height = np.maximum(height, np.sqrt(np.maximum(0, width**2-d**2)))
    alpha = smooth(height, 0, .85)*(198 + 34*grain)
    picture = relief(height, np.array([222, 231, 230]), alpha)
    return np.vstack((0*picture[:DOWN], picture[:-DOWN]))


def ice(puddle=None):
    # Distorted Voronoi edges give branching cracks that meet across opposite sides.
    rng = seeded(f"ice/{puddle}")
    n = FIELD*SPAN
    y, x = np.mgrid[:n, :n]
    grain = noise(rng, .6, .6, x.shape, True)
    haze = noise(rng, 9, 9, x.shape, True)
    u = x + 3*noise(rng, 4, 4, x.shape, True) + grain
    v = y + 3*noise(rng, 4, 4, x.shape, True)
    size = n if puddle is None else SPAN
    first = second = np.full(x.shape, float(n))
    for a, b in rng.uniform(0, size, (26 if puddle is None else 9, 2)):
        d = np.hypot((u-a+size/2) % size-size/2, (v-b+size/2) % size-size/2)
        second = np.minimum(second, np.maximum(first, d))
        first = np.minimum(first, d)
    crack = (1-smooth(second-first, .2, 2.3))*smooth(haze+.28*grain, -.7, .25)
    shine = smooth(noise(rng, 1.4, 18, x.shape, True), .35, 1)
    alpha = 74 + 38*haze + 16*grain + 120*crack + 56*shine
    height = .17*grain - 1.9*crack
    if puddle is not None:
        radius = np.hypot((x-32)/27, (y-32)/(17 if puddle else 24)) + .19*haze + .04*grain
        cover = smooth(1-radius, 0, .1) * smooth(np.minimum.reduce([x, y, 63-x, 63-y]), 0, 4)
        alpha = (alpha + 49 + 70*smooth(radius, .7, .95))*cover
        height += 2*cover
    return relief(height, np.array([194, 204, 204]) + (crack*36 + shine*27)[..., None], alpha)


def build(sheets, holes):
    floor = sheets.tileset(FLOOR, 52, 11, lambda i: ("floors_rugs_01", 0))
    wall = sheets.tileset(WALL, 53, 28)
    strips = {"thin": rime(False), "thick": rime(True)}
    field = ice()
    for (kind, q, side), (_, i) in index().items():
        if not side:
            img = on_floor(field, q) if kind == "ice" else on_floor(ice(q), 0)
            sheets.put(floor, i, img, {"CustomName": "Ice", "attachedFloor": ""})
        else:
            if kind in strips:
                img = on_wall(strips[kind], side, q)
            elif kind == "icicles":
                img = on_wall(icicles(q), side)
            else:
                img = rim(holes[kind, side], side)
            sheets.put(wall, i, img, sign_props(side))
