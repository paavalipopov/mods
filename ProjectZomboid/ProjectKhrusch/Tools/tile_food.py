"""Equipment for the dairy, meat and prepared food lines."""
import tile_models as M
from tile_power import Big
from tile_bakery import STEEL, RIM, IRON, PAINT, CREAM, DARK, RUST, DOUGH, trolley

SET = "khrusch_food_01"
BLUE = (54, 110, 151)
MEAT = (161, 65, 59)


def tank(m):
    m.shadow(.1, .1, 1.9, 1.9)
    for x in (.55, 1.45):
        for y in (.55, 1.45):
            m.box(x-.06, y-.06, 0, x+.06, y+.06, 36, IRON)
    m.lathe(1, 1, [(18,.2), (31,.75), (37,.76), (98,.76), (103,.76),
                   (133,.76), (139,.76), (151,.29), (151,0)],
            lambda z, k: BLUE if 98<z<103 else IRON if 31<z<37 or 133<z<139 else RIM if 37<z<133 else STEEL, back=True)
    m.cyl((1,1,151), (1,1,157), 24, IRON, ends=RIM)
    m.pipe([(.86,1,157), (.86,1,163), (1.14,1,163), (1.14,1,157)], 2, IRON)
    m.pipe([(1,1,21), (1,1,14), (1,1.87,14), (1,1.87,48)], 5, STEEL)
    m.wheel(1,1.94,44)
    m.gauge(1,1.79,85,11)


def bench(m, kind):
    m.shadow(.03,.08,.97,.91)
    for x in (.09,.91):
        for y in (.15,.85):
            m.box(x-.03,y-.03,0,x+.03,y+.03,56,IRON)
    m.box(.01,.06,55,.99,.94,61,STEEL,RIM)
    if kind == "cut":
        m.box(.05,.13,61,.94,.87,68,(154,108,68),DOUGH)
        for x in (.28,.54):
            m.cyl((x,.56,68),(x,.56,75),15,CREAM,ends=MEAT)
        m.box(.64,.36,68,.83,.39,79,STEEL)
        m.box(.81,.35,75,.98,.4,80,DARK)
    elif kind == "mill":
        m.box(.12,.14,61,.88,.57,89,PAINT)
        m.cyl((.5,.45,79),(.5,.86,79),12,IRON,ends=STEEL)
        m.lathe(.5,.36,[(89,.1),(103,.1),(117,.32),(119,.32),(119,0)],
                lambda z,k: DARK if z==119 else STEEL, back=True)
        m.box(.22,.59,61,.78,.93,65,IRON,RIM)
    elif kind == "press":
        m.cyl((.42,.39,61),(.42,.39,114),22,STEEL,ends=PAINT)
        m.pipe([(.42,.39,114),(.42,.39,124),(.88,.39,124)],3,IRON)
        m.pipe([(.42,.58,72),(.42,.93,72)],4,RIM)
        m.wheel(.42,.67,101)
    elif kind == "milk":
        for x in (.16,.39,.62,.85):
            for y in (.25,.5,.75):
                m.lathe(x,y,[(61,.085),(77,.085),(81,.05),(86,.05),(88,.06),(88,0)],
                        lambda z,k: RIM if z < 86 else BLUE, n=10, back=True)
    else:
        for y in (.29,.7):
            m.box(.07,y-.18,61,.93,y+.18,64,IRON,STEEL)
            for i in range(6):
                m.cyl((.16+i*.135,y,64),(.16+i*.135,y,68),5,DOUGH,n=8)


def rack(m, cheese=False):
    trolley(m)
    for x in (.1,.9):
        for y in (.14,.86):
            m.box(x-.022,y-.022,10,x+.022,y+.022,134,IRON)
    if cheese:
        for z in (20,49,78,107):
            m.box(.02,.08,z,.98,.92,z+3,STEEL)
            for x in (.29,.71):
                m.cyl((x,.5,z+3),(x,.5,z+17),18,(203,139,55),ends=(235,184,81))
    else:
        for y in (.14,.86):
            m.box(.08,y-.025,130,.92,y+.025,135,STEEL)
            for i in range(5):
                x = .17+i*.165
                m.rod((x,y,40),(x,y,132),1,CREAM)
                for z in (39,67,95):
                    m.lathe(x,y,[(z,.02),(z+4,.064),(z+21,.064),(z+26,.02)],
                            lambda a,k: RUST if i%2 else (124,49,40), n=10, back=True)


def kiln(m):
    m.shadow(.02,.02,.98,.98)
    m.box(.04,.04,0,.96,.89,145,IRON)
    m.box(.1,.89,27,.9,.93,137,RUST)
    m.box(.73,.93,64,.79,.99,91,DARK)
    m.gauge(.5,.94,113)
    m.cyl((.5,.32,145),(.5,.32,186),14,STEEL)
    for z in (7,13,19):
        m.box(.21,.89,z,.79,.91,z+2,DARK)


def lift(m):
    m.box(0,.03,0,2,.75,185,IRON)
    for x in (.1,1.01):
        m.box(x,.75,0,x+.89,.79,166,STEEL)
        for i in range(6):
            m.box(x+.07+i*.14,.79,0,x+.09+i*.14,.81,166,IRON)
    for i in range(12):
        x = .1+i*.15
        m.face([(x,.76,170),(x+.07,.76,170),(x+.15,.76,181),(x+.08,.76,181)],DOUGH)
    m.box(1.88,.81,66,1.99,.86,91,DARK)
    m.disc((1.94,.87,83),3,RUST,"south")


PIECES = [
    ("Dairy vat", tank, 2, 2), ("Freight doors", lift, 2, 1),
    ("Smoking chamber", kiln, 1, 1), ("Sausage rack", rack, 1, 1),
    ("Cheese rack", lambda m: rack(m, True), 1, 1),
    ("Cutting block", lambda m: bench(m,"cut"), 1, 1),
    ("Mincer", lambda m: bench(m,"mill"), 1, 1),
    ("Sausage press", lambda m: bench(m,"press"), 1, 1),
    ("Milk bottles", lambda m: bench(m,"milk"), 1, 1),
    ("Pelmeni trays", lambda m: bench(m,"trays"), 1, 1),
]


def pieces():
    first = 0
    for name, make, w, h in PIECES:
        yield first, name, make, w, h
        first += w*h


def build(sheets):
    depths = {}
    count = sum(w*h for _, _, w, h in PIECES)
    ts = sheets.tileset(SET, 56, count, lambda i: depths[i])
    for first, name, make, w, h in pieces():
        model = Big(name, w, h, stains=.05)
        make(model)
        tiles = M.paint(model, "N")
        for y in range(h):
            for x in range(w):
                i = first + y*w + x
                image, depths[i] = tiles[x, y]
                sheets.put(ts, i, image, dict(M.SOLID, CustomName=name, Facing="S"))
