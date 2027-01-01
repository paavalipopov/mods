"""Words painted on the walls through a stencil: names of wings, floor letters, flat numbers, notices. And
what somebody wrote there by hand.

The letters are strokes of our own, so the build needs no font. A stencil's letters have small breaks
where its bridges were: CUTS. Everything here is drawn flat, on a strip of wall seen straight on (s
along the wall, t up from the floor), and then laid on a W or N wall."""
import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFilter

import tilepack as T
from tile_base import WALL_FACES, WALL_PLANES, noise, seeded, smooth

PAINT = (224, 223, 210)
SPAN, TALL = 64, 200                    # one square of wall
SS = 4

# Strokes in a box 4 wide and 6 high
_O = [(1, 0), (0, 1), (0, 5), (1, 6), (3, 6), (4, 5), (4, 1), (3, 0), (1, 0)]
_BOWL = [(0, 3.4), (3, 3.4), (4, 2.6), (4, 0.9), (3, 0), (0, 0)]
_P = [(0, 0), (0, 6), (3, 6), (4, 5.2), (4, 3.6), (3, 2.7), (0, 2.7)]
GLYPHS = {
    "0": [_O],
    "1": [[(0.7, 4.8), (2.2, 6), (2.2, 0)]],
    "2": [[(0, 5), (1, 6), (3, 6), (4, 5), (4, 3.9), (0, 0), (4, 0)]],
    "3": [[(0, 5.1), (1, 6), (3, 6), (3.8, 5.2), (3.8, 4), (3, 3.2), (1.6, 3.2)],
          [(3, 3.2), (4, 2.4), (4, 0.9), (3, 0), (1, 0), (0, 0.9)]],
    "4": [[(3, 0), (3, 6), (0, 1.8), (4, 1.8)]],
    "5": [[(3.8, 6), (0.4, 6), (0.2, 3.3), (2.9, 3.6), (4, 2.7), (4, 1), (3, 0), (1, 0), (0, 0.8)]],
    "6": [[(3.7, 5.3), (2.9, 6), (1.1, 6), (0, 5), (0, 1), (1, 0), (3, 0), (4, 1), (4, 2.5), (3, 3.4),
           (0.2, 3.2)]],
    "7": [[(0, 6), (4, 6), (1.4, 0)]],
    "8": [[(1, 3.2), (0.2, 4), (0.2, 5.2), (1, 6), (3, 6), (3.8, 5.2), (3.8, 4), (3, 3.2), (1, 3.2),
           (0, 2.3), (0, 0.9), (1, 0), (3, 0), (4, 0.9), (4, 2.3), (3, 3.2)]],
    "9": [[(0.3, 0.7), (1.1, 0), (2.9, 0), (4, 1), (4, 5), (3, 6), (1, 6), (0, 5), (0, 3.5), (1, 2.6),
           (3.8, 2.8)]],
    "А": [[(0, 0), (1.7, 6), (2.3, 6), (4, 0)], [(0.7, 2.1), (3.3, 2.1)]],
    "В": [[(0, 3.4), (0, 6), (2.8, 6), (3.6, 5.3), (3.6, 4.1), (2.8, 3.4)], _BOWL + [(0, 3.4)]],
    "Е": [[(3.7, 6), (0, 6), (0, 0), (3.7, 0)], [(0, 3.1), (3, 3.1)]],
    "К": [[(0, 0), (0, 6)], [(3.8, 6), (0.1, 2.9), (4, 0)]],
    "М": [[(0, 0), (0, 6), (2, 2.4), (4, 6), (4, 0)]],
    "Н": [[(0, 0), (0, 6)], [(4, 0), (4, 6)], [(0, 3.1), (4, 3.1)]],
    "О": [_O],
    "Р": [_P],
    "С": [[(4, 4.9), (3, 6), (1, 6), (0, 5), (0, 1), (1, 0), (3, 0), (4, 1.1)]],
    "Т": [[(0, 6), (4, 6)], [(2, 6), (2, 0)]],
    "Х": [[(0, 0), (4, 6)], [(0, 6), (4, 0)]],
    "Б": [[(3.7, 6), (0, 6), (0, 0)], _BOWL],
    "Г": [[(0, 0), (0, 6), (3.7, 6)]],
    "Д": [[(-0.2, -1), (-0.2, 0), (4.2, 0), (4.2, -1)], [(0.5, 0), (1.3, 6), (3.5, 6), (3.5, 0)]],
    "Ж": [[(2, 0), (2, 6)], [(-0.3, 6), (1.9, 3.1), (-0.4, 0)], [(4.3, 6), (2.1, 3.1), (4.4, 0)]],
    "З": [[(0, 5.1), (1, 6), (3, 6), (3.8, 5.2), (3.8, 4), (3, 3.2), (1.6, 3.2)],
          [(3, 3.2), (4, 2.4), (4, 0.9), (3, 0), (1, 0), (0, 0.9)]],
    "И": [[(0, 6), (0, 0), (4, 6), (4, 0)]],
    "Й": [[(0, 6), (0, 0), (4, 6), (4, 0)], [(1.2, 7.4), (2, 7), (2.8, 7.4)]],
    "Л": [[(0, 0), (0.7, 0.5), (1.3, 6), (4, 6), (4, 0)]],
    "П": [[(0, 0), (0, 6), (4, 6), (4, 0)]],
    "У": [[(0, 6), (2.2, 2.4)], [(4, 6), (1.7, 0.6), (0.9, 0), (0.2, 0)]],
    "Ф": [[(2, -0.2), (2, 6.2)], [(1, 1.4), (0, 2.2), (0, 4.2), (1, 5), (3, 5), (4, 4.2), (4, 2.2),
                                   (3, 1.4), (1, 1.4)]],
    "Ц": [[(0, 6), (0, 0), (4.4, 0), (4.4, -1)], [(3.6, 0), (3.6, 6)]],
    "Ч": [[(0, 6), (0, 3.7), (0.9, 2.8), (4, 2.8)], [(4, 6), (4, 0)]],
    "Ш": [[(0, 6), (0, 0), (4, 0), (4, 6)], [(2, 0), (2, 6)]],
    "Щ": [[(0, 6), (0, 0), (4.5, 0), (4.5, -1)], [(1.9, 0), (1.9, 6)], [(3.8, 0), (3.8, 6)]],
    "Ы": [[(0, 6), (0, 0), (1.5, 0), (2.2, 0.8), (2.2, 2.6), (1.5, 3.4), (0, 3.4)], [(4, 0), (4, 6)]],
    "Ь": [[(0, 6), (0, 0)], _BOWL],
    "Э": [[(0, 5), (1, 6), (3, 6), (4, 5), (4, 1), (3, 0), (1, 0), (0, 1)], [(4, 3.1), (1.5, 3.1)]],
    "Ю": [[(0, 0), (0, 6)], [(0, 3.1), (1.5, 3.1)],
          [(2.2, 0), (1.5, 0.9), (1.5, 5.1), (2.2, 6), (3.3, 6), (4, 5.1), (4, 0.9), (3.3, 0), (2.2, 0)]],
    "Я": [[(4, 0), (4, 6), (1, 6), (0, 5.2), (0, 3.6), (1, 2.7), (4, 2.7)], [(2, 2.7), (0, 0)]],
    "!": [[(2, 6), (2, 1.9)], [(2, 0.1), (2, 0)]],
    ",": [[(1.6, 0.4), (1.1, -1)]],
    "-": [[(0.6, 3), (3.4, 3)]],
    " ": [],
}


