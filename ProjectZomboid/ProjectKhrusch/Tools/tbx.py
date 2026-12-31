"""Model of a BuildingEd building (.tbx), with a writer and a reader.

Format:
  - Writes version 3, the format the B41 BuildingEd saves.
  - The TIS B42 BuildingEd and WorldEd read version 3 too; on load they give every room
    (except "emptyoutside") the default ceiling ceilings_01_0.

Coordinates follow BuildingEd:
  - x grows east, y grows south; a floor has width x height squares.
  - Walls, doors and windows sit on square edges, so their x or y may equal the width
    or height (the east and south outer edges).

Object directions, as BuildingEd reads them:
  - door, window "N": on the north edge of square (x, y); "W": on its west edge.
  - stairs "N": climbs north over (x, y+1..y+3); you step off onto (x, y) one floor up.
    "W" climbs west the same way along x. There are no east or south stairs.
  - wall "W": runs west-east along the north edges of (x..x+len-1, y).
    wall "N": runs north-south along the west edges of (x, y..y+len-1).
"""
from xml.sax.saxutils import quoteattr
import xml.etree.ElementTree as ET

BUILDING_TILES = ["ExteriorWall", "ExteriorWallTrim", "Door", "DoorFrame", "Window",
                  "Curtains", "Shutters", "Stairs", "RoofCap", "RoofSlope", "RoofTop",
                  "GrimeWall"]
ROOM_TILES = ["InteriorWall", "InteriorWallTrim", "Floor", "GrimeFloor", "GrimeWall"]

# Enum order of each tile category (BuildingEd's BTC_* classes)
CATEGORY_ENUMS = {
    "exterior_walls": ["West", "North", "NorthWest", "SouthEast", "WestWindow",
                       "NorthWindow", "WestDoor", "NorthDoor"],
    "interior_walls": ["West", "North", "NorthWest", "SouthEast", "WestWindow",
                       "NorthWindow", "WestDoor", "NorthDoor"],
    "exterior_wall_trim": ["West", "North", "NorthWest", "SouthEast", "WestWindow",
                           "NorthWindow", "WestDoor", "NorthDoor"],
    "interior_wall_trim": ["West", "North", "NorthWest", "SouthEast", "WestWindow",
                           "NorthWindow", "WestDoor", "NorthDoor"],
    "floors": ["Floor"],
    "doors": ["West", "North", "WestOpen", "NorthOpen"],
    "door_frames": ["West", "North"],
    "windows": ["West", "North"],
    "curtains": ["West", "East", "North", "South"],
    "shutters": ["WestBelow", "WestAbove", "NorthLeft", "NorthRight"],
    "stairs": ["West1", "West2", "West3", "North1", "North2", "North3"],
    "grime_floor": ["West", "North", "East", "South", "SouthWest", "NorthWest", "NorthEast",
                    "SouthEast"],
    "grime_wall": ["West", "North", "NorthWest", "SouthEast", "WestWindow", "NorthWindow",
                   "WestDoor", "NorthDoor", "WestTrim", "NorthTrim", "NorthWestTrim",
                   "SouthEastTrim", "WestDoubleLeft", "WestDoubleRight", "NorthDoubleLeft",
                   "NorthDoubleRight"],
}


class TileEntry:
    """One BuildingEd tile entry: a category plus enum -> tile name."""

    def __init__(self, category, tiles, label=""):
        self.category = category
        self.tiles = dict(tiles)
        self.label = label

    def tile(self, enum):
        return self.tiles.get(enum)

    def key(self):
        return (self.category, tuple(sorted(self.tiles.items())))

    def __repr__(self):
        return f"TileEntry({self.category}, {self.label or next(iter(self.tiles.values()), '')})"


