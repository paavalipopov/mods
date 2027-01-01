"""Floors of a wing that are something other than flats, and wings that are one thing from the ground to
the roof: a clinic, a school, the police with civil defense.

Like a floor of flats, such a floor is 49 x 15 with a 3-wide corridor in the middle, in line with the gates
to the crossings, and rooms 6 deep on both sides. Rooms are as wide as one flat or several, so the outer
walls keep their rhythm of windows; khrusch_rooms.py furnishes them. Some floors are laid out in their own
way: the market and the gym are two floors high, and the cells stand in three tiers around a well.

A corridor's room is named "hall" where one can walk straight along its middle from crossing to crossing,
"hallway" where one can't. The hordes go by that, at the square (40, 7) of a wing; check_map.py checks it."""
import random

import kit
import kit_places as K
import khrusch_gen as G
import khrusch_rich
import khrusch_rooms as rooms
import switches
from khrusch_gen import CORRIDOR, FLAT_D, FLAT_W, Place, WING_D, WING_L
from tbx import Room

SOUTH = FLAT_D + CORRIDOR                       # 9: first row of the rooms on the south side
MIDDLE = FLAT_D + 1                             # 7: the row of the gates
RAIL = kit.RAILING_STEEL
STRAIGHT, DETOUR = "hall", "hallway"            # names of corridors with and without a straight way through

# The rooms of a floor from west to east: (kind, width in modules of 7). "lobby" is the way in from a
# courtyard, on the ground floor of a whole wing
FLOORS = {
    "kindergarten": dict(N=[("playroom", 2), ("naproom", 1), ("playroom", 2), ("naproom", 1), ("wc", 1)],
                         S=[("kidscloak", 1), ("kidsmusic", 2), ("kitchen", 1), ("doctor", 1), ("office", 1),
                            ("laundry", 1)]),
    "canteen": dict(N=[("dining", 5), ("wc", 1), ("staff", 1)],
                    S=[("kitchen", 2), ("coldstore", 1), ("drystore", 2), ("office", 1), ("cloak", 1)]),
    "library": dict(N=[("reading", 3), ("library", 2), ("reading", 2)],
                    S=[("library", 3), ("office", 1), ("library", 2), ("wc", 1)]),
    "baths": dict(N=[("changing", 2), ("showers", 2), ("steam", 1), ("barber", 1), ("office", 1)],
                  S=[("laundry", 2), ("changing", 2), ("showers", 2), ("steam", 1)]),
    "housing": dict(N=[("office", 2), ("archive", 2), ("office", 1), ("wc", 1), ("staff", 1)],
                    S=[("plumbers", 2), ("electricians", 2), ("workshop", 2), ("cleaner", 1)]),
    "club": dict(N=[("cinema", 4), ("bar", 1), ("wc", 1), ("chess", 1)],
                 S=[("billiards", 2), ("dance", 3), ("musicroom", 1), ("office", 1)]),
    "services": dict(N=[("barber", 2), ("tailor", 2), ("cobbler", 1), ("watches", 1), ("wc", 1)],
                     S=[("tvrepair", 2), ("photo", 1), ("laundry", 2), ("commission", 1), ("staff", 1)]),
    "post": dict(N=[("postoffice", 3), ("sorting", 2), ("office", 1), ("staff", 1)],
                 S=[("bank", 3), ("archive", 1), ("sorting", 2), ("wc", 1)]),
    "dormitory": dict(N=[("dorm", 1), ("dorm", 1), ("dorm", 1), ("dormkitchen", 1), ("dorm", 1),
                         ("dorm", 1), ("wc", 1)],
                      S=[("dorm", 1), ("dorm", 1), ("showers", 1), ("dorm", 1), ("dorm", 1), ("dorm", 1),
                         ("staff", 1)]),
    "rich": dict(own="rich", part=0),           # khrusch_rich.py
    "offices": dict(N=[("accounts", 2), ("cashdesk", 1), ("secretary", 1), ("director", 2), ("wc", 1)],
                    S=[("personnel", 1), ("typists", 2), ("meetings", 2), ("archive", 1), ("staff", 1)]),
    "bureau": dict(N=[("drawingoffice", 4), ("engineer", 1), ("copying", 1), ("wc", 1)],
                   S=[("computing", 3), ("drawings", 1), ("models", 2), ("staff", 1)]),
}

