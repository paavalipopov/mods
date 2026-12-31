"""Furniture and rooms for the places that aren't flats (khrusch_places.py): shops, wards, classrooms,
cells... Tiles are named like in kit.py; most groupings follow TileZed's BuildingFurniture.txt.

Pieces that vanilla draws only for west and north walls stand against a wall we see; `free` ones look the
same from behind, so they may turn any way."""
import tile_growth
import tile_marks
import tile_school
import tile_sewing
from kit import MODELS, WALL_PAINT, _e, _f


def _item(label, ts, W=None, N=None, E=None, S=None, deep=False, wall=False, free=False):
    """A piece of numbered tiles of one tileset. Each side: its tiles, west to east or north to south.
    deep: the piece runs away from its wall, like a bed. wall: it hangs on it. free: E is W, S is N."""
    if free:
        W, N = W or N, N or W
        E, S = E or W, S or N
    sides = {}
    for side, tiles in zip("WNES", (W, N, E, S)):
        if tiles:
            down = (side in "WE") != deep             # along a west wall, or away from a north one
            sides[side] = [((0, k) if down else (k, 0)) + (f"{ts}_{n:03d}",) for k, n in enumerate(tiles)]
    return _f(label, layer="WallFurniture" if wall else "Furniture", **sides)


# Shops
SHOP_COUNTER = _item("counter", "fixtures_counters_01", W=(43,), N=(45,), E=(47,), S=(41,))
SHOP_SHELF = _item("shop shelves", "location_shop_generic_01",
                   W=(75, 74), N=(72, 73), E=(79, 78), S=(76, 77))
GONDOLA = _item("free-standing shop shelves", "location_shop_generic_01",
                W=(15, 14, 13, 12), N=(8, 9, 10, 11), free=True)
WALL_SHELF = _item("shelves on the wall", "location_shop_generic_01",
                   W=(31,), N=(30,), E=(28,), S=(29,), wall=True)
FRIDGE_OPEN = _item("open shop fridge", "location_shop_generic_01", W=(69, 68, 67), N=(64, 65, 66))
FRIDGE_GLASS = _item("fridge with a glass door", "appliances_refrigeration_01",
                     W=(41,), N=(40,), E=(43,), S=(42,))
MEAT_CASE = _item("meat case", "location_shop_generic_01", W=(85, 84, 83), N=(80, 81, 82))
BREAD_CASE = _item("bread case", "location_shop_generic_01", W=(33, 32), N=(34, 35))
DISPLAY = _item("glass counter", "location_shop_generic_01", W=(99,), N=(101,), E=(103,), S=(97,))
PRODUCE_BIN = _item("vegetable bin", "location_shop_generic_01", W=(89,), N=(88,), E=(90,), S=(91,))
PRODUCE_STAND = _item("vegetable stand", "location_shop_generic_01",
                      W=(93,), N=(92,), E=(94,), S=(95,))
MAGAZINES = _item("newspaper stand", "location_shop_generic_01", W=(27, 26), N=(25, 24))
CLOTHES_RAIL = _item("clothes rail", "location_shop_generic_01", W=(49, 48), N=(50, 51), free=True)
CLOTHES_RAILS = _item("double clothes rail", "location_shop_generic_01",
                      W=(37, 36), N=(38, 39), free=True)
CLOTHES_STAND = _item("round clothes stand", "location_shop_generic_01", W=(52,), free=True)
CLOTHES_CLOSET = _item("open wardrobe", "location_shop_generic_01", W=(58, 57, 56), N=(59, 60, 61))
CLOTHES_SHELF = _item("shelf for clothes", "location_shop_generic_01", W=(63,), N=(62,))
SHOE_SHELF = _item("shoe shelf", "location_shop_generic_01", W=(87,), N=(86,))
SEWING_MACHINE, IRONING_BOARD = (
    _f(make.__name__.replace("_", " "), **{side: [(0, 0, f"{tile_sewing.TILESET}_{tile_sewing.index(make, side):03d}")]
                                           for side in tile_sewing.SIDES}) for make in tile_sewing.MODELS)