class FurnitureTiles:
    """One furniture item: orient -> {(x, y): tile name}."""

    def __init__(self, entries, layer="Furniture", corners=False, label="", nogrime=()):
        self.entries = {o: dict(t) for o, t in entries.items()}
        self.layer = layer
        self.corners = corners
        self.label = label
        self.nogrime = set(nogrime)

    def size(self, orient):
        t = self.entries[orient]
        return (max(x for x, _ in t) + 1, max(y for _, y in t) + 1)

    def key(self):
        return (self.layer, tuple(sorted((o, tuple(sorted(t.items())))
                                        for o, t in self.entries.items())))

    def __repr__(self):
        return f"FurnitureTiles({self.label})"


class Room:
    """part_of: another Room that this one belongs to for the game, but not for BuildingEd: they share
    their light switches and the name that loot goes by (the other's internal name)."""
    part_of = None

    def __init__(self, name, internal, color, wall=None, floor=None, wall_trim=None,
                 grime_floor=None, grime_wall=None):
        self.name = name
        self.internal = internal
        self.color = color
        self.tiles = {"InteriorWall": wall, "InteriorWallTrim": wall_trim, "Floor": floor,
                      "GrimeFloor": grime_floor, "GrimeWall": grime_wall}

    def __repr__(self):
        return f"Room({self.name}/{self.internal})"


class Obj:
    def __init__(self, kind, x, y, dir=None, **kw):
        self.kind = kind            # door, window, stairs, furniture, wall
        self.x, self.y, self.dir = x, y, dir
        self.__dict__.update(kw)

    def __repr__(self):
        return f"{self.kind}@{self.x},{self.y}{self.dir or ''}"


class Floor:
    def __init__(self, building):
        self.b = building
        self.w, self.h = building.w, building.h
        self.grid = [[None] * self.w for _ in range(self.h)]   # grid[y][x] -> Room
        self.objects = []
        self.openings = set()       # (x, y, dir) of doors and windows
        self.pieces = {}            # (x, y) -> [(furniture object, tile)]
        self.paving = {}            # (x, y) -> tile laid instead of the room's floor (maps only)

    def fill(self, room, x, y, w, h):
        for yy in range(y, y + h):
            for xx in range(x, x + w):
                if not (0 <= xx < self.w and 0 <= yy < self.h):
                    raise ValueError(f"room {room} outside floor at {xx},{yy}")
                self.grid[yy][xx] = room

    def room_at(self, x, y):
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.grid[y][x]
        return None

    def door(self, x, y, dir, tile=None, frame=None):
        o = Obj("door", x, y, dir, tile=tile or self.b.tiles["Door"],
                frame=frame or self.b.tiles["DoorFrame"])
        self.objects.append(o)
        self.openings.add((x, y, dir))
        return o

    def window(self, x, y, dir, tile=None, curtains="default", shutters=None):
        if curtains == "default":
            curtains = self.b.tiles["Curtains"]
        o = Obj("window", x, y, dir, tile=tile or self.b.tiles["Window"],
                curtains=curtains, shutters=shutters)
        self.objects.append(o)
        self.openings.add((x, y, dir))
        return o

    def stairs(self, x, y, dir, tile=None):
        if dir not in ("N", "W"):
            raise ValueError("BuildingEd stairs only climb north or west")
        o = Obj("stairs", x, y, dir, tile=tile or self.b.tiles["Stairs"])
        self.objects.append(o)
        return o

    def furniture(self, ftiles, orient, x, y):
        if orient not in ftiles.entries:
            raise ValueError(f"{ftiles} has no orient {orient}")
        o = Obj("furniture", x, y, None, ftiles=ftiles, orient=orient)
        self.objects.append(o)
        for (tx, ty), tile in ftiles.entries[orient].items():
            self.pieces.setdefault((x + tx, y + ty), []).append((o, tile))
        return o

    def take_away(self, o):
        """Remove a piece of furniture."""
        self.objects = [other for other in self.objects if other is not o]
        for at, pieces in self.pieces.items():
            self.pieces[at] = [(other, tile) for other, tile in pieces if other is not o]

    def wall(self, x, y, dir, length, exterior=None, interior=None):
        o = Obj("wall", x, y, dir, length=length, ext=exterior, int=interior)
        self.objects.append(o)
        return o


