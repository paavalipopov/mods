"""Steel on the walls of corridors and stair halls: switch cabinets, pipes, vents, conduit. And the wall
bars of a gym and the lifebelts of a swimming pool.

They are drawn in relief on a W or N wall, and the game treats them as part of the wall."""
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

import tile_pool
import tilepack as T
from tile_base import WALL_FACES, WALL_PLANES, mix, noise, seeded, smooth
from tile_posters import on_wall

STEEL, PIPE, DARK = (92, 97, 93), (104, 106, 100), (30, 31, 30)
RUST, YELLOW = (104, 64, 40), (190, 158, 62)
WOOD = (142, 104, 66)
CONDUIT = 177                    # px over the floor
SPAN, TALL = 64, 200              # one square of wall


class Relief:
    """Boxes and tubes on a wall. s runs along the wall, t up, out from the wall into the room."""

    def __init__(self, facing, name, ss=5):
        self.facing, self.name, self.ss = facing, name, ss
        self.light = 0.88 if facing == "W" else 1.0
        self.size = (T.FRAME_W * ss, T.FRAME_H * ss)
        self.img = Image.new("RGBA", self.size, (0, 0, 0, 0))
        self.draw = ImageDraw.Draw(self.img)

    def p(self, s, t, out=0.0):
        ox, oy = WALL_FACES[self.facing]
        _, (ax, ay), (nx, ny) = WALL_PLANES[self.facing]
        return ((ox + ax * s + nx * out) * self.ss, (oy + ay * s - t + ny * out) * self.ss)

    def tone(self, colour, k=1.0):
        return tuple(int(min(255, max(0, v * k * self.light))) for v in colour) + (255,)

    def face(self, s0, s1, t0, t1, out, colour, k=1.0):
        self.draw.polygon([self.p(s0, t0, out), self.p(s1, t0, out), self.p(s1, t1, out),
                           self.p(s0, t1, out)], fill=self.tone(colour, k))

    def shadow(self, s0, s1, t0, t1, strength=110):
        layer = Image.new("RGBA", self.size, (0, 0, 0, 0))
        ImageDraw.Draw(layer).polygon([self.p(s0, t0), self.p(s1, t0), self.p(s1, t1), self.p(s0, t1)],
                                      fill=(0, 0, 0, strength))
        layer = layer.filter(ImageFilter.GaussianBlur(2.4 * self.ss))
        layer.alpha_composite(self.img)
        self.img = layer
        self.draw = ImageDraw.Draw(self.img)

    def box(self, s0, s1, t0, t1, depth, colour):
        end = s0 if self.facing == "W" else s1             # the end that faces the camera
        p = self.p
        self.draw.polygon([p(s0, t1), p(s1, t1), p(s1, t1, depth), p(s0, t1, depth)],
                          fill=self.tone(colour, 1.35))
        self.draw.polygon([p(end, t0), p(end, t0, depth), p(end, t1, depth), p(end, t1)],
                          fill=self.tone(colour, 0.62))
        self.face(s0, s1, t0, t1, depth, colour, 0.95)

    def outline(self, s0, s1, t0, t1, out, colour, k_top=1.4, k_low=0.55, width=0.8):
        """A raised edge: light on top and left, dark below and right."""
        for a, b, k in (((s0, t1), (s1, t1), k_top), ((s0, t0), (s0, t1), k_top),
                        ((s0, t0), (s1, t0), k_low), ((s1, t0), (s1, t1), k_low)):
            self.draw.line([self.p(*a, out), self.p(*b, out)], fill=self.tone(colour, k),
                           width=max(1, round(width * self.ss)))

    def disc(self, s, t, r, out, colour, k=1.0):
        x, y = self.p(s, t, out)
        self.draw.ellipse((x - r * self.ss, y - r * self.ss, x + r * self.ss, y + r * self.ss),
                          fill=self.tone(colour, k))

    def tube(self, a, b, r, out, colour, steps=9):
        """A round pipe from a = (s, t) to b, upright or level, its axis `out` from the wall."""
        upright = a[0] == b[0]
        for i in range(steps):
            u0, u1 = (2 * i / steps - 1), (2 * (i + 1) / steps - 1)
            mid = (u0 + u1) / 2
            k = 0.62 + 0.72 * np.exp(-((mid - (0.1 if upright else 0.45)) / 0.55) ** 2)
            bulge = out + r * np.sqrt(max(0.0, 1 - mid * mid)) * 0.8
            if upright:
                self.face(a[0] + r * u0, a[0] + r * u1, a[1], b[1], bulge, colour, k)
            else:
                self.face(a[0], b[0], a[1] + r * u0, a[1] + r * u1, bulge, colour, k)

    def finish(self, rust=0.5, dirt=0.35):
        """Shrink, then wear it: rust in patches, streaks running down."""
        a = np.asarray(self.img.resize((T.FRAME_W, T.FRAME_H), Image.LANCZOS)).astype(np.float32).copy()
        rng, shape = seeded(f"steel/{self.name}/{self.facing}"), a.shape[:2]
        solid = a[..., 3] > 200
        patches = noise(rng, 5, 4, shape) + 0.7 * noise(rng, 1.4, 1.4, shape)
        a[..., :3] = mix(a[..., :3], RUST, smooth(patches, 0.7, 1.7) * rust * solid)
        runs = smooth(noise(rng, 26, 1.2, shape), 0.35, 1.3) * dirt
        a[..., :3] *= (1 - runs * solid)[..., None] * (1 + 0.05 * noise(rng, 7, 7, shape))[..., None]
        return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), "RGBA")