REGISTER = _item("cash register", "location_shop_accessories_01", W=(0,), N=(1,), E=(3,), S=(2,))
SODA_MACHINE = _item("soda machine", "location_shop_accessories_01", W=(18,), N=(19,))
SNACK_MACHINE = _item("snack machine", "location_shop_accessories_01", W=(16,), N=(17,))
PUBLIC_BENCH = _item("public bench", "location_shop_mall_01",
                     W=(33, 32), N=(34, 35), E=(37, 36), S=(38, 39))
ROUND_TABLE = _item("round table", "furniture_tables_high_01", W=(7,), free=True)
CAFE_CHAIR = _item("cafe chair", "furniture_seating_indoor_02", W=(4,), N=(5,), E=(6,), S=(7,))
BAR = _item("bar counter", "location_restaurant_bar_01", W=(7,), N=(5,), E=(3,), S=(1,))
BAR_SHELF = _item("shelves behind a bar", "location_restaurant_bar_01",
                  W=(39, 38, 37), N=(29, 30, 31))
BAR_STOOL = _item("bar stool", "location_restaurant_bar_01", W=(26,), free=True)
SERVING_LINE = _item("serving line", "location_restaurant_generic_01",
                     W=(29, 28, 27), N=(24, 25, 26), E=(37, 36, 35), S=(32, 33, 34))
RANGE = _item("range", "appliances_cooking_01", W=(41, 40), N=(42, 43), E=(49, 48), S=(50, 51))
FRIDGE_STEEL = _item("steel fridge", "appliances_refrigeration_01",
                     W=(9,), N=(8,), E=(11,), S=(10,))
STEEL_COUNTER = _item("steel counter", "fixtures_counters_01", W=(35,), N=(37,), E=(39,), S=(33,))
BIG_TABLE = _item("table", "furniture_tables_high_01", W=(11, 10), N=(8, 9), free=True)
RED_TABLE = _item("dark table", "furniture_tables_high_01", W=(33, 32), N=(34, 35), free=True)
WHITE_TABLE = _item("white table", "furniture_tables_high_01", W=(39, 38), N=(36, 37), free=True)
OFFICE_CHAIR = _item("office chair", "furniture_seating_indoor_01",
                     W=(49,), N=(50,), E=(48,), S=(51,))
RED_CHAIR = _item("red chair", "furniture_seating_indoor_01", W=(40,), N=(41,), E=(42,), S=(43,))
KID_CHAIR = _item("child's chair", "furniture_seating_indoor_02",
                  W=(12,), N=(13,), E=(14,), S=(15,))
KID_TABLE = _item("child's table", "furniture_tables_low_01", W=(21,), N=(20,), free=True)
METAL_CHAIR = _item("metal chair", "furniture_seating_indoor_01",
                    W=(53,), N=(54,), E=(52,), S=(55,))
OFFICE_DESK = _item("office desk", "location_business_office_generic_01",
                    W=(41, 40), N=(42, 43), E=(47, 46), S=(44, 45))
FILES = _item("filing cabinet", "location_business_office_generic_01",
              W=(17,), N=(16,), E=(25,), S=(24,))
FILES_CREAM = _item("cream filing cabinet", "location_business_office_generic_01",
                    W=(33,), N=(32,), E=(35,), S=(34,))
SCHOOL_DESK = _item("school desk", "location_community_school_01",
                    W=(12,), N=(13,), E=(15,), S=(14,))
SCHOOL_DESK_RED = _item("dark school desk", "location_community_school_01",
                        W=(4,), N=(5,), E=(7,), S=(6,))
COAT_HOOKS = _item("coat hooks", "location_community_school_01",
                   W=(37,), N=(36,), E=(39,), S=(38,), wall=True)
CLOCK = _item("clock", "location_community_school_01",
              W=(33,), N=(32,), E=(35,), S=(34,), wall=True)
COUCH = _item("examination couch", "location_community_medical_01",
              W=(2, 3), N=(1, 0), E=(6, 7), S=(5, 4), deep=True)
SURGERY_TABLE = _item("operating table", "location_community_medical_01",
                      W=(34, 35), N=(33, 32), deep=True, free=True)
DRIP = _item("drip stand", "location_community_medical_01", W=(24,), N=(25,), E=(26,), S=(27,))
SCALE = _item("scales", "location_community_medical_01", W=(8,), N=(9,), E=(10,))
WARD_BED = _item("hospital bed", "location_community_medical_01",
                 W=(22, 23), N=(17, 16), E=(20, 21), S=(19, 18), deep=True)
