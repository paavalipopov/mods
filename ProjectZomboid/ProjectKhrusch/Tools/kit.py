"""The Khrusch kit: every tile, room type and furniture piece the templates use.

Restyling the megastructure means editing this file only. Tiles are named explicitly
(BuildingEd spelling: 3-digit index), so the kit does not depend on the order of entries
in TileZed's BuildingTiles.txt or BuildingFurniture.txt. Every name here exists in the
B42 tile definitions. Some wallpapers are B42-only (walls_interior_house_01 beyond 63), so
the B41 TileZed shows them only with the B42 tile images from make_tilesheets.py.

Furniture orientations: W/N/E/S name the wall the piece stands against (W = back to the
west wall, facing east), as in BuildingEd.
"""
import zlib
from functools import lru_cache

import tile_models
import tile_pieces
import tile_pool
import tile_posters
import tile_power
import tile_ruins
import tile_signs
import tile_steel
import tile_water
from tbx import TileEntry, FurnitureTiles, Room


def _e(cat, label, **tiles):
    return TileEntry(cat, tiles, label)


def _walls(cat, label, tileset, base):
    """A wall set laid out like the vanilla sheets: plain pieces at base..base+3,
    window pieces at base+8, base+9, door pieces at base+10, base+11."""
    def n(i):
        return f"{tileset}_{base + i:03d}"
    return _e(cat, label, West=n(0), North=n(1), NorthWest=n(2), SouthEast=n(3),
              WestWindow=n(8), NorthWindow=n(9), WestDoor=n(10), NorthDoor=n(11))


def _f(label, corners=False, layer="Furniture", **orients):
    """orients: W/N/E/S (and SW/NW/NE/SE for counters) -> [(x, y, tile), ...]."""
    return FurnitureTiles({o: {(x, y): t for x, y, t in v} for o, v in orients.items()},
                          layer=layer, corners=corners, label=label)


# ---------------------------------------------------------------------------------------
# Walls (railings are walls too: steel balusters, hoppable, a sheet rope can be tied)
# ---------------------------------------------------------------------------------------
EXT_WALL = _walls("exterior_walls", "concrete panels", "khrusch_walls_01", 0)   # ours
# The same with the seam between two panels on its left edge (layout.py picks the places)
EXT_SEAM = _e("exterior_walls", "concrete panels, seam", **dict(
    EXT_WALL.tiles, West="khrusch_walls_01_012", North="khrusch_walls_01_013"))
W_LAUNDRY = _e("interior_walls", "grey paint over white tiles",
               West="walls_interior_bathroom_01_016",
               North="walls_interior_bathroom_01_017",
               NorthWest="walls_interior_bathroom_01_018",
               SouthEast="walls_interior_bathroom_01_019",
               WestWindow="walls_interior_bathroom_01_024",
               NorthWindow="walls_interior_bathroom_01_025",
               WestDoor="walls_interior_bathroom_01_026",
               NorthDoor="walls_interior_bathroom_01_027")
W_UTILITY = _e("interior_walls", "bare grey concrete",
               West="walls_garage_01_036",
               North="walls_garage_01_037",
               NorthWest="walls_garage_01_038",
               SouthEast="walls_garage_01_039",
               WestWindow="walls_garage_01_044",
               NorthWindow="walls_garage_01_045",
               WestDoor="walls_garage_01_046",
               NorthDoor="walls_garage_01_047")
WALLPAPERS = [_walls("interior_walls", "cream floral wallpaper", "walls_interior_house_01", 112),
              _walls("interior_walls", "grey patterned wallpaper", "walls_interior_house_03", 16),
              _walls("interior_walls", "beige striped wallpaper", "walls_interior_house_01", 64),
              _walls("interior_walls", "green striped wallpaper", "walls_interior_house_01", 96),
              _walls("interior_walls", "blue striped wallpaper", "walls_interior_house_01", 80),
              _walls("interior_walls", "faded floral wallpaper", "khrusch_walls_01", 48),
              _walls("interior_walls", "faded pink wallpaper", "khrusch_walls_01", 52),
              _walls("interior_walls", "faded green damask", "khrusch_walls_01", 64)]
# Better flats (khrusch_rich.py), and the corridor they share
RICH_WALLPAPERS = [_walls("interior_walls", f"{what} damask", "walls_interior_house_02", base)
                   for what, base in (("navy", 64), ("golden", 68), ("burgundy", 80), ("green", 84))]
W_PANELS = _walls("interior_walls", "dark wooden panels", "walls_interior_house_02", 100)
W_VENEER = _walls("interior_walls", "veneer, olive paint", "khrusch_walls_01", 128)             # ours
PARAPET = _walls("exterior_walls", "concrete parapet with a rail", "khrusch_walls_01", 4)   # ours
# Corridors and stair halls: oil paint below, whitewash above (ours, build_tiles.py)
CORRIDOR_PAINTS = [_walls("interior_walls", "leaf paint, whitewash", "khrusch_walls_01", 16),
                   _walls("interior_walls", "pine paint, whitewash", "khrusch_walls_01", 20),
                   _walls("interior_walls", "washed paint, whitewash", "khrusch_walls_01", 32)]
DIRTY_PAINTS = [_walls("interior_walls", "leaf paint, dirty", "khrusch_walls_01", 36),    # run-down parts
                _walls("interior_walls", "pine paint, dirty", "khrusch_walls_01", 68),
                _walls("interior_walls", "washed paint, dirty", "khrusch_walls_01", 80)]
# Places that aren't flats, each in its own oil paint (khrusch_places.py)
PLACE_PAINTS = {paint: _walls("interior_walls", f"{paint} paint, whitewash", "khrusch_walls_01", base)
                for paint, base in (("sky", 84), ("mint", 96), ("ochre", 100), ("slate", 112),
                                    ("brown", 116))}
W_BURNT = _walls("interior_walls", "soot", "khrusch_walls_01", 132)                          # ours, after a fire
PAINTS = [_walls("interior_walls", "off-white paint", "walls_interior_house_03", 20),
          _walls("interior_walls", "beige paint", "walls_interior_house_03", 32),
          _walls("interior_walls", "sage paint", "walls_interior_house_01", 20)]
W_LIVING = WALLPAPERS[0]
W_FLAT_HALL = PAINTS[1]
W_KITCHEN = _e("interior_walls", "cream paint over beige tiles",
               West="walls_interior_bathroom_01_004",
               North="walls_interior_bathroom_01_005",
               NorthWest="walls_interior_bathroom_01_006",
               SouthEast="walls_interior_bathroom_01_007",
               WestWindow="walls_interior_bathroom_01_012",
               NorthWindow="walls_interior_bathroom_01_013",
               WestDoor="walls_interior_bathroom_01_014",
               NorthDoor="walls_interior_bathroom_01_015")
BATH_TILES = [_walls("interior_walls", "white tiles, blue diamonds", "walls_interior_bathroom_01", 64),
              _walls("interior_walls", "white tiles", "walls_interior_bathroom_01", 20),
              _walls("interior_walls", "yellow tiles", "walls_interior_bathroom_01", 96)]
W_BATH = BATH_TILES[0]
# Walls that can hold our windows, and vanilla's shop window. build_tiles.py draws their pieces in this
# order: for the wide window 4 each in khrusch_walls_02 (W and N for half A, W and N for half B), for the
# narrow one 2 each in khrusch_walls_03 (W, N), for the shop window 2 each in khrusch_walls_05
_PLACE_WALLS = [*PLACE_PAINTS.values(), W_LAUNDRY, BATH_TILES[1]]
_RICH_WALLS = [*RICH_WALLPAPERS, W_PANELS]
WIDE_WALLS = ([EXT_WALL] + WALLPAPERS + _PLACE_WALLS + [W_KITCHEN, W_UTILITY] + PAINTS + _RICH_WALLS
              + [W_BURNT] + BATH_TILES[::2])