WINGS = {               # from the ground to the roof
    "hospital": [
        dict(N=[("emergency", 2), ("treatment", 1), ("lobby", 1), ("reception", 2), ("pharmacy", 1)],
             S=[("doctor", 1), ("dentist", 1), ("wc", 1), ("lobby", 1), ("morgue", 2), ("coldstore", 1)]),
        dict(N=[("laboratory", 2), ("doctor", 1), ("waiting", 1), ("xray", 2), ("wc", 1)],
             S=[("doctor", 1), ("doctor", 1), ("medstore", 1), ("treatment", 1), ("staff", 2),
                ("archive", 1)]),
        dict(N=[("ward", 1), ("ward", 1), ("ward", 1), ("nurses", 1), ("ward", 1), ("ward", 1), ("wc", 1)],
             S=[("ward", 1), ("ward", 1), ("medstore", 1), ("ward", 1), ("ward", 1), ("ward", 1),
                ("treatment", 1)]),
        dict(N=[("ward", 1), ("ward", 2), ("nurses", 1), ("ward", 1), ("ward", 1), ("wc", 1)],
             S=[("ward", 2), ("dining", 2), ("ward", 1), ("ward", 1), ("cleaner", 1)]),
        dict(N=[("surgery", 2), ("scrub", 1), ("nurses", 1), ("surgery", 2), ("scrub", 1)],
             S=[("ward", 1), ("medstore", 1), ("laboratory", 2), ("ward", 1), ("staff", 1), ("wc", 1)]),
        dict(N=[("office", 1), ("office", 2), ("archive", 1), ("doctor", 1), ("staff", 1), ("wc", 1)],
             S=[("dining", 3), ("kitchen", 1), ("drystore", 1), ("laundry", 2)]),
    ],
    "school": [
        dict(N=[("cloak", 2), ("wc", 1), ("lobby", 1)], S=[("kitchen", 1), ("dining", 2), ("lobby", 1)],
             end="gym", part=0),
        dict(N=[("class2", 2), ("class2", 2)], S=[("class2", 2), ("gymstore", 1), ("teachers", 1)],
             end="gym", part=1),
        dict(N=[("class", 2), ("class", 2), ("wc", 1), ("class", 2)],
             S=[("chemistry", 2), ("schoolstore", 1), ("library", 3), ("principal", 1)]),
        dict(N=[("class", 2), ("class", 2), ("wc", 1), ("class", 2)],
             S=[("musicroom", 2), ("art", 2), ("class2", 2), ("schoolstore", 1)]),
        dict(N=[("workshop", 3), ("schoolstore", 1), ("wc", 1), ("class", 2)],
             S=[("tailor", 2), ("class", 2), ("class", 2), ("doctor", 1)]),
        dict(N=[("teachers", 1), ("class", 2), ("wc", 1)], S=[("musicroom", 2), ("class", 2)],
             end="assembly", part=0),
    ],
    # The police: two floors of theirs, the district's civil defense post and its shelter, and the cells
    "police": [
        dict(N=[("duty", 2), ("interrogation", 1), ("lobby", 1), ("passports", 2), ("wc", 1)],
             S=[("evidence", 1), ("policeoffice", 2), ("lobby", 1), ("briefing", 2), ("policelockers", 1)]),
        dict(N=[("detective", 2), ("interrogation", 1), ("chief", 1), ("detective", 2), ("wc", 1)],
             S=[("armoury", 1), ("riotgear", 1), ("policearchive", 1), ("policeoffice", 2), ("redcorner", 1),
                ("belongings", 1)]),
        dict(N=[("command", 3), ("sirens", 1), ("radioroom", 1), ("medpost", 1), ("wc", 1)],
             S=[("cdclass", 3), ("dosimetry", 2), ("suits", 2)], title="defense"),
        dict(N=[("decon", 2), ("filters", 1), ("shelter", 2), ("waterstore", 1), ("wc", 1)],
             S=[("rations", 2), ("gasmasks", 2), ("generator", 1), ("rescue", 2)], title="defense"),
        dict(own="cells", part=0),
        dict(own="cells", part=1),
    ],
}
# The wings around a power plant (khrusch_power.py). In the north and in the west, the lobby in the middle leads
# into it on every floor: its doors are where khrusch_power.py expects them
WINGS.update({f"plant {side}": [dict(N=n, S=s, title="plant") for n, s in floors] for side, floors in {
    "north": [                                  # boilers: their workshops, the changing rooms, the canteen
        ([("machineshop", 3), ("lobby", 1), ("weldshop", 2), ("wc", 1)],
         [("compressors", 2), ("drystore", 1), ("lobby", 1), ("weldshop", 2), ("cleaner", 1)]),
        ([("workclothes", 3), ("showers", 2), ("laundry", 1), ("wc", 1)],
         [("workclothes", 2), ("showers", 1), ("lobby", 1), ("workclothes", 2), ("medpost", 1)]),
        ([("instruments", 3), ("laboratory", 2), ("office", 1), ("wc", 1)],
         [("office", 2), ("archive", 1), ("lobby", 1), ("instruments", 2), ("store", 1)]),
        ([("dining", 4), ("kitchen", 2), ("wc", 1)],
         [("staff", 2), ("coldstore", 1), ("lobby", 1), ("drystore", 2), ("cleaner", 1)]),
        ([("machineshop", 3), ("store", 2), ("office", 1), ("wc", 1)],
         [("pumproom", 3), ("lobby", 1), ("heaters", 3)]),
        ([("fanroom", 3), ("store", 2), ("staff", 1), ("wc", 1)],
         [("fanroom", 3), ("lobby", 1), ("store", 2), ("cleaner", 1)]),
    ],
    "west": [                                   # everything electrical
        ([("cablestore", 3), ("lobby", 1), ("electricians", 2), ("wc", 1)],
         [("switchroom", 3), ("lobby", 1), ("switchroom", 3)]),
        ([("batteryroom", 3), ("electricians", 2), ("staff", 1), ("wc", 1)],
         [("switchroom", 3), ("lobby", 1), ("switchroom", 3)]),
        ([("dispatcher", 2), ("engineer", 1), ("office", 2), ("archive", 1), ("wc", 1)],
         [("relayroom", 3), ("lobby", 1), ("relayroom", 3)]),
        ([("instruments", 3), ("electricians", 2), ("office", 1), ("wc", 1)],
         [("batteryroom", 3), ("lobby", 1), ("switchroom", 3)]),
        ([("machineshop", 3), ("store", 2), ("staff", 1), ("wc", 1)],
         [("cablestore", 3), ("lobby", 1), ("store", 3)]),
        ([("fanroom", 3), ("electricians", 2), ("cleaner", 1), ("wc", 1)],
         [("store", 3), ("lobby", 1), ("fanroom", 3)]),
    ],
    "east": [                                   # coal, and water for the boilers
        ([("chemfilters", 3), ("lobby", 1), ("pumproom", 2), ("wc", 1)],
         [("reagents", 3), ("lobby", 1), ("chemfilters", 3)]),
        ([("laboratory", 3), ("office", 1), ("laboratory", 2), ("wc", 1)],
         [("chemfilters", 3), ("pumproom", 2), ("reagents", 2)]),
        ([("heaters", 3), ("pumproom", 3), ("wc", 1)], [("heaters", 3), ("store", 2), ("staff", 2)]),
        ([("machineshop", 3), ("weldshop", 2), ("staff", 1), ("wc", 1)], [("store", 3), ("machineshop", 3), ("cleaner", 1)]),
        ([("workclothes", 3), ("showers", 2), ("staff", 1), ("wc", 1)], [("dining", 3), ("kitchen", 2), ("drystore", 2)]),
        ([("fanroom", 3), ("store", 3), ("wc", 1)], [("store", 3), ("archive", 2), ("staff", 1), ("cleaner", 1)]),
    ],
    "south": [                                  # the administration, evening classes, rooms for workers from afar
        ([("policeoffice", 2), ("cloak", 1), ("lobby", 1), ("personnel", 2), ("wc", 1)],
         [("medpost", 2), ("doctor", 1), ("lobby", 1), ("cashdesk", 1), ("accounts", 2)]),
        ([("meetings", 3), ("secretary", 1), ("engineer", 2), ("wc", 1)],
         [("accounts", 2), ("personnel", 1), ("typists", 2), ("office", 2)]),
        ([("drawingoffice", 4), ("engineer", 1), ("copying", 1), ("wc", 1)],
         [("office", 2), ("archive", 2), ("office", 2), ("staff", 1)]),
        ([("cdclass", 2), ("class", 2), ("class", 2), ("wc", 1)], [("library", 2), ("class", 2), ("cdclass", 2), ("staff", 1)]),
        ([("dining", 4), ("kitchen", 2), ("wc", 1)], [("chess", 1), ("billiards", 2), ("dance", 3), ("cleaner", 1)]),
        ([("dorm", 1), ("dorm", 1), ("dorm", 1), ("dormkitchen", 1), ("dorm", 1), ("dorm", 1), ("wc", 1)],
         [("dorm", 1), ("dorm", 1), ("showers", 1), ("dorm", 1), ("dorm", 1), ("dorm", 1), ("staff", 1)]),
    ],
}.items()})
TIERS = sum(spec.get("own") == "cells" for spec in WINGS["police"])
DEFENSE = [spec.get("title") for spec in WINGS["police"]].index("defense")     # where the post is
MARKET = [dict(own="market", part=0), dict(own="market", part=1)]
PAINT_OF = {"kindergarten": "ochre", "canteen": "ochre", "library": "brown", "baths": "sky",
            "housing": "slate", "club": "brown", "services": "ochre", "post": "sky", "dormitory": "brown",
            "hospital": "mint", "school": "sky", "police": "slate", "market": "ochre", "rich": "brown",
            "offices": "brown", "bureau": "sky", "pool": "sky", "water": "mint", "radio": "slate", "printing": "brown", **{place: "slate" for place in WINGS if place.startswith("plant")}}