class Building:
    def __init__(self, w, h, tiles):
        self.w, self.h = w, h
        self.tiles = {k: tiles.get(k) for k in BUILDING_TILES}
        self.floors = []
        self.properties = {}

    def add_floor(self):
        f = Floor(self)
        self.floors.append(f)
        return f

    def rooms(self):
        seen, ids = [], set()
        for f in self.floors:
            for row in f.grid:
                for r in row:
                    if r is not None and id(r) not in ids:
                        ids.add(id(r))
                        seen.append(r)
        return seen

    def write(self, path):
        with open(path, "w", encoding="utf-8", newline="\n") as fh:
            fh.write(self.to_xml())

    def to_xml(self):
        rooms = self.rooms()
        entries, ekeys = [], {}

        def add(e):
            if e is None:
                return
            k = e.key()
            if k not in ekeys:
                ekeys[k] = len(entries)
                entries.append(e)

        for k in BUILDING_TILES:
            add(self.tiles[k])
        for r in rooms:
            for k in ROOM_TILES:
                add(r.tiles[k])
        for f in self.floors:
            for o in f.objects:
                for e in object_entries(o):
                    add(e)
        # Sort entries like BuildingEd does (any order reads back fine)
        entries.sort(key=lambda e: (e.category, sorted(e.tiles.items())))
        ekeys = {e.key(): i for i, e in enumerate(entries)}

        def eidx(e):
            return "0" if e is None else str(ekeys[e.key()] + 1)

        def ours(o):
            """Things painted on walls exist only on the map; BuildingEd has no such layer."""
            return o.kind == "furniture" and o.ftiles.layer == "WallPaint"

        furn, fkeys = [], {}
        for f in self.floors:
            for o in f.objects:
                if o.kind == "furniture" and not ours(o):
                    k = o.ftiles.key()
                    if k not in fkeys:
                        fkeys[k] = len(furn)
                        furn.append(o.ftiles)

        out = ['<?xml version="1.0" encoding="UTF-8"?>']
        atts = f'version="3" width="{self.w}" height="{self.h}"'
        for k in BUILDING_TILES:
            atts += f' {k}="{eidx(self.tiles[k])}"'
        out.append(f"<building {atts}>")
        if self.properties:
            out.append(" <properties>")
            for k, v in self.properties.items():
                out.append(f"  <property name={quoteattr(k)} value={quoteattr(v)}/>")
            out.append(" </properties>")
        for e in entries:
            out.append(f' <tile_entry category="{e.category}">')
            for en in CATEGORY_ENUMS.get(e.category) or sorted(e.tiles):
                if e.tiles.get(en):
                    out.append(f'  <tile enum="{en}" tile="{e.tiles[en]}"/>')
            out.append(" </tile_entry>")
        for ft in furn:
            a = ""
            if ft.corners:
                a += ' corners="true"'
            if ft.layer != "Furniture":
                a += f' layer="{ft.layer}"'
            out.append(f" <furniture{a}>")
            for orient in ["W", "N", "E", "S", "SW", "NW", "NE", "SE"]:
                if orient not in ft.entries:
                    continue
                g = ' grime="false"' if orient in ft.nogrime else ""
                out.append(f'  <entry orient="{orient}"{g}>')
                tiles = ft.entries[orient]
                for (x, y) in sorted(tiles):          # x-major, like BuildingEd
                    out.append(f'   <tile x="{x}" y="{y}" name="{tiles[(x, y)]}"/>')
                out.append("  </entry>")
            out.append(" </furniture>")
        out.append(" <user_tiles/>")
        out.append(" <used_tiles>" + " ".join(str(i + 1) for i in range(len(entries)))
                   + "</used_tiles>")
        out.append(" <used_furniture>" + " ".join(str(i) for i in range(len(furn)))
                   + "</used_furniture>")
        for r in rooms:
            c = " ".join(str(v) for v in r.color)
            a = " ".join(f'{k}="{eidx(r.tiles[k])}"' for k in ROOM_TILES)
            out.append(f" <room Name={quoteattr(r.name)} InternalName={quoteattr(r.internal)}"
                       f' Color="{c}" {a}/>')
        for f in self.floors:
            out.append(" <floor>")
            for o in f.objects:
                if not ours(o):
                    out.append("  " + object_xml(o, eidx, fkeys))
            cells = []
            for y in range(self.h):
                cells.append(",".join(str(rooms.index(f.grid[y][x]) + 1)
                                      if f.grid[y][x] is not None else "0"
                                      for x in range(self.w)))
            out.append("  <rooms>\n" + ",\n".join(cells) + "\n</rooms>")
            out.append(" </floor>")
        out.append("</building>")
        return "\n".join(out) + "\n"