NARROW_WALLS = ([EXT_WALL, W_KITCHEN] + CORRIDOR_PAINTS + DIRTY_PAINTS + PAINTS[1:] + [W_UTILITY]
                + _PLACE_WALLS + [PAINTS[0]] + WALLPAPERS + _RICH_WALLS + [W_BURNT] + BATH_TILES[::2])
FRONT_WALLS = [EXT_WALL, W_UTILITY, W_KITCHEN, W_LAUNDRY, CORRIDOR_PAINTS[0], DIRTY_PAINTS[1], *BATH_TILES,
               *PLACE_PAINTS.values(), *PAINTS, *_RICH_WALLS]


def window_wall(entry, window):
    """The wall entry whose window pieces fit `window`, one of our windows (a TileEntry) or the shop window.
    Other windows get `entry` itself; a wall we have no pieces for raises ValueError."""
    west = window.tile("West") or ""
    first = 0
    if west == WINDOW_METAL.tile("West"):
        walls, tiles, step = FRONT_WALLS, "khrusch_walls_05", 2
    elif west.startswith("khrusch_windows_"):
        half = int(west.rsplit("_", 1)[1]) % 24 // 8         # 0 = A, 1 = B, 2 = C
        walls, tiles, step = ((NARROW_WALLS, "khrusch_walls_03", 2) if half == 2 else
                              (WIDE_WALLS, "khrusch_walls_02", 4))
        first = 0 if half == 2 else 2 * half
    else:
        return entry
    for k, e in enumerate(walls):
        if e.tile("West") == entry.tile("West"):
            base = step * k + first
            return TileEntry(entry.category, dict(
                entry.tiles, WestWindow=f"{tiles}_{base:03d}",
                NorthWindow=f"{tiles}_{base + 1:03d}"), entry.label + ", our window")
    raise ValueError(f"no wall piece for {window.label} in {entry.label}")


def window_grime(entry, wall_tile):
    """The grime tile for one of the wall pieces above, or None for other walls. Vanilla's grime
    is cut for its own windows and would lie across our glass."""
    tileset, _, n = (wall_tile or "").rpartition("_")
    walls, step = {"khrusch_walls_02": (WIDE_WALLS, 4),
                   "khrusch_walls_03": (NARROW_WALLS, 2)}.get(tileset, (None, 0))
    if walls is None:
        return None
    for k, e in enumerate(WIDE_GRIME, len(walls)):
        if e.tile("West") == entry.tile("West"):
            return f"{tileset}_{step * k + int(n) % step:03d}"
    raise ValueError(f"no grime piece for {entry.label}")




class Railing:
    """A level railing (a wall, for exterior and interior squares) and the sloping one that goes with
    it along a flight of stairs that climbs north (furniture on the west edges of three squares).
    slope_west: tiles for a flight that climbs west, on the north edges."""

    def __init__(self, label, tileset, level, slope, slope_west=()):
        names = ("West", "North", "NorthWest", "SouthEast")
        tiles = {en: f"{tileset}_{level + k:03d}" for k, en in enumerate(names)}
        self.walls = dict(exterior=_e("exterior_walls", label, **tiles),
                          interior=_e("interior_walls", label, **tiles))
        self.slope = _f("railing", W=[(0, k, f"{tileset}_{n:03d}") for k, n in enumerate(slope)])
        self.slope_w = _f("railing", N=[(k, 0, f"{tileset}_{n:03d}") for k, n in enumerate(slope_west)])


RAILING_WOOD = Railing("railing: steel, wooden handrail", "fixtures_railings_01", 28, (5, 6, 7))
RAILING_STEEL = Railing("railing: dark steel", "fixtures_railings_01", 36, (21, 22, 23), (18, 17, 16))
# With a wire mesh over it, for places where one must not climb over: nobody gets out of water again
RAILING_MESH = Railing("railing: wire mesh", "khrusch_railings_02", 0, ())
# Ours: the bars in the wall's colour, a red-brown handrail. Not in the map now: Pavel liked it too, but
# chose steel (Dec 23)
RAILINGS_PAINTED = [Railing(f"railing: {c} bars, brown handrail", "khrusch_railings_01", 8 * k,
                            (8 * k + 5, 8 * k + 6, 8 * k + 7))
                    for k, c in enumerate(("leaf", "pine", "washed"))]


def is_railing(entry):
    return any("railings" in (t or "") for t in entry.tiles.values())


# ---------------------------------------------------------------------------------------
# Floors
# ---------------------------------------------------------------------------------------
F_PUBLIC = _e("floors", "worn grey-green tiles",
              Floor="floors_interior_tilesandwood_01_014")
F_LAUNDRY = _e("floors", "dark grey tiles",
               Floor="location_restaurant_bar_01_024")
F_UTILITY = _e("floors", "old concrete",                     # ours; see VARIANTS
               Floor="khrusch_floors_01_000")
F_DIRTY = _e("floors", "old concrete, dirty", Floor="khrusch_floors_01_008")
F_FLAT_HALL = _e("floors", "worn grey boards",
                 Floor="industry_railroad_05_044")
F_LIVING = _e("floors", "old boards painted red-brown",
              Floor="industry_railroad_05_023")
F_KITCHEN = _e("floors", "dull grey linoleum",
               Floor="floors_interior_tilesandwood_01_022")
F_BATH = _e("floors", "small grey tiles",
            Floor="location_shop_mall_01_022")
# Ours: ground that lies inside the block (khrusch_odd.py), and what is left of a floor after a fire
GROUND = {name: _e("floors", f"{name} indoors", Floor=f"khrusch_floors_02_{first:03d}")
          for name, first in tile_ruins.ground_index().items()}

# ---------------------------------------------------------------------------------------
# Grime: dirt along the bottom of walls and the floor beside them
# ---------------------------------------------------------------------------------------
GRIME_FLOOR_DARK = _e("grime_floor", "dark dirt",
                      West="overlay_grime_floor_01_000",
                      North="overlay_grime_floor_01_001",
                      East="overlay_grime_floor_01_009",
                      South="overlay_grime_floor_01_008",
                      SouthWest="overlay_grime_floor_01_011",
                      NorthWest="overlay_grime_floor_01_002",
                      NorthEast="overlay_grime_floor_01_003",
                      SouthEast="overlay_grime_floor_01_010")
GRIME_FLOOR_LIGHT = _e("grime_floor", "brown dirt",
                       West="overlay_grime_floor_01_028",
                       North="overlay_grime_floor_01_029",
                       East="overlay_grime_floor_01_037",
                       South="overlay_grime_floor_01_036",
                       SouthWest="overlay_grime_floor_01_039",
                       NorthWest="overlay_grime_floor_01_030",
                       NorthEast="overlay_grime_floor_01_031",
                       SouthEast="overlay_grime_floor_01_038")
GRIME_WALL_DARK = _e("grime_wall", "dark dirt",
                     **{e: f"overlay_grime_wall_01_{i:03d}" for e, i in (
                         ("West", 0), ("North", 1), ("NorthWest", 2), ("SouthEast", 3),
                         ("WestWindow", 8), ("NorthWindow", 9), ("WestDoor", 10),
                         ("NorthDoor", 11), ("WestTrim", 32), ("NorthTrim", 33),
                         ("NorthWestTrim", 34), ("SouthEastTrim", 35), ("WestDoubleLeft", 36),
                         ("WestDoubleRight", 37), ("NorthDoubleLeft", 38),
                         ("NorthDoubleRight", 39))})