# Where a stencil's bridges cross each letter: lines in the same box, cut out of its strokes
_MID = [(2, -1.5), (2, 7.5)]
_STEM = [(1.02, -1.5), (1.02, 7.5)]
CUTS = {
    "0": [_MID], "2": [[(2.8, 4.1), (5, 3.7)], [(-1, 0.98), (2.2, 0.98)]], "3": [_MID],
    "4": [[(2.25, 0.9), (2.25, 2.7)], [(2.15, 7), (2.15, 4.2)]], "5": [[(-1, 5.0), (1.4, 5.0)], [(2, -1), (2, 1.3)]],
    "6": [_MID], "7": [[(2.4, 5.0), (5, 5.0)]], "8": [_MID], "9": [_MID],
    "А": [[(2, 4.6), (2, 7.5)], [(2, 1.2), (2, 3)]], "Б": [_STEM], "В": [_STEM], "Г": [_STEM],
    "Д": [[(-1, 0.95), (5, 0.95)]], "Е": [_STEM], "Ж": [[(1.2, -1), (1.2, 7)], [(2.8, -1), (2.8, 7)]],
    "З": [_MID], "И": [[(1.1, 4.2), (2.9, 1.8)]], "Й": [[(1.1, 4.2), (2.9, 1.8)]], "К": [[(0.95, -1), (0.95, 7)]],
    "Л": [[(3.0, 4.5), (3.0, 7)]], "М": [[(0.95, 2.6), (0.95, 7)], [(3.05, 2.6), (3.05, 7)]],
    "Н": [_MID], "О": [_MID], "П": [[(2, 4.5), (2, 7.5)]], "Р": [_STEM],
    "С": [_MID], "Т": [[(-1, 5.0), (5, 5.0)]], "У": [[(0.6, 1.5), (2.6, 3.9)]],
    "Ф": [[(1.15, 0.5), (1.15, 5.9)], [(2.85, 0.5), (2.85, 5.9)]], "Х": [[(-1, 3), (5, 3)]],
    "Ц": [[(1.0, -0.8), (1.0, 1)], [(2.65, -0.8), (2.65, 1)]], "Ч": [[(3.0, 1.8), (3.0, 3.8)]],
    "Ш": [[(1, -1), (1, 1)], [(3, -1), (3, 1)]], "Щ": [[(0.95, -0.8), (0.95, 1)], [(2.85, -0.8), (2.85, 1)]],
    "Ы": [[(0.95, -1), (0.95, 4)]], "Ь": [[(1.02, -1), (1.02, 4.2)]], "Э": [_MID],
    "Ю": [[(0.85, 2), (0.85, 4)], [(2.75, -1), (2.75, 7)]], "Я": [[(2.98, 1.8), (2.98, 7)]],
}
TAILS = {"Д": -1.0, "Ц": -1.0, "Щ": -1.0, ",": -1.4}            # letters that hang below the line
# Letters wider or narrower than the others
WIDTHS = {"Д": 1.1, "Ж": 1.45, "М": 1.2, "Ф": 1.25, "Ц": 1.1, "Ш": 1.4, "Щ": 1.5, "Ы": 1.6, "Ю": 1.45,
          " ": 0.55, ",": 0.6, "-": 0.7}