WHITE_CABINET = _item("metal cabinet", "furniture_storage_02", W=(1,), N=(0,), E=(3,), S=(2,))
CLOTHES_LOCKER = _item("mesh locker", "furniture_storage_02", W=(9,), N=(8,), E=(10,), S=(11,))
YELLOW_LOCKER = _item("yellow locker", "furniture_storage_02", W=(12,), N=(13,), E=(14,), S=(15,))
STEEL_TRUNK = _item("trunk", "furniture_storage_02", W=(29,), N=(28,), E=(31,), S=(30,), free=True)
PALE_BOOKCASE = _item("pale bookcase", "furniture_shelving_01", W=(45,), N=(44,), E=(46,), S=(47,))
WIDE_SHELF = _item("low wide shelf", "furniture_shelving_01", W=(22, 20), N=(16, 18))
PLAIN_BED = _item("plain bed", "furniture_bedding_01", W=(32, 33), N=(35, 34), deep=True, free=True)
BUNK = _item("steel bunk", "furniture_bedding_01", W=(86, 87), N=(85, 84), deep=True, free=True)
CAMP_BED = _item("iron bed", "furniture_bedding_01", W=(66, 67), N=(65, 64), deep=True, free=True)
THEATRE_SEATS = _item("theatre seats", "location_entertainment_theatre_01",
                      W=(0,), N=(1,), E=(2,), S=(3,))
PIANO = _item("piano", "recreational_01", W=(13, 12), N=(8, 9))
PIANO_BENCH = _item("piano bench", "recreational_01", W=(15, 14), N=(10, 11), free=True)
SPEAKER = _item("loudspeaker", "recreational_01", W=(78,), N=(76,), E=(79,), S=(77,))
AMPLIFIER = _item("amplifier", "recreational_01", W=(73,), N=(72,), E=(74,), S=(75,))
MICROPHONE = _item("microphone", "appliances_com_01", W=(71,), N=(69,), E=(70,), S=(68,))
KICK_DRUM = _item("bass drum", "recreational_01", W=(67,), N=(64,), E=(59,), S=(56,))
TOM_DRUM = _item("tom drum", "recreational_01", W=(68,), N=(65,), E=(61,), S=(57,))
SNARE_DRUM = _item("snare drum", "recreational_01", W=(66,), N=(69,), E=(60,), S=(58,))
DRUM_STOOL = _item("drummer's stool", "recreational_01", W=(62,), free=True)
BILLIARDS = _item("billiard table", "recreational_01", W=(7, 6), N=(2, 3), free=True)
WALL_MIRROR = _item("mirror", "walls_decoration_01",
                    W=(3, 2), N=(0, 1), E=(23, 22), S=(20, 21), wall=True)
BARBER_CHAIR = _item("barber's chair", "location_services_beauty_01",
                     W=(1,), N=(2,), E=(0,), S=(3,))
HAIR_DRYER = _item("hair dryer", "location_services_beauty_01", W=(9,), N=(11,), E=(8,), S=(10,))
MEDICINE_CABINET = _item("medicine cabinet", "fixtures_bathroom_01",
                         W=(29,), N=(28,), E=(38,), S=(37,), wall=True)
URINAL = _item("urinal", "fixtures_bathroom_01", W=(9,), N=(8,), E=(11,), S=(10,), wall=True)
PEDESTAL_BASIN = _item("pedestal basin", "fixtures_sinks_01", W=(13,), N=(12,), E=(29,), S=(28,))
HOOP = _item("basketball hoop", "recreational_sports_01",
             W=(25,), N=(24,), E=(27,), S=(26,), wall=True)
WEIGHT_BENCH = _item("weight bench", "recreational_sports_01",
                     W=(42, 43), N=(41, 40), E=(46, 47), S=(45, 44), deep=True)
GYM_MAT = _f("gym mat", layer="FloorFurniture", N=[(0, 0, "recreational_sports_01_035"), (0, 1, "recreational_sports_01_034")])
# A volleyball net along a west or a north edge: its first square, those between, its last
NET_FIRST, NET, NET_LAST = (_item("net", "recreational_sports_01", W=(_w,), N=(_n,))
                            for _w, _n in ((93, 88), (92, 89), (91, 90)))