def object_entries(o):
    if o.kind == "door":
        return [o.tile, o.frame]
    if o.kind == "window":
        return [o.tile, o.curtains, o.shutters]
    if o.kind == "stairs":
        return [o.tile]
    if o.kind == "wall":
        return [o.ext, o.int]
    return []


def object_xml(o, eidx, fkeys):
    if o.kind == "door":
        return (f'<object type="door" FrameTile="{eidx(o.frame)}" x="{o.x}" y="{o.y}"'
                f' dir="{o.dir}" Tile="{eidx(o.tile)}"/>')
    if o.kind == "window":
        return (f'<object type="window" CurtainsTile="{eidx(o.curtains)}"'
                f' ShuttersTile="{eidx(o.shutters)}" x="{o.x}" y="{o.y}" dir="{o.dir}"'
                f' Tile="{eidx(o.tile)}"/>')
    if o.kind == "stairs":
        return (f'<object type="stairs" x="{o.x}" y="{o.y}" dir="{o.dir}"'
                f' Tile="{eidx(o.tile)}"/>')
    if o.kind == "furniture":
        return (f'<object type="furniture" FurnitureTiles="{fkeys[o.ftiles.key()]}"'
                f' orient="{o.orient}" x="{o.x}" y="{o.y}"/>')
    if o.kind == "wall":
        return (f'<object type="wall" length="{o.length}" InteriorTile="{eidx(o.int)}"'
                f' ExteriorTrim="0" InteriorTrim="0" x="{o.x}" y="{o.y}" dir="{o.dir}"'
                f' Tile="{eidx(o.ext)}"/>')
    raise ValueError(o.kind)