def _outline(points, width):
    """The polygons of a stroke with sharp corners and square ends."""
    pts = [np.array(q, np.float64) for q in points]
    closed = np.allclose(pts[0], pts[-1]) and len(pts) > 2
    r = width / 2
    out = []
    for i, (a, b) in enumerate(zip(pts, pts[1:])):
        d = (b - a) / np.linalg.norm(b - a)
        nrm = np.array((-d[1], d[0])) * r
        a = a if closed or i else a - d * r
        b = b if closed or i < len(pts) - 2 else b + d * r
        out.append([a + nrm, b + nrm, b - nrm, a - nrm])
    corners = [(pts[-2], pts[0], pts[1])] if closed else []
    corners += list(zip(pts, pts[1:], pts[2:]))
    for a, v, b in corners:
        d1, d2 = (v - a) / np.linalg.norm(v - a), (b - v) / np.linalg.norm(b - v)
        turn = d1[0] * d2[1] - d1[1] * d2[0]
        if abs(turn) < 1e-6:
            continue
        side = -np.sign(turn) * r                       # the outer side of the corner
        n1, n2 = np.array((-d1[1], d1[0])) * side, np.array((-d2[1], d2[0])) * side
        tip = (n1 + n2) / (1 + np.dot(d1, d2)) if np.dot(d1, d2) > -0.6 else (n1 + n2) / 2
        out.append([v, v + n1, v + tip, v + n2])
    return out


class Strip:
    """A strip of wall some squares long, to paint on through stencils."""

    def __init__(self, squares=1):
        self.w = squares * SPAN
        self.img = Image.new("L", (self.w * SS, TALL * SS), 0)

    def _px(self, points):
        return [(s * SS, (TALL - t) * SS) for s, t in points]

    def shape(self, strokes, width, cuts=(), gap=0.0, low=None, high=None):
        """Strokes (lists of points in s, t), minus the bridges, minus what is below low or above
        high."""
        layer = Image.new("L", self.img.size, 0)
        d = ImageDraw.Draw(layer)
        for points in strokes:
            for polygon in _outline(points, width):
                d.polygon(self._px(polygon), fill=255)
        for points in cuts:
            for a, b in zip(points, points[1:]):
                d.line(self._px((a, b)), fill=0, width=max(1, round(gap * SS)))
        if low is not None:
            d.rectangle([0, (TALL - low) * SS, self.w * SS, TALL * SS], fill=0)
        if high is not None:
            d.rectangle([0, 0, self.w * SS, (TALL - high) * SS], fill=0)
        self.img = ImageChops.lighter(self.img, layer)

    def text(self, text, at, t0, height, width, gap, stroke, align="centre", fit=False):
        """Letters `height` tall and about `width` wide, standing on t0. align: which part of the text
        is at s = at. fit: squeeze a letter that hangs below the line into the height."""
        s = at - {"left": 0, "centre": 0.5, "right": 1}[align] * text_width(text, width, gap)
        bridge = max(1.15, 0.42 * stroke)
        top = t0 + height
        if fit:
            t0 -= TAILS.get(text, 0) * (height - stroke) / (6 - TAILS.get(text, 0))
        ky = (top - t0 - stroke) / 6
        for ch in text:
            w = width * WIDTHS.get(ch, 1)

            def on(q, s=s, kx=(w - stroke) / 4):
                return s + stroke / 2 + q[0] * kx, t0 + stroke / 2 + q[1] * ky
            self.shape([[on(q) for q in points] for points in GLYPHS[ch]], stroke,
                       [[on(q) for q in points] for points in CUTS.get(ch, ())], bridge,
                       t0 + TAILS.get(ch, 0) * ky, None if ch == "Й" else top)
            s += w + gap


def text_width(text, width, gap):
    return sum(width * WIDTHS.get(ch, 1) for ch in text) + (len(text) - 1) * gap


def brushed(strip, name, strength=0.94):
    """The paint that came through, as an (TALL, w) mask from 0 to 1, t down: crisp edges, thin in
    places, worn off here and there."""
    rng = seeded(name)
    w = strip.w
    mask = np.asarray(strip.img.resize((w, TALL), Image.BOX)).astype(np.float32) / 255
    worn = 0.90 + 0.12 * noise(rng, 9, 9, (TALL, w)) - 0.34 * smooth(
        noise(rng, 1.3, 1.3, (TALL, w)) + 0.35 * noise(rng, 7, 7, (TALL, w)), 0.55, 1.15)
    streaks = 1 - 0.20 * smooth(noise(rng, 60, 1.3, (TALL, w)), 0.3, 1.1)
    # A little paint got under the edges of the stencil
    haze = Image.fromarray((mask * 255).astype(np.uint8), "L").filter(ImageFilter.GaussianBlur(1.6))
    mask = np.maximum(mask, np.asarray(haze).astype(np.float32) / 255 * 0.16)
    return np.clip(mask * worn * streaks * strength, 0, 1)