BALE = _item("straw bale", "vegetation_farm_01", W=(8,), N=(9,), free=True)
BALES = _item("straw bales", "vegetation_farm_01", W=(10,), N=(11,), free=True)
TROUGH = _item("trough", "location_farm_accesories_01", W=(5, 4), N=(6, 7), free=True)
KENNEL = _item("kennel", "location_farm_accesories_01", W=(8,), N=(9,), E=(10,), S=(11,))
PARK_BENCH = _item("bench", "furniture_seating_outdoor_01", W=(3, 2), N=(0, 1), E=(7, 6), S=(4, 5))
TELEVISION = _item("television", "appliances_television_01", W=(0,), N=(1,), E=(2,), S=(3,))
MONITORS = _item("screens", "security_01", W=(5,), N=(4,))
SCREEN_WALL = _item("folding screen", "location_business_office_generic_01",
                    W=(26, 18), N=(27, 19), free=True)
PINBOARD = _item("pinboard", "location_business_office_generic_01",
                 W=(37, 36), N=(38, 39), wall=True)
SOFA_RED = _item("sofa", "furniture_seating_indoor_02",
                 W=(51, 50), N=(48, 49), E=(53, 52), S=(54, 55))
ARMCHAIR_RED = _item("armchair", "furniture_seating_indoor_02", W=(45,), N=(44,), E=(46,), S=(47,))
# Toilet stalls are walls and doors, lower than others: partitions between them, and a door between two posts in front
STALL_WALLS = {side: _e(cat, "toilet stall", **{name: f"fixtures_bathroom_01_{n:03d}" for name, n in (
    ("West", 56), ("North", 60), ("WestDoor", 62), ("NorthDoor", 58))})
    for side, cat in (("exterior", "exterior_walls"), ("interior", "interior_walls"))}
STALL_FRAME = _e("door_frames", "no frame")
STALL_DOOR = _e("doors", "door of a toilet stall", **{side: f"fixtures_bathroom_01_{64 + k:03d}" for k, side in
                                                          enumerate(("West", "North", "WestOpen", "NorthOpen"))})
SOAP = _item("towel box", "fixtures_bathroom_01", W=(17,), N=(16,), E=(15,), S=(14,), wall=True)
RADIO = _item("radio set", "appliances_com_01", W=(57,), N=(56,), E=(59,), S=(58,))
BANK_COUNTER = _item("bank counter", "location_business_bank_01",
                     W=(49, 48), N=(50, 51), E=(53, 52), S=(54, 55))
BANK_WINDOW = _item("bank counter with windows", "location_business_bank_01",
                    W=(25, 24), N=(26, 27), E=(29, 28), S=(30, 31))
DEPOSIT_BOXES = _item("deposit boxes", "location_business_bank_01", W=(40,), N=(41,), wall=True)
LIBRARY_LAMP = _item("table lamp", "lighting_indoor_01", W=(13,), N=(37,), E=(45,), S=(53,))
CHAIR_PLAIN = _item("plain chair", "furniture_seating_indoor_02", W=(1,), N=(0,), E=(3,), S=(2,))
KITCHEN_CABINET = _item("white counter", "location_hospitality_sunstarmotel_02",
                        W=(13,), N=(14,), E=(15,), S=(12,))

# Hospital: by hand, BuildingFurniture.txt doesn't have them
_MED = "location_community_medical_01"
BEDSIDE = _item("bedside cabinet", _MED, W=(36,), N=(37,), E=(38,), S=(39,))
INSTRUMENTS = _item("instrument cabinet", _MED, W=(153, 152), N=(154, 155), E=(246, 247), S=(239, 238))
MORGUE_DRAWERS = _item("morgue drawers", _MED, W=(66,), N=(67,), wall=True)
AUTOPSY_TABLE = _item("autopsy table", _MED, W=(76, 77), N=(79, 78), deep=True, free=True)
DENTIST_CHAIR = _item("dentist's chair", _MED, W=(114, 115), N=(113, 112), deep=True, free=True)
DENTIST_UNIT = _item("dentist's unit", _MED, W=(116, 117), N=(119, 118), deep=True, free=True)
WAITING_SEATS = _item("row of seats", _MED, W=(57, 56), N=(58, 59), E=(61, 60), S=(62, 63))
TROLLEY = _item("instrument trolley", _MED, W=(50,), N=(49,), E=(48,), S=(51,))
STRETCHER = _item("stretcher", _MED, W=(74, 75), N=(73, 72), deep=True, free=True)
MICROSCOPE = _item("microscope", _MED, W=(137,), N=(136,), E=(138,), S=(139,))
LIGHT_BOX = _item("light box", _MED, W=(54,), N=(55,), wall=True)
XRAYS = [_item("x-ray picture", _MED, W=(w,), N=(n,), wall=True)
         for w, n in ((165, 156), (162, 159), (161, 166), (164, 157))]
