"""The picture on the screen where one chooses where to start: spawnSelectImagePyramid.zip.

Without it the game draws that screen from worldmap.xml, and in 42.23 this ends in an error box over the
Next button. The zip has the picture in squares of 256 pixels, once at full size (0/) and each time half as
big (1/, 2/...), and pyramid.txt with the squares of the world that it covers.

    python start_map.py [--courts 33] [--seed khrusch] [--out ../Previews/map_places.png]"""
import argparse
import io
import os
import zipfile

from PIL import Image, ImageDraw

import khrusch_block as KB
import tile_signs as T
import world_map as W

SCALE, SS = 2, 2                    # pixels per square of the world; drawn so many times bigger
TILE = 256
MARGIN, LEGEND = 40, 470            # squares: open ground shown around the block; the legend's width
SQUEEZE = 0.8                       # letters never get narrower than this share of their width
PAPER, OPEN = (219, 215, 192), (203, 203, 176)
INK, PALE, RED = (44, 42, 38), (236, 232, 214), (168, 44, 34)
# The colours of the game's own map
COLOURS = {"Residential": (210, 158, 105), "yes": (210, 158, 105), "tertiary": (171, 158, 143),
           "CommunityServices": (139, 117, 235), "Medical": (229, 128, 151), "Hospitality": (127, 206, 225),
           "RetailAndCommercial": (184, 205, 84), "RestaurantsAndEntertainment": (245, 225, 60),
           "Industrial": (56, 54, 53)}
ROWS = [("Residential", "ЖИЛЫЕ КВАРТИРЫ", "flats"), ("Industrial", "ПРОМЫШЛЕННОСТЬ", "factories, power plants"),
        ("Medical", "ПОЛИКЛИНИКИ", "clinics"),
        ("CommunityServices", "УЧРЕЖДЕНИЯ", "police, schools, offices, baths"),
        ("RetailAndCommercial", "ТОРГОВЫЕ РЯДЫ, ДОМ БЫТА", "markets, services"),
        ("RestaurantsAndEntertainment", "СТОЛОВЫЕ, КЛУБЫ, БАССЕЙНЫ", "canteens, clubs, pools"),
        ("Hospitality", "ОБЩЕЖИТИЯ, СПЕЦЖИЛФОНД", "dormitories, better flats")]


def _font(size):
    from PIL import ImageFont
    for name in ("LiberationSansNarrow-Regular.ttf", "DejaVuSans.ttf", "arial.ttf"):
        try:
            return ImageFont.truetype(name, size)
        except OSError:
            pass
    return ImageFont.load_default()


class Sheet:
    """The picture, drawn in squares of the world."""

    def __init__(self, w, h):
        self.size = w, h
        self.k = SCALE * SS
        self.img = Image.new("RGB", (w * self.k, h * self.k), PAPER)
        self.d = ImageDraw.Draw(self.img)

    def box(self, x, y, w, h, fill):
        self.d.rectangle([x * self.k, y * self.k, (x + w) * self.k - 1, (y + h) * self.k - 1], fill=fill)

    def text(self, text, x, y, height, ink=INK, align="centre", most=None, width=0.62):
        """In the letters painted on the walls. (x, y): the middle of the line, or its left end. A long text is
        squeezed a little to be at most so wide, and gets smaller"""
        wide = T.text_width(text, width * height, 0.2 * height)
        if most and wide * SQUEEZE > most:
            height *= most / (wide * SQUEEZE)
        w, gap, stroke = width * height, 0.2 * height, 0.17 * height
        wide = T.text_width(text, w, gap)
        if most and wide > most:
            w, gap, wide = w * most / wide, gap * most / wide, most
        x, y = x - (wide / 2 if align == "centre" else 0), y + height / 2
        for ch in text:
            cw = w * T.WIDTHS.get(ch, 1)
            for points in T.GLYPHS[ch]:
                self.d.line([((x + stroke / 2 + px * (cw - stroke) / 4) * self.k,
                              (y - stroke / 2 - py * (height - stroke) / 6) * self.k) for px, py in points],
                            fill=ink, width=max(1, round(stroke * self.k)), joint="curve")
            x += cw + gap

    def picture(self):
        return self.img.resize((self.size[0] * SCALE, self.size[1] * SCALE), Image.LANCZOS)


