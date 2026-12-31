"""What is left of a mannequin: a heap of plaster, coarse dust and broken pieces, and the puff in which it falls apart.

ProjectKhrusch_Mannequins.lua shows the frames of the puff one after the other and puts a heap on the floor."""
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

import tilepack as T
from tile_base import seeded

HEAPS, FRAMES = 3, 7
FIRST_PUFF = 8                                  # tile of its first frame; the heaps begin at 0
MIDDLE = (64, 224)                              # of a square's floor in its picture
LIGHT, PLASTER, SHADE, DARK = (236, 233, 225), (212, 208, 198), (160, 155, 145), (98, 93, 86)
SS = 4


def _shard(rng, x, y, r, lift):
    """A broken piece seen from above, as (outline of its top, how thick it is)."""
    n = rng.integers(5, 8)
    turn = rng.uniform(0, 2 * np.pi)
    angles = np.sort((np.arange(n) + rng.uniform(-0.32, 0.32, n)) * 2 * np.pi / n) + turn
    far = r * rng.uniform(0.62, 1.1, n)
    return [(x + f * np.cos(a), y - lift + 0.55 * f * np.sin(a)) for a, f in zip(angles, far)]


def heap(k):
    """A heap of coarse dust with pieces in it. k: which one."""
    rng = seeded(f"chalk/heap/{k}")
    size = (T.FRAME_W * SS, T.FRAME_H * SS)
    cx, cy = MIDDLE

    def px(points):
        return [(x * SS, y * SS) for x, y in points]

    def spot(d, x, y, r, colour):
        d.ellipse([(x - r) * SS, (y - 0.55 * r) * SS, (x + r) * SS, (y + 0.55 * r) * SS], fill=colour)

    # Dust all around, thinner towards the edges
    dust = Image.new("RGBA", size, (*PLASTER, 0))
    d = ImageDraw.Draw(dust)
    for _ in range(420):
        x, y = cx + rng.normal(0, 14.5), cy + rng.normal(0, 6.4)
        spot(d, x, y, rng.uniform(0.5, 2.6), (*(LIGHT if rng.random() < 0.4 else PLASTER), int(rng.uniform(60, 170))))
    img = dust.filter(ImageFilter.GaussianBlur(0.5 * SS))
    d = ImageDraw.Draw(img)

    def height(x, y):
        return 11.5 * max(0.0, 1 - ((x - cx) / 19) ** 2 - ((y - cy) / 9.5) ** 2) ** 0.8

    # The heap itself: grains from the back to the front, darker below
    grains = [(cx + 18 * a * np.cos(b), cy + 9 * a * np.sin(b)) for a, b in
              zip(np.sqrt(rng.uniform(0, 1, 900)), rng.uniform(0, 2 * np.pi, 900))]
    for x, y in sorted(grains, key=lambda q: q[1]):
        up = height(x, y)
        tone = np.clip(0.60 + 0.028 * up + 0.012 * (cx - x) + rng.uniform(-0.13, 0.13), 0.4, 1.08)
        colour = tuple(int(min(255, c * tone)) for c in LIGHT)
        r = rng.uniform(0.7, 1.7)
        d.ellipse([(x - r) * SS, (y - up - 0.8 * r) * SS, (x + r) * SS, (y - up + 0.8 * r) * SS], fill=(*colour, 255))
    # Pieces: many small ones, a few big ones on top
    pieces = [(cx + rng.normal(0, 13.5), cy + rng.normal(0, 6), rng.uniform(1.3, 3)) for _ in range(34)]
    pieces += [(cx + rng.uniform(-13, 13), cy + rng.uniform(-3, 6), rng.uniform(3.8, 6.5)) for _ in range(6)]
    for x, y, r in sorted(pieces, key=lambda q: q[1]):
        up, thick = height(x, y), 0.35 * r + 0.6
        top = _shard(rng, x, y, r, up + thick)
        low = [(a, b + thick) for a, b in top]
        d.polygon(px([(a + 0.6, b + 0.9) for a, b in low]), fill=(*DARK, 120))              # its shadow
        for i in range(len(top)):                                                           # its broken edge
            j = (i + 1) % len(top)
            d.polygon(px([top[i], top[j], low[j], low[i]]), fill=(*SHADE, 255))
        tone = rng.uniform(0.9, 1.0)
        d.polygon(px(top), fill=(*(int(c * tone) for c in LIGHT), 255))
        if r > 3.5:                             # hollow: one sees the inside of the shell
            mx, my = (sum(v) / len(top) for v in zip(*top))
            d.polygon(px([(mx + 0.62 * (a - mx) + 0.5, my + 0.62 * (b - my) + 0.3) for a, b in top]), fill=(*SHADE, 255))
            d.polygon(px([(mx + 0.5 * (a - mx) + 0.7, my + 0.5 * (b - my) + 0.7) for a, b in top]), fill=(*PLASTER, 255))
    return img.resize((T.FRAME_W, T.FRAME_H), Image.LANCZOS)


def puff(k):
    """Frame k of the puff: a burst where the body was, then a cloud that spreads, thins and sinks."""
    t = (k + 0.6) / FRAMES
    rng = seeded("chalk/puff")
    size = (T.FRAME_W * 2, T.FRAME_H * 2)
    out = Image.new("RGBA", size, (*LIGHT, 0))
    cx, cy = MIDDLE
    wide = 9 + 30 * t ** 0.6                                        # half its width
    thick = 235 * (1 - t) ** 1.25
    for _ in range(110):
        a, b, far = rng.uniform(0, 2 * np.pi), rng.uniform(0, 1), rng.uniform(0.1, 1) ** 0.7
        far *= 0.45 + 0.55 * np.sin(np.pi * (0.12 + 0.8 * b)) + rng.normal(0, 0.16)
        x = cx + wide * far * np.cos(a)
        y = cy + 0.4 * wide * far * np.sin(a) - (84 * b + 6) * (1 - 0.62 * t ** 1.3)
        r = (4 + 9 * t) * rng.uniform(0.6, 1.4)
        tone = rng.uniform(0.86, 1.0)
        layer = Image.new("RGBA", size, (0, 0, 0, 0))
        ImageDraw.Draw(layer).ellipse([(x - r) * 2, (y - r) * 2, (x + r) * 2, (y + r) * 2],
                                      fill=(*(int(c * tone) for c in LIGHT), int(min(255, thick * rng.uniform(0.25, 0.6)))))
        out.alpha_composite(layer)
    out = out.filter(ImageFilter.GaussianBlur(3 + 5 * t))
    d = ImageDraw.Draw(out)
    for _ in range(46):                                             # grains that fly out and fall
        a, speed, up = rng.uniform(0, 2 * np.pi), rng.uniform(18, 46), rng.uniform(20, 78)
        x = cx + speed * t * np.cos(a)
        y = cy + 0.45 * speed * t * np.sin(a) - max(0.0, up + 24 * t - 118 * t * t)
        r = rng.uniform(0.5, 1.3)
        d.ellipse([(x - r) * 2, (y - r) * 2, (x + r) * 2, (y + r) * 2],
                  fill=(*(LIGHT if rng.random() < 0.6 else SHADE), int(255 * (1 - 0.6 * t))))
    return out.resize((T.FRAME_W, T.FRAME_H), Image.LANCZOS)