ANATOMY = _item("anatomy poster", _MED, W=(12,), N=(11,), wall=True)
EYE_CHART = _item("eye chart", _MED, W=(28,), N=(29,), wall=True)
FIRST_AID = _item("first-aid box", _MED, W=(89,), N=(88,), E=(91,), S=(90,), wall=True)
BED_CURTAIN = _item("bed curtain", _MED, W=(45,), N=(41,))        # across the middle of a square, W: north to south
RECEPTION = _item("reception desk", _MED, W=(106, 105, 104), N=(107, 108, 109))
# On one square its stand, on the next its lamp, over a table
SURGERY_LAMP = _f("operating lamp", N=[(0, 0, f"{_MED}_071"), (0, 1, f"{_MED}_070")],
                  W=[(0, 0, f"{_MED}_068"), (1, 0, f"{_MED}_069")])
XRAY_MACHINE = _f("x-ray machine", W=[(0, 1, f"{_MED}_141"), (1, 1, f"{_MED}_142"), (1, 0, f"{_MED}_143")],
                  N=[(1, 0, f"{_MED}_242"), (1, 1, f"{_MED}_241"), (0, 1, f"{_MED}_240")])
# Cells
_POL = "location_community_police_01"
CELL_BED = _item("cell bunk", _POL, W=(25, 24), N=(26, 27), E=(31, 30), S=(28, 29))
CELL_SEAT = _item("cell bench", _POL, W=(33,), N=(34,), E=(35,), S=(32,))
KID_DRAWINGS = _f("children's drawings", layer="WallFurniture", N=[(k, 0, t) for k, t in enumerate(tile_school.DRAWINGS)],
                  W=[(0, k, f"khrusch_school_02_{2 * len(tile_school.FLAT) + k:03d}")
                     for k in range(len(tile_school.DRAWINGS))])

# Civil defense
_ARMY, _OFFICE2, _MACHINES = "location_military_generic_01", "location_business_office_generic_02", "industry_02"
TERMINAL = _item("control desk", "security_01", W=(1,), N=(0,), E=(3,), S=(2,))
ARMY_LOCKER = _item("army locker", _ARMY, W=(23,), N=(22,), E=(31,), S=(30,))
ARMY_CRATE = _item("army crate", _ARMY, W=(1,), N=(0,), free=True)
ARMY_CRATE_UP = _item("army crate on another", _ARMY, W=(3,), N=(2,), free=True)
HAM_RADIO = _item("army radio", "appliances_com_01", W=(9,), N=(8,), E=(11,), S=(10,))
PHONE_BLACK = _item("black telephone", _OFFICE2, W=(4,), N=(5,), E=(6,), S=(7,))
PHONE_RED = _item("red telephone", _OFFICE2, W=(8,), N=(9,), E=(10,), S=(11,))
GENERATOR = _item("old generator", "appliances_misc_01", W=(4,), N=(5,), E=(6,), S=(7,))
WATER_COOLER = _item("water dispenser", "location_business_office_generic_01",
                     W=(48,), N=(49,), E=(56,), S=(57,))
FILTER_UNIT = _item("filter unit", _MACHINES, W=(55,), N=(54,), free=True)
DUCT = _item("air duct", _MACHINES, W=(8,), N=(9,), wall=True)
FIRE_CART = _item("extinguisher on a cart", "industry_03", W=(68,), N=(69,), E=(71,), S=(70,))
OXYGEN_CART = _item("oxygen on a cart", "industry_03", W=(64,), N=(65,), E=(67,), S=(66,))
_TANK = [(0, 0, f"{_MACHINES}_074"), (1, 0, f"{_MACHINES}_075"), (0, 1, f"{_MACHINES}_072"),
         (1, 1, f"{_MACHINES}_073")]