def on_wall(mask, facing, square=0, colour=PAINT):
    """Lay one square of a flat mask (t down) on a W or N wall. -> a tile's picture"""
    ox, oy = WALL_FACES[facing]
    slope = WALL_PLANES[facing][1][1]
    flat = Image.fromarray((mask[:, square * SPAN:(square + 1) * SPAN] * 255).astype(np.uint8), "L")
    # Output pixel (x, y) shows s = x - ox, t = oy + slope * s - y of the wall
    out = flat.resize((SPAN * SS, TALL * SS), Image.BILINEAR).transform(
        (T.FRAME_W * SS, T.FRAME_H * SS), Image.AFFINE,
        (1, 0, -ox * SS, -slope, 1, (TALL - oy + slope * ox) * SS), Image.BILINEAR)
    alpha = out.resize((T.FRAME_W, T.FRAME_H), Image.BOX)
    img = Image.new("RGBA", alpha.size, colour + (0,))
    img.putalpha(alpha)
    return img


# ---------------------------------------------------------------------------------------
# The signs, in the order of khrusch_signs_01. The flat numbers come first: ProjectKhrusch_Locks.lua
# reads them off the wall by their tiles. Each sign takes 2 tiles (W, N) for every square it is
# long, square 0 on the left as you look at the wall.
# ---------------------------------------------------------------------------------------
# The name of a wing says where it is: letters count from north to south and numbers from west to east, one
# for every half courtyard. So wings that run west to east have odd numbers, the others have even ones, and
# no two are the same. This is where the middle of the map would be; there is a crossing, which has no name
MIDDLE = "ХРУШ", 374
# The letters that names count in. Without Ё, Й, Ъ, Ы and Ь, which are left out of such codes, and
# without Ю and Я: two rows would be a letter away from swear words
ALPHABET = "АБВГДЕЖЗИКЛМНОПРСТУФХЦЧШЩЭ"
REACH = range(-48, 51)           # names drawn on either side of it: enough for 49 courtyards
FLOORS = "АБВГДЕЖЗ"              # from the ground up
FLATS = range(1, 14, 2)          # numbers on the side of a corridor that we see
# Pavel reviewed the words (Dec 24): simple, and from an ordinary society. What is strange about the block
# began with the apocalypse, so no official text knows of it, only people who wrote on the walls later
NOTICES = {                      # name -> lines, two squares wide. "smoking" has a picture (_no_smoking)
    "doors": ("ЗАКРЫВАЙТЕ", "ДВЕРИ"),
    "quiet": ("СОБЛЮДАЙТЕ", "ТИШИНУ"),
    "smoking": None,
    "litter": ("НЕ МУСОРИТЬ",),
    "feet": ("ВЫТИРАЙТЕ", "НОГИ"),
    "no entry": ("НЕ ВХОДИТЬ",),
    "laundry": ("ПРАЧЕЧНАЯ",),
    "electrical": ("ЩИТОВАЯ",),
}
MAIL = "ПОЧТОВЫЕ ЯЩИКИ"          # over the mailboxes, four squares wide
# By hand, with a piece of coal, two squares wide
SCRAWLS, COAL = {
    "scrawl": ("ЭТАЖА А НЕТ", "ИДИ ДАЛЬШЕ", "ВНИЗ"),    # the staircases that loop (ProjectKhrusch_Stairs.lua)
    "scrawl checked": ("ПРОВЕРЕНО,", "МЕРТВЫХ НЕТ"),    # as sappers wrote on walls after the war: no mines
    "scrawl bricks": ("ТАМ КТО-ТО", "ЕСТЬ"),            # beside doorways that were bricked up
}, (34, 31, 30)
# The second tileset, khrusch_signs_02. What places are called: name -> (squares, lines)
TITLES = {"farm": (2, "ФЕРМА")}
# Beside doors, two squares wide: name -> lines
PLATES = {
    "grocery": ("ГАСТРОНОМ",), "bakery": ("ХЛЕБ",), "butcher": ("МЯСО",), "produce": ("ОВОЩИ,", "ФРУКТЫ"),
    "clothes": ("ОДЕЖДА",), "shoes": ("ОБУВЬ",), "household": ("ХОЗТОВАРЫ",),
    "tools": ("ИНСТРУМЕНТЫ",), "pharmacy": ("АПТЕКА",), "books": ("КНИГИ",), "toys": ("ИГРУШКИ",),
    "electronics": ("ЭЛЕКТРО-", "ТОВАРЫ"), "fabrics": ("ТКАНИ",), "sport": ("СПОРТТОВАРЫ",),
    "cafe": ("БУФЕТ",), "commission": ("КОМИССИОН-", "НЫЙ МАГАЗИН"), "florist": ("ЦВЕТЫ",),
    "music": ("КУЛЬТТОВАРЫ",), "tobacco": ("ТАБАК",),
    "tailor": ("АТЕЛЬЕ",), "barber": ("ПАРИК-", "МАХЕРСКАЯ"), "cobbler": ("РЕМОНТ", "ОБУВИ"),
    "watches": ("РЕМОНТ", "ЧАСОВ"), "tvrepair": ("РЕМОНТ", "ТЕЛЕВИЗОРОВ"), "photo": ("ФОТОАТЕЛЬЕ",),
    "bank": ("СБЕРКАССА",), "postoffice": ("ПОЧТА,", "ТЕЛЕГРАФ"),
    "reception": ("РЕГИСТРАТУРА",), "emergency": ("ПРИЕМНЫЙ", "ПОКОЙ"), "xray": ("РЕНТГЕН",),
    "laboratory": ("ЛАБОРАТОРИЯ",), "surgery": ("ОПЕРАЦИОН-", "НАЯ"),
    "principal": ("ДИРЕКТОР",), "teachers": ("УЧИТЕЛЬСКАЯ",), "gym": ("СПОРТЗАЛ",),
    "assembly": ("АКТОВЫЙ", "ЗАЛ"), "chemistry": ("КАБИНЕТ", "ХИМИИ"), "workshop": ("МАСТЕРСКАЯ",),
    "cloakroom": ("ГАРДЕРОБ",), "duty": ("ДЕЖУРНАЯ", "ЧАСТЬ"), "detective": ("УГОЛОВНЫЙ", "РОЗЫСК"),
    "armoury": ("ОРУЖЕЙНАЯ",), "cells": ("КАМЕРЫ",), "archive": ("АРХИВ",), "store": ("СКЛАД",),
    "passports": ("ПАСПОРТНЫЙ", "СТОЛ"), "chief": ("НАЧАЛЬНИК",),
}
# The third one, khrusch_signs_03: a tileset holds no more than 512 tiles. The names of wings have tilesets of
# their own
MORE_PLATES = {
    "decon": ("САНПРО-", "ПУСКНИК"), "medpost": ("МЕДПУНКТ",), "command": ("ШТАБ",),
    "sirens": ("СИРЕНА",), "radioroom": ("РАДИО",), "shelter": ("УБЕЖИЩЕ",), "filters": ("ВЕНТИЛЯЦИЯ",),
    "homeclub": ("КЛУБ", "ЖИЛЬЦОВ"), "redcorner": ("КРАСНЫЙ", "УГОЛОК"), "attendant": ("ДЕЖУРНАЯ", "ПО ЭТАЖУ"),
    "accounts": ("БУХГАЛТЕРИЯ",), "cashdesk": ("КАССА",), "personnel": ("ОТДЕЛ", "КАДРОВ"), "typists": ("МАШБЮРО",),
    "secretary": ("ПРИЕМНАЯ",), "meetings": ("ЗАЛ", "ЗАСЕДАНИЙ"), "drawingoffice": ("ЧЕРТЕЖНЫЙ", "ЗАЛ"),
    "engineer": ("ГЛАВНЫЙ", "ИНЖЕНЕР"), "copying": ("СВЕТОКОПИЯ",), "computing": ("МАШИННЫЙ", "ЗАЛ"),
    "models": ("МАКЕТНАЯ",), "street": ("УЛИЦА", "МИРА"),
}