GRIME_WALL_LIGHT = _e("grime_wall", "brown dirt",
                      **{e: f"overlay_grime_wall_01_{i:03d}" for e, i in (
                          ("West", 16), ("North", 17), ("NorthWest", 18), ("SouthEast", 19),
                          ("WestWindow", 24), ("NorthWindow", 25), ("WestDoor", 26),
                          ("NorthDoor", 27), ("WestTrim", 40), ("NorthTrim", 41),
                          ("NorthWestTrim", 42), ("SouthEastTrim", 43), ("WestDoubleLeft", 44),
                          ("WestDoubleRight", 45), ("NorthDoubleLeft", 46),
                          ("NorthDoubleRight", 47))})

WIDE_GRIME = [GRIME_WALL_DARK, GRIME_WALL_LIGHT]     # drawn for the wide window too

# ---------------------------------------------------------------------------------------
# Doors, windows, stairs
# ---------------------------------------------------------------------------------------
def _own_door(label, k):
    """Door k of ours (tile_props.DOORS and RICH_DOOR)."""
    return _e("doors", label, **{en: f"khrusch_doors_01_{4 * k + i:03d}" for i, en in
                                 enumerate(("West", "North", "WestOpen", "NorthOpen"))})


# Flat entrances: steel doors, painted brown or green, red primer, or battered grey
DOORS_FLAT = {c: _own_door(f"steel flat door: {c}", d)
              for d, c in enumerate(("brown", "green", "primer", "grey"))}
DOOR_FLAT = DOORS_FLAT["brown"]
DOOR_ODDS = {"abandoned": {"grey": 60, "primer": 30, "brown": 10},      # by flat story
             None: {"brown": 45, "green": 22, "primer": 13, "grey": 20}}
# Doors inside flats: plain white panel doors, no glass
DOOR_INNER = _e("doors", "white panels",
                West="fixtures_doors_01_000",
                North="fixtures_doors_01_001",
                WestOpen="fixtures_doors_01_002",
                NorthOpen="fixtures_doors_01_003")
DOOR_RICH = _own_door("dark red panels", 7)     # vanilla's, but with a lock that needs its key
DOOR_SERVICE = _own_door("service door: steel with louvres", 5)
# Between corridors and stair halls, and on the way in: a steel gate with a wheel (ours)
DOOR_SECTION = _own_door("section door: steel gate", 4)
# From the corridors to the courtyards: steel with a window of wired glass, seen through (ours)
DOOR_YARD = _own_door("yard door: steel, wired glass", 6)
FRAME = _e("door_frames", "white frame",
           West="fixtures_doors_frames_01_000",
           North="fixtures_doors_frames_01_001")
FRAME_DARK = _e("door_frames", "dark frame",
                West="fixtures_doors_frames_01_004",
                North="fixtures_doors_frames_01_005")
# Kitchens and stair halls: a narrow white window, one pane with a small vent pane over it (ours)
WINDOW = _e("windows", "narrow white window",
            West="khrusch_windows_01_016",
            North="khrusch_windows_01_017")
# Living rooms: one squarish window two squares wide, in two halves (ours, build_tiles.py).
# A is the half on the left as you look at it: the west square of a north wall, the south
# square of a west wall. The wall pieces around it have a wider opening (WIDE_WALLS).
WINDOW_WIDE = {h: _e("windows", f"wide white window, half {h}",
                     West=f"khrusch_windows_01_{b:03d}", North=f"khrusch_windows_01_{b + 1:03d}")
               for h, b in (("A", 0), ("B", 8))}
# The same windows with a sunburst grille, for the ground floor: (half, where the sun rises, are we
# looking from the street). Nobody can break them or climb through them
GRILLE_KINDS = [("left", True), ("left", False), ("right", True), ("right", False)]
WINDOW_BARRED = {(h, sun, front): _e("windows", f"barred window {h}, sun {sun}",
                                     West=f"khrusch_windows_02_{24 * g + b:03d}",
                                     North=f"khrusch_windows_02_{24 * g + b + 1:03d}")
                 for g, (sun, front) in enumerate(GRILLE_KINDS)
                 for h, b in (("A", 0), ("B", 8), ("C", 16))}
# What a fire leaves of them, and a doorway without a door
WINDOW_CHARRED = {h: _e("windows", f"charred window frame, half {h}", West=f"khrusch_windows_01_{b:03d}",
                        North=f"khrusch_windows_01_{b + 1:03d}") for h, b in (("A", 24), ("B", 26), ("C", 28))}
NO_DOOR = _e("doors", "open doorway")
CURTAINS_OURS = {(h, st): _e("curtains", f"white curtains {h}, {st}",       # C: narrow window
                             **{side: f"khrusch_curtains_01_{b + 4 * (st == 'open') + k:03d}"
                                for k, side in enumerate(("West", "East", "North", "South"))})
                 for h, b in (("A", 0), ("B", 8), ("C", 16)) for st in ("closed", "open")}
CURTAINS = _e("curtains", "white net curtains",
              West="fixtures_windows_curtains_01_008",
              East="fixtures_windows_curtains_01_009",
              North="fixtures_windows_curtains_01_010",
              South="fixtures_windows_curtains_01_011")
STAIRS = _e("stairs", "concrete steps", **{f"{side}{k + 1}": f"khrusch_stairs_01_{b + k:03d}"
                                          for side, b in (("West", 0), ("North", 8))
                                          for k in range(3)})

BUILDING_TILES = {"ExteriorWall": EXT_WALL, "Door": DOOR_INNER, "DoorFrame": FRAME,
                  "Window": WINDOW, "Curtains": CURTAINS, "Stairs": STAIRS}


# ---------------------------------------------------------------------------------------
# Rooms (Name shown in BuildingEd, InternalName drives loot and zombie spawns)
# ---------------------------------------------------------------------------------------
GRIMY = dict(grime_floor=GRIME_FLOOR_DARK, grime_wall=GRIME_WALL_DARK)


def rooms(dirty=False):
    """Fresh Room objects for the shared spaces of one building. dirty: for its run-down parts."""
    utility = dict(wall=W_UTILITY, floor=F_DIRTY if dirty else F_UTILITY, **(GRIMY if dirty else {}))
    R = {}
    R["corridor"] = corridor_room(0, dirty)
    R["stairhall"] = stairhall_room(0, dirty)
    R["rail"] = RAILING_STEEL
    # The open well and the opening above each flight. No floor, no walls of its own:
    # railings are drawn as wall objects around it.
    R["well"] = Room("Stair well (open)", "stairwell", (40, 40, 60), None, None)
    # The booth over the stairs, on the roof
    R["booth"] = Room("Roof booth", "stairwell", (130, 170, 200), W_UTILITY, F_DIRTY,
                      grime_floor=GRIME_FLOOR_DARK)
    R["laundry"] = Room("Laundry", "laundry", (110, 160, 230), W_LAUNDRY, F_LAUNDRY,
                        **(GRIMY if dirty else dict(grime_floor=GRIME_FLOOR_DARK)))
    R["rubbish"] = Room("Rubbish room", "garbage", (150, 140, 90), W_UTILITY, F_DIRTY, **GRIMY)
    R["storage"] = Room("Storage cages", "storageunit", (170, 150, 120), **utility)
    R["electrical"] = Room("Electrical room", "janitor", (200, 170, 80), **utility)
    return R


def _painted_room(name, internal, colour, paint, dirty):
    """A room of the block's common space. paint: one of CORRIDOR_PAINTS, by number. dirty: with the
    dirt of a run-down part."""
    if dirty:
        return Room(name, internal, colour, DIRTY_PAINTS[paint], F_DIRTY, **GRIMY)
    return Room(name, internal, colour, CORRIDOR_PAINTS[paint], F_UTILITY)