# What is painted beside a room's door, where that isn't its kind; None: nothing. Pavel wants few words on the walls:
# in one corridor each only once and two at the most, and only those that somebody would look for. Shops all have theirs
PLATE_OF = {"director": "principal", **dict.fromkeys((
    "library", "archive", "store", "cloak", "changing", "workclothes", "decon", "laundry", "machineshop", "workshop",
    "weldshop", "fanroom", "filters", "radioroom", "detective", "emergency", "laboratory", "typists", "meetings",
    "drawingoffice", "copying", "postoffice", "instruments", "pumproom", "heaters"))}
MOST_PLATES = 2
SHOPPING = ("title market", "title services")   # every shop and workshop has its name


def stories(place, floors):
    """What the floors of a place are, from the lowest up."""
    if place in WINGS:
        return WINGS[place][:floors]
    return MARKET if place == "market" else [FLOORS[place]]


class Story:
    """One floor of a place being drawn: where it is, its paint, and what is written on its walls."""

    def __init__(self, f, level, x0, y0, vertical, place, part, seed, name, code, title):
        self.p = Place(f, x0, y0, WING_L, WING_D, swap=vertical)
        self.level, self.code = level, code             # the wing's name on its walls, or None
        self.steel = title == "plant"                   # steel windows and doors
        self.name = f"{name} {level}"
        self.title = f"title {title}"
        self.paint = kit.PLACE_PAINTS[PAINT_OF[place]]
        self.rng = random.Random(f"{seed}/{place}/{part}")
        # Ground-floor windows have grilles
        self.bars = self.rng.choice(["left", "right"]) if level == 0 else None

    def room(self, name, internal, colour, floor, wall=None):
        return Room(f"{name} {self.name}", internal, colour, wall or self.paint, floor)