# The fourth, khrusch_signs_04: the power plant and the sewing factory. Words that people there use themselves: they
# work "в закройном", and what comes last is "утюжка"
WORKS_PLATES = {
    "boilers": ("КОТЛЫ",), "turbines": ("ТУРБИНЫ",), "control": ("ГЛАВНЫЙ", "ЩИТ"), "mills": ("МЕЛЬНИЦЫ",),
    "coal": ("УГОЛЬ",), "relayroom": ("РЕЛЕЙНАЯ",), "batteryroom": ("АККУМУЛЯ-", "ТОРНАЯ"),
    "weldshop": ("СВАРКА",), "compressors": ("КОМПРЕС-", "СОРНАЯ"), "pumproom": ("НАСОСНАЯ",),
    "heaters": ("БОЙЛЕРНАЯ",), "dispatcher": ("ДИСПЕТЧЕР",), "shift": ("НАЧАЛЬНИК", "СМЕНЫ"),
    "danger": ("НЕ ВЛЕЗАЙ,", "УБЬЕТ"), "helmet": ("НАДЕНЬ", "КАСКУ"),
    "sewinghall": ("ШВЕЙНЫЙ", "ЦЕХ"), "cutting": ("ЗАКРОЙНЫЙ", "ЦЕХ"), "ironing": ("УТЮЖКА",),
    "patterns": ("ЛЕКАЛЬНАЯ",), "goods": ("СКЛАД", "ПРОДУКЦИИ"), "dispatch": ("ЭКСПЕДИЦИЯ",),
    "showroom": ("ЗАЛ", "ОБРАЗЦОВ"), "changing": ("РАЗДЕВАЛКА",), "dining": ("СТОЛОВАЯ",),
    "management": ("ДИРЕКЦИЯ",), "keep clear": ("ПРОХОД НЕ", "ЗАГРОМОЖДАТЬ"), "iron off": ("УХОДЯ,", "ВЫКЛЮЧИ УТЮГ"),
}