def cabinet(facing):
    """A switch cabinet: louvres, two lamps, a warning triangle, a conduit up to the main line."""
    r = Relief(facing, "cabinet")
    r.tube((32, 138), (32, CONDUIT), 2.0, 1.5, PIPE)
    r.box(13, 51, 60, 140, 8, STEEL)
    r.shadow(12, 53, 52, 62)
    r.outline(16, 48, 63.5, 136.5, 8, STEEL)
    for t in range(120, 133, 3):
        r.face(23, 41, t, t + 1.5, 8, DARK)
        r.face(23, 41, t + 1.5, t + 2.0, 8, STEEL, 1.4)
    r.disc(28, 111, 2.4, 8, DARK)
    r.disc(28, 111, 1.7, 8, (226, 226, 206))
    r.disc(36, 111, 2.4, 8, DARK)
    r.disc(36, 111, 1.7, 8, (150, 34, 28))
    r.draw.polygon([r.p(32, 98, 8), r.p(23, 83, 8), r.p(41, 83, 8)], fill=r.tone(DARK))
    r.draw.polygon([r.p(32, 95.6, 8), r.p(25, 84.2, 8), r.p(39, 84.2, 8)], fill=r.tone(YELLOW))
    r.draw.line([r.p(32.8, 93, 8), r.p(30.6, 88.6, 8), r.p(33.4, 88.8, 8), r.p(31.4, 85, 8)],
                fill=r.tone(DARK), width=round(1.2 * r.ss))
    r.face(44, 46, 98, 108, 9, PIPE, 1.3)
    r.face(24, 40, 68, 74, 8, (150, 148, 138))
    r.face(26, 38, 70.4, 71.8, 8, DARK, 1.3)
    return r.finish()


def pipes(facing):
    """Two risers from the floor into a vented box under the ceiling."""
    r = Relief(facing, "pipes")
    for s in (21, 39):
        r.tube((s, 0), (s, 152), 5, 4, PIPE)
        for t in (30, 104):
            r.tube((s, t), (s, t + 6), 6.4, 4, PIPE)
    for t in (62, 136):
        r.face(12, 48, t, t + 2.4, 10, STEEL, 0.8)
        r.face(12, 48, t + 2.4, t + 3.0, 10, STEEL, 1.4)
    r.box(9, 53, 150, 188, 11, STEEL)
    r.outline(11, 51, 152.5, 185.5, 11, STEEL)
    for i in range(6):
        for j in range(4):
            r.face(15 + 6 * i, 18 + 6 * i, 157 + 7 * j, 161 + 7 * j, 11, DARK)
    return r.finish(rust=0.65)


def vent(facing):
    """A grille over a ventilation shaft, high on the wall, soot around it."""
    r = Relief(facing, "vent")
    r.box(14, 50, 126, 162, 2.5, STEEL)
    r.face(17, 47, 129, 159, 2.5, DARK)
    for t in range(130, 158, 4):
        r.face(17, 47, t, t + 2, 3.2, STEEL, 0.85)
    r.shadow(10, 54, 118, 172, 150)
    return r.finish()


def conduit(facing, drop=False):
    """The line that feeds the lamps, under the ceiling. drop: with a branch down to a lamp."""
    r = Relief(facing, "conduit")
    if drop:
        r.tube((32, 159), (32, CONDUIT), 1.6, 1.2, PIPE)
    r.tube((0, CONDUIT), (SPAN, CONDUIT), 2.1, 1.5, PIPE)
    if drop:
        r.box(26, 38, CONDUIT - 5, CONDUIT + 5, 5, STEEL)
        r.outline(27, 37, CONDUIT - 4, CONDUIT + 4, 5, STEEL, width=0.6)
    else:
        r.face(30.5, 33.5, CONDUIT - 3.6, CONDUIT + 3.6, 4, STEEL, 0.8)
    return r.finish(rust=0.35, dirt=0.25)


def wall_bars(facing):
    """Gymnastic wall bars: wooden uprights and rungs."""
    r = Relief(facing, "wall bars")
    for t in range(16, 160, 11):
        r.tube((6, t), (58, t), 1.7, 6, WOOD)
    for s in (4, 57):
        r.box(s, s + 3.5, 0, 164, 8, WOOD)
    r.shadow(3, 62, 4, 160, 70)
    return r.finish(rust=0, dirt=0.25)


# Name -> how to draw it, in the order of khrusch_steel_01 (W, then N, of each)
def lifebelt(facing):
    return on_wall(tile_pool.lifebelt(SPAN, TALL), facing)


STEELWORK = {"cabinet": cabinet, "pipes": pipes, "vent": vent, "conduit": conduit,
             "conduit to a lamp": lambda facing: conduit(facing, drop=True), "wall bars": wall_bars, "lifebelt": lifebelt}