def corridor_room(paint, dirty=False):
    return _painted_room("Corridor", "hall", (120, 190, 170), paint, dirty)


def stairhall_room(paint, dirty=False):
    return _painted_room("Stair hall", "stairwell", (150, 200, 230), paint, dirty)


def passage_room(tag, paint, dirty=False):
    return _painted_room(f"Passage {tag}", "lobby", (170, 210, 160), paint, dirty)


SIDE_ROOMS = {          # beside a passage. kind: (label, internal name, colour, walls, floor)
    "mailroom": ("Mailroom", "post", (230, 200, 120), PAINTS[1], F_PUBLIC),
    "watch": ("Caretaker's post", "khruschroom", (200, 170, 200), PAINTS[2], F_KITCHEN),
    "prams": ("Pram store", "storageunit", (170, 150, 120), W_UTILITY, F_UTILITY),
}


def side_room(kind, tag, dirty=False):
    label, internal, colour, wall, floor = SIDE_ROOMS[kind]
    return Room(f"{label} {tag}", internal, colour, wall, floor,
                **(GRIMY if dirty else dict(grime_floor=GRIME_FLOOR_DARK)))


def flat_rooms(tag="", dirty=False, rng=None):
    """Rooms of one flat. Every flat needs its own Room objects: BuildingEd only puts a
    wall between squares of *different* rooms, so two neighbouring flats sharing a
    'kitchen' room would have no wall between their kitchens.

    - dirty: dark grime in every room, for poor and abandoned flats. The others have brown grime
      in some rooms.
    - rng: pick this flat's wallpaper, hall paint and bathroom tiles from the palettes
      (WALLPAPERS, PAINTS, BATH_TILES), and its grime; without it, the first of each."""
    living = rng.choice(WALLPAPERS) if rng else W_LIVING
    hall = rng.choice(PAINTS) if rng else W_FLAT_HALL
    bath = rng.choice(BATH_TILES) if rng else W_BATH
    t = f"Flat {tag}: " if tag else "Flat: "

    def worn():
        if dirty:
            return GRIMY
        return dict(grime_floor=GRIME_FLOOR_LIGHT if rng is None or rng.random() < 0.6 else None,
                    grime_wall=GRIME_WALL_LIGHT if rng is not None and rng.random() < 0.3 else None)
    # Halls and living rooms have loot lists of their own (ProjectKhrusch_Loot.lua): vanilla's "hall"
    # is a utility closet full of tools and scrap, and the living room is also the bedroom here
    rooms = {"flat_hall": Room(t + "hall", "khruschhall", (210, 180, 140), hall, F_FLAT_HALL,
                               **worn()),
             "living": Room(t + "living room", "khruschroom", (230, 150, 110), living, F_LIVING,
                            **worn()),
             "kitchen": Room(t + "kitchen", "kitchen", (240, 220, 120), W_KITCHEN, F_KITCHEN,
                             **worn()),
             "bath": Room(t + "bathroom", "bathroom", (120, 200, 230), bath, F_BATH, **worn())}
    # Two rooms for the game instead of four. It saves the list of all rooms of the map whenever somebody has
    # walked 8 squares, and flats are nine tenths of ours
    rooms["kitchen"].part_of = rooms["living"]
    rooms["bath"].part_of = rooms["flat_hall"]
    return rooms


# ---------------------------------------------------------------------------------------
# Furniture
# ---------------------------------------------------------------------------------------
BED_DOUBLE = _f("double bed",
                W=[(0, 0, "furniture_bedding_01_030"), (0, 1, "furniture_bedding_01_028"), (1, 0, "furniture_bedding_01_031"), (1, 1, "furniture_bedding_01_029")],
                N=[(0, 0, "furniture_bedding_01_025"), (0, 1, "furniture_bedding_01_024"), (1, 0, "furniture_bedding_01_027"), (1, 1, "furniture_bedding_01_026")],
                E=[(0, 0, "furniture_bedding_01_018"), (0, 1, "furniture_bedding_01_016"), (1, 0, "furniture_bedding_01_019"), (1, 1, "furniture_bedding_01_017")],
                S=[(0, 0, "furniture_bedding_01_021"), (0, 1, "furniture_bedding_01_020"), (1, 0, "furniture_bedding_01_023"), (1, 1, "furniture_bedding_01_022")])
WARDROBE = _f("wardrobe",
              W=[(0, 0, "furniture_storage_01_017"), (0, 1, "furniture_storage_01_016")],
              N=[(0, 0, "furniture_storage_01_018"), (1, 0, "furniture_storage_01_019")],
              E=[(0, 0, "furniture_storage_01_021"), (0, 1, "furniture_storage_01_020")],
              S=[(0, 0, "furniture_storage_01_022"), (1, 0, "furniture_storage_01_023")])
SIDEBOARD = _f("sideboard",
               W=[(0, 0, "furniture_storage_02_033"), (0, 1, "furniture_storage_02_032")],
               N=[(0, 0, "furniture_storage_02_034"), (1, 0, "furniture_storage_02_035")],
               E=[(0, 0, "furniture_storage_02_037"), (0, 1, "furniture_storage_02_036")],
               S=[(0, 0, "furniture_storage_02_038"), (1, 0, "furniture_storage_02_039")])
DRESSER = _f("dresser",
             W=[(0, 0, "furniture_storage_01_012")],
             N=[(0, 0, "furniture_storage_01_013")],
             E=[(0, 0, "furniture_storage_01_014")],
             S=[(0, 0, "furniture_storage_01_015")])
COFFEE_TABLE = _f("coffee table",
                  W=[(0, 0, "furniture_tables_low_01_012")],
                  N=[(0, 0, "furniture_tables_low_01_013")],
                  E=[(0, 0, "furniture_tables_low_01_012")],
                  S=[(0, 0, "furniture_tables_low_01_013")])
TV = _f("TV",
        W=[(0, 0, "appliances_television_01_008")],
        N=[(0, 0, "appliances_television_01_009")],
        E=[(0, 0, "appliances_television_01_010")],
        S=[(0, 0, "appliances_television_01_011")])
SOFA = _f("sofa",
          W=[(0, 0, "furniture_seating_indoor_01_019"), (0, 1, "furniture_seating_indoor_01_018")],
          N=[(0, 0, "furniture_seating_indoor_01_017"), (1, 0, "furniture_seating_indoor_01_016")],
          E=[(0, 0, "furniture_seating_indoor_01_023"), (0, 1, "furniture_seating_indoor_01_022")],
          S=[(0, 0, "furniture_seating_indoor_01_020"), (1, 0, "furniture_seating_indoor_01_021")])
ARMCHAIR = _f("armchair",
              W=[(0, 0, "furniture_seating_indoor_01_008")],
              N=[(0, 0, "furniture_seating_indoor_01_009")],
              E=[(0, 0, "furniture_seating_indoor_01_010")],
              S=[(0, 0, "furniture_seating_indoor_01_011")])
STOVE = _f("stove",
           W=[(0, 0, "appliances_cooking_01_012")],
           N=[(0, 0, "appliances_cooking_01_013")],
           E=[(0, 0, "appliances_cooking_01_014")],
           S=[(0, 0, "appliances_cooking_01_015")])
FRIDGE = _f("fridge",
            W=[(0, 0, "appliances_refrigeration_01_001")],
            N=[(0, 0, "appliances_refrigeration_01_000")],
            E=[(0, 0, "appliances_refrigeration_01_003")],
            S=[(0, 0, "appliances_refrigeration_01_002")])