# In stair halls, beside the gate of a wing: what is behind it on this floor. Not inside, where people know (Pavel,
# Dec 30). Two squares wide, over the light switches
GATES = {
    "hospital": ("ПОЛИКЛИНИКА",), "school": ("ШКОЛА",), "police": ("МИЛИЦИЯ",), "defense": ("ПУНКТ ГО",),
    "market": ("ТОРГОВЫЙ", "РЯД"), "kindergarten": ("ДЕТСКИЙ", "САД"), "canteen": ("СТОЛОВАЯ",),
    "library": ("БИБЛИОТЕКА",), "baths": ("БАНЯ",), "housing": ("ЖЭК",), "club": ("ДОМ", "КУЛЬТУРЫ"),
    "services": ("ДОМ БЫТА",), "post": ("ПОЧТА",), "dormitory": ("ОБЩЕЖИТИЕ",), "rich": ("СПЕЦЖИЛФОНД",),
    "offices": ("УПРАВЛЕНИЕ",), "bureau": ("ПРОЕКТНОЕ", "БЮРО"), "factory": ("ЗАВОД",),
    "sewing": ("ШВЕЙНАЯ", "ФАБРИКА"), "plant": ("ТЭЦ",), "pool": ("БАССЕЙН",), "food": ("ПИЩЕВОЙ", "КОМБИНАТ"),
    "water": ("ВОДОКАНАЛ",), "radio": ("РАДИОЗАВОД",), "printing": ("ТИПОГРАФИЯ",),
}
# On maps and on the walls of corridors elsewhere: what there is, and in which wing (_pointers)
WAYS_TO = {
    "hospital": "ПОЛИКЛИНИКА", "police": "МИЛИЦИЯ", "defense": "ПУНКТ ГО", "school": "ШКОЛА",
    "market": "ТОРГОВЫЙ РЯД", "kindergarten": "ДЕТСКИЙ САД", "canteen": "СТОЛОВАЯ", "library": "БИБЛИОТЕКА",
    "baths": "БАНЯ", "housing": "ЖЭК", "club": "ДОМ КУЛЬТУРЫ", "services": "ДОМ БЫТА", "post": "ПОЧТА",
    "dormitory": "ОБЩЕЖИТИЕ", "farm": "ФЕРМА", "factory": "ЗАВОД", "sewing": "ШВЕЙНАЯ ФАБРИКА",
    "rich": "СПЕЦЖИЛФОНД", "offices": "УПРАВЛЕНИЕ", "bureau": "ПРОЕКТНОЕ БЮРО", "plant": "ТЭЦ",
    "pool": "БАССЕЙН", "food": "ПИЩЕКОМБИНАТ", "water": "ВОДОКАНАЛ", "radio": "РАДИОЗАВОД",
    "printing": "ТИПОГРАФИЯ",
}


def row_name(k):
    """The letters k half courtyards south of the middle: ХРУЧ, ХРУШ, ХРУЩ..."""
    size = len(ALPHABET)
    n = 0
    for ch in MIDDLE[0]:
        n = size * n + ALPHABET.index(ch)
    n = (n + k) % size ** len(MIDDLE[0])
    out = ""
    for _ in MIDDLE[0]:
        n, r = divmod(n, size)
        out = ALPHABET[r] + out
    return out


def column_name(k):
    """The number k half courtyards east of it."""
    return f"{MIDDLE[1] + k:03d}"


# A wing's name takes two squares: letters over numbers at one end of them, and room for the floor's letter
# or an arrow at the other
CODE_T, CODE_H, CODE_GAP = 90, 28, 6
MARGIN, LETTER_W, LETTER_GAP = 4, 16.2, 3
CODE_W = text_width(MIDDLE[0], LETTER_W, LETTER_GAP)


def _row(text, side):
    at = MARGIN if side == "left" else 2 * SPAN - MARGIN
    return 2, lambda p: p.text(text, at, CODE_T + CODE_H + CODE_GAP, CODE_H, LETTER_W, LETTER_GAP, 4.6,
                               align=side)


def _column(text, side):
    centre = MARGIN + CODE_W / 2
    return 2, lambda p: p.text(text, centre if side == "left" else 2 * SPAN - centre, CODE_T, CODE_H,
                               19, 5, 4.9)


def _floor(letter):
    """The floor's letter, as tall as both lines of the name to its left. On the name's second
    square."""
    return 1, lambda p: p.text(letter, 46, CODE_T, 2 * CODE_H + CODE_GAP,
                               28 / max(1, WIDTHS.get(letter, 1)), 0, 8.4, fit=True)


ROOM = 12                        # pixels between words and the edges of their squares


def _notice(lines, squares=2, top=121, height=14.5, step=19, width=10.5, stroke=2.9):
    top += 8 * (len(lines) > 2)

    def paint(p):
        gap = 0.83 * stroke
        w = min(width, min((SPAN * squares - 2 * ROOM - gap * (len(line) - 1)) / text_width(line, 1, 0)
                           for line in lines))
        for i, line in enumerate(lines):
            p.text(line, SPAN * squares / 2, top - step * i, height, w, gap, stroke)
    return squares, paint


def _no_smoking():
    """A crossed-out cigarette in a circle, and "НЕ КУРИТЬ" beside it."""
    s0, t0, r = 24, 121.5, 18.5
    circle = [(s0 + r * np.sin(k * np.pi / 14), t0 + r * np.cos(k * np.pi / 14)) for k in range(29)]
    bar = [(s0 - r * 0.7, t0 + r * 0.7), (s0 + r * 0.7, t0 - r * 0.7)]

    def paint(p):
        p.shape([circle], 3.3, [[(s0, t0 + 10), (s0, t0 + 30)], [(s0, t0 - 30), (s0, t0 - 10)]], 1.7)
        # The cigarette, its filter and the smoke, with room for the bar across them
        p.shape([[(s0 - 4.6, t0 - 2), (s0 + 10.4, t0 - 2)], [(s0 - 10.4, t0 - 2), (s0 - 8.6, t0 - 2)]], 5, [bar], 6.6)
        p.shape([[(s0 + 11, t0 + 3), (s0 + 9, t0 + 5.4), (s0 + 11, t0 + 7.8)],
                 [(s0 + 6.4, t0 + 3), (s0 + 4.6, t0 + 5.4), (s0 + 6.6, t0 + 8.2), (s0 + 5.2, t0 + 10.8)]], 1.7)
        p.shape([bar], 3.3)
        p.text("НЕ", 50, 124.5, 14.5, 10.6, 2.4, 3, align="left")
        p.text("КУРИТЬ", 50, 104.5, 14.5, 10.4, 2.3, 3, align="left")
    return 2, paint


