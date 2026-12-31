"""Workstations for the sewing factory and for tailors. Each model occupies one square."""
import tile_models as models

DARK_WOOD = (78, 43, 27)
STEEL = (84, 99, 94)
BLACK = (42, 45, 43)
ENAMEL = (182, 194, 166)
CLOTH = (77, 111, 138)


def sewing_machine():
    m = models.Model("sewing machine")
    m.shadow(.07, .18, .93, .83)
    for x in (.12, .84):
        for y in (.27, .68):
            m.box(x, y, 0, x + .045, y + .045, 55, STEEL)
        m.box(x, .18, 0, x + .05, .8, 3, STEEL)
    m.box(.13, .31, 9, .87, .36, 15, STEEL)
    m.box(.36, .51, 3, .59, .72, 7, BLACK)
    m.box(.03, .17, 54, .97, .82, 58, DARK_WOOD)

    # Fabric under the presser foot, hanging over the front edge.
    m.box(.17, .29, 58, .42, .83, 59, CLOTH)
    m.box(.17, .82, 32, .42, .84, 59, CLOTH)
    m.box(.57, .39, 58, .73, .61, 80, ENAMEL)
    m.box(.24, .4, 75, .74, .58, 84, ENAMEL)
    m.box(.21, .39, 70, .34, .6, 85, ENAMEL)
    m.rod((.28, .54, 59), (.28, .54, 71), 1.2, BLACK)
    m.rod((.73, .49, 78), (.8, .49, 78), 9, BLACK, n=16)
    m.disc((.81, .49, 78), 6, models.GREY, plane="east")
    m.rod((.63, .5, 84), (.63, .5, 94), 3.5, models.RED)
    return m


def ironing_board():
    m = models.Model("ironing board")
    m.shadow(.1, .3, .9, .72)
    for y in (.36, .64):
        for x in (.14, .86):
            m.rod((x, y, 1), (1 - x, y, 61), 2, STEEL)
    m.box(.04, .28, 59, .96, .72, 63, models.GREY, models.PAPER)
    m.box(.2, .27, 63, .45, .73, 64, CLOTH)
    m.box(.2, .72, 38, .45, .74, 64, CLOTH)
    m.box(.58, .4, 63, .85, .59, 66, BLACK)
    m.box(.63, .41, 66, .85, .58, 72, STEEL)
    for x in (.68, .82):
        m.rod((x, .5, 71), (x, .5, 78), 1.7, BLACK)
    m.rod((.68, .5, 78), (.82, .5, 78), 2.4, BLACK)
    return m


TILESET = "khrusch_sewing_01"
MODELS = sewing_machine, ironing_board
SIDES = "NWSE"                                  # each model stands with its back to one of them, in this order


def index(model, side):
    """The number of a model's tile in the tileset."""
    return SIDES.index(side) * len(MODELS) + MODELS.index(model)


def build(sheets):
    depths = {}
    ts = sheets.tileset(TILESET, 40, len(MODELS) * len(SIDES), lambda i: depths[i])
    for side, facing in zip(SIDES, "SENW"):
        for make in MODELS:
            model, i = make(), index(make, side)
            image, depths[i] = models.paint(model, side)[0, 0]
            sheets.put(ts, i, image, dict(models.SOLID, CustomName=model.name.title(), Facing=facing))