COUNTER = _f("counter", corners=True,
             W=[(0, 0, "fixtures_counters_01_075")],
             N=[(0, 0, "fixtures_counters_01_077")],
             E=[(0, 0, "fixtures_counters_01_079")],
             S=[(0, 0, "fixtures_counters_01_073")],
             SW=[(0, 0, "fixtures_counters_01_074")],
             NW=[(0, 0, "fixtures_counters_01_076")],
             NE=[(0, 0, "fixtures_counters_01_078")],
             SE=[(0, 0, "fixtures_counters_01_072")])
KITCHEN_SINK = _f("sink",
                  W=[(0, 0, "fixtures_sinks_01_004")],
                  N=[(0, 0, "fixtures_sinks_01_005")],
                  E=[(0, 0, "fixtures_sinks_01_006")],
                  S=[(0, 0, "fixtures_sinks_01_007")])
KITCHEN_TABLE = _f("table",
                   W=[(0, 0, "furniture_tables_high_01_012")],
                   N=[(0, 0, "furniture_tables_high_01_013")],
                   E=[(0, 0, "furniture_tables_high_01_012")],
                   S=[(0, 0, "furniture_tables_high_01_013")])
CHAIR = _f("chair",
           W=[(0, 0, "furniture_seating_indoor_01_056")],
           N=[(0, 0, "furniture_seating_indoor_01_057")],
           E=[(0, 0, "furniture_seating_indoor_01_058")],
           S=[(0, 0, "furniture_seating_indoor_01_059")])
TOILET = _f("toilet",
            W=[(0, 0, "fixtures_bathroom_01_001")],
            N=[(0, 0, "fixtures_bathroom_01_000")],
            E=[(0, 0, "fixtures_bathroom_01_002")],
            S=[(0, 0, "fixtures_bathroom_01_003")])
BATH_SINK = _f("basin",
               W=[(0, 0, "fixtures_sinks_01_015")],
               N=[(0, 0, "fixtures_sinks_01_014")],
               E=[(0, 0, "fixtures_sinks_01_031")],
               S=[(0, 0, "fixtures_sinks_01_030")])
BATHTUB = _f("bath",
             W=[(0, 0, "fixtures_bathroom_01_026"), (1, 0, "fixtures_bathroom_01_027")],
             N=[(0, 0, "fixtures_bathroom_01_025"), (0, 1, "fixtures_bathroom_01_024")],
             E=[(0, 0, "fixtures_bathroom_01_054"), (1, 0, "fixtures_bathroom_01_055")],
             S=[(0, 0, "fixtures_bathroom_01_053"), (0, 1, "fixtures_bathroom_01_052")])
SHOWER_TRAY = _f("shower with a tray",             # vanilla has none for the other walls
                 W=[(0, 0, "fixtures_bathroom_01_033")],
                 N=[(0, 0, "fixtures_bathroom_01_032")])
WASHER = _f("washer",
            W=[(0, 0, "appliances_laundry_01_005")],
            N=[(0, 0, "appliances_laundry_01_004")],
            E=[(0, 0, "appliances_laundry_01_007")],
            S=[(0, 0, "appliances_laundry_01_006")])
DRYER = _f("dryer",
           W=[(0, 0, "appliances_laundry_01_013")],
           N=[(0, 0, "appliances_laundry_01_012")],
           E=[(0, 0, "appliances_laundry_01_015")],
           S=[(0, 0, "appliances_laundry_01_014")])
FOLDING_TABLE = _f("folding table",
                   W=[(0, 0, "furniture_tables_high_01_049"), (0, 1, "furniture_tables_high_01_048")],
                   N=[(0, 0, "furniture_tables_high_01_050"), (1, 0, "furniture_tables_high_01_051")],
                   E=[(0, 0, "furniture_tables_high_01_049"), (0, 1, "furniture_tables_high_01_048")],
                   S=[(0, 0, "furniture_tables_high_01_050"), (1, 0, "furniture_tables_high_01_051")])
WHEELIE_BIN = _f("bin",
                 W=[(0, 0, "trashcontainers_01_001")],
                 N=[(0, 0, "trashcontainers_01_000")],
                 E=[(0, 0, "trashcontainers_01_003")],
                 S=[(0, 0, "trashcontainers_01_002")])
CHUTE = _f("chute hatch (placeholder)",
           W=[(0, 0, "trashcontainers_01_019")],
           N=[(0, 0, "trashcontainers_01_019")],
           E=[(0, 0, "trashcontainers_01_019")],
           S=[(0, 0, "trashcontainers_01_019")])
DUMPSTER = _f("dumpster",
              W=[(0, 0, "trashcontainers_01_009"), (0, 1, "trashcontainers_01_008")],
              N=[(0, 0, "trashcontainers_01_010"), (1, 0, "trashcontainers_01_011")],
              E=[(0, 0, "trashcontainers_01_029"), (0, 1, "trashcontainers_01_028")],
              S=[(0, 0, "trashcontainers_01_030"), (1, 0, "trashcontainers_01_031")])
BAGS = _f("bin bags",
          W=[(0, 0, "trash_01_040")],
          N=[(0, 0, "trash_01_040")],
          E=[(0, 0, "trash_01_040")],
          S=[(0, 0, "trash_01_040")])
BAGS2 = _f("bin bags",
           W=[(0, 0, "trash_01_042")],
           N=[(0, 0, "trash_01_042")],
           E=[(0, 0, "trash_01_042")],
           S=[(0, 0, "trash_01_042")])
LITTER = _f("litter",
            W=[(0, 0, "trash_01_022")],
            N=[(0, 0, "trash_01_022")],
            E=[(0, 0, "trash_01_022")],
            S=[(0, 0, "trash_01_022")])
MATTRESS = _f("old mattress",
              W=[(0, 0, "carpentry_02_076"), (1, 0, "carpentry_02_077")],
              N=[(0, 0, "carpentry_02_079"), (0, 1, "carpentry_02_078")],
              E=[(0, 0, "carpentry_02_076"), (1, 0, "carpentry_02_077")],
              S=[(0, 0, "carpentry_02_079"), (0, 1, "carpentry_02_078")])
BOXES = _f("boxes",
           W=[(0, 0, "furniture_storage_02_016")],
           N=[(0, 0, "furniture_storage_02_017")],
           E=[(0, 0, "furniture_storage_02_018")],
           S=[(0, 0, "furniture_storage_02_019")])
OLD_CHAIR = _f("old chair",
               W=[(0, 0, "furniture_seating_indoor_02_001")],
               N=[(0, 0, "furniture_seating_indoor_02_000")],
               E=[(0, 0, "furniture_seating_indoor_02_003")],
               S=[(0, 0, "furniture_seating_indoor_02_002")])
METAL_SHELF = _f("metal shelves",
                 W=[(0, 0, "furniture_shelving_01_025"), (0, 1, "furniture_shelving_01_024")],
                 N=[(0, 0, "furniture_shelving_01_026"), (1, 0, "furniture_shelving_01_027")],
                 E=[(0, 0, "furniture_shelving_01_025"), (0, 1, "furniture_shelving_01_024")],
                 S=[(0, 0, "furniture_shelving_01_026"), (1, 0, "furniture_shelving_01_027")])
LOCKER = _f("locker",
            W=[(0, 0, "furniture_storage_02_004")],
            N=[(0, 0, "furniture_storage_02_005")],
            E=[(0, 0, "furniture_storage_02_006")],
            S=[(0, 0, "furniture_storage_02_007")])
BOOKCASE = _f("bookcase",
              W=[(0, 0, "furniture_shelving_01_041")],
              N=[(0, 0, "furniture_shelving_01_040")],
              E=[(0, 0, "furniture_shelving_01_042")],
              S=[(0, 0, "furniture_shelving_01_043")])