def _scrawl(name):
    """Words written by hand: every letter a little off, the lines not straight, strokes gone over twice."""
    lines = SCRAWLS[name]

    def paint(p):
        rng = seeded(name)
        for text, t0, height in zip(lines, (144, 126, 109) if len(lines) > 2 else (138, 118), (16, 14, 13)):
            width = min(9, (2 * SPAN - 30) / text_width(text, 1.28, 0))
            s, lean = 7 + 12 * rng.random(), 0.12 * (rng.random() - 0.3)
            for ch in text:
                w, high = width * WIDTHS.get(ch, 1), height * (0.88 + 0.24 * rng.random())
                x0, y0 = s, t0 + lean * (s - SPAN) + 2.4 * (rng.random() - 0.5)
                slant = 0.06 + 0.16 * rng.random()
                for again in range(2):
                    strokes = []
                    for points in GLYPHS[ch]:
                        pts = [(x0 + (q[0] / 4 * w) + slant * q[1] / 6 * high + 1.1 * (rng.random() - 0.5),
                                y0 + q[1] / 6 * high + 1.1 * (rng.random() - 0.5)) for q in points]
                        strokes.append(pts)
                    p.shape(strokes, 1.9 - 0.5 * again)
                s += w * 1.28
    return 2, paint


def _arrow(side):
    """An arrow to a wing, beside its name on the same two squares."""
    def paint(p):
        a, b, k = (92, 124, 9) if side == "left" else (36, 4, -9)
        p.shape([[(b, 138), (a + 1.5 * k, 138)]], 4.6)
        p.shape([[(a + k, 147), (a, 138), (a + k, 129)]], 4.6, [[(a - k, 138), (a + 2 * k, 138)]], 1.9)
    return 2, paint


def _title(squares, *lines):
    """What a place is called, as tall as a wing's name."""
    if len(lines) > 1:
        return _notice(lines, squares, top=126, height=22, step=30, width=17, stroke=4)
    return _notice(lines, squares, top=108, height=30, width=22, stroke=5)


def _gate(*lines):
    """What is behind a gate, higher on the wall than a light switch."""
    if len(lines) > 1:
        return _notice(lines, top=157, height=17, step=22.5, width=13, stroke=3.2)
    return _notice(lines, top=138, height=24, width=17, stroke=4)


def _plates(titles, plates):
    out = {f"title {name}": _title(*spec) for name, spec in titles.items()}
    out.update((name, _notice(lines, height=16.5, step=22, width=12.5)) for name, lines in plates.items())
    return out


def plates():
    """{name: (squares, painter)} of the second tileset, in tile order."""
    return {**_plates(TITLES, PLATES), **_pointers()}


def works_plates():
    return _plates({}, WORKS_PLATES)


def more_plates():
    """... of the third."""
    return _plates({}, MORE_PLATES)


# A pointer is put together on two squares: what there is over the address, "ХРУС 380 В", both in the middle. The
# letters of the address are on its first square, the number and the floor on the second
POINTER_T, ADDRESS_T, POINTER_AT = 127, 104, 6


def _pointer_painters():
    def words(text):
        size = min(12.5, (2 * SPAN - 1.5 * ROOM - 2.6 * (len(text) - 1)) / text_width(text, 1, 0))
        return lambda p: p.text(text, SPAN, POINTER_T, 16.5, size, 2.6, 3.1)

    def address(text, at):
        return lambda p: p.text(text, at, ADDRESS_T, 15.5, 9.4, 2.4, 2.8, align="left")
    return words, address


def _pointers():
    words, address = _pointer_painters()
    out = {f"to {name}": (2, words(text)) for name, text in WAYS_TO.items()}
    for ch in FLOORS:
        out[f"to floor {ch}"] = 1, address(ch, 45)
    return out


def rows(side):
    """The letters in the names of wings."""
    return lambda: {f"row {row_name(k)} {side}": _row(row_name(k), side) for k in REACH}


def columns(side):
    """Their numbers."""
    return lambda: {f"column {column_name(k)} {side}": _column(column_name(k), side) for k in REACH}


def addresses():
    """Both, small, for the pointers."""
    _, address = _pointer_painters()
    out = {}
    for k in REACH:
        out[f"to row {row_name(k)}"] = 1, address(row_name(k) + "-", POINTER_AT - 1)
        out[f"to column {column_name(k)}"] = 1, address(column_name(k), 2)
    return out


