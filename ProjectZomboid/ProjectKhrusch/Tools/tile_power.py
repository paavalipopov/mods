"""The machines of the power plant (khrusch_power.py): boilers five floors high, turbines, pumps, fans, coal
mills, transformers, a control board, the conveyor for coal, a chimney and a cooling tower.

They are built like the furniture in tile_models.py, but most stand in one place only, so they have just the
one side that we see there. A piece that is higher than a floor is cut into floors. Where a machine goes on
through the ceiling its top is flat black, like that of a cut wall."""
import hashlib
import math
import multiprocessing
import os
import pickle
import zlib

import numpy as np
from PIL import Image

import paths
import tile_models as M
import tilepack as T
from tile_base import seeded
from tile_models import BLACK, CREAM, CUT, DARK, STEEL, STOREY, TABLE, Model

SQ = 90.5                       # px of a square along x or y, as Model.rod counts
CASING, CASING_DARK = (150, 156, 150), (124, 131, 127)          # sheets around a boiler
FRAME, FRAME_LIGHT = (72, 84, 82), (92, 106, 103)               # its steel frame
SILVER, STEAM, WATER = (164, 166, 160), (146, 62, 50), (80, 108, 90)
AIR, FUEL, COPPER = (102, 114, 122), (164, 128, 58), (140, 92, 62)
TURBINE, TURBINE_DARK, GENERATOR = (134, 150, 136), (104, 120, 108), (98, 116, 122)
CONCRETE, SOOT, COAL = (150, 148, 140), (58, 56, 54), (38, 38, 41)
BOARD, BOARD_LIGHT = (150, 164, 152), (170, 182, 170)
YELLOW, RED, WHITE = (196, 158, 52), (150, 48, 40), (206, 204, 194)
PORCELAIN = (112, 58, 42)


def shade(c, k):
    return tuple(min(255, max(0, int(v * k))) for v in c)