WATER_TANK = _f("water tank", W=_TANK, N=_TANK, E=_TANK, S=_TANK)

# Better flats
_SEATS3, _RUGS = "furniture_seating_indoor_03", "floors_rugs_01"
LEATHER_CHAIR = _item("leather armchair", _SEATS3, W=(40,), N=(41,), E=(42,), S=(43,))
FANCY_CHAIR = _item("carved chair", _SEATS3, W=(44,), N=(45,), E=(46,), S=(47,))
PERSIAN_RUGS = [_f(f"{colour} rug", layer="FloorFurniture", **{side: [
    (0, 0, f"{_RUGS}_{b + 3:03d}"), (1, 0, f"{_RUGS}_{b:03d}"), (0, 1, f"{_RUGS}_{b + 1:03d}"),
    (1, 1, f"{_RUGS}_{b + 2:03d}")] for side in "WNES"})
    for colour, b in (("mauve", 80), ("green", 88), ("red", 96), ("dark", 104))]
PICTURES = [_item("picture", "walls_decoration_01", W=(w,), N=(n,), wall=True)
            for w, n in ((34, 35), (43, 42), (47, 46), (56, 57))]

# Offices and the design bureau
_CHURCH = "location_community_church_small_01"
TYPEWRITER, DRAWING_BOARD, BLOCK_MODEL = MODELS["typewriter"], MODELS["drawing board"], MODELS["model of the block"]
TAPE_CABINET, LOGIC_CABINET = MODELS["tape cabinet"], MODELS["logic cabinet"]
CHESS_BOARD = MODELS["chess board"]
LAID_TABLE = {what: MODELS[f"laid table, {what}"] for what in ("candle", "bowl", "bottle", "eaten", "end")}
SAFE = _item("safe", "location_business_bank_01", W=(43,), N=(42,), E=(45,), S=(44,))
CONSOLE = _item("console", "appliances_com_01", W=(53,), N=(52,), E=(55,), S=(54,))
BUST = _item("bust", "location_entertainment_gallery_02", W=(48,), N=(51,))
LECTERN = _item("lectern", _CHURCH, W=(45,), N=(44,), E=(47,), S=(46,))
RED_BANNER = _item("red banner", _CHURCH, W=(84,), N=(78,), wall=True)
CHESTERFIELD = _item("black armchair", _SEATS3, W=(100,), N=(101,), E=(103,), S=(102,))

# Out of doors, for floors where that is inside (khrusch_odd.py)
_PARK, _ORNAMENTAL, _CAMP, _GRAVES = ("location_community_park_01", "vegetation_ornamental_01", "camping_01",
                                      "location_community_cemetary_01")
SANDBOX, LAUNDRY_LINE, CARPET_FRAME = MODELS["sandbox"], MODELS["laundry line"], MODELS["carpet frame"]
STREET_LAMP = MODELS["street lamp"]


def _spread(label, ts, layer="Furniture", **sides):
    """A piece over several squares. Each side: {(x, y): number of the tile}"""
    return _f(label, layer=layer, **{side: [(x, y, f"{ts}_{n:03d}") for (x, y), n in tiles.items()]
                                     for side, tiles in sides.items()})


SLIDE = _spread("slide", _PARK, N={(0, 0): 17, (0, 1): 16}, W={(0, 0): 18, (1, 0): 19}, S={(0, 0): 31, (0, 1): 30},
                E={(0, 0): 38, (1, 0): 39})
SWINGS = _spread("swings", _PARK, N={(0, 0): 1, (0, 1): 0, (1, 0): 3, (2, 0): 4, (3, 0): 2},
                 W={(0, 0): 13, (1, 0): 14, (0, 1): 12, (0, 2): 11, (0, 3): 10})