def signs():
    """{name: (squares, painter)} in tile order."""
    out = {}
    for n in FLATS:
        out[f"flat {n}"] = 1, lambda p, n=n: p.text(f"{n:02d}", 25.5, 118, 19, 12, 2.8, 3.4)
    for ch in FLOORS:
        out[f"floor {ch}"] = _floor(ch)
        out[f"wide floor {ch}"] = 2, lambda p, ch=ch: p.text(ch, SPAN, CODE_T, 2 * CODE_H + CODE_GAP,
                                                             30 / max(1, WIDTHS.get(ch, 1)), 0, 8.8, fit=True)
        out[f"flat on {ch}"] = 1, lambda p, ch=ch: p.text(ch, 51, 118, 19, 12, 0, 3.4)
    for side in ("left", "right"):
        out[f"arrow {side}"] = _arrow(side)
    for name, lines in NOTICES.items():
        out[name] = _notice(lines) if lines else _no_smoking()
    out["mail"] = _notice((MAIL,), squares=4, top=150)
    out.update((name, _scrawl(name)) for name in SCRAWLS)
    return out


# ---------------------------------------------------------------------------------------
# In the block that never ends only stair halls have names, one step per courtyard, and they are put together from
# single letters and digits. The map files have blank ones where they belong, and ProjectKhrusch_Names.lua paints
# them. A name is in the middle of two squares: letters over numbers. In corridors there is an arrow in place of the
# line that is the same at both ends
# ---------------------------------------------------------------------------------------
BLANK = "*"
LETTERS, DIGITS = ALPHABET + BLANK, "0123456789" + BLANK
LATER = {False: (BLANK, "E"), True: (BLANK, "S")}       # in place of a wing's (row, column): the script knows it


def _slot(ch, centre, bottom, height, width, widest, stroke):
    """One letter in its own place. A wide one is squeezed and painted with a finer brush."""
    if ch == BLANK:
        return 1, lambda p: None
    wide = WIDTHS.get(ch, 1)
    fits, fine = min(width, widest / wide), stroke * (0.8 if wide > 1.15 else 1)
    return 1, lambda p: p.text(ch, centre, bottom, height, fits, 0, fine)


def halls():
    """The big ones: 4 letters and 3 digits, each at its place, and arrows. They stand in the middle of two squares, so
    the second digit and the arrows lie half on either. Letters 0 and 1 are on the left square, 2 and 3 on the right
    one, and so are the digits' places: the first digit, the second, again the second, the third."""
    apart = 23
    out = {f"letter {k} {ch}": _slot(ch, SPAN + (k - 1.5) * apart - SPAN * (k // 2), CODE_T + CODE_H + CODE_GAP, CODE_H,
                                     16.2, 21, 4.4)
           for k in range(4) for ch in LETTERS}
    out.update({f"digit {k} {ch}": _slot(ch, SPAN + (at - 1) * apart - SPAN * (k // 2), CODE_T, CODE_H, 17, 17, 4.6)
                for k, at in enumerate((0, 1, 1, 2)) for ch in DIGITS})
    for line, t in (("low", CODE_T + CODE_H / 2), ("high", CODE_T + 1.5 * CODE_H + CODE_GAP)):
        for side, tip, k in (("left", SPAN - 23, 10), ("right", SPAN + 23, -10)):
            for q in (0, 1):
                a = tip - SPAN * q
                out[f"way {side} {line} {q}"] = 1, lambda p, a=a, k=k, t=t: (
                    p.shape([[(a + 4.6 * k, t), (a + 1.5 * k, t)]], 5),
                    p.shape([[(a + k, t + 10), (a, t), (a + k, t - 10)]], 5, [[(a - k, t), (a + 2 * k, t)]], 2.1))
    return out


def small_halls():
    """Small ones for the pointers: the letters are on the first square, the number and the floor on the second."""
    out = {f"small letter {k} {ch}": _slot(ch, 11 + 13 * k, ADDRESS_T, 15.5, 9.4, 12.2, 2.6)
           for k in range(4) for ch in LETTERS}
    out.update({f"small digit {k} {ch}": _slot(ch, 7 + 11.8 * k, ADDRESS_T, 15.5, 9.4, 9.4, 2.6)
                for k in range(3) for ch in DIGITS})
    out.update({f"small floor {ch}": _slot(ch, 50, ADDRESS_T, 15.5, 9.4, 11, 2.6) for ch in FLOORS + BLANK})
    return out


def gates():
    """First the blank one that the map files have. ProjectKhrusch_Names.lua knows what belongs there."""
    return {f"gate {BLANK}": (2, lambda p: None), **{f"gate {name}": _gate(*lines) for name, lines in GATES.items()}}


SHEETS = (("khrusch_signs_01", 14, signs), ("khrusch_signs_02", 16, plates), ("khrusch_signs_03", 19, more_plates),
          ("khrusch_names_01", 21, rows("left")), ("khrusch_names_02", 22, rows("right")),
          ("khrusch_names_03", 23, columns("left")), ("khrusch_names_04", 24, columns("right")),
          ("khrusch_names_05", 25, addresses), ("khrusch_signs_04", 33, works_plates),
          ("khrusch_names_06", 34, halls), ("khrusch_names_07", 35, small_halls), ("khrusch_signs_05", 44, gates))
COLOURS = dict.fromkeys(SCRAWLS, COAL)       # everything else is in PAINT


def sign_index(sheet=signs):
    """{name: (first tile, squares)} for the signs of one tileset."""
    out, at = {}, 0
    for name, (squares, _) in sheet().items():
        out[name] = at, squares
        at += 2 * squares
    return out


def sign_props(facing):
    return {"WallOverlay": "", "attached" + facing: ""}