RUG_RED = _f("rug", layer="FloorFurniture",
             W=[(0, 0, "floors_rugs_01_022"), (0, 1, "floors_rugs_01_018"), (0, 2, "floors_rugs_01_016"), (1, 0, "floors_rugs_01_023"), (1, 1, "floors_rugs_01_019"), (1, 2, "floors_rugs_01_017")],
             N=[(0, 0, "floors_rugs_01_022"), (0, 1, "floors_rugs_01_016"), (1, 0, "floors_rugs_01_021"), (1, 1, "floors_rugs_01_020"), (2, 0, "floors_rugs_01_023"), (2, 1, "floors_rugs_01_017")],
             E=[(0, 0, "floors_rugs_01_022"), (0, 1, "floors_rugs_01_018"), (0, 2, "floors_rugs_01_016"), (1, 0, "floors_rugs_01_023"), (1, 1, "floors_rugs_01_019"), (1, 2, "floors_rugs_01_017")],
             S=[(0, 0, "floors_rugs_01_022"), (0, 1, "floors_rugs_01_016"), (1, 0, "floors_rugs_01_021"), (1, 1, "floors_rugs_01_020"), (2, 0, "floors_rugs_01_023"), (2, 1, "floors_rugs_01_017")])
RUG_GREEN = _f("rug", layer="FloorFurniture",
               W=[(0, 0, "floors_rugs_01_006"), (0, 1, "floors_rugs_01_002"), (0, 2, "floors_rugs_01_000"), (1, 0, "floors_rugs_01_007"), (1, 1, "floors_rugs_01_003"), (1, 2, "floors_rugs_01_001")],
               N=[(0, 0, "floors_rugs_01_006"), (0, 1, "floors_rugs_01_000"), (1, 0, "floors_rugs_01_005"), (1, 1, "floors_rugs_01_004"), (2, 0, "floors_rugs_01_007"), (2, 1, "floors_rugs_01_001")],
               E=[(0, 0, "floors_rugs_01_006"), (0, 1, "floors_rugs_01_002"), (0, 2, "floors_rugs_01_000"), (1, 0, "floors_rugs_01_007"), (1, 1, "floors_rugs_01_003"), (1, 2, "floors_rugs_01_001")],
               S=[(0, 0, "floors_rugs_01_006"), (0, 1, "floors_rugs_01_000"), (1, 0, "floors_rugs_01_005"), (1, 1, "floors_rugs_01_004"), (2, 0, "floors_rugs_01_007"), (2, 1, "floors_rugs_01_001")])
PLANT = _f("plant",
           W=[(0, 0, "vegetation_indoor_01_007")],
           N=[(0, 0, "vegetation_indoor_01_007")],
           E=[(0, 0, "vegetation_indoor_01_007")],
           S=[(0, 0, "vegetation_indoor_01_007")])
LAMP = _f("floor lamp",
          W=[(0, 0, "lighting_indoor_01_058")],
          N=[(0, 0, "lighting_indoor_01_058")],
          E=[(0, 0, "lighting_indoor_01_058")],
          S=[(0, 0, "lighting_indoor_01_058")])
LAMP_BURNING = _f("lamp that burns", **{side: [(0, 0, "khrusch_fixtures_01_006")] for side in "WNES"})
BED_SINGLE = _f("single bed",
                W=[(0, 0, "furniture_bedding_01_028"), (1, 0, "furniture_bedding_01_029")],
                N=[(0, 0, "furniture_bedding_01_027"), (0, 1, "furniture_bedding_01_026")],
                E=[(0, 0, "furniture_bedding_01_016"), (1, 0, "furniture_bedding_01_017")],
                S=[(0, 0, "furniture_bedding_01_023"), (0, 1, "furniture_bedding_01_022")])
SHELF_LOW = _f("low shelf",
               W=[(0, 0, "furniture_shelving_01_023")],
               N=[(0, 0, "furniture_shelving_01_019")],
               E=[(0, 0, "furniture_shelving_01_055")],
               S=[(0, 0, "furniture_shelving_01_051")])
# Ours (build_tiles.py): vanilla's hangs near one end of its square
LIGHT_SWITCH = _f("light switch", layer="WallFurniture",
                  W=[(0, 0, "khrusch_switches_01_000")],
                  N=[(0, 0, "khrusch_switches_01_001")],
                  E=[(0, 0, "khrusch_switches_01_002")],
                  S=[(0, 0, "khrusch_switches_01_003")])
# Ours (build_tiles.py): a red emergency lamp high on the wall; its light comes from
# media/lua/server/ProjectKhrusch_EmergencyLights.lua and works without power
EMERGENCY_LAMP = _f("emergency lamp", layer="WallFurniture",
                    W=[(0, 0, "khrusch_fixtures_01_000")],
                    N=[(0, 0, "khrusch_fixtures_01_001")],
                    E=[(0, 0, "khrusch_fixtures_01_002")],
                    S=[(0, 0, "khrusch_fixtures_01_003")])

# Ours: a steel bank of mailboxes on the wall (a container with vanilla's mail in it)
MAILBOXES = [_f(f"mailboxes, {what}", layer="WallFurniture",
                **{side: [(0, 0, f"khrusch_props_01_{8 + 4 * m + k:03d}")]
                   for k, side in enumerate("WNES")})
             for m, what in enumerate(("blue", "green", "blue, broken open", "green, broken open"))]


def _floor_piece(label, base):
    """A thing on the floor in front of a door, turned to the wall the door is in."""
    return _f(label, layer="FloorFurniture",
              **{side: [(0, 0, f"khrusch_props_01_{base + (side in 'WE'):03d}")] for side in "WNES"})


FOOT_GRATE = _floor_piece("foot grate", 0)
RAG_MAT = _floor_piece("rag mat", 2)
RUNNER = _floor_piece("carpet runner", 4)

# Ours: words and steelwork on north and west walls. The game makes them part of the wall
WALL_PAINT = "WallPaint"


def _on_wall(label, tileset, first, squares):
    """Tiles W, N for each square; square 0 is on the left as you look at the wall, which is the
    south end of a west wall."""
    def tile(q, side):
        return f"{tileset}_{first + 2 * q + (side == 'N'):03d}"
    return _f(label, layer=WALL_PAINT,
              N=[(q, 0, tile(q, "N")) for q in range(squares)],
              W=[(0, squares - 1 - q, tile(q, "W")) for q in range(squares)])


FLOOR_LETTERS = tile_signs.FLOORS           # Cyrillic, from the ground up
SIGN_TILES = "khrusch_signs", "khrusch_names", "khrusch_posters"
SIGNS = {name: _on_wall(f"sign: {name}", tileset, first, squares)
         for tileset, _, sheet in tile_signs.SHEETS
         for name, (first, squares) in tile_signs.sign_index(sheet).items()}
STEELWORK = {name: _on_wall(name, "khrusch_steel_01", 2 * k, 1)
             for k, name in enumerate(tile_steel.STEELWORK)}
POSTERS = {name: _on_wall(name, "khrusch_posters_01", first, squares)
           for name, (first, squares) in tile_posters.index().items()}
# Windows that are only painted on an outer wall (tile_windows.blind_window), by half and curtain; and curtains that hang
# on a wall without a window
BLIND = {(half, state): _on_wall(f"blind window {half}, {state}", "khrusch_blind_01", 4 * h + 2 * s, 1)
         for h, half in enumerate("ABC") for s, state in enumerate(("closed", "open"))}
BARE_CURTAINS = {(half, state): _f(f"curtain on a wall {half}, {state}", layer="WallFurniture",
                                   **{side: [(0, 0, f"khrusch_curtains_01_{8 * h + 4 * s + k:03d}")]
                                      for k, side in enumerate("WENS")})
                 for h, half in enumerate("ABC") for s, state in enumerate(("closed", "open"))}