class Big(Model):
    """A model with more shapes. levels: how many floors it goes through."""

    def __init__(self, name, w=1, h=1, levels=1, stains=0.10, ss=3):
        super().__init__(name, w, h, stains)
        self.levels, self.ss = levels, ss

    def cyl(self, a, b, r, colour, n=16, ends=None):
        """A cylinder from a to b, r in px. Only what we see of it."""
        a, b = np.array(a, float), np.array(b, float)
        scale = np.array((SQ, SQ, 1.0))
        d = (b - a) * scale
        d /= np.linalg.norm(d)
        u = np.cross(d, (0, 0, 1) if abs(d[2]) < 0.9 else (1, 0, 0))
        u /= np.linalg.norm(u)
        v = np.cross(d, u)
        eye = np.array((0.577, 0.577, 0.577))
        for k in range(n):
            mid = 2 * math.pi * (k + 0.5) / n
            if (math.cos(mid) * u + math.sin(mid) * v) @ eye < -0.25:
                continue
            p, q = ((math.cos(t) * u + math.sin(t) * v) * r / scale
                    for t in (2 * math.pi * k / n, 2 * math.pi * (k + 1) / n))
            self.face([a + p, a + q, b + q, b + p], colour)
        ring = [(math.cos(2 * math.pi * k / n) * u + math.sin(2 * math.pi * k / n) * v) * r / scale for k in range(n)]
        for end in (a, b):
            self.face([end + p for p in ring], ends or colour)

    def ball(self, c, r, colour, n=12):
        x, y, z = c
        for i in range(n // 2):
            t0, t1 = math.pi * i / (n // 2) - math.pi / 2, math.pi * (i + 1) / (n // 2) - math.pi / 2
            for k in range(n):
                a, b = 2 * math.pi * k / n, 2 * math.pi * (k + 1) / n
                if math.cos((a + b) / 2 - math.pi / 4) < -0.6 and t1 < 0.6:
                    continue
                self.face([(x + r * math.cos(t) * math.cos(s) / SQ, y + r * math.cos(t) * math.sin(s) / SQ,
                            z + r * math.sin(t)) for t, s in ((t0, a), (t0, b), (t1, b), (t1, a))], colour)

    def pipe(self, points, r, colour, bands=None, n=12):
        """A pipe through some points. bands: the colour of the rings that say what is in it."""
        for a, b in zip(points, points[1:]):
            self.cyl(a, b, r, colour, n)
            if bands:
                a, b = np.array(a, float), np.array(b, float)
                length = np.linalg.norm((b - a) * (SQ, SQ, 1.0))
                for k in range(1, int(length // 70) + 1):
                    c = a + (b - a) * (k * 70 - 22) / length
                    self.cyl(c, c + (b - a) * 9 / length, r + 0.8, bands, n)
        for p in points[1:-1]:
            self.ball(p, r * 1.04, colour)

    def flange(self, at, along, r, colour=DARK, thick=5):
        """A ring around a pipe. along: x, y or z"""
        x, y, z = at
        d = {"x": (thick / SQ, 0, 0), "y": (0, thick / SQ, 0), "z": (0, 0, thick)}[along]
        self.cyl((x - d[0] / 2, y - d[1] / 2, z - d[2] / 2), (x + d[0] / 2, y + d[1] / 2, z + d[2] / 2), r, colour)

    def lathe(self, x, y, profile, colour, n=64, ribs=None, back=False):
        """A round tower: profile of (z, radius in squares). colour(z, k) of its k-th strip; back: also the
        inside of its far side."""
        for (z0, r0), (z1, r1) in zip(profile, profile[1:]):
            for k in range(n):
                a, b = 2 * math.pi * k / n, 2 * math.pi * (k + 1) / n
                front = math.cos((a + b) / 2 - math.pi / 4) > -0.05
                if not front and not back:
                    continue
                pts = [(x + r * math.cos(t), y + r * math.sin(t), z) for t, r, z in ((a, r0, z0), (b, r0, z0),
                                                                                     (b, r1, z1), (a, r1, z1))]
                c = colour((z0 + z1) / 2, k) if callable(colour) else colour
                if front:
                    mid = (a + b) / 2                       # a soft change of light around it
                    light = 0.62 + 0.40 * max(0, math.sin(mid)) + 0.16 * max(0, math.cos(mid))
                    self.face(pts, c, light)
                else:
                    self.face(pts, shade(c, 0.5), 0.8)

    def south(self, x0, x1, z0, z1, y, colour, light=None, layer=1):
        """A flat patch that looks south."""
        self.face([(x0, y, z0), (x1, y, z0), (x1, y, z1), (x0, y, z1)], colour, light, layer)

    def east(self, y0, y1, z0, z1, x, colour, light=None, layer=1):
        self.face([(x, y0, z0), (x, y1, z0), (x, y1, z1), (x, y0, z1)], colour, light, layer)

    def gauge(self, x, y, z, r=8, plane="south", turn=0.8, layer=2):
        self.disc((x, y, z), r, DARK, plane, layer)
        self.disc((x, y, z), r * 0.80, WHITE, plane, layer + 1)
        c, s = 0.62 * r * math.cos(turn), 0.62 * r * math.sin(turn)
        if plane == "south":
            self.face([(x - 0.008, y, z), (x + 0.008, y, z), (x + c / SQ, y, z + s)], RED, 1.0, layer + 2)
        else:
            self.face([(x, y + 0.008, z), (x, y - 0.008, z), (x, y - c / SQ, z + s)], RED, 0.9, layer + 2)

    def wheel(self, x, y, z, r=9, plane="south", colour=RED):
        """The hand wheel of a valve."""
        self.disc((x, y, z), r, colour, plane, 2)
        self.disc((x, y, z), r * 0.72, SOOT, plane, 3)
        w = 1.4 / SQ
        for t in (0.4, 0.4 + math.pi / 3, 0.4 + 2 * math.pi / 3):
            c, s = r * 0.8 * math.cos(t), r * 0.8 * math.sin(t)
            if plane == "south":
                self.face([(x - c / SQ - w, y, z - s), (x + c / SQ - w, y, z + s), (x + c / SQ + w, y, z + s),
                           (x - c / SQ + w, y, z - s)], colour, 1.0, 4)
            else:
                self.face([(x, y + c / SQ - w, z - s), (x, y - c / SQ - w, z + s), (x, y - c / SQ + w, z + s),
                           (x, y + c / SQ + w, z - s)], colour, 0.85, 4)

    def cut(self, x0, y0, x1, y1, level=0):
        """The flat black top of what goes on through the ceiling."""
        z = STOREY * (level + 1) - 0.5
        self.face([(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)], CUT, 1.0, 3)


# ---------------------------------------------------------------------------------------
# A boiler: 7 x 8 squares, five floors high, its front to the south. Only that and its east side show
# ---------------------------------------------------------------------------------------
BOILER = 7, 8, 5


def _boiler_wall(m, rng):
    """The casing with its frame, on all floors."""
    W, D, levels = BOILER
    top = STOREY * levels
    front, side = D - 0.55, W - 0.50                # where the sheets are; frame and pipes stand out from them
    for lv in range(levels):
        z0 = STOREY * lv
        for k in range(13):                         # sheets, no two quite alike
            x = 0.5 * k
            for r in range(3):
                c = shade(CASING, rng.uniform(0.93, 1.05))
                m.south(x, x + 0.5, z0 + 64 * r, z0 + 64 * (r + 1), front, c, None, 0)
                m.south(x, x + 0.5, z0 + 64 * r, z0 + 64 * r + 1.3, front, CASING_DARK, 0.9, 1)
            m.south(x, x + 0.012, z0, z0 + STOREY, front, CASING_DARK, 0.9, 1)
        for k in range(15):
            y = 0.5 * k
            for r in range(3):
                c = shade(CASING, rng.uniform(0.93, 1.05))
                m.east(y, min(front, y + 0.5), z0 + 64 * r, z0 + 64 * (r + 1), side, c, None, 0)
                m.east(y, min(front, y + 0.5), z0 + 64 * r, z0 + 64 * r + 1.3, side, CASING_DARK, 0.8, 1)
            m.east(y, y + 0.012, z0, z0 + STOREY, side, CASING_DARK, 0.8, 1)
        for z in (z0 + 30, z0 + 126):               # beams that hold the walls in
            m.box(0.05, front, z, W - 0.42, front + 0.10, z + 13, FRAME)
            m.south(0.05, W - 0.42, z + 5, z + 8, front + 0.10, FRAME_LIGHT, None, 1)
            m.box(side, 0.05, z, side + 0.10, front + 0.10, z + 13, FRAME)
            m.east(0.05, front, z + 5, z + 8, side + 0.10, FRAME_LIGHT, None, 1)
    for x in (0.02, 3.35, W - 0.55):                # columns
        m.box(x, front, 0, x + 0.28, front + 0.20, top, FRAME)
        for lv in range(levels * 2):
            m.south(x + 0.06, x + 0.22, 96 * lv + 8, 96 * lv + 88, front + 0.20, shade(FRAME, 0.82), None, 1)
    for y in (0.02, 2.4, 4.9):
        m.box(side, y, 0, side + 0.20, y + 0.28, top, FRAME)
        for lv in range(levels * 2):
            m.east(y + 0.06, y + 0.22, 96 * lv + 8, 96 * lv + 88, side + 0.20, shade(FRAME, 0.82), None, 1)
    for lv in range(levels):
        m.cut(0, 0, side, front, lv)
        for x in (0.02, 3.35, W - 0.55):
            m.cut(x, front, x + 0.28, front + 0.20, lv)
        for y in (0.02, 2.4, 4.9):
            m.cut(side, y, side + 0.20, y + 0.28, lv)
    return front, side


def _door(m, x, z, w, h, y, colour=SOOT):
    """A door in the casing: a frame, hinges and a latch."""
    m.south(x - 0.05, x + w + 0.05, z - 5, z + h + 5, y, FRAME, None, 1)
    m.box(x, y, z, x + w, y + 0.05, z + h, colour)
    for dz in (0.2, 0.75):
        m.box(x - 0.05, y + 0.03, z + h * dz, x + 0.07, y + 0.07, z + h * dz + 4, STEEL)
    m.box(x + w - 0.08, y + 0.05, z + h * 0.45, x + w - 0.03, y + 0.10, z + h * 0.45 + 8, STEEL)


def _hatch(m, y, z, r, x, colour=SOOT):
    """A round hatch on the east side."""
    m.disc((x + 0.01, y, z), r + 4, FRAME, "east", 1)
    m.cyl((x, y, z), (x + 0.05, y, z), r, colour, 14)
    m.box(x + 0.05, y - 0.02, z - r * 0.7, x + 0.08, y + 0.02, z + r * 0.7, STEEL)


def _burner(m, x, z, y):
    """The mouth of a burner: its air box, and the pipe that blows coal dust into it from above."""
    m.cyl((x, y, z), (x, y + 0.16, z), 40, FRAME, 20)
    m.cyl((x, y + 0.16, z), (x, y + 0.24, z), 32, CASING_DARK, 20)
    m.cyl((x, y + 0.24, z), (x, y + 0.34, z), 17, SOOT, 16)
    for k in range(8):
        t = 2 * math.pi * k / 8 + 0.2
        m.cyl((x + 36 * math.cos(t) / SQ, y + 0.16, z + 36 * math.sin(t)),
              (x + 36 * math.cos(t) / SQ, y + 0.18, z + 36 * math.sin(t)), 2.4, STEEL, 6)
    m.disc((x - 0.22, y + 0.245, z + 6), 4, BLACK, "south", 2)          # a peephole


def boiler():
    W, D, levels = BOILER
    m = Big("boiler", W, D, levels, stains=0.10)
    rng = seeded("boiler sheets")
    front, side = _boiler_wall(m, rng)
    f, s = front, side
    # А: the pit for ash. A plinth, funnels, doors to rake it out
    m.box(0, 0, 0, W - 0.30, D - 0.25, 20, CONCRETE)
    for x in (0.55, 1.95, 3.85, 5.15):
        _door(m, x + 0.08, 40, 0.72, 58, f + 0.02)
        m.south(x + 0.20, x + 0.68, 50, 54, f + 0.075, FRAME_LIGHT, None, 1)
        m.south(x + 0.20, x + 0.68, 60, 64, f + 0.075, FRAME_LIGHT, None, 1)
    m.pipe([(0.30, f + 0.24, 172), (6.3, f + 0.24, 172)], 8, AIR)
    for x in (0.99, 2.39, 4.29, 5.59):
        m.pipe([(x, f + 0.24, 172), (x, f + 0.24, 112)], 5, AIR)
        m.wheel(x, f + 0.32, 146, 8)
    for y in (1.4, 3.8, 6.2):
        _hatch(m, y, 78, 20, s)
    # Б and В: the burners, three and three
    for lv in (1, 2):
        z = STOREY * lv
        for x in (1.05, 3.05, 5.15) if lv == 1 else (1.95, 4.35):
            _burner(m, x, z + 82, f)
            m.pipe([(x, f + 0.30, z + 82), (x, f + 0.36, z + 82), (x, f + 0.36, STOREY * 3 + 6)], 10, SOOT)
            for q in (z + 118, z + 170):
                m.flange((x, f + 0.36, q), "z", 14)
        for x in (0.62, 2.45, 4.05, 6.20):
            m.gauge(x, f + 0.03, z + 160, 7, turn=x * 2)
    m.box(0.30, f + 0.02, STOREY * 2 + 158, 6.30, f + 0.20, STOREY * 2 + 178, AIR)      # their air
    # Г: where the dust comes down from the bunkers, doors, blowers that clean the tubes
    z = STOREY * 3
    m.pipe([(0.9, f + 0.36, z + 6), (5.6, f + 0.36, z + 6)], 12, SOOT)
    m.pipe([(3.05, f + 0.36, z + 6), (3.05, f + 0.36, z + 190)], 12, SOOT)
    for x in (0.60, 5.30):
        _door(m, x, z + 60, 0.62, 58, f + 0.02, CASING_DARK)
    for x in (1.75, 4.30):
        m.box(x, f, z + 88, x + 0.36, f + 0.16, z + 108, FRAME)
        m.cyl((x + 0.18, f + 0.16, z + 98), (x + 0.18, f + 0.42, z + 98), 6, STEEL, 10)
        m.wheel(x + 0.18, f + 0.43, z + 98, 8)
    m.gauge(2.45, f + 0.03, z + 150, 10, turn=2.2)
    m.gauge(3.95, f + 0.03, z + 150, 10, turn=0.6)
    # Д: headers across the front, with steam in them, and the valves
    z = STOREY * 4
    for q, r, c in ((58, 15, SILVER), (108, 19, SILVER)):
        m.pipe([(0.35, f + 0.22, z + q), (6.30, f + 0.22, z + q)], r, c, STEAM)
        for x in (0.35, 6.30):
            m.flange((x, f + 0.22, z + q), "x", r + 4)
    for k in range(11):
        x = 0.62 + 0.52 * k
        m.pipe([(x, f + 0.22, z + 108), (x, f + 0.10, z + 188)], 4.5, SILVER, n=8)
    for x in (1.6, 3.2, 4.9):
        m.cyl((x, f + 0.22, z + 58), (x, f + 0.42, z + 58), 8, DARK, 10)
        m.wheel(x, f + 0.43, z + 58, 12)
    # The east side: risers, a duct with hot air, hatches
    for y in (0.75, 1.05, 1.35, 1.65):
        m.pipe([(s + 0.24, y, 150), (s + 0.24, y, STOREY * 5)], 8, SILVER if y < 1.5 else WATER, n=10)
    m.box(s, 3.0, STOREY + 40, s + 0.36, 4.6, STOREY * 3 + 100, AIR)
    for q in range(STOREY + 52, STOREY * 3 + 90, 38):
        m.east(3.0, 4.6, q, q + 3, s + 0.365, shade(AIR, 0.8), None, 1)
        m.south(s, s + 0.36, q, q + 3, 4.605, shade(AIR, 0.8), None, 1)
    m.box(s, 4.6, STOREY + 60, s + 0.36, 7.30, STOREY + 118, AIR)
    for y in (5.2, 5.9, 6.6):
        m.east(y, y + 0.03, STOREY + 60, STOREY + 118, s + 0.365, shade(AIR, 0.8), None, 1)
    for lv, ys in ((2, (5.6, 6.8)), (3, (2.2, 5.6, 6.8)), (4, (3.7, 5.6, 6.8))):
        for y in ys:
            _hatch(m, y, STOREY * lv + 84, 17, s, CASING_DARK)
    return m


def drum():
    """The steam drum that lies across the top of a boiler: 7 x 3."""
    m = Big("steam drum", 7, 3, 1, stains=0.08)
    m.shadow(0.15, 0.55, 6.9, 2.55)
    y, z, r = 1.5, 92, 62
    for x in (0.9, 3.4, 5.9):                       # saddles
        m.box(x, 0.85, 0, x + 0.28, 2.15, 44, FRAME)
    m.cyl((0.45, y, z), (6.55, y, z), r, SILVER, 24)
    for x0, x1, q in ((0.30, 0.45, 0.86), (0.18, 0.30, 0.62), (6.55, 6.70, 0.86), (6.70, 6.82, 0.62)):
        m.cyl((x0, y, z), (x1, y, z), r * q, SILVER, 20)
    for x in (1.6, 2.7, 4.3, 5.4):                  # seams, and rings that hold the lagging
        m.cyl((x, y, z), (x + 0.04, y, z), r + 1, shade(SILVER, 0.75), 24)
    m.cyl((6.82, y, z), (6.88, y, z), 20, DARK, 14)              # a manhole in the end
    for x in (1.1, 2.1, 3.0):                       # safety valves
        m.pipe([(x, y, z + r - 6), (x, y, z + r + 22)], 8, STEEL)
        m.box(x - 0.09, y - 0.09, z + r + 18, x + 0.09, y + 0.09, z + r + 34, RED)
    m.pipe([(4.9, y, z + r - 4), (4.9, y, z + r + 20), (6.6, y, z + r + 20), (6.6, 0.35, z + r + 20)], 11, SILVER, STEAM)
    for x in np.arange(0.75, 6.4, 0.5):             # tubes down into the boiler
        m.pipe([(x, y + 0.60, z - 18), (x, y + 0.86, 30), (x, y + 0.86, 0)], 6, SILVER, n=8)
    m.box(3.62, y + 0.66, 70, 3.74, y + 0.76, 138, BLACK)          # the water gauge
    m.south(3.65, 3.71, 76, 132, y + 0.765, (190, 200, 190), 1.1, 1)
    m.south(3.65, 3.71, 76, 108, y + 0.767, (70, 110, 120), 1.0, 2)
    return m


# ---------------------------------------------------------------------------------------
# The turbine hall
# ---------------------------------------------------------------------------------------
def turbine():
    """A turbine with its generator on the operating floor: 12 x 3."""
    m = Big("turbine", 12, 3, 1, stains=0.07)
    y = 1.5
    m.shadow(0.10, 0.12, 11.95, 2.98, 0.30)
    m.box(0.12, 0.30, 0, 11.88, 2.70, 9, CONCRETE, (138, 134, 122))
    m.south(0.12, 11.88, 3, 7, 2.703, YELLOW, 1.0, 1)
    # The governor and the board at the front end
    m.box(0.22, 0.95, 9, 0.95, 2.05, 64, TURBINE_DARK)
    m.cyl((0.58, 1.5, 64), (0.58, 1.5, 92), 12, TURBINE, 14)
    m.wheel(0.62, 2.06, 44, 15)
    m.box(0.24, 2.18, 9, 0.98, 2.34, 78, BOARD)
    for k in range(6):
        m.gauge(0.36 + 0.24 * (k % 3), 2.345, 64 - 20 * (k // 3), 8, turn=k * 1.1)
    # High pressure: a round casing in two halves, bolted together
    m.box(1.00, 0.75, 9, 2.95, 2.25, 40, TURBINE_DARK)
    m.cyl((1.05, y, 62), (2.90, y, 62), 50, TURBINE, 24)
    m.cyl((0.95, y, 62), (1.05, y, 62), 36, TURBINE_DARK, 20)
    m.box(1.02, y - 0.66, 58, 2.93, y + 0.66, 66, TURBINE_DARK)
    for k in range(9):
        m.cyl((1.12 + 0.21 * k, y + 0.60, 66), (1.12 + 0.21 * k, y + 0.60, 71), 3.4, STEEL, 6)
    for x in (1.45, 1.95, 2.45):
        m.cyl((x, y, 62), (x + 0.05, y, 62), 52, shade(TURBINE, 0.84), 24)
    m.pipe([(1.40, 2.62, 9), (1.40, 2.62, 58), (1.40, 2.05, 66)], 13, SILVER, STEAM)
    m.pipe([(2.30, 2.62, 9), (2.30, 2.62, 58), (2.30, 2.05, 66)], 13, SILVER, STEAM)
    for x in (1.40, 2.30):
        m.flange((x, 2.62, 34), "z", 18)
    # The pipe over to low pressure
    m.pipe([(2.55, y, 104), (2.55, y, 150), (4.95, y, 150), (4.95, y, 128)], 21, SILVER, STEAM, 16)
    m.box(2.95, 0.95, 9, 3.45, 2.05, 74, TURBINE_DARK, TURBINE)     # a bearing between them
    m.gauge(3.20, 2.06, 56, 8, turn=1.9)
    # Low pressure: a wide casing with sloping shoulders
    x0, x1, q0, q1 = 3.45, 6.55, 0.42, 2.58
    m.box(x0, q0, 9, x1, q1, 66, TURBINE)
    m.box(x0 - 0.04, q0 - 0.05, 60, x1 + 0.04, q1 + 0.05, 70, TURBINE_DARK)
    a, b = (x0 + 0.50, q0 + 0.52, 128), (x1 - 0.50, q1 - 0.52, 128)
    m.face([(a[0], a[1], 128), (b[0], a[1], 128), (b[0], b[1], 128), (a[0], b[1], 128)], TURBINE)
    m.face([(x0, q1, 70), (x1, q1, 70), (b[0], b[1], 128), (a[0], b[1], 128)], TURBINE)
    m.face([(x1, q0, 70), (x1, q1, 70), (b[0], b[1], 128), (b[0], a[1], 128)], TURBINE)
    for k in range(13):
        x = x0 + 0.10 + 0.24 * k
        m.cyl((x, q1 + 0.01, 70), (x, q1 + 0.01, 74.5), 3.4, STEEL, 6)
    for x in (4.35, 5.65):                          # manholes on the slope
        m.cyl((x, q1 - 0.24, 92), (x, q1 - 0.19, 97), 17, TURBINE_DARK, 16)
    for x in np.arange(x0 + 0.35, x1, 0.62):
        m.south(x, x + 0.05, 10, 60, q1 + 0.002, shade(TURBINE, 0.8), None, 1)
    m.box(6.55, 1.00, 9, 7.15, 2.00, 72, TURBINE_DARK, TURBINE)     # the coupling under its cover
    m.box(6.62, 1.05, 72, 7.08, 1.95, 84, YELLOW)
    # The generator, with doors to its windings and the coolers underneath
    m.box(7.15, 0.62, 9, 10.55, 2.38, 58, GENERATOR)
    m.cyl((7.20, y, 66), (10.50, y, 66), 62, GENERATOR, 26)
    for x in (7.15, 10.42):
        m.cyl((x, y, 66), (x + 0.13, y, 66), 66, shade(GENERATOR, 0.8), 26)
    for x in (7.65, 8.55, 9.45):
        m.south(x, x + 0.62, 18, 48, 2.383, shade(GENERATOR, 1.14), None, 1)
        m.south(x + 0.05, x + 0.57, 22, 44, 2.383, shade(GENERATOR, 0.92), None, 2)
        for dz in (26, 32, 38):
            m.south(x + 0.10, x + 0.52, dz, dz + 2.4, 2.383, BLACK, 1.0, 3)
    for x in (8.2, 9.1, 10.0):
        m.cyl((x, y, 66), (x + 0.03, y, 66), 63, shade(GENERATOR, 0.86), 26)
    m.south(8.62, 9.02, 84, 100, 2.13, CREAM, 1.0, 6)
    # The exciter at the end of the shaft
    m.box(10.55, 1.05, 9, 11.75, 1.95, 34, TURBINE_DARK)
    m.cyl((10.62, y, 58), (11.45, y, 58), 33, GENERATOR, 18)
    m.cyl((11.45, y, 58), (11.60, y, 58), 24, DARK, 16)
    m.disc((11.605, y, 58), 18, SOOT, "east", 2)
    for k in range(5):
        m.cyl((10.72 + 0.14 * k, y, 58), (10.76 + 0.14 * k, y, 58), 34, SOOT, 18)
    return m


def condenser():
    """What is under a turbine: its foundation of concrete, the condenser, coolers. 12 x 3."""
    m = Big("condenser", 12, 3, 1, stains=0.12)
    y = 1.5
    m.shadow(0.10, 0.10, 11.95, 2.98, 0.35)
    for x in (0.12, 2.95, 7.05, 11.18):             # the frame that carries the turbine
        for q in (0.12, 2.18):
            m.box(x, q, 0, x + 0.70, q + 0.70, STOREY - 34, CONCRETE)
    m.box(0.12, 0.12, STOREY - 34, 11.88, 2.88, STOREY - 1, CONCRETE)
    m.south(0.12, 11.88, STOREY - 34, STOREY - 32, 2.882, shade(CONCRETE, 0.7), None, 1)
    m.cut(0.12, 0.12, 11.88, 2.88)
    m.box(3.85, 0.5, 0, 4.10, 2.5, 26, FRAME)
    m.box(6.35, 0.5, 0, 6.60, 2.5, 26, FRAME)
    m.box(3.80, 0.40, 26, 6.80, 2.52, 138, TURBINE_DARK)
    m.box(4.20, 0.70, 138, 6.40, 2.20, STOREY - 34, TURBINE_DARK)
    for x in np.arange(4.05, 6.75, 0.45):           # ribs
        m.box(x, 2.52, 28, x + 0.06, 2.58, 136, shade(TURBINE_DARK, 1.1))
    m.box(6.80, 0.50, 34, 7.02, 2.42, 130, FRAME)   # the lid where its tubes begin
    for k in range(7):
        m.cyl((3.90 + 0.45 * k, 2.55, 132), (3.90 + 0.45 * k, 2.60, 132), 3, STEEL, 6)
    m.gauge(4.72, 2.585, 100, 10, turn=2.4)
    m.gauge(5.17, 2.585, 100, 10, turn=0.9)
    # Cooling water, in and out through the floor
    m.pipe([(3.55, 2.30, 0), (3.55, 2.30, 60), (3.55, 1.5, 60), (3.80, 1.5, 60)], 23, WATER, None, 14)
    m.pipe([(3.30, 1.10, 0), (3.30, 1.10, 108), (3.80, 1.10, 108)], 23, WATER, None, 14)
    # Oil: a tank and two coolers under the front end
    m.box(1.05, 0.55, 0, 2.55, 1.55, 70, FUEL)
    m.south(1.10, 2.50, 30, 33, 1.552, shade(FUEL, 0.7), None, 1)
    for x in (1.25, 2.05):
        m.cyl((x, 2.35, 8), (x, 2.35, 128), 19, TURBINE, 16)
        m.flange((x, 2.35, 112), "z", 24)
        m.flange((x, 2.35, 22), "z", 24)
        m.pipe([(x, 2.35, 128), (x, 2.35, 146), (x, 1.2, 146), (x, 1.2, 70)], 6, FUEL, n=8)
    # Bus bars from the generator, in their boxes
    for k, x in enumerate((8.55, 9.20, 9.85)):
        m.box(x, 1.55, 92, x + 0.34, 2.70, 118, STEEL)
        m.box(x, 2.44, 0, x + 0.34, 2.70, 92, STEEL)
        m.south(x + 0.05, x + 0.29, 60, 66, 2.703, (YELLOW, (70, 112, 74), RED)[k], 1.0, 1)
        m.cyl((x + 0.17, 2.0, 118), (x + 0.17, 2.0, STOREY - 34), 10, PORCELAIN, 12)
    return m


def crane():
    """The bridge crane of the turbine hall: two girders from rail to rail, 14 squares apart, a trolley and
    its hook. It hangs under the ceiling: 3 x 14."""
    m = Big("bridge crane", 3, 14, 1, stains=0.06)
    c, d = (176, 142, 58), (136, 108, 44)
    for x in (0.25, 2.25):
        m.box(x, 0.15, 138, x + 0.36, 13.85, 170, c)
        for y in np.arange(0.6, 13.6, 0.8):
            m.east(y, y + 0.05, 140, 168, x + 0.361, d, None, 1)
        m.box(x + 0.10, 0.15, 170, x + 0.24, 13.85, 175, DARK)
    for y in (0.10, 13.45):                         # the carriages on the rails
        m.box(0.05, y, 122, 2.85, y + 0.42, 140, DARK)
        for x in (0.45, 2.40):
            m.cyl((x, y + 0.42, 122), (x, y + 0.48, 122), 13, STEEL, 14)
    m.box(0.30, 5.55, 175, 2.60, 7.05, 184, DARK)   # the trolley
    m.box(0.55, 5.75, 184, 1.35, 6.35, 191, FRAME)
    m.cyl((1.45, 6.1, 186), (1.45, 6.9, 186), 5, STEEL, 10)
    for x in (1.30, 1.40, 1.50, 1.60):
        m.rod((x, 6.35, 62), (x, 6.35, 176), 0.8, SOOT, 4)
    m.box(1.22, 6.22, 44, 1.68, 6.48, 64, YELLOW)
    m.pipe([(1.45, 6.35, 44), (1.45, 6.35, 30)], 3, DARK, n=8)
    m.pipe([(1.45, 6.35, 30), (1.36, 6.35, 22), (1.42, 6.35, 14), (1.54, 6.35, 17), (1.56, 6.35, 24)], 3.4, DARK, n=8)
    m.box(2.62, 11.6, 78, 2.98, 12.7, 138, (120, 134, 128))         # the driver's cabin
    m.east(11.68, 12.62, 98, 130, 2.985, (92, 116, 124), None, 1)
    m.south(2.66, 2.94, 98, 130, 12.705, (92, 116, 124), None, 1)
    return m


def crane_rail():
    """The beam along a wall that the crane runs on."""
    m = Big("crane rail", 1, 1, 1, stains=0.06)
    m.box(-0.01, 0.06, 88, 1.01, 0.34, 116, FRAME)
    m.box(-0.01, 0.17, 116, 1.01, 0.25, 122, DARK)
    m.south(-0.01, 1.01, 100, 103, 0.343, FRAME_LIGHT, None, 1)
    m.box(0.44, 0, 60, 0.56, 0.30, 88, FRAME)
    return m


STROKES = {                     # of a number: from, to, on a grid of 2 x 4
    1: (((0, 3), (1, 4)), ((1, 4), (1, 0))), 2: (((0, 4), (2, 4)), ((2, 4), (2, 2)), ((2, 2), (0, 2)), ((0, 2), (0, 0)),
                                                ((0, 0), (2, 0))),
    3: (((0, 4), (2, 4)), ((2, 4), (2, 0)), ((0.4, 2), (2, 2)), ((2, 0), (0, 0)))}


def number(k):
    """An enamelled plate with the number of a boiler, on its front."""
    m = Big(f"number {k}", 1, 1, 1, stains=0.02, ss=4)
    y = 0.90
    m.box(0.20, y - 0.02, 112, 0.80, y, 166, WHITE)
    m.south(0.215, 0.785, 113.5, 164.5, y + 0.001, RED, 1.0, 1)
    m.south(0.235, 0.765, 115.5, 162.5, y + 0.002, WHITE, 1.06, 2)
    w = 3.2
    for (xa, za), (xb, zb) in STROKES[k]:
        a, b = np.array((0.5 * SQ + 11 * (xa - 1), 122 + 8.5 * za)), np.array((0.5 * SQ + 11 * (xb - 1), 122 + 8.5 * zb))
        d = (b - a) / np.linalg.norm(b - a)
        n = np.array((-d[1], d[0])) * w
        a, b = a - d * w, b + d * w
        m.face([(p[0] / SQ, y + 0.003, p[1]) for p in (a - n, b - n, b + n, a + n)], (40, 42, 44), 1.0, 3)
    return m


# ---------------------------------------------------------------------------------------
# Machines for the ground floor and for the wings
# ---------------------------------------------------------------------------------------
def mill():
    """A drum full of steel balls that grinds coal to dust: 5 x 3."""
    m = Big("coal mill", 5, 3, 1, stains=0.16)
    body, dark = (112, 110, 104), (84, 82, 78)
    m.shadow(0.05, 0.10, 4.95, 2.95, 0.38)
    for x in (0.35, 3.10):
        m.box(x, 0.75, 0, x + 0.55, 2.25, 44, CONCRETE)
        m.box(x + 0.05, 1.05, 44, x + 0.50, 1.95, 74, dark)
    m.cyl((0.95, 1.5, 88), (3.05, 1.5, 88), 66, body, 28)
    for x0, x1, r in ((0.62, 0.95, 40), (3.05, 3.42, 40), (0.30, 0.62, 26), (3.42, 3.90, 26)):
        m.cyl((x0, 1.5, 88), (x1, 1.5, 88), r, dark, 22)
    for x in (1.40, 1.90, 2.40):
        for k in range(20):                         # bolts of its lining
            t = 2 * math.pi * k / 20
            p = (1.5 + 66 * math.cos(t) / SQ, 88 + 66 * math.sin(t))
            if math.cos(t) > -0.5:
                m.cyl((x, p[0], p[1]), (x + 0.05, p[0], p[1]), 4, dark, 6)
    m.cyl((2.72, 1.5, 88), (2.90, 1.5, 88), 78, dark, 40)       # the big gear
    for k in range(40):
        t = 2 * math.pi * k / 40
        m.box(2.72, 1.5 + 78 * math.cos(t) / SQ - 0.025, 88 + 78 * math.sin(t) - 3, 2.90,
              1.5 + 78 * math.cos(t) / SQ + 0.025, 88 + 78 * math.sin(t) + 3, STEEL)
    m.box(2.62, 2.30, 0, 4.80, 2.92, 14, CONCRETE)  # the motor that turns it
    m.cyl((2.66, 2.58, 34), (2.96, 2.58, 34), 16, STEEL, 14)
    m.cyl((2.96, 2.58, 34), (3.45, 2.58, 34), 5, STEEL, 8)
    m.cyl((3.45, 2.58, 40), (4.60, 2.58, 40), 25, WATER, 18)
    for k in range(7):
        m.cyl((3.58 + 0.14 * k, 2.58, 40), (3.61 + 0.14 * k, 2.58, 40), 27, shade(WATER, 0.8), 18)
    m.box(3.75, 2.42, 60, 4.20, 2.74, 72, shade(WATER, 0.85))
    m.pipe([(0.42, 1.5, 88), (0.18, 1.5, 88), (0.18, 1.5, 191)], 17, SOOT)      # coal in, dust out
    m.pipe([(3.80, 1.5, 88), (4.35, 1.5, 88), (4.35, 1.5, 191)], 21, SOOT)
    m.flange((4.35, 1.5, 150), "z", 26)
    m.cut(0.0, 1.31, 0.38, 1.69)
    m.cut(4.10, 1.25, 4.60, 1.75)
    return m


def fan():
    """A fan in a casing like a snail, taller than a man, with its motor: 4 x 3."""
    m = Big("fan", 4, 3, 1, stains=0.10)
    c, d = AIR, shade(AIR, 0.78)
    m.shadow(0.08, 0.12, 3.92, 2.92, 0.36)
    m.box(0.15, 0.95, 0, 2.05, 2.05, 16, CONCRETE)
    m.box(2.20, 0.45, 0, 3.55, 2.70, 10, CONCRETE)
    # The snail: around the shaft its edge runs farther and farther out
    x0, x1, cy, cz, ring = 2.35, 3.25, 1.55, 82, []
    for k in range(29):
        t = math.pi * 2 * k / 28
        r = 52 + 26 * k / 28
        ring.append((cy - r * math.cos(t) / SQ, cz + r * math.sin(t)))
    for (ya, za), (yb, zb) in zip(ring, ring[1:]):
        m.face([(x0, ya, za), (x1, ya, za), (x1, yb, zb), (x0, yb, zb)], c)
    for x in (x0, x1):
        m.face([(x, y, z) for y, z in ring], c)
    m.box(x0, cy - 0.88, cz - 6, x1, cy - 0.36, 191, c)         # its mouth, up into a duct
    m.cut(x0, cy - 0.88, x1, cy - 0.36)
    for z in (120, 150, 180):
        m.east(cy - 0.88, cy - 0.36, z, z + 4, x1 + 0.004, d, None, 1)
        m.south(x0, x1, z, z + 4, cy - 0.355, d, None, 1)
    m.cyl((x1, cy, cz), (x1 + 0.34, cy, cz), 40, d, 22)          # where the air comes in
    m.disc((x1 + 0.345, cy, cz), 33, BLACK, "east", 2)
    for k in range(6):
        t = math.pi * k / 6
        p, q = 33 * math.cos(t) / SQ, 33 * math.sin(t)
        m.rod((x1 + 0.35, cy - p, cz - q), (x1 + 0.35, cy + p, cz + q), 1.2, STEEL, 4)
    m.cyl((1.75, cy, 58), (2.35, cy, 58), 7, STEEL, 10)          # the shaft and the motor
    m.box(1.72, cy - 0.20, 16, 1.95, cy + 0.20, 66, d)
    m.cyl((0.35, cy, 54), (1.50, cy, 54), 34, WATER, 20)
    for k in range(6):
        m.cyl((0.50 + 0.17 * k, cy, 54), (0.54 + 0.17 * k, cy, 54), 36, shade(WATER, 0.8), 20)
    m.cyl((1.50, cy, 54), (1.72, cy, 54), 11, YELLOW, 12)
    m.box(0.62, cy - 0.18, 82, 1.10, cy + 0.18, 98, shade(WATER, 0.85))
    return m


def pump():
    """A pump and its motor on a frame, with its pipes: 2 x 1."""
    m = Big("pump", 2, 1, 1, stains=0.08, ss=4)
    m.shadow(0.04, 0.12, 1.96, 0.94)
    m.box(0.10, 0.28, 0, 1.90, 0.78, 12, CONCRETE)
    m.box(0.14, 0.34, 12, 1.86, 0.72, 17, DARK)
    m.cyl((0.20, 0.53, 38), (0.92, 0.53, 38), 19, GENERATOR, 18)
    for k in range(6):
        m.cyl((0.28 + 0.10 * k, 0.53, 38), (0.30 + 0.10 * k, 0.53, 38), 20.5, shade(GENERATOR, 0.8), 18)
    m.box(0.42, 0.44, 56, 0.70, 0.62, 65, shade(GENERATOR, 0.85))
    m.box(0.92, 0.44, 17, 1.12, 0.62, 50, YELLOW)
    m.cyl((1.12, 0.53, 38), (1.52, 0.53, 38), 21, WATER, 18)
    m.cyl((1.52, 0.53, 38), (1.60, 0.53, 38), 26, shade(WATER, 0.85), 18)
    m.pipe([(1.60, 0.53, 38), (1.82, 0.53, 38), (1.82, 0.53, 12)], 11, WATER)
    m.pipe([(1.32, 0.53, 54), (1.32, 0.53, 104), (1.32, 0.08, 104)], 11, WATER)
    m.flange((1.32, 0.53, 68), "z", 16)
    m.cyl((1.32, 0.60, 88), (1.32, 0.74, 88), 5, DARK, 8)
    m.wheel(1.32, 0.75, 88, 13)
    m.gauge(1.62, 0.40, 84, 8, turn=1.2)
    m.rod((1.62, 0.40, 60), (1.62, 0.40, 78), 1.5, STEEL)
    return m


def heater():
    """A heat exchanger that stands upright: 1 x 1."""
    m = Big("heater", 1, 1, 1, stains=0.09, ss=4)
    m.shadow(0.12, 0.12, 0.94, 0.94)
    for t in (0.3, 1.9, 3.6, 5.2):
        x, y = 0.5 + 0.27 * math.cos(t), 0.5 + 0.27 * math.sin(t)
        m.box(x - 0.04, y - 0.04, 0, x + 0.04, y + 0.04, 26, DARK)
    m.cyl((0.5, 0.5, 20), (0.5, 0.5, 160), 32, SILVER, 22)
    m.cyl((0.5, 0.5, 160), (0.5, 0.5, 170), 27, SILVER, 20)
    m.cyl((0.5, 0.5, 170), (0.5, 0.5, 176), 17, SILVER, 18)
    for z in (36, 118):
        m.flange((0.5, 0.5, z), "z", 37, DARK, 7)
    for z in (62, 92):
        m.flange((0.5, 0.5, z), "z", 32.6, shade(SILVER, 0.75), 2)
    m.pipe([(0.5, 0.80, 52), (0.5, 0.97, 52), (0.5, 0.97, 0)], 9, WATER)
    m.pipe([(0.80, 0.5, 142), (0.97, 0.5, 142), (0.97, 0.5, 0)], 9, SILVER, STEAM)
    m.gauge(0.5, 0.862, 104, 9, turn=2.0)
    m.south(0.40, 0.60, 72, 84, 0.858, CREAM, 1.0, 2)
    return m


def deaerator():
    """A tank for boiler water with a column on it that drives the air out: 8 x 2."""
    m = Big("deaerator", 8, 2, 1, stains=0.08)
    m.shadow(0.12, 0.25, 7.9, 1.95)
    y, z, r = 1.0, 72, 56
    for x in (1.1, 3.9, 6.6):
        m.box(x, 0.45, 0, x + 0.26, 1.55, 40, FRAME)
    m.cyl((0.50, y, z), (7.40, y, z), r, SILVER, 24)
    for x0, x1, q in ((0.36, 0.50, 0.84), (0.24, 0.36, 0.58), (7.40, 7.54, 0.84), (7.54, 7.66, 0.58)):
        m.cyl((x0, y, z), (x1, y, z), r * q, SILVER, 20)
    for x in (1.7, 2.8, 5.1, 6.2):
        m.cyl((x, y, z), (x + 0.04, y, z), r + 1, shade(SILVER, 0.75), 24)
    m.cyl((3.95, y, z + 40), (3.95, y, 176), 36, SILVER, 22)
    m.cyl((3.95, y, 176), (3.95, y, 186), 25, SILVER, 20)
    m.flange((3.95, y, 140), "z", 42, DARK, 7)
    m.pipe([(3.95, y + 0.36, 160), (3.95, y + 0.80, 160), (3.95, y + 0.80, 0)], 9, WATER)
    m.pipe([(5.6, y, z + r - 6), (5.6, y, 150), (7.75, y, 150), (7.75, y, 0)], 11, SILVER, STEAM)
    m.box(2.22, y + 0.60, 48, 2.34, y + 0.70, 106, BLACK)
    m.south(2.25, 2.31, 52, 102, y + 0.705, (190, 200, 190), 1.1, 1)
    m.south(2.25, 2.31, 52, 82, y + 0.707, (70, 110, 120), 1.0, 2)
    m.gauge(2.62, y + 0.66, 96, 10, turn=0.7)
    return m


def compressor():
    """A piston compressor with its wheel, and the tank beside it: 3 x 2."""
    m = Big("compressor", 3, 2, 1, stains=0.09)
    m.shadow(0.05, 0.10, 2.95, 1.92)
    m.box(0.10, 0.25, 0, 1.95, 1.65, 14, CONCRETE)
    c, d = GENERATOR, shade(GENERATOR, 0.8)
    m.box(0.30, 0.55, 14, 1.15, 1.35, 62, c)
    for x in (0.52, 0.94):
        m.cyl((x, 0.95, 62), (x, 0.95, 112), 17, c, 16)
        for z in range(68, 110, 8):
            m.flange((x, 0.95, z), "z", 21, d, 3)
        m.cyl((x, 0.95, 112), (x, 0.95, 122), 20, d, 16)
    m.cyl((1.20, 0.95, 50), (1.34, 0.95, 50), 44, d, 26)          # the wheel, behind a guard
    m.disc((1.345, 0.95, 50), 32, SOOT, "east", 2)
    for k in range(3):
        t = math.pi * k / 3 + 0.3
        p, q = 34 * math.cos(t) / SQ, 34 * math.sin(t)
        m.rod((1.35, 0.95 - p, 50 - q), (1.35, 0.95 + p, 50 + q), 3, d, 4)
    m.cyl((1.42, 0.95, 40), (1.92, 0.95, 40), 23, WATER, 18)
    m.cyl((2.50, 1.0, 12), (2.50, 1.0, 150), 34, WATER, 22)        # the tank
    m.cyl((2.50, 1.0, 150), (2.50, 1.0, 160), 26, WATER, 20)
    for z in (30, 132):
        m.flange((2.50, 1.0, z), "z", 35, shade(WATER, 0.8), 3)
    m.pipe([(0.94, 0.95, 122), (0.94, 0.95, 136), (2.50, 0.60, 136)], 6, STEEL, n=8)
    m.gauge(2.50, 1.385, 112, 10, turn=2.1)
    m.box(2.44, 0.94, 160, 2.56, 1.06, 172, RED)
    return m


def water_filter():
    """A tank full of sand or resin that cleans the water for the boilers: 2 x 2."""
    m = Big("water filter", 2, 2, 1, stains=0.09)
    c = (126, 140, 134)
    m.shadow(0.10, 0.10, 1.95, 1.95)
    for t in (0.8, 2.3, 3.9, 5.5):
        x, y = 1 + 0.62 * math.cos(t), 1 + 0.62 * math.sin(t)
        m.box(x - 0.06, y - 0.06, 0, x + 0.06, y + 0.06, 40, DARK)
    m.cyl((1, 1, 36), (1, 1, 142), 74, c, 30)
    for z0, z1, q in ((26, 36, 0.86), (142, 154, 0.90), (154, 164, 0.68), (164, 169, 0.40)):
        m.cyl((1, 1, z0), (1, 1, z1), 74 * q, c, 28)
    for z in (36, 88, 139):
        m.flange((1, 1, z), "z", 75, shade(c, 0.8), 3)
    m.cyl((1, 1.80, 92), (1, 1.90, 92), 22, shade(c, 0.85), 18)     # a manhole
    for k in range(8):
        t = 2 * math.pi * k / 8
        m.cyl((1 + 18 * math.cos(t) / SQ, 1.90, 92 + 18 * math.sin(t)), (1 + 18 * math.cos(t) / SQ, 1.92, 92 + 18 * math.sin(t)),
              2.6, STEEL, 6)
    m.pipe([(1, 1, 166), (1, 1, 180), (1.90, 1, 180), (1.90, 1, 0)], 7, WATER, n=10)
    m.pipe([(0.35, 1.70, 60), (0.35, 1.93, 60), (0.35, 1.93, 0)], 7, WATER, n=10)
    m.cyl((0.35, 1.93, 60), (0.35, 1.97, 60), 4, DARK, 8)
    m.wheel(0.35, 1.985, 60, 13)
    m.wheel(1.985, 1.0, 70, 13, "east")
    m.gauge(1.42, 1.72, 128, 10, turn=1.0)
    return m


def batteries():
    """A rack of accumulators in glass jars: 1 x 1."""
    m = Big("accumulators", 1, 1, 1, stains=0.05, ss=4)
    wood, glass, acid = (112, 96, 76), (150, 168, 160), (96, 112, 104)
    m.shadow(-0.3, 0.08, 1.3, 0.86, 0.30)
    for x in (0.03, 0.89):
        for y in (0.10, 0.70):
            m.box(x, y, 0, x + 0.08, y + 0.08, 84, wood)
    for z, y0, y1 in ((26, 0.08, 0.80), (84, 0.08, 0.50)):
        m.box(0, y0, z, 1.0, y1, z + 5, wood)
        for y in ((0.12, 0.46) if z == 26 else (0.13,)):
            for k in range(4):
                x = 0.04 + 0.24 * k
                m.box(x, y, z + 5, x + 0.19, y + 0.28, z + 40, glass)
                m.south(x + 0.015, x + 0.175, z + 7, z + 31, y + 0.281, acid, 0.95, 1)
                for q in range(5):
                    m.south(x + 0.03 + 0.03 * q, x + 0.042 + 0.03 * q, z + 9, z + 29, y + 0.282, (70, 74, 78), 0.9, 2)
                m.box(x + 0.01, y + 0.01, z + 40, x + 0.18, y + 0.27, z + 42, (70, 72, 74))
                for q, c in ((0.045, RED), (0.125, (60, 84, 120))):
                    m.box(x + q, y + 0.11, z + 42, x + q + 0.03, y + 0.16, z + 49, c)
                if k < 3:
                    m.box(x + 0.14, y + 0.12, z + 47, x + 0.30, y + 0.15, z + 49, (150, 150, 146))
    return m


def reel():
    """A wooden drum of cable: 2 x 1."""
    m = Big("cable reel", 2, 1, 1, stains=0.10, ss=4)
    wood = (142, 116, 82)
    m.shadow(0.12, 0.08, 1.90, 0.95, 0.40)
    x, r = 1.0, 66
    m.cyl((x, 0.14, r), (x, 0.78, r), 44, BLACK, 26)
    for k in range(7):
        y = 0.20 + 0.075 * k
        m.cyl((x, y, r), (x, y + 0.045, r), 46, (40, 42, 46), 26)
    for y in (0.08, 0.78):
        m.cyl((x, y, r), (x, y + 0.08, r), r, wood, 30)
    for k in range(-4, 5):                          # its boards
        w = math.sqrt(max(0, 1 - (k * 14 / r) ** 2)) * r / SQ
        m.south(x - w, x + w, r + k * 14 - 0.8, r + k * 14 + 0.8, 0.8605, shade(wood, 0.6), 1.0, 1)
    m.disc((x, 0.861, r), 9, SOOT, "south", 2)
    for k in range(6):
        t = 2 * math.pi * k / 6 + 0.3
        m.disc((x + 30 * math.cos(t) / SQ, 0.861, r + 30 * math.sin(t)), 3.4, STEEL, "south", 2)
    return m


# ---------------------------------------------------------------------------------------
# The control room: a board along the wall and a desk in front of it
# ---------------------------------------------------------------------------------------
BOARDS = ("network", "generator", "turbine", "boiler", "recorders", "protection")


def board(kind):
    """One square of the board, against a wall."""
    m = Big(f"control board, {kind}", 1, 1, 1, stains=0.03, ss=4)
    m.shadow(-0.3, 0.05, 1.3, 0.62, 0.30)            # it goes on under the next square
    m.box(0, 0.04, 0, 1.0, 0.40, 9, DARK)
    m.box(0, 0.04, 9, 1.0, 0.44, 178, BOARD, BOARD_LIGHT)
    y, rng = 0.445, seeded(kind)
    m.south(0.0, 0.010, 9, 178, y, shade(BOARD, 0.6), None, 1)
    m.south(0.0, 1.0, 64, 65.4, y, shade(BOARD, 0.6), None, 1)

    def patch(x0, x1, z0, z1, c, layer=2, light=1.0):
        m.south(x0, x1, z0, z1, y, c, light, layer)

    def lamp(x, z, c, on=True, r=3.2):
        m.disc((x, y, z), r + 1, DARK, "south", 3, 10)
        m.disc((x, y, z), r, c if on else shade(c, 0.45), "south", 4, 10)
    amber, green, red = (226, 158, 60), (96, 160, 90), (196, 62, 48)
    if kind == "network":                           # a plan of the lines, with their switches
        patch(0.0, 1.0, 74, 172, (196, 200, 184))
        for z, c in ((158, RED), (128, (64, 108, 70)), (98, YELLOW)):
            patch(0.0, 1.0, z - 1.5, z + 1.5, c, 3)
        for x, z0, z1, c in ((0.22, 128, 158, RED), (0.66, 98, 158, RED), (0.44, 98, 128, (64, 108, 70)),
                             (0.86, 80, 98, YELLOW), (0.22, 80, 128, (64, 108, 70))):
            patch(x - 0.012, x + 0.012, z0, z1, c, 3)
            zz = (z0 + z1) / 2
            patch(x - 0.045, x + 0.045, zz - 4.5, zz + 4.5, BLACK, 4)
            patch(x - 0.028, x + 0.028, zz - 2.8, zz + 2.8, red if rng.random() < 0.4 else green, 5, 1.1)
        for x in (0.22, 0.66):
            m.disc((x, y, 84), 6.5, BLACK, "south", 5, 16)
            m.disc((x, y, 84), 4.6, (196, 200, 184), "south", 6, 16)
    elif kind in ("generator", "turbine", "boiler"):
        for r, z in enumerate((156, 130)):
            for k in range(3 if kind != "turbine" else 2):
                n = 3 if kind != "turbine" else 2
                x = (k + 0.5) / n
                size = 12 if n == 3 else 16
                if kind == "generator":             # square instruments
                    patch(x - 0.135, x + 0.135, z - 12, z + 12, BLACK, 3)
                    patch(x - 0.115, x + 0.115, z - 10, z + 10, WHITE, 4)
                    a = rng.uniform(0.5, 2.6)
                    m.face([(x - 0.01, y, z - 9), (x + 0.01, y, z - 9), (x + 0.10 * math.cos(a), y, z - 9 + 16 * math.sin(a))],
                           BLACK, 1.0, 5)
                else:
                    m.gauge(x, y, z, size, turn=rng.uniform(0.2, 2.9), layer=3)
        for k in range(8):
            lamp(0.10 + 0.115 * k, 106, (amber, green, red)[k % 3], rng.random() < 0.5)
        patch(0.08, 0.92, 78, 94, shade(BOARD, 0.86))
        for k in range(5):
            patch(0.13 + 0.16 * k, 0.21 + 0.16 * k, 82, 90, BLACK, 3)
            patch(0.155 + 0.16 * k, 0.185 + 0.16 * k, 84, 90 if k % 2 else 88, CREAM, 4)
    elif kind == "recorders":                       # paper that moves, and a pen on it
        for k in range(4):
            x, z = 0.27 + 0.46 * (k % 2), 146 - 44 * (k // 2)
            patch(x - 0.19, x + 0.19, z - 19, z + 19, BLACK, 3)
            patch(x - 0.16, x + 0.16, z - 14, z + 16, WHITE, 4)
            line = [(x - 0.10 + 0.2 * rng.random(), z - 14 + 6 * j) for j in range(6)]
            for (xa, za), (xb, zb) in zip(line, line[1:]):
                m.face([(xa - 0.008, y, za), (xa + 0.008, y, za), (xb + 0.008, y, zb), (xb - 0.008, y, zb)],
                       (60, 80, 140) if k % 2 else RED, 1.0, 5)
            patch(x - 0.16, x + 0.16, z - 18, z - 15, STEEL, 4)
    else:                                           # relays under glass, and lamps for what went wrong
        for r in range(3):
            for k in range(4):
                x, z = 0.14 + 0.24 * k, 160 - 26 * r
                patch(x - 0.095, x + 0.095, z - 10, z + 10, BLACK, 3)
                patch(x - 0.075, x + 0.075, z - 8, z + 8, (72, 84, 84), 4)
                patch(x - 0.05, x + 0.05, z - 3, z + 5, COPPER, 5)
        for k in range(16):
            lamp(0.09 + 0.055 * k, 82 + 9 * (k % 2), (amber, red)[k % 2], rng.random() < 0.3, 2.4)
    for x in (0.25, 0.75):                          # doors below
        patch(x - 0.21, x + 0.21, 16, 58, shade(BOARD, 1.05))
        patch(x + 0.14, x + 0.17, 34, 42, DARK, 3)
        for z in (20, 24, 28):
            patch(x - 0.12, x + 0.12, z, z + 1.6, DARK, 3)
    patch(0.30, 0.70, 173, 177, CREAM, 3)
    return m


DESKS = ("keys", "gauges", "telephones", "log", "end")     # the last one closes the desk in the east


def control_desk(kind):
    """One square of the desk. Its back is to the board; whoever sits south of it looks over it."""
    m = Big(f"control desk, {kind}", 1, 1, 1, stains=0.03, ss=4)
    m.shadow(-0.3, 0.10, 1.3, 0.98, 0.30)
    rng = seeded(f"desk {kind}")
    c, d = BOARD, shade(BOARD, 0.8)
    x1 = 0.94 if kind == "end" else 1.0
    m.box(0, 0.22, 0, x1, 0.62, 52, d)
    m.box(0, 0.16, 52, x1, 0.40, 88, c, BOARD_LIGHT)
    m.face([(0, 0.40, 88), (x1, 0.40, 88), (x1, 0.74, 64), (0, 0.74, 64)], c)
    m.box(0, 0.74, 58, x1, 0.92, 64, (112, 78, 52))              # a ledge of wood to write on
    m.face([(x1, 0.40, 52), (x1, 0.74, 52), (x1, 0.74, 64), (x1, 0.40, 88)], c)
    m.south(0, x1, 40, 58, 0.742, d, None, 0)

    def on(u, v, out=0.0):
        """A point of the slope: u from the left, v from the front edge up."""
        return u * x1, 0.74 - 0.34 * v + out * 0.0026, 64 + 24 * v + out * 0.96

    def patch(u0, u1, v0, v1, colour, layer=1, light=1.06):
        m.face([on(u0, v0), on(u1, v0), on(u1, v1), on(u0, v1)], colour, light, layer)

    def knob(u, v, colour, r=0.028, layer=2):
        m.face([on(u + r * math.cos(2 * math.pi * k / 10), v + r * 2.4 * math.sin(2 * math.pi * k / 10))
                for k in range(10)], colour, 1.1, layer)
    patch(0.0, 0.012, 0, 1, d)
    if kind == "keys":
        for r in range(3):
            for k in range(8):
                u, v = 0.10 + 0.115 * k, 0.18 + 0.24 * r
                knob(u, v, BLACK, 0.036)
                m.box(u * x1 - 0.010, on(u, v)[1] - 0.012, on(u, v)[2], u * x1 + 0.010, on(u, v)[1] + 0.012,
                      on(u, v)[2] + 7, (CREAM, RED, (70, 112, 74))[(k + r) % 3])
        for k in range(8):
            knob(0.10 + 0.115 * k, 0.90, ((226, 158, 60), (196, 62, 48), (96, 160, 90))[k % 3] if rng.random() < 0.5
                 else (92, 80, 60))
    elif kind == "gauges":
        for k in range(4):
            u = 0.16 + 0.225 * k
            patch(u - 0.095, u + 0.095, 0.46, 0.94, BLACK)
            patch(u - 0.080, u + 0.080, 0.51, 0.90, WHITE, 2, 1.1)
            m.face([on(u - 0.008, 0.53), on(u + 0.008, 0.53), on(u + 0.06 * math.cos(k * 1.3 + 0.5), 0.84)], BLACK, 1.0, 3)
        for k in range(9):
            knob(0.10 + 0.10 * k, 0.22, (BLACK, CREAM, RED)[k % 3], 0.030)
    elif kind == "telephones":
        patch(0.06, 0.52, 0.12, 0.92, shade(BOARD, 0.86))
        for r in range(4):
            for k in range(6):
                knob(0.11 + 0.072 * k, 0.24 + 0.19 * r, CREAM if (r + k) % 4 else (226, 158, 60), 0.020)
        for x in (0.62, 0.80):                      # two handsets on their rests
            m.box(x, 0.46, 82, x + 0.13, 0.68, 88, BLACK)
            m.rod((x + 0.065, 0.42, 93), (x + 0.065, 0.72, 86), 3.4, BLACK, 8)
        m.rod((0.56, 0.44, 86), (0.56, 0.58, 118), 1.3, DARK, 6)        # a microphone
        m.ball((0.56, 0.59, 120), 5, BLACK, 8)
    else:
        patch(0.10, 0.88, 0.14, 0.90, (204, 198, 178), 1, 1.08)         # the log lies open
        patch(0.48, 0.50, 0.14, 0.90, (150, 144, 126), 2)
        for r in range(6):
            patch(0.14, 0.44, 0.24 + 0.10 * r, 0.26 + 0.10 * r, (96, 100, 120), 2)
            if r < 4:
                patch(0.54, 0.84, 0.44 + 0.10 * r, 0.46 + 0.10 * r, (96, 100, 120), 2)
        m.rod(on(0.60, 0.22, 3), on(0.80, 0.30, 3), 1.2, RED, 6)
    return m


# ---------------------------------------------------------------------------------------
# On the roofs
# ---------------------------------------------------------------------------------------
def lantern(part):
    """One square of a long skylight that stands on the roof of a hall, 3 squares deep. part: "middle", or the
    end in the "west" or in the "east"."""
    m = Big(f"skylight, {part}", 1, 3, 1, stains=0.07)
    c, roof, glass = (128, 134, 130), (104, 106, 106), (84, 104, 110)
    x0, x1 = (0.12 if part == "west" else 0), (0.88 if part == "east" else 1)
    m.shadow(-0.3 if part != "west" else 0, 0.1, 1.3 if part != "east" else 1.05, 2.98, 0.30)
    m.box(x0, 0.30, 0, x1, 2.70, 26, c)
    for y, s in ((2.70, 1), (0.30, -1)):
        m.face([(x0, y, 26), (x1, y, 26), (x1, y - 0.22 * s, 92), (x0, y - 0.22 * s, 92)], glass, None, 0)
        for x in (x0 + 0.02, 0.33, 0.66):           # glazing bars
            m.face([(x, y + 0.003 * s, 26), (x + 0.035, y + 0.003 * s, 26), (x + 0.035, y + (0.003 - 0.22) * s, 92),
                    (x, y + (0.003 - 0.22) * s, 92)], DARK, None, 1)
        m.face([(x0, y + (0.003 - 0.11) * s, 58), (x1, y + (0.003 - 0.11) * s, 58), (x1, y + (0.003 - 0.12) * s, 61),
                (x0, y + (0.003 - 0.12) * s, 61)], DARK, None, 1)
    m.box(x0 - (0.04 if part == "west" else 0), 0.42, 92, x1 + (0.04 if part == "east" else 0), 2.58, 97, c, roof)
    for ya, yb, za, zb in ((0.42, 1.5, 97, 112), (1.5, 2.58, 112, 97)):
        m.face([(x0, ya, za), (x1, ya, za), (x1, yb, zb), (x0, yb, zb)], roof)
    if part == "east":
        m.face([(x1, 0.30, 26), (x1, 2.70, 26), (x1, 2.48, 92), (x1, 0.52, 92)], c)
        m.face([(x1, 0.42, 97), (x1, 2.58, 97), (x1, 1.5, 112)], c)
    return m


def steam_vent():
    """The end of the pipe from a boiler's safety valve: a silencer on the roof. 1 x 1."""
    m = Big("steam vent", 1, 1, 1, stains=0.12, ss=4)
    m.shadow(0.22, 0.22, 0.86, 0.86)
    m.flange((0.5, 0.5, 5), "z", 20, DARK, 8)
    m.cyl((0.5, 0.5, 0), (0.5, 0.5, 60), 8, SILVER, 12)
    m.cyl((0.5, 0.5, 60), (0.5, 0.5, 130), 17, SILVER, 18)
    for z in (62, 95, 128):
        m.flange((0.5, 0.5, z), "z", 18, shade(SILVER, 0.75), 3)
    m.cyl((0.5, 0.5, 130), (0.5, 0.5, 146), 9, SILVER, 12)
    m.cyl((0.5, 0.5, 152), (0.5, 0.5, 156), 16, DARK, 16)
    for t in (0.5, 2.6, 4.7):
        m.rod((0.5 + 7 / SQ * math.cos(t), 0.5 + 7 / SQ * math.sin(t), 144), (0.5 + 7 / SQ * math.cos(t),
              0.5 + 7 / SQ * math.sin(t), 154), 1.2, DARK, 4)
    return m


LETTERS = "ТЭЦ1234"


def letter(ch):
    """A letter as tall as a man can reach, on a frame at the edge of a roof, to be read from the south:
    2 x 1."""
    import tile_signs
    m = Big(f"letter {LETTERS.index(ch)}", 2, 1, 1, stains=0.06, ss=4)
    y0, y1, low, tall, wide, half = 0.56, 0.70, 44, 128, 118, 9.0
    m.shadow(0.1, 0.35, 1.9, 0.95, 0.24)
    for x in (0.42, 1.58):                          # the frame that holds it
        m.rod((x, 0.50, 0), (x, 0.50, low + tall - 6), 2.6, FRAME, 6)
        m.rod((x, 0.50, low + tall - 40), (x, 0.06, 0), 2.0, FRAME, 6)
    for z in (low + 14, low + tall / 2, low + tall - 14):
        m.rod((0.30, 0.50, z), (1.70, 0.50, z), 2.0, FRAME, 6)
    strokes = [stroke for stroke in tile_signs.GLYPHS[ch]]
    for stroke in strokes:
        at = [np.array((SQ + (u / 4 - 0.5) * wide, low + half + v / 6 * (tall - 2 * half))) for u, v in stroke]
        for a, b in zip(at, at[1:]):
            if np.allclose(a, b):
                continue
            d = (b - a) / np.linalg.norm(b - a)
            n = np.array((-d[1], d[0])) * half
            a_, b_ = a - d * half * 0.6, b + d * half * 0.6
            q = [a_ - n, b_ - n, b_ + n, a_ + n]
            m.face([(p[0] / SQ, y1, p[1]) for p in q], RED, 1.05, 1)
            for e, g in zip(q, q[1:] + q[:1]):
                m.face([(e[0] / SQ, y0, e[1]), (g[0] / SQ, y0, g[1]), (g[0] / SQ, y1, g[1]), (e[0] / SQ, y1, e[1])],
                       shade(RED, 0.72))
    return m


# ---------------------------------------------------------------------------------------
# The yard
# ---------------------------------------------------------------------------------------
def _insulator(m, x, y, z0, z1, r=8, colour=PORCELAIN):
    m.cyl((x, y, z0), (x, y, z1), r * 0.5, colour, 10)
    for z in np.arange(z0 + 3, z1 - 2, 6.5):
        m.cyl((x, y, z), (x, y, z + 3), r, colour, 14)
    m.cyl((x, y, z1), (x, y, z1 + 6), r * 0.4, STEEL, 8)


def transformer():
    """A tank of oil with cooling fins all around, and three bushings on top: 3 x 3."""
    m = Big("transformer", 3, 3, 1, stains=0.12)
    c, d = (120, 128, 124), (94, 101, 98)
    m.shadow(0.05, 0.05, 2.98, 2.98, 0.42)
    for y in (0.75, 1.95):                          # rails and rollers
        m.box(0.15, y, 0, 2.85, y + 0.12, 7, DARK)
    m.box(0.55, 0.70, 7, 2.35, 2.05, 112, c)
    m.box(0.48, 0.63, 104, 2.42, 2.12, 114, d)
    for k in range(9):                              # fins on the south and east side
        x = 0.62 + 0.20 * k
        m.box(x, 2.05, 20, x + 0.05, 2.62, 98, c)
    m.box(0.58, 2.30, 24, 2.32, 2.40, 30, d)
    m.box(0.58, 2.30, 88, 2.32, 2.40, 94, d)
    for k in range(6):
        y = 0.80 + 0.21 * k
        m.box(2.35, y, 20, 2.86, y + 0.05, 98, c)
    for z in (24, 88):
        m.box(2.56, 0.76, z, 2.66, 2.0, z + 6, d)
    m.cyl((0.60, 0.50, 146), (1.90, 0.50, 146), 17, c, 18)         # the tank that oil swells into
    m.box(0.80, 0.42, 112, 0.90, 0.58, 132, d)
    m.box(1.65, 0.42, 112, 1.75, 0.58, 132, d)
    m.pipe([(2.05, 0.50, 146), (2.18, 0.62, 146), (2.18, 0.85, 114)], 5, c, n=8)
    for x in (0.85, 1.45, 2.05):
        m.cyl((x, 1.45, 112), (x, 1.45, 122), 12, d, 14)
        _insulator(m, x, 1.45, 120, 178, 10)
    for x in (0.95, 1.25, 1.55, 1.85):
        _insulator(m, x, 1.86, 112, 136, 6)
    m.box(0.62, 2.63, 50, 0.98, 2.66, 74, CREAM)
    m.south(0.80, 1.30, 104, 113, 2.123, CREAM, 1.0, 1)
    m.gauge(1.75, 2.124, 109, 5)
    return m


def breaker():
    """A switch for high tension: three porcelain columns on a frame. 3 x 1."""
    m = Big("breaker", 3, 1, 1, stains=0.08)
    m.shadow(0.05, 0.15, 2.95, 0.95, 0.35)
    for x in (0.20, 2.68):
        m.box(x, 0.36, 0, x + 0.12, 0.64, 52, FRAME)
    m.box(0.12, 0.34, 52, 2.88, 0.66, 62, FRAME)
    for x in (0.50, 1.50, 2.50):
        m.cyl((x, 0.5, 62), (x, 0.5, 84), 15, (120, 128, 124), 16)
        _insulator(m, x, 0.5, 84, 158, 11)
        m.rod((x, 0.5, 164), (x, 0.05, 172), 1.5, STEEL, 6)
        m.rod((x, 0.5, 164), (x, 0.95, 172), 1.5, STEEL, 6)
    m.box(1.10, 0.66, 14, 1.60, 0.86, 48, (120, 128, 124))
    m.box(1.30, 0.66, 48, 1.38, 0.72, 58, DARK)
    m.south(1.18, 1.52, 32, 42, 0.862, YELLOW, 1.0, 1)
    return m


def _heap(name, w, h, peaks, high):
    """Loose coal: a rough surface over w x h squares."""
    m = Big(name, w, h, 1, stains=0.0, ss=3)
    rng = seeded(name)
    n = 13                                          # patches along a square
    X, Y = np.meshgrid(np.arange(w * n + 1) / n, np.arange(h * n + 1) / n)
    Z = np.zeros(X.shape)
    for x, y, r, z in peaks:
        q = np.hypot(X - x, Y - y) / r
        Z = np.maximum(Z, z * np.clip(1 - q, 0, 1) ** 0.9)
    rim = np.minimum(np.minimum(X, w - X), np.minimum(Y, h - Y))
    rough = rng.normal(size=X.shape)
    Z = Z * (1 + 0.05 * rough) + 3.0 * np.abs(rough) * (Z > 2)
    Z = np.minimum(Z, high) * np.clip(rim / 0.25, 0, 1)
    for j in range(h * n):
        for i in range(w * n):
            z = Z[j, i], Z[j, i + 1], Z[j + 1, i + 1], Z[j + 1, i]
            if max(z) < 1.2:
                continue
            q = [(X[j, i], Y[j, i], z[0]), (X[j, i + 1], Y[j, i + 1], z[1]), (X[j + 1, i + 1], Y[j + 1, i + 1], z[2]),
                 (X[j + 1, i], Y[j + 1, i], z[3])]
            c = shade(COAL, rng.uniform(0.72, 1.30) * (1.7 if rng.random() < 0.03 else 1))
            m.face([q[0], q[1], q[2]], c)
            m.face([q[0], q[2], q[3]], shade(c, rng.uniform(0.85, 1.15)))
    return m


def heap(size):
    return {"big": lambda: _heap("heap of coal", 6, 5, [(2.6, 2.4, 2.3, 126), (4.0, 2.7, 1.9, 94), (1.7, 2.9, 1.6, 66)],
                                 170),
            "middle": lambda: _heap("heap of coal, smaller", 4, 3, [(1.7, 1.45, 1.4, 80), (2.6, 1.6, 1.3, 58)], 120),
            "small": lambda: _heap("heap of coal, small", 2, 2, [(1.0, 1.0, 1.0, 46)], 60)}[size]()


def trolley():
    """A tipping trolley with coal in it, on a narrow track: 2 x 1."""
    m = Big("coal trolley", 2, 1, 1, stains=0.18, ss=4)
    c = (110, 72, 54)
    m.shadow(0.10, 0.10, 1.90, 0.94, 0.42)
    for x in (0.45, 1.55):
        for y in (0.20, 0.80):
            m.cyl((x, y - 0.03, 15), (x, y + 0.03, 15), 14, DARK, 14)
        m.cyl((x, 0.20, 15), (x, 0.80, 15), 3, STEEL, 6)
    m.box(0.15, 0.22, 20, 1.85, 0.30, 29, DARK)
    m.box(0.15, 0.70, 20, 1.85, 0.78, 29, DARK)
    m.box(0.02, 0.44, 20, 1.98, 0.56, 27, DARK)
    lo, hi = (0.40, 0.36, 1.60, 0.64, 32), (0.18, 0.04, 1.82, 0.96, 84)
    a = [(lo[0], lo[1], lo[4]), (lo[2], lo[1], lo[4]), (lo[2], lo[3], lo[4]), (lo[0], lo[3], lo[4])]
    b = [(hi[0], hi[1], hi[4]), (hi[2], hi[1], hi[4]), (hi[2], hi[3], hi[4]), (hi[0], hi[3], hi[4])]
    for k in range(4):
        q = (k + 1) % 4
        m.face([a[k], a[q], b[q], b[k]], c)
        m.rod(b[k], b[q], 2.6, shade(c, 0.8), 6)
    rng = seeded("load")
    m.face([(x, y, 80) for x, y, _ in b], COAL, 1.0)
    for _ in range(150):
        x, y = rng.uniform(0.24, 1.76), rng.uniform(0.12, 0.88)
        r, z = rng.uniform(3, 8), 80 + 22 * (1 - abs(x - 1) / 0.8) * (1 - abs(y - 0.5) / 0.5)
        m.box(x - r / SQ, y - r / SQ, z - r, x + r / SQ, y + r / SQ, z + r * 0.6, shade(COAL, rng.uniform(0.7, 1.4)))
    return m


def track():
    """A square of the narrow track that the trolleys run on, along the wall behind it."""
    m = Big("narrow track", 1, 1, 1, stains=0.14, ss=4)
    for x in (0.10, 0.60):
        m.box(x, 0.04, 0, x + 0.20, 0.96, 3, (84, 66, 52))
    for y in (0.20, 0.80):
        m.box(0, y - 0.03, 3, 1.0, y + 0.03, 5, DARK)
        m.box(0, y - 0.015, 5, 1.0, y + 0.015, 7.5, (128, 116, 104))
    return m


def hopper():
    """A grate over the pit that trolleys tip their coal into: 3 x 2."""
    m = Big("hopper", 3, 2, 1, stains=0.14)
    m.box(0.05, 0.05, 0, 2.95, 0.22, 16, CONCRETE)
    m.box(0.05, 0.05, 0, 0.22, 1.95, 16, CONCRETE)
    m.box(0.05, 1.78, 0, 2.95, 1.95, 16, CONCRETE)
    m.box(2.78, 0.05, 0, 2.95, 1.95, 16, CONCRETE)
    m.face([(0.22, 0.22, 3), (2.78, 0.22, 3), (2.78, 1.78, 3), (0.22, 1.78, 3)], BLACK, 0.8)
    for x in np.arange(0.36, 2.75, 0.16):
        m.box(x, 0.22, 9, x + 0.035, 1.78, 13, STEEL)
    for y in (0.70, 1.25):
        m.box(0.22, y, 8, 2.78, y + 0.04, 12, STEEL)
    m.box(0.05, 1.955, 5, 2.95, 1.957, 11, YELLOW)
    rng = seeded("spilt")
    for _ in range(60):
        x, y, r = rng.uniform(0.25, 2.75), rng.uniform(0.25, 1.75), rng.uniform(2, 6)
        m.box(x - r / SQ, y - r / SQ, 11, x + r / SQ, y + r / SQ, 11 + r, shade(COAL, rng.uniform(0.7, 1.4)))
    return m


CONVEYOR = 12, 2, 5             # from the wall of the plant down to the yard, going east


def conveyor():
    """The gallery that carries coal up from the yard: it leaves the wall four floors up and comes down to the
    ground 12 squares farther east, on legs of steel."""
    W, D, levels = CONVEYOR
    m = Big("conveyor", W, D, levels, stains=0.10)
    top, low, high = STOREY * 4 + 20, 26, 118       # its floor at the wall and at the foot; how high it is
    skin, roof = (128, 136, 130), (104, 74, 62)

    def floor(x):
        return top + (low - top) * x / (W - 0.2)
    y0, y1, n = 0.32, 1.72, 40
    rng = seeded("conveyor")
    for k in range(n):                              # its side in strips of corrugated steel
        xa, xb = (W - 0.2) * k / n, (W - 0.2) * (k + 1) / n
        c = shade(skin, 0.93 + 0.12 * (k % 2) + rng.uniform(-0.03, 0.03))
        for p, q in ((0.0, 0.42), (0.42, 0.72), (0.72, 1.0)):
            glass = q == 0.72 and k % 5 in (2, 3)
            m.face([(xa, y1, floor(xa) + high * p), (xb, y1, floor(xb) + high * p), (xb, y1, floor(xb) + high * q),
                    (xa, y1, floor(xa) + high * q)], (62, 76, 84) if glass else c)
            m.face([(xa, y0, floor(xa) + high * p), (xb, y0, floor(xb) + high * p), (xb, y0, floor(xb) + high * q),
                    (xa, y0, floor(xa) + high * q)], shade(c, 0.6))
        m.face([(xa, y0, floor(xa)), (xb, y0, floor(xb)), (xb, y1, floor(xb)), (xa, y1, floor(xa))], DARK)
        ridge = (y0 + y1) / 2
        for ya, yb in ((y0 - 0.06, ridge), (ridge, y1 + 0.06)):
            za, zb = (0, 16) if ya < ridge - 0.1 else (16, 0)
            m.face([(xa, ya, floor(xa) + high + za), (xb, ya, floor(xb) + high + za), (xb, yb, floor(xb) + high + zb),
                    (xa, yb, floor(xa) + high + zb)], shade(roof, 0.95 + 0.10 * (k % 2)))
    for z in (0, high - 4):
        m.face([(0, y1 + 0.003, top + z), (W - 0.2, y1 + 0.003, low + z), (W - 0.2, y1 + 0.003, low + z + 6),
                (0, y1 + 0.003, top + z + 6)], FRAME)
    xe = W - 0.2                                    # the open lower end, with the belt in it
    m.face([(xe, y0, low), (xe, y1, low), (xe, y1, low + high), (xe, (y0 + y1) / 2, low + high + 16), (xe, y0, low + high)],
           (26, 27, 28), 1.0)
    m.box(xe - 0.5, y0 + 0.25, low - 10, xe + 0.12, y1 - 0.25, low + 26, BLACK)
    m.cyl((xe + 0.06, y0 + 0.22, low + 14), (xe + 0.06, y1 - 0.22, low + 14), 13, STEEL, 14)
    m.box(xe - 0.6, y0, 0, xe - 0.4, y1, low, FRAME)
    for x in (2.6, 5.6, 8.6):                       # the legs
        z1 = floor(x)
        for y in (y0 + 0.05, y1 - 0.05):
            m.box(x - 0.07, y - 0.07, 0, x + 0.07, y + 0.07, z1, FRAME)
            m.box(x + 0.55, y - 0.07, 0, x + 0.69, y + 0.07, floor(x + 0.62), FRAME)
            z, turn = 0, 0
            while z + 96 < z1:
                a, b = (x, x + 0.62) if turn else (x + 0.62, x)
                m.rod((a, y, z), (b, y, z + 96), 2.6, FRAME_LIGHT, 4)
                m.box(x, y - 0.03, z + 94, x + 0.62, y + 0.03, z + 99, FRAME)
                z, turn = z + 96, 1 - turn
        z, turn = 0, 0
        while z + 96 < z1:
            a, b = (y0, y1) if turn else (y1, y0)
            m.rod((x + 0.62, a, z), (x + 0.62, b, z + 96), 2.6, FRAME_LIGHT, 4)
            z, turn = z + 96, 1 - turn
        m.box(x - 0.16, y0 - 0.1, 0, x + 0.80, y1 + 0.1, 7, CONCRETE)
    return m


def flue():
    """The duct from the boilers to the chimney: 6 x 2."""
    m = Big("flue", 6, 2, 1, stains=0.15)
    c = (118, 112, 104)
    m.shadow(0, 0.1, 6, 1.95, 0.40)
    for x in (0.8, 3.0, 5.2):
        m.box(x, 0.25, 0, x + 0.30, 1.75, 62, CONCRETE)
    m.box(0, 0.18, 62, 6, 1.82, 178, c)
    for x in np.arange(0.35, 6, 0.55):
        m.box(x, 0.14, 60, x + 0.08, 1.86, 181, shade(c, 0.84))
    m.south(1.55, 1.95, 86, 128, 1.823, shade(c, 0.7), None, 1)
    m.box(1.50, 1.82, 104, 1.56, 1.87, 110, STEEL)
    return m


CHIMNEY = 5, 5, 9


def chimney():
    """Of concrete, with red and white bands at the top and a ladder in a cage: 5 x 5, nine floors high."""
    W, D, levels = CHIMNEY
    m = Big("chimney", W, D, levels, stains=0.16)
    top, x, y = STOREY * levels - 6, 2.5, 2.5
    m.shadow(0.1, 0.1, 4.95, 4.95, 0.45)

    def radius(z):
        return 2.22 - 0.72 * z / top
    rng = seeded("rings")
    rings = {}

    def colour(z, k):
        if z > top - 4 * 96:
            return RED if int((top - z) // 96) % 2 == 0 else WHITE
        c = shade(CONCRETE, rings.setdefault(int(z // 48), rng.uniform(0.95, 1.04)))
        streak = seeded(f"streak {k}").random()
        return shade(c, 0.88) if streak < 0.16 else c
    step = [0, 26, *range(48, int(top), 48), top]
    profile = [(0, 2.40), (26, 2.40)] + [(z, radius(z)) for z in step[1:]]
    m.lathe(x, y, profile, colour, 48)
    for z in range(48, int(top) - 4 * 96, 48):      # where the forms met
        r = radius(z) + 0.004
        m.lathe(x, y, [(z - 1.2, r), (z + 1.2, r)], shade(CONCRETE, 0.8), 48)
    r = radius(top)
    m.lathe(x, y, [(top - 150, r - 0.12), (top, r - 0.12)], SOOT, 40, back=True)
    ring = [(x + q * math.cos(2 * math.pi * k / 40), y + q * math.sin(2 * math.pi * k / 40), top)
            for q in (r, r - 0.14) for k in range(41)]
    for k in range(40):
        m.face([ring[k], ring[k + 1], ring[42 + k], ring[41 + k]], shade(RED, 0.9))
    for z in (STOREY * 4 + 90, STOREY * 7 + 60):    # platforms for whoever climbs up there
        q = radius(z)
        n = 32
        for k in range(n):
            a, b = 2 * math.pi * k / n, 2 * math.pi * (k + 1) / n
            p = [(x + s * math.cos(t), y + s * math.sin(t)) for s, t in ((q, a), (q, b), (q + 0.42, b), (q + 0.42, a))]
            m.face([(*c, z) for c in p], DARK, 0.95)
            m.face([(*p[2], z - 5), (*p[3], z - 5), (*p[3], z), (*p[2], z)], FRAME)
            m.rod((*p[3], z), (*p[3], z + 34), 1.2, FRAME_LIGHT, 4)
            for h in (18, 34):
                m.rod((*p[3], z + h), (*p[2], z + h), 1.2, FRAME_LIGHT, 4)
    for z in range(20, int(top) - 10, 12):          # the ladder on the south-east
        q, t = radius(z) + 0.10, math.pi / 4
        c, s = math.cos(t), math.sin(t)
        a = (x + q * c - 0.13 * s, y + q * s + 0.13 * c)
        b = (x + q * c + 0.13 * s, y + q * s - 0.13 * c)
        m.rod((*a, z), (*b, z), 1.0, FRAME, 4)
        q1 = radius(z + 12) + 0.10
        for e, w in ((a, 1), (b, -1)):
            m.rod((*e, z), (x + q1 * c - 0.13 * s * w, y + q1 * s + 0.13 * c * w, z + 12), 1.4, FRAME, 4)
        if z > 160 and (z - 20) % 48 == 0:
            loop = [(x + (q + 0.30 * math.sin(math.pi * k / 6)) * c - 0.20 * math.cos(math.pi * k / 6) * s,
                     y + (q + 0.30 * math.sin(math.pi * k / 6)) * s + 0.20 * math.cos(math.pi * k / 6) * c, z)
                    for k in range(7)]
            for e, g in zip(loop, loop[1:]):
                m.rod(e, g, 0.9, FRAME_LIGHT, 4)
    m.box(4.28, 2.05, 0, 4.86, 2.95, 88, SOOT)      # the door for soot
    m.south(4.34, 4.80, 8, 80, 2.955, FRAME, None, 1)
    return m


TOWER = 12, 12, 8


def tower():
    """A cooling tower: a shell of concrete on crossed legs, with a pool under it. 12 x 12, eight floors high."""
    W, D, levels = TOWER
    m = Big("cooling tower", W, D, levels, stains=0.14, ss=2)
    top, foot, x, y = STOREY * levels - 10, 62, 6.0, 6.0

    def radius(z):
        u = (z - 0.76 * top) / top                  # a hyperbola, narrowest at three quarters
        return 3.95 * math.sqrt(1 + (u / (0.62 if u < 0 else 0.60)) ** 2) * 0.985
    n = 72
    m.lathe(x, y, [(0, 5.92), (15, 5.92)], CONCRETE, n)
    m.lathe(x, y, [(15, 5.92), (15.1, 5.74)], CONCRETE, n)
    water = [(x + 5.74 * math.cos(2 * math.pi * k / 48), y + 5.74 * math.sin(2 * math.pi * k / 48), 7) for k in range(48)]
    m.face(water, (36, 46, 46), 1.0)
    r0, r1 = 5.62, radius(foot)
    for k in range(24):                             # the legs
        a = 2 * math.pi * k / 24
        for turn in (-1, 1):
            b = a + turn * math.pi / 24
            m.rod((x + r0 * math.cos(a), y + r0 * math.sin(a), 7),
                  (x + r1 * math.cos(b), y + r1 * math.sin(b), foot + 4), 5.5, shade(CONCRETE, 0.95), 6)
    m.lathe(x, y, [(foot - 34, r1 - 1.2), (foot + 6, r1 - 0.35)], (52, 52, 50), 40, back=True)

    def colour(z, k):
        c = shade(CONCRETE, 1.02 if k % 2 else 0.95)
        s = seeded(f"stain {k // 2}").random()
        if s < 0.22:                                # where water ran down
            c = shade(c, 1 - 0.15 * min(1, max(0, z / top - 0.30 - s) / 0.35))
        return shade(c, 0.90) if z > top - 40 else c
    zs = [foot, *range(96, int(top), 48), top]
    m.lathe(x, y, [(z, radius(z)) for z in zs], colour, n)
    m.lathe(x, y, [(foot - 2, r1 + 0.05), (foot + 12, r1 + 0.05)], shade(CONCRETE, 0.9), n)
    inner = [z for z in zs if z > top - 640]
    m.lathe(x, y, [(z, radius(z) - 0.10) for z in inner], shade(CONCRETE, 0.9), n, back=True)
    r = radius(top)
    for k in range(n):
        a, b = 2 * math.pi * k / n, 2 * math.pi * (k + 1) / n
        m.face([(x + q * math.cos(t), y + q * math.sin(t), top) for q, t in ((r, a), (r, b), (r - 0.12, b), (r - 0.12, a))],
               shade(CONCRETE, 1.05))
    m.lathe(x, y, [(top - 34, r + 0.03), (top - 30, r + 0.03)], shade(CONCRETE, 0.75), n)
    return m



# ---------------------------------------------------------------------------------------
# The tiles. A machine's squares get those of khrusch_power_01, khrusch_power_02... in the order of PIECES;
# squares that look alike share one. What they look like is known only once they are painted, so the list is
# kept with the pictures in .cache until one of the drawing files changes.
# ---------------------------------------------------------------------------------------
def _legs(level, i, j):
    return level == 0 and (i in (2, 3, 5, 6, 8, 9) or i >= 10)          # one can walk under the gallery


def _always(level, i, j):
    return True


def _never(level, i, j):
    return False


# name -> (how to make it, the sides it can stand on, where it is in one's way)
PIECES = {
    "boiler": (boiler, "N", _always), "steam drum": (drum, "N", _always),
    "turbine": (turbine, "N", _always), "condenser": (condenser, "N", _always),
    "bridge crane": (crane, "N", _never), "crane rail": (crane_rail, "NS", _never),
    **{f"number {k}": (lambda k=k: number(k), "N", _never) for k in STROKES},
    "coal mill": (mill, "N", _always), "fan": (fan, "N", _always),
    "pump": (pump, "WNES", _always), "heater": (heater, "N", _always), "deaerator": (deaerator, "N", _always),
    "compressor": (compressor, "WNES", _always), "water filter": (water_filter, "N", _always),
    "accumulators": (batteries, "WN", _always), "cable reel": (reel, "WN", _always),
    **{f"control board, {kind}": (lambda kind=kind: board(kind), "WN", _always) for kind in BOARDS},
    **{f"control desk, {kind}": (lambda kind=kind: control_desk(kind), "N", _always) for kind in DESKS},
    "transformer": (transformer, "N", _always), "breaker": (breaker, "WN", _always),
    **{f"heap of coal, {size}": (lambda size=size: heap(size), "N", _always) for size in ("big", "middle", "small")},
    "coal trolley": (trolley, "WN", _always), "narrow track": (track, "WN", _never), "hopper": (hopper, "N", _always),
    **{f"skylight, {part}": (lambda part=part: lantern(part), "N", _always) for part in ("west", "middle", "east")},
    "steam vent": (steam_vent, "N", _always),
    **{f"letter {k}": (lambda ch=ch: letter(ch), "N", _always) for k, ch in enumerate(LETTERS)},
    "conveyor": (conveyor, "N", _legs), "flue": (flue, "N", _always),
    "chimney": (chimney, "N", _always), "cooling tower": (tower, "N", _always),
}
TILESET, PER_SET, FIRST_ID = "khrusch_power", 512, 31
IN_THE_WAY = dict(BlocksPlacement="", solidtrans="", MaterialType="Metal_Solid")
_index = None


def _paint(job):
    name, side, level = job
    m = PIECES[name][0]()
    tiles = M.paint(m, side, level if m.levels > 1 else None, m.ss)
    size = (m.w, m.h) if side in "NS" else (m.h, m.w)
    return job, size, {at: (zlib.compress(img.tobytes(), 1), zlib.compress(depth.tobytes(), 1))
                       for at, (img, depth) in tiles.items()}


def _file(kind):
    """What is kept in .cache for the drawing files as they are now."""
    key = hashlib.sha1(b"".join(open(os.path.join(paths.HERE, f), "rb").read()
                                for f in ("tile_power.py", "tile_models.py", "tile_base.py"))).hexdigest()[:16]
    return os.path.join(paths.CACHE, f"power_{kind}_{key}.pickle")


def paint_all():
    """Paint every machine and keep the result. Tile 0 can't be seen: it is what blocks squares of a machine
    where nothing shows."""
    jobs = [(name, side, level) for name, (make, sides, _) in PIECES.items() for side in sides
            for level in range(make().levels)]
    empty = zlib.compress(bytes(T.FRAME_W * T.FRAME_H * 4)), zlib.compress(bytes(T.FRAME_W * T.FRAME_H))
    pictures, index, known = [(*empty, IN_THE_WAY)], {}, {}
    # Large models need several full-size depth buffers.
    with multiprocessing.Pool(min(2, os.cpu_count() or 1)) as pool:
        for (name, side, level), (w, h), tiles in pool.imap(_paint, jobs):
            solid = PIECES[name][2]
            mine = index[name, side, level] = {}
            for (i, j), look in sorted(tiles.items(), key=lambda t: t[0][::-1]):
                props = IN_THE_WAY if solid(level, i, j) else {}
                tile = known.setdefault((look, bool(props)), len(pictures))
                if tile == len(pictures):
                    pictures.append((*look, dict(props, CustomName=name.split(",")[0].title())))
                mine[i, j] = tile
            if level == 0 and solid is _always:
                for i in range(w):
                    for j in range(h):
                        mine.setdefault((i, j), 0)
    os.makedirs(paths.CACHE, exist_ok=True)
    for old in os.listdir(paths.CACHE):
        if old.startswith("power_"):
            os.remove(os.path.join(paths.CACHE, old))
    for kind, what in (("pictures", pictures), ("index", index)):
        with open(_file(kind), "wb") as f:
            pickle.dump(what, f)


def _kept(kind):
    if not os.path.exists(_file("index")):
        paint_all()
    with open(_file(kind), "rb") as f:
        return pickle.load(f)


def pictures():
    """[(picture, depth map, properties)] of every tile, in order."""
    size = T.FRAME_W, T.FRAME_H
    return [(Image.frombytes("RGBA", size, zlib.decompress(img)),
             np.frombuffer(zlib.decompress(depth), np.uint8).reshape(size[::-1]), props)
            for img, depth, props in _kept("pictures")]


def tile_name(k):
    return f"{TILESET}_{k // PER_SET + 1:02d}_{k % PER_SET:03d}"


def squares(name, side="N", level=0):
    """{(i, j): tile} of one floor of a machine that stands with its back to a side."""
    global _index
    _index = _index or _kept("index")
    return {at: tile_name(k) for at, k in _index[name, side, level].items()}
