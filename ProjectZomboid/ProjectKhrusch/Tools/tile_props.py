"""Small fixtures of our own."""
from PIL import Image, ImageDraw, ImageFilter

import tilepack as T
from tile_base import WALL_PLANES

LAMP_FACINGS = ("W", "N", "E", "S")


def emergency_lamp(facing, ss=4):
    """A small steel box high on the wall with a glowing red lens."""
    (ox, oy), (ax, ay), (nx, ny) = WALL_PLANES[facing]
    s0, s1, t0, t1, depth = 22, 42, 150, 160, 5

    def p(s, t, out=0.0):
        return ((ox + ax * s + nx * out) * ss, (oy + ay * s - t + ny * out) * ss)

    size = (T.FRAME_W * ss, T.FRAME_H * ss)
    glow = Image.new("RGBA", size, (0, 0, 0, 0))
    gx, gy = p((s0 + s1) / 2, (t0 + t1) / 2)
    ImageDraw.Draw(glow).ellipse((gx - 22 * ss, gy - 14 * ss, gx + 22 * ss, gy + 14 * ss),
                                 fill=(255, 40, 30, 70))
    glow = glow.filter(ImageFilter.GaussianBlur(7 * ss))
    img = Image.new("RGBA", size, (0, 0, 0, 0))
    img.alpha_composite(glow)
    d = ImageDraw.Draw(img)
    end = s0 if facing in ("W", "E", "S") else s1          # the end that faces the camera
    d.polygon([p(end, t0), p(end, t0, depth), p(end, t1, depth), p(end, t1)],
              fill=(120, 120, 118, 255))                      # side
    d.polygon([p(s0, t1), p(s1, t1), p(s1, t1, depth), p(s0, t1, depth)],
              fill=(196, 196, 190, 255))                      # top
    d.polygon([p(s0, t0, depth), p(s1, t0, depth), p(s1, t1, depth), p(s0, t1, depth)],
              fill=(150, 150, 146, 255))                      # front frame
    d.polygon([p(s0 + 2.5, t0 + 2, depth), p(s1 - 2.5, t0 + 2, depth),
               p(s1 - 2.5, t1 - 2, depth), p(s0 + 2.5, t1 - 2, depth)],
              fill=(185, 28, 22, 255))                        # lens
    d.polygon([p(s0 + 7, t0 + 3.5, depth), p(s1 - 7, t0 + 3.5, depth),
               p(s1 - 7, t1 - 3.5, depth), p(s0 + 7, t1 - 3.5, depth)],
              fill=(255, 105, 80, 255))                       # bright core
    return img.resize((T.FRAME_W, T.FRAME_H), Image.LANCZOS)


def lamp_props(facing):
    return {"CustomName": "Emergency Light", "GroupName": "Red", "Facing": facing,
            "IsHigh": "", "MoveType": "WallObject", "attached" + facing: ""}
