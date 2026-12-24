"""A picture of the whole block: every wing that is something other than flats, with its name and floors,
the farms and the factory. Rows and columns carry the letters and numbers of the crossings' names.

    python block_map.py [--courts 17] [--seed khrusch] [--out ../Previews/map_places.png]"""
import argparse
import os

from PIL import Image, ImageDraw

import khrusch_block as KB
import khrusch_places as P
import tile_signs as T

SCALE = 100 / KB.MODULE                 # pixels per square of the map
SS = 3
LEFT, TOP, RIGHT, BOTTOM = 96, 40, 96, 34
BACK, YARD, FLATS, CROSSING = (30, 32, 36), (42, 45, 48), (84, 87, 91), (112, 115, 119)
INK, DIM = (232, 230, 218), (160, 163, 166)
OTHER = (62, 134, 128)                  # the single floors that are not shops
COLOURS = {"hospital": (186, 74, 74), "police": (70, 112, 184), "school": (150, 104, 176),
           "market": (206, 128, 40), "farm": (70, 118, 58), "factory": (126, 92, 66)}


def write(d, text, x, y, height=9.0, width=5.4, gap=2.0, stroke=1.5, align="centre", ink=INK, most=None):
    """Text in the letters painted on the walls, without the breaks of a stencil. (x, y): its bottom line.
    most: squeeze it into so many pixels."""
    wide = T.text_width(text, width, gap)
    if most and wide > most:
        width, gap = width * most / wide, gap * most / wide
        wide = most
    x -= {"left": 0, "centre": 0.5, "right": 1}[align] * wide
    for ch in text:
        w = width * T.WIDTHS.get(ch, 1)
        for points in T.GLYPHS[ch]:
            line = [((x + stroke / 2 + px * (w - stroke) / 4) * SS,
                     (y - stroke / 2 - py * (height - stroke) / 6) * SS) for px, py in points]
            d.line(line, fill=ink, width=round(stroke * SS), joint="curve")
        x += w + gap


def draw(plan, path):
    side = plan.extent * SCALE
    size = round(LEFT + side + RIGHT), round(TOP + side + BOTTOM)
    img = Image.new("RGB", (size[0] * SS, size[1] * SS), BACK)
    d = ImageDraw.Draw(img)
    cross, wing, step = KB.CROSS * SCALE, KB.WING_L * SCALE, KB.MODULE * SCALE

    def box(x, y, w, h, fill):
        d.rectangle([x * SS, y * SS, (x + w) * SS - 1, (y + h) * SS - 1], fill=fill)

    def corner(i, j):
        return LEFT + i * step, TOP + j * step
    box(LEFT, TOP, side, side, YARD)
    whats = {}                                              # wing -> its place, and on which floors
    for (w, lv), (place, _) in sorted(plan.places.items()):
        whats.setdefault(w, (place, []))[1].append(lv)
    for i, j in plan.crossings:
        box(*corner(i, j), cross, cross, CROSSING)
    for w in KB.wing_list(plan.courts):
        i, j, vertical = w
        x, y = corner(i, j)
        colour = FLATS
        if w in whats:
            colour = COLOURS.get(whats[w][0], OTHER)
        elif w not in plan.wings:
            colour = COLOURS["factory"]
        box(*((x, y + cross, cross, wing) if vertical else (x + cross, y, wing, cross)), colour)
    for kind, courts in (("farm", plan.farms), ("factory", plan.factories)):
        for i, j in courts:
            x, y = corner(i, j)
            box(x + cross, y + cross, wing, wing, COLOURS[kind])
            write(d, T.WAYS_TO[kind], x + cross + wing / 2, y + step - 7, most=wing - 6)
    for w, (place, floors) in whats.items():                # beside the wing, in the courtyard it borders
        i, j, vertical = w
        x, y = corner(i, j)
        text = T.WAYS_TO[place]
        if place not in P.WINGS:
            text += " " + "-".join(dict.fromkeys((T.FLOORS[floors[0]], T.FLOORS[floors[-1]])))
        if vertical:
            write(d, text, x + cross + 4, y + cross + wing / 2 + 4, align="left", most=wing - 8)
        else:
            write(d, text, x + cross + wing / 2, y + cross + 14, most=wing - 6)
    for k in range(plan.courts + 1):
        letters, number = plan.name(0, k)[0], plan.name(k, 0)[1]
        x, y = corner(k, k)
        write(d, letters, LEFT - 14, y + cross / 2 + 6, 12, 8, 2.6, 1.9, "right", DIM)
        write(d, number, x + cross / 2, TOP - 12, 12, 8, 2.6, 1.9, "centre", DIM)
    img.resize(size, Image.LANCZOS).save(path)


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    ap = argparse.ArgumentParser()
    ap.add_argument("--courts", type=int, default=17)
    ap.add_argument("--seed", default="khrusch")
    ap.add_argument("--out", default=os.path.join(here, "..", "Previews", "map_places.png"))
    a = ap.parse_args()
    draw(KB.standard(a.courts, seed=a.seed), a.out)


if __name__ == "__main__":
    main()