RUINS = {name: _on_wall(name, "khrusch_ruins_01", 2 * k, 1) for k, name in enumerate(tile_ruins.ON_WALLS)}
# What a fire leaves of vanilla's furniture (ours, blackened): pieces by name, and vanilla's tiles in our order
CHARRED_FROM = []


def _charred(item):
    out = {}
    for side, squares in item.entries.items():
        for at, tile in squares.items():
            if tile not in CHARRED_FROM:
                CHARRED_FROM.append(tile)
            out.setdefault(side, []).append((*at, f"khrusch_burnt_01_{CHARRED_FROM.index(tile):03d}"))
    return _f(f"charred {item.label}", **out)


CHARRED = {item.label: _charred(item) for item in (
    STOVE, FRIDGE, TOILET, BATHTUB, SHOWER_TRAY, BATH_SINK, WASHER, BED_DOUBLE, BED_SINGLE, WARDROBE, SIDEBOARD,
    BOOKCASE, DRESSER, SOFA, ARMCHAIR, TV, KITCHEN_TABLE, CHAIR)}
# Furniture that vanilla doesn't have (tile_models.py)
MODELS = {name: _f(name, **{side: [(i, j, f"khrusch_models_01_{tile_models.index()[name, side] + k:03d}")
                                   for k, (i, j) in enumerate(tile_models.squares(name, side))]
                            for side in tile_models.SIDES})
          for name in tile_models.MODELS}


@lru_cache(maxsize=None)
def power(name, level=0):
    """A machine of the power plant (tile_power.PIECES), or what is on one of its floors."""
    sides = tile_power.PIECES[name][1]
    return _f(name, **{side: [(i, j, tile) for (i, j), tile in tile_power.squares(
        name, side if side in sides else sides[0], level).items()] for side in (sides if len(sides) > 1 else "WNES")})


def machines(tiles):
    """{name: piece} of a tileset of ours that is drawn from models (tile_pieces.py), {(name, floor): piece} for what is
    higher than one"""
    high = {name for name, _, _, _, _, floors in tiles.PIECES if floors > 1}
    return {(name, level) if name in high else name: _f(name, **sides)
            for (name, level), sides in tile_pieces.looks(tiles).items()}


WATERWORKS = machines(tile_water)

POWER_BLOCK = _f("machine", **{side: [(0, 0, tile_power.tile_name(0))] for side in "WNES"})     # can't be seen

# ---------------------------------------------------------------------------------------
# Factory (khrusch_factory.py). Room names are vanilla ones with fitting loot lists:
# metalfabrication, metalshipping, factorystorage, weldingworkshop, controlroom, ...
# ---------------------------------------------------------------------------------------
W_FACTORY = DIRTY_PAINTS[1]
F_FACTORY = _e("floors", "worn concrete slabs", Floor="industry_01_007")
F_DECK = _e("floors", "rusty metal deck", Floor="industry_01_039")
F_BRIDGE = _e("floors", "dark metal grating", Floor="industry_01_012")

def factory_rooms():
    """Shared rooms of one factory; its smaller rooms come from factory_room()."""
    grime = dict(grime_floor=GRIME_FLOOR_DARK)
    return {
        "hall": Room("Factory hall", "metalfabrication", (150, 160, 175), W_FACTORY, F_FACTORY,
                     **grime),
        # The open space above the hall. Vanilla names such rooms "empty" too.
        "void": Room("Open to below", "empty", (40, 40, 60), None, None),
        "deck": Room("Gallery", "metalfabrication", (200, 150, 110), W_FACTORY, F_DECK),
        "bridge": Room("Bridge", "metalfabrication", (170, 120, 90), None, F_BRIDGE),
        "corridor": Room("Factory corridor", "hall", (120, 190, 170), W_FACTORY, F_DIRTY, **GRIMY),
    }


FACTORY_ROOMS = {       # kind: (label, internal name, colour, walls, floor)
    "changing": ("Changing room", "changeroom", (120, 200, 200), W_LAUNDRY, F_LAUNDRY),
    "showers": ("Showers", "bathroom", (120, 200, 230), W_LAUNDRY, F_BATH),
    "canteen": ("Canteen", "cafeteria", (240, 220, 120), CORRIDOR_PAINTS[0], F_KITCHEN),
    "kitchen": ("Canteen kitchen", "cafeteriakitchen", (250, 190, 110), W_KITCHEN, F_KITCHEN),
    "break": ("Break room", "breakroom", (230, 210, 150), CORRIDOR_PAINTS[0], F_KITCHEN),
    "firstaid": ("First aid", "medical", (240, 160, 160), W_BATH, F_BATH),
    "store": ("Parts store", "factorystorage", (170, 150, 120), W_UTILITY, F_UTILITY),
    "loading": ("Loading bay", "metalshipping", (160, 140, 90), W_UTILITY, F_FACTORY),
    "tools": ("Tool store", "metalfabricationstorage", (190, 160, 80), W_UTILITY, F_UTILITY),
    "welding": ("Welding shop", "weldingworkshop", (220, 140, 90), W_UTILITY, F_FACTORY),
    "workshop": ("Workshop", "metalfabrication", (200, 150, 110), W_UTILITY, F_FACTORY),
    "plant": ("Boiler room", "janitor", (200, 120, 100), W_UTILITY, F_FACTORY),
    "control": ("Switch room", "controlroom", (200, 170, 80), W_UTILITY, F_UTILITY),
    "lab": ("Test laboratory", "laboratory", (160, 220, 190), W_BATH, F_BATH),
    "office": ("Office", "office", (210, 180, 140), PAINTS[1], F_LIVING),
    "drawing": ("Drawing office", "office", (220, 190, 150), PAINTS[0], F_LIVING),
    "archive": ("Archive", "officestorage", (170, 160, 130), PAINTS[2], F_LIVING),
}


def factory_room(kind, tag=""):
    label, internal, colour, wall, floor = FACTORY_ROOMS[kind]
    return Room(f"{label} {tag}".strip(), internal, colour, wall, floor, **GRIMY)


def _run(ts, tiles, along):
    """[(x, y, tile)] for numbered tiles of a tileset, laid along x or y."""
    return [(i, 0, f"{ts}_{n:03d}") if along == "x" else (0, i, f"{ts}_{n:03d}")
            for i, n in enumerate(tiles)]


def _machine(label, ts, W, N, E, S):
    """A machine up to several squares long; W and E pieces run along y, N and S along x."""
    return _f(label, W=_run(ts, W, "y"), N=_run(ts, N, "x"), E=_run(ts, E, "y"),
              S=_run(ts, S, "x"))


LATHE = _machine("lathe", "industry_03", (0, 1, 2), (3, 4, 5), (8, 9, 10), (11, 12, 13))
LATHE_BLUE = _machine("lathe", "industry_03", (32, 33, 34), (35, 36, 37), (40, 41, 42),
                      (43, 44, 45))
PRESS = _machine("press", "industry_03", (50,), (51,), (49,), (48,))
PRESS_BLUE = _machine("press", "industry_03", (54,), (55,), (53,), (52,))
VICE_BENCH = _machine("bench with vices", "industry_03", (85, 84), (82, 83), (81, 80), (86, 87))
STEEL_BENCH = _machine("steel bench", "industry_03", (89, 88), (90, 91), (89, 88), (90, 91))
OLD_BENCH = _machine("old bench", "industry_03", (93, 92), (94, 95), (93, 92), (94, 95))
BELT = _machine("belt", "industry_02", (44,), (45,), (44,), (45,))
BELT_PRESS = _machine("belt press", "industry_02", (46,), (47,), (46,), (47,))
OVEN = _f("curing oven", N=_run("industry_02", (48, 49), "x"), S=_run("industry_02", (48, 49), "x"))
ROBOT = _f("robot arm", N=_run("industry_02", (156, 157), "x"),
           W=_run("industry_02", (158, 159), "y"))