# ---------------------------------------------------------------------------------------
# Walls, windows, railings
# ---------------------------------------------------------------------------------------
def door_column(w):
    """Where a room's door is: beside where a flat's would be, in its middle module."""
    return FLAT_W * ((w // FLAT_W - 1) // 2) + 2


def windows(p, lx, w, side, bars=None, skip=(), steel=False, small=False, curtains=None):
    """The windows of a floor of flats: per module a wide one and a narrow one, mirrored in turns. steel: two
    pairs of a factory's windows instead. small: two narrow ones, over the stalls of a washroom. curtains: "open" or
    "closed"."""
    y = 0 if side == "N" else WING_D - 1
    for m in range(lx // FLAT_W, (lx + w) // FLAT_W):
        if m in skip:
            continue
        if small and not steel:
            for k in (3, 5):
                G.narrow_window(p, FLAT_W * m + k, y, side, bars)
            continue
        if steel:
            for k in (1, 2, 4, 5):
                p.window(FLAT_W * m + k, y, side, tile=kit.WINDOW_METAL, curtains=None)
            continue
        wide, narrow = (1, 5) if m % 2 == 0 else (4, 1)
        found = G.wide_window(p, FLAT_W * m + wide, y, side, bars)
        found.append(G.narrow_window(p, FLAT_W * m + narrow, y, side, bars))
        for half, o in zip("ABC", found):
            o.curtains = kit.CURTAINS_OURS[half, curtains] if curtains else None


def edge_wall(p, lx, ly, side, entry):
    """Put a wall, a railing or nothing ({}) on one side of a square. entry: exterior= and interior="""
    x, y, d = p.edge(lx, ly, side)
    p.f.wall(x, y, "W" if d == "N" else "N", 1, **entry)


def fence(p, holes, steps=()):
    """Railings around open squares. steps: (x, y, side) edges where one steps off a flight."""
    for x, y in sorted(holes):
        for side, (dx, dy) in (("N", (0, -1)), ("S", (0, 1)), ("W", (-1, 0)), ("E", (1, 0))):
            if (x + dx, y + dy) not in holes:
                edge_wall(p, x, y, side, {} if (x, y, side) in steps else RAIL.walls)


def flight(p, lx, ly):
    """A flight of stairs that climbs local west over (lx + 1 .. lx + 3, ly) and lands on (lx, ly) one
    floor up, with a railing on both sides."""
    d = p.side("W")
    x, y = p.sq(lx, ly)
    p.f.stairs(x, y, d)
    for off in (0, 1):
        if d == "N":
            p.f.furniture(RAIL.slope, "W", x + off, y + 1)
        else:
            p.f.furniture(RAIL.slope_w, "N", x + 1, y + off)


def open_space(wall=None):
    """The open space over a floor: no floor, and walls only where the outer ones are. Vanilla names
    such rooms "empty"."""
    return Room("Open to below", "empty", (40, 40, 60), wall, None)


# ---------------------------------------------------------------------------------------
# Rooms along a corridor
# ---------------------------------------------------------------------------------------
def room(s, kind, lx, w, side, tag, depth=FLAT_D, shop=None):
    """One room on the north or south side of the wing, from column lx on. shop: columns where it has
    no shop window; None if it isn't a shop."""
    p, y = s.p, 0 if side == "N" else WING_D - depth
    p.fill(rooms.make(kind, tag, s.paint), lx, y, w, depth)
    x, y0, _, _ = p.rect(lx, y, w, depth)
    q = Place(p.f, x, y0, w, depth, swap=p.sw)
    d, inner = door_column(w), depth - 1 if side == "N" else 0
    way_out = kind == "lobby"
    doors = [(d, inner, OPPOSITE[side])]
    glass = way_out or shop is not None
    leaf = kit.DOOR_SECTION if s.steel else kit.DOOR_YARD
    q.door(*doors[0], tile=leaf if glass else kit.DOOR_SERVICE, frame=kit.FRAME_DARK)
    if way_out:                                 # straight across, to the courtyard
        out = (d, depth - 1 - inner, side)
        doors.append(out)
        q.door(*out, tile=leaf, frame=kit.FRAME_DARK)
        step = q.outside(*out)
        if step:
            q.f.furniture(kit.FOOT_GRATE, q.side(side), *step)
    if shop is not None and side == "N":
        for k in range(w):
            if k % FLAT_W in (0, 5, 6) and lx + k not in shop:
                q.window(k, inner, "S", tile=kit.WINDOW_METAL, curtains=None)
    windows(p, lx, w, side, s.bars, [(lx + d) // FLAT_W] if way_out else (), s.steel, small=kind == "wc")
    rooms.furnish(kind, q, w, depth, doors, s.rng)
    if way_out:
        q.furniture(kit.EMERGENCY_LAMP, "W", 0, depth - 1)
    switches.place_in(q, 0, 0, w, depth, doors[0][:2])


OPPOSITE = G.OPPOSITE


def rows(s, spec, **kw):
    for side in "NS":
        x = 0
        for k, (kind, modules) in enumerate(spec[side]):
            room(s, kind, x, FLAT_W * modules, side, f"{s.name}{side}{k + 1}", **kw)
            x += FLAT_W * modules


# Where the duty roster hangs. Who reads it learns something (ProjectKhrusch_Stairs.lua)
ROSTERS = ("title police", "title housing")
NAMES_AT = {0, 1, WING_L - 2, WING_L - 1}       # where a corridor's name is


def corridor_things(s, spec, y, length=WING_L):
    """What is on the wall of a corridor or an aisle that we see, its north one, on row y: plates beside doors, lamps and
    the line that feeds them, light switches, the way to the crossings. What the place is called is painted outside, in
    the stair halls (khrusch_gen.GATE_SIGNS)."""
    p, taken = s.p, set(NAMES_AT)
    x, said = 0, set()
    for kind, modules in spec["N"]:
        plate = kind if s.title in SHOPPING else PLATE_OF.get(kind, kind)
        if plate == "dining" and s.title == "title canteen":
            plate = None                        # that is what the gate says
        at = x + door_column(FLAT_W * modules) + 1
        if (plate in kit.SIGNS and plate not in said and not {at, at + 1} & taken
                and (len(said) < MOST_PLATES or s.title in SHOPPING)):
            p.furniture(kit.SIGNS[plate], "N", at, y)
            taken |= {at, at + 1}
            said.add(plate)
        x += FLAT_W * modules
    if spec.get("end"):                         # the way into the hall at the end
        p.furniture(kit.SIGNS[spec["end"]], "N", length - 2, y)
        taken |= {length - 2, length - 1}

    def free(x):
        return 0 <= x < length and x not in taken and p.edge(x, y, "N") not in p.f.openings

    def hang(name, wide, spots):
        at = next((x for x in spots if all(free(x + k) for k in range(wide))), None)
        if at is not None:
            p.furniture(kit.POSTERS[name], "N", at, y)
            taken.update(range(at, at + wide))
    if s.title in ROSTERS:
        hang("roster", 2, (10, 24, 31, 38))
    if s.title in ("title school", "title kindergarten"):       # what the children drew, and notices
        for item, spots in ((K.KID_DRAWINGS, (9, 23, 37)), (K.PINBOARD, (13, 27, 41)), (K.KID_DRAWINGS, (34, 16, 30))):
            wide = len(item.entries.get(p.side("N"), ()))
            at = next((x for x in spots if wide and all(free(x + k) for k in range(wide))), None)
            if at is not None:
                p.furniture(item, "N", at, y)
                taken.update(range(at, at + wide))
    if s.title == "title defense":
        hang("poster gas mask", 1, (12, 26, 36))
        hang("poster shelter", 1, (30, 38, 45))
    lamps = set()
    for x in range(6, length, FLAT_W):
        at = next((a for a in (x, x + 1, x - 1, x + 2) if free(a)), None)
        if at is not None:
            lamps.add(at)
            p.furniture(kit.EMERGENCY_LAMP, "N", at, y)
    for x in range(length):
        p.furniture(kit.STEELWORK["conduit to a lamp" if x in lamps else "conduit"], "N", x, y)
    for x in (1, 15, 33, 46):                   # switches: on a bare square, or beside the name at the end
        near = [a for a in (x, x + 1, x - 1, x + 2, x - 2, x + 3, x - 3, x + 4, x - 4)
                if free(a) and a not in lamps and a < length - 1]
        if near or (x in NAMES_AT and p.edge(x, y, "N") not in p.f.openings):
            p.furniture(kit.LIGHT_SWITCH, "N", near[0] if near and x not in NAMES_AT else x, y)
    if s.code:
        if length == WING_L:
            G.corridor_names(p, y, s.code, s.level)
        else:                                   # the corridor has one end
            G.corridor_name(p, y, s.code, s.level, 0)


def ordinary(s, spec):
    """A corridor with rooms on both sides, up to the hall at its end if it has one."""
    p, length = s.p, FLAT_W * sum(m for _, m in spec["N"])
    way = DETOUR if spec.get("end") == "gym" else STRAIGHT
    p.fill(s.room("Corridor", way, (120, 190, 170), kit.F_PUBLIC), 0, FLAT_D, length, CORRIDOR)
    rows(s, spec)
    corridor_things(s, spec, FLAT_D, length)
    for x in range(4, length, FLAT_W):
        p.furniture(kit.EMERGENCY_LAMP, "S", x, SOUTH - 1)
    if "end" in spec:
        OWN[spec["end"]](s, spec["part"], length)


# ---------------------------------------------------------------------------------------
# Market: an aisle two floors high between two rows of shops, with kiosks in it; upstairs more shops
# along galleries, a bridge between them, and two flights of stairs down to the aisle
# ---------------------------------------------------------------------------------------
ANCHORS = {0: "grocery", 1: "clothes"}          # two modules wide, at the west end
SHOPS = {0: ["bakery", "butcher", "produce", "household", "tools", "pharmacy", "electronics", "shoes",
             "tobacco", "books", "produce", "store", "household"],
         1: ["books", "toys", "music", "fabrics", "sport", "commission", "florist", "cafe", "watches",
             "photo", "electronics", "shoes", "furniture", "store"]}
LOWER, UPPER = 5, 4                             # how deep the shops are
WELLS = ((9, 23), (26, 42))                     # the open part of the upper floor: columns from, to
LANDINGS = (8, 25)                              # where the flights arrive, on row 8
KIOSKS = {"Newsstand": ("conveniencestore", K.MAGAZINES), "Ice cream": ("candystore", K.FRIDGE_GLASS),
          "Tobacco kiosk": ("tobaccostore", K.SHOP_SHELF), "Drinks": ("conveniencestore", K.FRIDGE_GLASS)}


def shop_rows(rng, part, ground):
    """The shops on both sides, seven modules each. On the ground floor the way in is in the middle."""
    kinds = rng.sample(SHOPS[part], len(SHOPS[part]))
    middle = ("lobby", 1) if ground else (kinds.pop(), 1)
    wide = kinds.pop(), 2
    north = [(ANCHORS[part], 2), (kinds.pop(), 1), middle, (kinds.pop(), 1), wide]
    middle = middle if ground else (kinds.pop(), 1)
    return dict(N=north, S=[(kinds.pop(), 1) for _ in range(3)] + [middle] +
                [(kinds.pop(), 1) for _ in range(3)])


def market(s, part, _=0):
    p, depth = s.p, UPPER if part else LOWER
    spec = shop_rows(s.rng, part, s.level == 0)
    p.fill(s.room("Market hall", DETOUR if part else STRAIGHT, (190, 200, 190), kit.F_BATH), 0, depth,
           WING_L, WING_D - 2 * depth)
    if part:
        holes = {(x, y) for a, b in WELLS for x in range(a, b) for y in range(FLAT_D, SOUTH)}
        for a, b in WELLS:
            p.fill(open_space(), a, FLAT_D, b - a, CORRIDOR)
        fence(p, holes, steps={(x + 1, 8, "W") for x in LANDINGS})
    else:
        for x in LANDINGS:
            flight(p, x, 8)
        for k, x in enumerate((18, 32, 39)):
            kiosk(s, x, f"{s.name}/{k}")
        p.furniture(K.SODA_MACHINE, "W", 0, 9)
    # The bridge ends at x 26 and nobody walks along the middle of the upper floor
    windowless = set(NAMES_AT)
    rows(s, spec, depth=depth, shop=windowless)
    last = WING_D - depth - 1
    for x in (5, 19, 33) if part else (4, 21, 35, 46):
        p.furniture(K.PUBLIC_BENCH, "S", x, last)
    for x in (12, 27, 40) if part else (14, 43):
        p.furniture(kit.PLANT, "S", x, last)
    corridor_things(s, spec, depth)
    for x in range(3, WING_L, FLAT_W):
        p.furniture(kit.EMERGENCY_LAMP, "S", x, last)


def kiosk(s, x, tag, y=8):
    """A glazed box of 3 x 2. In a market it stands on the south side of the aisle, clear of the shops' doors."""
    kind = s.rng.choice(list(KIOSKS))
    internal, goods = KIOSKS[kind]
    p = s.p
    p.fill(Room(f"{kind} {tag}", internal, (230, 190, 120), kit.W_UTILITY, kit.F_UTILITY), x, y, 3, 2)
    p.door(x, y + 1, "W", tile=kit.DOOR_SERVICE, frame=kit.FRAME_DARK)
    for i in range(3):
        p.window(x + i, y, "N", tile=kit.WINDOW_METAL, curtains=None)
    q = Place(p.f, *p.rect(x, y, 3, 2)[:2], 3, 2, swap=p.sw)
    fit = rooms.Fit(q, 3, 2, [(0, 1, "W")], s.rng)
    fit.put(K.SHOP_COUNTER, "S", 0, 0)
    fit.on(K.REGISTER, "S", 0, 0)
    fit.put(K.DISPLAY, "S", 1, 0)
    fit.put(goods, "E", 2, 0, cover=True) or fit.put(K.SHOP_SHELF, "E", 2, 0, cover=True)


# ---------------------------------------------------------------------------------------
# The end of a school wing: a gym two floors high, or the assembly hall
# ---------------------------------------------------------------------------------------
F_GYM = kit._e("floors", "gym boards", Floor="recreational_sports_01_063")


def _hall_at_end(s, x0, name, internal, colour, floor, door=MIDDLE, curtains=None):
    """A room as deep as the wing, from column x0 to its end. -> its width"""
    p, w = s.p, WING_L - x0
    p.fill(s.room(name, internal, colour, floor), x0, 0, w, WING_D)
    p.door(x0, door, "W", tile=kit.DOOR_YARD, frame=kit.FRAME_DARK)
    for side in "NS":
        windows(p, x0, w, side, s.bars, curtains=curtains)
    for side, x, y in (("W", x0, 1), ("W", x0, 12), ("N", x0 + 7, 0), ("N", x0 + 14, 0)):
        p.furniture(kit.EMERGENCY_LAMP, side, x, y)
    p.furniture(kit.LIGHT_SWITCH, "W", x0, door + 1)
    return w


def gym(s, part, x0):
    p = s.p
    if part == 0:
        w = _hall_at_end(s, x0, "Gym", "gym", (220, 190, 120), F_GYM, door=8)
        p.furniture(K.HOOP, "W", x0, MIDDLE)
        p.furniture(K.HOOP, "E", x0 + w - 1, MIDDLE)
        for y in (2, 4, 10):
            p.furniture(kit.BENCH_SEAT, "W", x0, y)
        for x in (3, 10, 17):
            p.furniture(kit.STEELWORK["wall bars"], "N", x0 + x, 0)
        net = [K.NET_FIRST, *[K.NET] * 7, K.NET_LAST]
        for k, item in enumerate(net):              # a volleyball net across the middle
            p.furniture(item, "W", x0 + w // 2, 3 + k)
        for x in (x0 + 2, x0 + 4):
            p.furniture(K.WEIGHT_BENCH, "N", x, 0)
        return
    # Upstairs only a balcony over it, and no way on to the crossing
    w = WING_L - x0
    p.fill(s.room("Gym balcony", DETOUR, (200, 180, 130), F_GYM), x0, 0, 2, WING_D)
    p.fill(open_space(s.paint), x0 + 2, 0, w - 2, WING_D)
    p.door(x0, MIDDLE, "W", tile=kit.DOOR_YARD, frame=kit.FRAME_DARK)
    for y in range(WING_D):
        edge_wall(p, x0 + 2, y, "W", RAIL.walls)
    for side in "NS":
        windows(p, x0, w, side)
    for y in (1, 4, 9, 12):
        p.furniture(kit.BENCH_SEAT, "W", x0, y)
    for y in (3, 11):
        p.furniture(kit.EMERGENCY_LAMP, "W", x0, y)
    p.furniture(kit.LIGHT_SWITCH, "W", x0, MIDDLE - 1)


def assembly(s, _, x0):
    """Rows of seats, and a stage between drapes: the presidium's table, a lectern, a piano, loudspeakers, a bust."""
    p = s.p
    w = _hall_at_end(s, x0, "Assembly hall", "theatre", (200, 160, 170), rooms.F_PARQUET, curtains="open")
    hall = rooms.Fit(Place(p.f, *p.rect(x0, 0, w, WING_D)[:2], w, WING_D, swap=p.sw), w, WING_D, [(0, MIDDLE, "W")], s.rng)
    for x in range(3, 13, 2):                   # rows of seats that look east, an aisle in the middle
        for y in (*range(1, MIDDLE - 1), *range(MIDDLE + 2, WING_D - 1)):
            hall.put(K.THEATRE_SEATS, "W", x, y)
    front, back = 15, w - 1                     # the stage
    ends = "right", "left"                      # tied back to the outer walls; on a north wall it is the other way round
    for y, piece in ((0, "full"), (1, ends[p.sw]), (WING_D - 2, ends[not p.sw]), (WING_D - 1, "full")):
        hall.lay(K.DRAPES[piece], front, y, "W")
    for y in (2, WING_D - 3):
        hall.put(K.SPEAKER, "E", front, y)
    hall.put(K.MICROPHONE, "E", front, MIDDLE)
    hall.put(K.LECTERN, "E", front + 1, MIDDLE + 3)
    for y in (5, 7):                            # the presidium, facing the hall
        hall.put(K.RED_TABLE, "W", front + 2, y)
        for j in (0, 1):
            hall.put(K.CHAIR_PLAIN, "E", front + 3, y + j)
    hall.line(K.PIANO, "N", start=front + 1, n=1, cover=True)
    for x in range(front, back):                # its bench
        if (x, 0) in hall.taken and hall.put(K.PIANO_BENCH, "N", x, 1):
            break
    hall.line(K.BUST, "N", start=front + 2, n=1, cover=True)
    hall.hang(K.RED_BANNER, "N", n=2, start=front)
    for y in (1, WING_D - 1):
        hall.put(kit.PLANT, "W", back, y)
    hall.put(kit.BOXES, "N", back, WING_D - 3)


# ---------------------------------------------------------------------------------------
# Cells in tiers: 14 of 3 x 5 on either side of a hall; above, walkways around a well
# ---------------------------------------------------------------------------------------
CELL_W, CELL_D, FIRST_CELL, CELLS = 3, 5, 3, 14
BARS = dict(exterior=kit._walls("exterior_walls", "bars", "location_community_police_01", 0),
            interior=kit._walls("interior_walls", "bars", "location_community_police_01", 0))
BAR_DOOR = kit._e("doors", "barred door", **{en: f"location_community_police_01_{4 + i:03d}" for i, en in
                                             enumerate(("West", "North", "WestOpen", "NorthOpen"))})
NO_FRAME = kit._e("door_frames", "no frame")
WELL = (6, 43)                                  # columns from, to; rows 6-8
TIER_FLIGHTS = {0: (5, 8), 1: (42, 6)}          # where the flight up from a tier lands


def cells(s, tier, _=0):
    p = s.p
    p.fill(s.room("Cell block", DETOUR if tier else STRAIGHT, (150, 160, 170), kit.F_UTILITY), 0, CELL_D,
           WING_L, WING_D - 2 * CELL_D)
    if tier:
        p.fill(open_space(), WELL[0], FLAT_D, WELL[1] - WELL[0], CORRIDOR)
        x, y = TIER_FLIGHTS[tier - 1]
        fence(p, {(a, b) for a in range(*WELL) for b in range(FLAT_D, SOUTH)}, steps={(x + 1, y, "W")})
    if tier < TIERS - 1:
        flight(p, *TIER_FLIGHTS[tier])
    for side in "NS":
        y0, front, inner = (0, CELL_D - 1, "S") if side == "N" else (WING_D - CELL_D, WING_D - CELL_D, "N")
        for k in range(CELLS):
            cell(s, FIRST_CELL + CELL_W * k, y0, front, side, f"{s.name}{side}{k + 1}")
        end = FIRST_CELL + CELL_W * CELLS
        for kind, x, w, at in (("cleaner", 0, FIRST_CELL, 2), ("wc", end, WING_L - end, 1)):
            p.fill(rooms.make(kind, f"{s.name}{side}", s.paint), x, y0, w, CELL_D)
            q = Place(p.f, *p.rect(x, y0, w, CELL_D)[:2], w, CELL_D, swap=p.sw)
            door = (at, front - y0, inner)
            q.door(*door, tile=kit.DOOR_SERVICE, frame=kit.FRAME_DARK)
            G.narrow_window(p, x + 1, 0 if side == "N" else WING_D - 1, side, "left")
            rooms.furnish(kind, q, w, CELL_D, [door], s.rng)
            switches.place_in(q, 0, 0, w, CELL_D, door[:2])
    for x in [*range(FIRST_CELL), *range(FIRST_CELL + CELL_W * CELLS, WING_L)]:
        p.furniture(kit.STEELWORK["conduit"], "N", x, CELL_D)
    p.furniture(kit.EMERGENCY_LAMP, "W", 0, SOUTH)
    p.furniture(kit.LIGHT_SWITCH, "W", 0, SOUTH - 1)
    p.furniture(kit.SIGNS["cells"], "W", 0, CELL_D)
    if s.code:
        G.corridor_names(p, CELL_D, s.code, s.level)
    for k in range(CELLS):                      # where two cells meet, on one side and then on the other
        side, y = ("N", CELL_D) if k % 2 else ("S", WING_D - CELL_D - 1)
        p.furniture(kit.EMERGENCY_LAMP, side, FIRST_CELL + CELL_W * k, y)


def cell(s, x, y0, front, side, tag):
    """A cell of 3 x 5 with a barred front: a bunk, a toilet by the window, a basin."""
    p, inner = s.p, OPPOSITE[side]
    p.fill(Room(f"Cell {tag}", "prisoncells", (190, 190, 200), kit.W_UTILITY, kit.F_UTILITY), x, y0,
           CELL_W, CELL_D)
    for i in range(CELL_W):
        edge_wall(p, x + i, front, inner, BARS)
    p.door(x + 1, front, inner, tile=BAR_DOOR, frame=NO_FRAME)
    G.narrow_window(p, x + 1, 0 if side == "N" else WING_D - 1, side, "left")
    q = Place(p.f, *p.rect(x, y0, CELL_W, CELL_D)[:2], CELL_W, CELL_D, swap=p.sw)
    fit = rooms.Fit(q, CELL_W, CELL_D, [(1, front - y0, inner)], s.rng)
    fit.put(s.rng.choice([K.CAMP_BED, K.CAMP_BED, K.BUNK]), "W", 0, 1 if side == "N" else 2)
    fit.put(kit.TOILET, side, 2, 0 if side == "N" else CELL_D - 1)
    fit.put(kit.BATH_SINK, "E", 2, 2)
    fit.put(K.BEDSIDE, "W", 0, 2 if side == "N" else 3)
    if s.rng.random() < 0.25:
        fit.put(kit.LITTER, "N", 1, 1)


OWN = {"market": market, "gym": gym, "assembly": assembly, "cells": cells,
       "rich": lambda s, _: khrusch_rich.floor(s)}


# ---------------------------------------------------------------------------------------
# Who the zombies of a floor were: names of zones in ProjectKhrusch_Crowds.lua
CROWDS = {"hospital": "Hospital", "school": "School", "police": "Police", "defense": "Defense",
          "market": "Market", "rich": "Rich", "kindergarten": "Kindergarten", "canteen": "Canteen",
          "library": "Library", "baths": "Baths", "housing": "Housing", "club": "Club", "services": "Services",
          "post": "Post", "dormitory": "Dormitory", "offices": "Offices", "bureau": "Bureau", "plant": "Plant"}


def crowd(place, part, floors):
    spec = stories(place, floors)[part]
    return "Khrusch" + ("Prison" if spec.get("own") == "cells" else CROWDS[spec.get("title", place)])


def gates(place, part, floors):
    """-> does a floor of a place have the gate at its west end, the one at its east end, and the door
    that hangs there"""
    spec = stories(place, floors)[part]
    east = not (spec.get("end") == "gym" and spec["part"])
    return True, east, kit.DOOR_SECTION if place == "police" or place.startswith("plant") else kit.DOOR_YARD


def lay_out(f, level, x0, y0, vertical, place, part, seed, name, code, floors):
    """Draw floor `part` of a place on floor `level` of a building, in the wing whose north-west square is
    (x0, y0). name: tells it from other places; code: what is painted on the walls, (row, column)."""
    spec = stories(place, floors)[part]
    s = Story(f, level, x0, y0, vertical, place, part, seed, name, code, spec.get("title", place))
    if "own" in spec:
        OWN[spec["own"]](s, spec["part"])
        return
    if place in FLOORS:                         # the same place, turned round
        if s.rng.random() < 0.5:
            spec = dict(spec, N=spec["N"][::-1], S=spec["S"][::-1])
        if s.rng.random() < 0.5:
            spec = dict(spec, N=spec["S"], S=spec["N"])
    ordinary(s, spec)
