"""Puts pictures that tests took in the game (LAB.shot) on one sheet, three in a row, with their names.

python3 sheet.py FOLDER OUT.jpg NAME...

FOLDER: the game's folder with the screenshots. NAME: as in LAB.shot, such as p_deck, or g_01-12 for g_01 to g_12."""
import os
import re
import sys

from PIL import Image, ImageDraw

W, H, COLUMNS = 640, 360, 3


def names(args):
    for a in args:
        m = re.fullmatch(r"(.*?)(\d+)-(\d+)", a)
        if m:
            yield from (f"{m[1]}{n:0{len(m[2])}d}" for n in range(int(m[2]), int(m[3]) + 1))
        else:
            yield a


def main(folder, out, *args):
    found = []
    for name in names(args):
        path = os.path.join(folder, f"khrusch_{name}.png")
        if os.path.exists(path):
            found.append((name, Image.open(path).convert("RGB").resize((W, H), Image.LANCZOS)))
    sheet = Image.new("RGB", (W * COLUMNS, H * -(-len(found) // COLUMNS)))
    for k, (name, picture) in enumerate(found):
        ImageDraw.Draw(picture).text((W // 2 - 20, 4), name, fill=(255, 255, 0))
        sheet.paste(picture, (W * (k % COLUMNS), H * (k // COLUMNS)))
    sheet.save(out, quality=85)
    print(f"{len(found)} pictures, {sheet.width} x {sheet.height}")


if __name__ == "__main__":
    main(*sys.argv[1:])