def draw(plan):
    """The block as the in-game map shows it, with a legend beside it. -> a picture from square 0, 0 on"""
    x0, y0 = plan.origin
    right = x0 + plan.extent + MARGIN
    s = Sheet(right + LEGEND, y0 + plan.extent + MARGIN)
    s.box(x0 - MARGIN, y0 - MARGIN, plan.extent + 2 * MARGIN, plan.extent + 2 * MARGIN, OPEN)
    for x, y, w, h, _, value in W.rectangles(plan):
        s.box(x, y, w, h, COLOURS[value])
    for i, j in plan.crossings:
        x, y = plan.crossing_at(i, j)
        s.box(x, y, KB.CROSS, KB.CROSS, tuple(round(0.86 * c) for c in COLOURS["Residential"]))
        for k, line in enumerate(plan.hall(i, j) if plan.endless else ()):
            s.text(line, x + KB.CROSS / 2, y + KB.CROSS / 2 - 3 + 6 * k, 4.6, INK, most=KB.CROSS - 1.5)
    dark = {w for ij in (*plan.factories, *plan.plants) for w in KB.court_wings(*ij)}
    for w in () if plan.endless else KB.wing_list(plan.courts):
        x, y = plan.wing_at(w)
        ink = PALE if w in dark else INK
        if w[2]:
            for k, line in enumerate(plan.name(w)):
                s.text(line, x + KB.CROSS / 2, y + KB.WING_L / 2 - 3.2 + 6.4 * k, 4.4, ink, most=KB.CROSS - 2)
        else:
            s.text("-".join(plan.name(w)), x + KB.WING_L / 2, y + KB.CROSS / 2, 5.4, ink)
    for place, on, w in W.places(plan):
        x, y = plan.wing_at(w)                          # beside the wing, in the courtyard next to it
        text = W.title(place, on)
        if w[2]:
            s.text(text, x + KB.CROSS + 3, y + KB.WING_L / 2, 7, align="left", most=KB.WING_L - 6)
        else:
            s.text(text, x + KB.WING_L / 2, y + KB.CROSS + 8, 7, most=KB.WING_L - 6)
    for ij, kind in (*plan.factories.items(), *dict.fromkeys(plan.farms, "farm").items()):
        x, y = (v + KB.CROSS + KB.WING_L / 2 for v in plan.crossing_at(*ij))
        dark = W.KINDS.get(kind) == "Industrial"
        lines = T.WAYS_TO[kind].split()
        for k, line in enumerate(lines):
            s.text(line, x, y + (k - (len(lines) - 1) / 2) * 14 + (14 if kind == "farm" else 0), 9, PALE if dark else INK,
                   most=KB.WING_L - 6)
    for x, y in (plan.court_at(*ij) for ij in plan.plants):
        s.text(T.WAYS_TO["plant"], x + 17.5, y + 20, 11, PALE)
    if plan.courts > 3:
        legend(s, right + 24, y0 - MARGIN + 30, plan)
    return s.picture()


def legend(s, x, y, plan):
    from_, to = (" ".join(plan.hall(k, k)) for k in (1, plan.courts - 1)) if plan.endless else (
        "-".join(plan.name(w)) for w in ((0, 0, False), (plan.courts - 1, plan.courts, False)))
    s.text("ЖИЛОЙ МАССИВ", x, y + 14, 28, align="left")
    s.text("ХРУЩ", x, y + 72, 58, RED, align="left", width=0.8)
    font = _font(21 * s.k)

    def small(text, y):
        s.d.text((x * s.k, y * s.k), text, fill=INK, font=font, anchor="ls")
    small("the middle of a block without end" if plan.endless else
          f"{plan.courts} x {plan.courts} courtyards, {plan.floors} floors", y + 142)
    small("here stair halls from" if plan.endless else "wings named from", y + 178)
    s.text(from_, x + 205, y + 171, 17, align="left")
    small("to", y + 206)
    s.text(to, x + 205, y + 199, 17, align="left")
    y += 260
    for value, name, english in ROWS:
        s.box(x, y, 50, 50, COLOURS[value])
        s.text(name, x + 66, y + 13, 22, align="left", most=LEGEND - 24 - 66 - 16)
        s.d.text(((x + 66) * s.k, (y + 48) * s.k), english, fill=INK, font=font, anchor="ls")
        y += 80


def pyramid(picture, squares, path):
    """squares: (width, height) of the world that the picture shows"""
    levels = [picture.convert("RGBA")]
    while max(levels[-1].size) > 2 * TILE:
        w, h = levels[-1].size
        levels.append(levels[-1].resize(((w + 1) // 2, (h + 1) // 2), Image.BOX))
    with zipfile.ZipFile(path, "w", zipfile.ZIP_STORED) as z:
        z.writestr("pyramid.txt", "VERSION=1\nbounds=0 0 %d %d\nimageSize=%d %d\nminFilter=linear\nmagFilter=linear"
                   % (*squares, *picture.size))
        for k, img in enumerate(levels):
            z.writestr(zipfile.ZipInfo(f"{k}/"), b"")
            for ty in range(-(-img.height // TILE)):
                for tx in range(-(-img.width // TILE)):
                    tile = Image.new("RGBA", (TILE, TILE), (0, 0, 0, 0))
                    tile.paste(img.crop((TILE * tx, TILE * ty, min(TILE * (tx + 1), img.width),
                                         min(TILE * (ty + 1), img.height))))
                    data = io.BytesIO()
                    tile.save(data, "PNG")
                    z.writestr(f"{k}/tile{tx}x{ty}.png", data.getvalue())


def write(plan, folder):
    """-> width and height of the world that the picture covers, in squares"""
    picture = draw(plan)
    size = picture.width // SCALE, picture.height // SCALE
    pyramid(picture, size, os.path.join(folder, "spawnSelectImagePyramid.zip"))
    return size


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    ap = argparse.ArgumentParser()
    ap.add_argument("--courts", type=int, default=KB.COURTS)
    ap.add_argument("--seed", default="khrusch")
    ap.add_argument("--out", default=os.path.join(here, "..", "Previews", "map_places.png"))
    a = ap.parse_args()
    draw(KB.standard(a.courts, seed=a.seed)).save(a.out)


if __name__ == "__main__":
    main()