SWING_LEGS = _spread("legs of swings", _PARK, N={(0, 0): 1, (0, 1): 0}, W={(0, 0): 13, (1, 0): 14})   # the far end
_ROUND = {(0, 0): 23, (0, 1): 20, (1, 0): 22, (1, 1): 21}
ROUNDABOUT = _spread("roundabout", _PARK, W=_ROUND, N=_ROUND, E=_ROUND, S=_ROUND)
PICNIC = _spread("yard table", _CAMP, N={(0, 0): 9, (0, 1): 8, (1, 0): 11, (1, 1): 10},
                 W={(0, 0): 15, (0, 1): 12, (1, 0): 14, (1, 1): 13})
FLOWERBED = [_item("flowerbed", _ORNAMENTAL, W=(n,), free=True) for n in (16, 17, 18)]
PHONES = _item("telephones", "street_decoration_01", W=(38,), N=(39,), E=(46,), S=(47,))
BUSHES = [_f("bush", **{side: [(0, 0, t)] for side in "WNES"}) for t in (
    "vegetation_foliage_01_009", "vegetation_foliage_01_002", "vegetation_foliage_01_004", "f_bushes_1_064",
    "f_bushes_1_100")]
# Trees stand in two parts, the trunk and its leaves: (tileset, trunk, leaves)
TREES = [tuple(_f(part, **{side: [(0, 0, f"{ts}_{n:03d}")] for side in "WNES"})
               for part, n in (("tree", trunk), ("leaves", crown)))
         for ts, trunk, crown in (("e_riverbirch_1", 2, 14), ("e_americanlinden_1", 2, 14), ("e_riverbirch_1", 1, 13),
                                  ("e_redmaple_1", 1, 13))]


def _edges(label, ts, W, N, E, S):
    return _f(label, layer="FloorFurniture", **{side: [(0, 0, f"{ts}_{n:03d}")] for side, n in
                                                zip("WNES", (W, N, E, S))})


KERB = _edges("kerb", "street_curbs_01", 40, 41, 9, 8)
MANHOLE = _edges("manhole", "street_decoration_01", 15, 15, 15, 15)
DRAIN = _edges("drain", "street_decoration_01", 14, 13, 14, 13)

# Plants that got in: tufts of grass, ferns and weeds on the floor, creepers on W and N walls by size
TUFTS = [_f("weeds", **{side: [(0, 0, t)] for side in "WNES"}) for t in (
    *(f"e_newgrass_1_{n:03d}" for n in (1, 3, 9, 11, 17, 21)), *(f"d_generic_1_{n:03d}" for n in (48, 51, 54, 80, 85, 86)),
    *(f"d_plants_1_{n:03d}" for n in (16, 18, 20, 32, 37, 52)))]
CREEPERS = [_f("creeper", layer="WallPaint", W=[(0, 0, f"f_wallvines_1_{w:03d}")], N=[(0, 0, f"f_wallvines_1_{n:03d}")])
            for w, n in ((24, 26), (25, 27), (30, 32), (31, 33), (36, 38), (37, 39), (42, 44), (43, 45))]
LEAVES = [_edges("dead leaves", "d_floorleaves_1", n, n, n, n) for n in (0, 2, 5, 8)]

# People who had nowhere to go
TENT = _spread("tent", _CAMP, W={(0, 0): 2, (1, 0): 3}, N={(0, 0): 1, (0, 1): 0})
SLEEPING_BAGS = [_spread("sleeping bag", "camping_02", E={(0, 0): b, (1, 0): b + 1}, W={(0, 0): b + 4, (1, 0): b + 5},
                         N={(0, 0): b + 3, (0, 1): b + 2}, S={(0, 0): b + 7, (0, 1): b + 6}) for b in (48, 56, 16, 40)]
WOOD_STOVE = _item("iron stove", "crafted_05", W=(6,), N=(7,), E=(5,), S=(4,))
BURN_BARREL = _item("fire barrel", "crafted_05", W=(58,), free=True)
SANDBAGS = _item("sandbags", "carpentry_02", W=(12,), N=(13,), E=(14,), S=(15,))
WATER_BARREL = _item("water barrel", "carpentry_02", W=(123,), free=True)
PLANTBED = _item("plant bed", "vegetation_indoor_01", W=(8,), free=True)
GRAVE = _spread("grave", _GRAVES, W={(0, 0): 40, (1, 0): 41}, E={(0, 0): 40, (1, 0): 41}, N={(0, 0): 43, (0, 1): 42},
                S={(0, 0): 43, (0, 1): 42})