def read(path):
    """Read a .tbx into the model, applying BuildingEd's reader rules.

    - Raises ValueError for anything BuildingEd's reader would reject.
    - Entries of the wrong category become none, as in BuildingEd.
    """
    root = ET.parse(path).getroot()
    if root.tag != "building":
        raise ValueError("not a building file")
    version = root.get("version")
    if version not in ("1.0", "2", "3", "4"):
        raise ValueError(f"unknown version {version}")
    w, h = int(root.get("width")), int(root.get("height"))
    entries, furn, rooms = [], [], []
    for el in root:
        if el.tag == "tile_entry":
            cat = el.get("category")
            if cat not in CATEGORY_ENUMS:
                raise ValueError(f"unknown category {cat}")
            enums = CATEGORY_ENUMS[cat]
            tiles = {}
            for t in el:
                if enums and t.get("enum") not in enums:
                    raise ValueError(f"unknown {cat} enum {t.get('enum')}")
                tiles[t.get("enum")] = t.get("tile")
            entries.append(TileEntry(cat, tiles))
        elif el.tag == "furniture":
            ents = {}
            for e in el:
                o = e.get("orient")
                if o not in ("W", "N", "E", "S", "SW", "NW", "NE", "SE"):
                    raise ValueError(f"bad furniture orient {o}")
                ents[o] = {(int(t.get("x")), int(t.get("y"))): t.get("name") for t in e}
            furn.append(FurnitureTiles(ents, layer=el.get("layer", "Furniture"),
                                       corners=el.get("corners") == "true"))

    def entry(s, cat=None):
        i = int(s or 0)
        if 1 <= i <= len(entries):
            e = entries[i - 1]
            if cat and e.category not in (cat if isinstance(cat, tuple) else (cat,)):
                return None     # wrong category -> none, like BuildingEd
            return e
        return None

    b = Building(w, h, {})
    cats = {"ExteriorWall": "exterior_walls", "ExteriorWallTrim": "exterior_wall_trim",
            "Door": "doors", "DoorFrame": "door_frames", "Window": "windows",
            "Curtains": "curtains", "Shutters": "shutters", "Stairs": "stairs",
            "RoofCap": "roof_caps", "RoofSlope": "roof_slopes", "RoofTop": "roof_tops",
            "GrimeWall": "grime_wall"}
    for k in BUILDING_TILES:
        b.tiles[k] = entry(root.get(k), cats[k])
    for el in root.findall("room"):
        r = Room(el.get("Name"), el.get("InternalName"),
                 tuple(int(v) for v in el.get("Color").split()),
                 wall=entry(el.get("InteriorWall"), "interior_walls"),
                 floor=entry(el.get("Floor"), "floors"),
                 wall_trim=entry(el.get("InteriorWallTrim"), "interior_wall_trim"),
                 grime_floor=entry(el.get("GrimeFloor"), "grime_floor"),
                 grime_wall=entry(el.get("GrimeWall"), "grime_wall"))
        rooms.append(r)
    for el in root.findall("floor"):
        f = b.add_floor()
        for o in el.findall("object"):
            t = o.get("type")
            x, y, d = int(o.get("x")), int(o.get("y")), o.get("dir")
            if not (0 <= x < w + 1 and 0 <= y < h + 1):
                raise ValueError(f"invalid object coordinates {x},{y}")
            if t not in ("furniture", "roof") and d not in ("N", "S", "E", "W"):
                raise ValueError(f"invalid object direction {d}")
            if t == "door":
                f.objects.append(Obj("door", x, y, d, tile=entry(o.get("Tile"), "doors"),
                                     frame=entry(o.get("FrameTile"), "door_frames")))
            elif t == "window":
                f.objects.append(Obj("window", x, y, d, tile=entry(o.get("Tile"), "windows"),
                                     curtains=entry(o.get("CurtainsTile"), "curtains"),
                                     shutters=entry(o.get("ShuttersTile"), "shutters")))
            elif t == "stairs":
                st = entry(o.get("Tile"), "stairs")
                if st is None:
                    raise ValueError("stairs without a stairs tile would crash BuildingEd")
                f.objects.append(Obj("stairs", x, y, d, tile=st))
            elif t == "furniture":
                i = int(o.get("FurnitureTiles"))
                if not 0 <= i < len(furn):
                    raise ValueError(f"furniture index {i} out of range")
                if o.get("orient") not in furn[i].entries:
                    raise ValueError("furniture orient missing")
                f.objects.append(Obj("furniture", x, y, None, ftiles=furn[i],
                                     orient=o.get("orient")))
            elif t == "wall":
                f.objects.append(Obj("wall", x, y, d, length=int(o.get("length")),
                                     ext=entry(o.get("Tile"), "exterior_walls"),
                                     int=entry(o.get("InteriorTile"), "interior_walls")))
            else:
                raise ValueError(f"unknown object type {t}")
        csv = (el.find("rooms").text or "").replace("\n", "").strip()
        vals = [int(v) for v in csv.split(",")] if csv else []
        if len(vals) != w * h:
            raise ValueError(f"room grid has {len(vals)} cells, expected {w * h}")
        for i, v in enumerate(vals):
            if v:
                if v > len(rooms):
                    raise ValueError(f"room index {v} out of range")
                f.grid[i // w][i % w] = rooms[v - 1]
    return b