BANDSAW = _machine("band saw", "industry_02", (264,), (265,), (266,), (267,))
DRILL = _machine("drill press", "industry_02", (268,), (271,), (270,), (269,))
SWITCHGEAR = _machine("switch cabinets", "industry_02", (171, 172, 163), (168, 169, 170),
                      (167, 167, 167), (161, 161, 161))
TANK = _f("tank", N=_run("industry_02", (280, 281, 282, 283), "x"),
          S=_run("industry_02", (64, 65, 66, 67), "x"),
          W=_run("industry_02", (303, 302, 301, 300), "y"),
          E=_run("industry_02", (295, 294, 293, 292), "y"))
TUMBLER = _machine("mixing drum", "industry_04", (0,), (4,), (2,), (6,))
COLUMN = _machine("steel column", "industry_01", (48,), (49,), (48,), (49,))
COLUMN_LAMP = _f("steel column", **{side: [(0, 0, f"khrusch_fixtures_01_00{4 + (side in 'NS')}")]
                                   for side in "WNES"})     # the same with an emergency lamp
BARREL = _machine("barrel", "industry_01", (22,), (22,), (23,), (23,))
PALLET = _machine("empty pallet", "construction_01", (5,), (5,), (5,), (5,))
PALLET_FULL = _machine("loaded pallet", "construction_01", (4,), (4,), (4,), (4,))
WORKBENCH = _machine("workbench", "location_business_machinery_01", (19, 18), (16, 17),
                     (23, 22), (20, 21))
PEGBOARD = _f("pegboard", layer="WallFurniture",
              W=_run("location_business_machinery_01", (27, 26), "y"),
              N=_run("location_business_machinery_01", (24, 25), "x"),
              E=_run("location_business_machinery_01", (31, 30), "y"),
              S=_run("location_business_machinery_01", (28, 29), "x"))
TOOL_CABINET = _machine("tool cabinet", "location_business_machinery_01", (33,), (32,), (35,),
                        (34,))
CRATE = _machine("crate", "carpentry_01", (16,), (16,), (19,), (19,))
TALL_LOCKER = _machine("metal locker", "furniture_storage_02", (1,), (0,), (3,), (2,))
BENCH_SEAT = _machine("wooden bench", "furniture_seating_indoor_02", (63, 62), (60, 61),
                      (63, 62), (60, 61))
SHOWER = _machine("shower", "fixtures_bathroom_01", (31,), (30,), (23,), (22,))
LONG_TABLE = _machine("long table", "furniture_tables_high_01", (5,), (4,), (5,), (4,))
FOLDING_CHAIR = _machine("folding chair", "furniture_seating_indoor_01", (61,), (60,), (63,),
                         (62,))
DESK = _machine("desk", "furniture_tables_high_01", (25, 24), (26, 27), (29, 28), (30, 31))
CHALKBOARD = _f("chalkboard", layer="WallFurniture",
                N=_run("location_community_school_01", (19, 20, 21), "x"),
                S=_run("location_community_school_01", (27, 28, 29), "x"),
                W=_run("location_community_school_01", (18, 17, 16), "y"),
                E=_run("location_community_school_01", (26, 25, 24), "y"))
SICK_BED = _f("hospital bed", N=_run("furniture_bedding_01", (65, 64), "y"),
              S=_run("furniture_bedding_01", (65, 64), "y"),
              W=_run("furniture_bedding_01", (66, 67), "x"),
              E=_run("furniture_bedding_01", (66, 67), "x"))
SINK_BIG = _machine("industrial sink", "fixtures_sinks_01", (32,), (33,), (34,), (35,))
WINDOW_METAL = _e("windows", "steel frame", West="fixtures_windows_metal_008",
                  North="fixtures_windows_metal_009")

# ---------------------------------------------------------------------------------------
# Map-only tiles: written into the game's map files, never into BuildingEd templates
# (the B41 TileZed has no ceilings tileset). Game spelling, no zero padding.
# ---------------------------------------------------------------------------------------
CEILING = "ceilings_01_0"         # B42: what the TIS tools put above every room
# Flat roofs, as vanilla builds them: concrete over the ceiling tile, some of it stained
ROOF_FLOOR = ["floors_exterior_street_01_17"] * 24 + ["floors_exterior_street_01_16"]
ROOF_GRIME = [f"overlay_grime_floor_01_{i}" for i in (12, 14, 20, 22, 28, 34, 36)]
ROOF_GRIME_SHARE = 7              # percent of roof squares
ROOF_VENT = ["rooftop_furniture_1", "rooftop_furniture_23"]    # a metal box with a cap
GROUND_GRASS = ["blends_natural_01_16", "blends_natural_01_21", "blends_natural_01_22",
                "blends_natural_01_23"]
GROUND_ASPHALT = ["blends_street_01_96", "blends_street_01_101", "blends_street_01_102",
                  "blends_street_01_103"]
GROUND_PAVING = ["floors_exterior_tilesandstone_01_3"]      # concrete slabs
GROUND_SOIL = ["blends_natural_01_64", "blends_natural_01_69", "blends_natural_01_70", "blends_natural_01_71"]

# ---------------------------------------------------------------------------------------
# Variants: tiles that take turns on the map, so that wear doesn't repeat on every square.
# BuildingEd tile name -> ([tile], [odds]). The templates keep the first one.
# ---------------------------------------------------------------------------------------
VARIANTS = {f"khrusch_floors_01_{_v:03d}": ([f"khrusch_floors_01_{_v + _k:03d}" for _k in range(8)], _odds)
            for _v, _odds in ((0, [28, 28, 28, 4, 4, 2, 4, 2]), (8, [25, 25, 24, 5, 5, 6, 5, 5]))}
for _name, (_, _count, _, _odds) in tile_ruins.GROUND.items():
    _first = tile_ruins.ground_index()[_name]
    VARIANTS[GROUND[_name].tile("Floor")] = [f"khrusch_floors_02_{_first + _k:03d}" for _k in range(_count)], _odds
for _plain, _odds in (("bottom", (14, 1)), ("deck", (18, 1))):         # tiles of the swimming pool
    VARIANTS[f"{tile_pool.TILESET}_{tile_pool.index()[_plain]:03d}"] = (
        [f"{tile_pool.TILESET}_{tile_pool.index()[_n]:03d}" for _n in (_plain, _plain + ", stained")], _odds)
for _p, _entry in enumerate(CORRIDOR_PAINTS + DIRTY_PAINTS + list(PLACE_PAINTS.values()) + [W_BURNT]):
    for _f_, _side in enumerate(("West", "North")):        # as in tile_walls.WEAR
        VARIANTS[_entry.tile(_side)] = (
            [_entry.tile(_side)] + [f"khrusch_walls_04_{10 * _p + 2 * _v + _f_:03d}" for _v in range(5)],
            [34, 34, 12, 7, 9, 4] if _entry in DIRTY_PAINTS else [42, 42, 5, 3, 5, 3])


SPOILS_SIGNS = 2, 5             # peeling paint and scrawls, not where a sign is


def vary(tile, x, y, level, sign=False):
    """The variant of a tile for one square, always the same for the same square."""
    if tile not in VARIANTS:
        return tile
    tiles, odds = VARIANTS[tile]
    if sign:
        odds = [0 if i in SPOILS_SIGNS else k for i, k in enumerate(odds)]
    n = zlib.crc32(f"{tile},{x},{y},{level}".encode()) % sum(odds)
    for t, k in zip(tiles, odds):
        n -= k
        if n < 0:
            return t