OPEN_GRAVE = _spread("open grave", _GRAVES, W={(0, 0): 32, (1, 0): 33}, E={(0, 0): 32, (1, 0): 33},
                     N={(0, 0): 35, (0, 1): 34}, S={(0, 0): 35, (0, 1): 34})
CROSS = _item("wooden cross", _GRAVES, W=(38,), N=(39,), E=(37,), S=(36,))

# A building site
_SITE = "construction_01"
MIXER = _item("cement mixer", _SITE, W=(7,), N=(6,), E=(15,), S=(14,))
_SAND = {(0, 0): 67, (0, 1): 64, (1, 0): 66, (1, 1): 65}
SAND_PILE = _spread("sand pile", _SITE, W=_SAND, N=_SAND, E=_SAND, S=_SAND)
LADDER = _item("ladder", "carpentry_02", W=(84,), N=(85,), wall=True)
FLOODLIGHT = _item("floodlight", "lighting_outdoor_01", W=(48,), N=(49,), E=(50,), S=(51,))
BARRIER = _item("barrier", _SITE, W=(9,), N=(8,), free=True)

# Mannequins in everyday clothes: pictures of vanilla's (lab/cut_dummies.py). Vanilla's own are figures in space,
# and in a dark house one sees them through the walls. The side is the one they look at
DUMMIES = [_f(f"dummy {n + 1}", **{look: [(0, 0, f"khrusch_dummies_01_{4 * n + k:03d}")] for k, look in enumerate("NESW")})
           for n in range(12)]

# What halls have on their walls (tile_school.py): drapes of a stage, on the west or north edge of a square, and things
# of any length, square 0 on the left as you look at the wall
DRAPES = {name: _f(f"drape, {name}", W=[(0, 0, f"khrusch_school_01_{2 * k:03d}")],
                   N=[(0, 0, f"khrusch_school_01_{2 * k + 1:03d}")]) for k, name in enumerate(tile_school.DRAPES)}


def _stretch(names, squares):
    first = [2 * tile_school.FLAT.index(name) for name in (names[0], *names[1:2] * (squares - 2), names[2])]
    return _f(names[1], layer=WALL_PAINT, N=[(q, 0, f"khrusch_school_02_{k + 1:03d}") for q, k in enumerate(first)],
              W=[(0, squares - 1 - q, f"khrusch_school_02_{k:03d}") for q, k in enumerate(first)])


CINEMA_SCREEN = _stretch(tile_school.SCREEN, 4)
BARRES = {squares: _stretch(tile_school.BARRE, squares) for squares in (2, 3, 4)}

# Plaster that grows (tile_growth.py). Walls: item q goes to every fourth square, so that a run of them joins, eastwards
# on a north wall and southwards on a west one. Floors: item 3 * (y % 3) + x % 3
_GROWS = {key: f"{tileset}_{n:03d}" for key, (tileset, n) in tile_growth.index().items()}
GROWTH = {kind: [_f("plaster growth", layer=WALL_PAINT, N=[(0, 0, _GROWS[kind, q, "N"])],
                    W=[(0, 0, _GROWS[kind, tile_growth.RUN - 1 - q, "W"])]) for q in range(tile_growth.RUN)]
          for kind in tile_growth.WALLS}
GROWTH_FLOOR = {kind: [_edges("plaster on the floor", tile_growth.ON_FLOORS, *(int(_GROWS[kind, q, None][-3:]),) * 4)
                       for q in range(tile_growth.FIELD ** 2)] for kind in tile_growth.FLOORS}
# On the floor of a corridor (tile_marks.py): {name: item}. The boxes and the words go with N, the others look to a side
_MARKED = {}
for (_name, _side), _n in tile_marks.index().items():
    _MARKED.setdefault(_name, {})[_side] = [(0, 0, f"khrusch_marks_01_{_n:03d}")]
MARKS = {name: _f("marks on the floor", layer="FloorFurniture", **sides) for name, sides in _MARKED.items()}
MOUNDS = [_f("mound of plaster", **{side: [(0, 0, _GROWS["mound", q, None])] for side in "WNES"})
          for q in range(tile_growth.MOUNDS)]
