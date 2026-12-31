"""The block on the game's own map (the M key): worldmap.xml has the buildings, in the colours the game uses
for their kind, and worldmap-annotations.lua the names of wings and places.

The format is vanilla's: polygons of whole squares, clockwise with y down, each with one property that
decides its colour. The game reads worldmap.xml.bin, which has them in cells of 256 x 256 squares; it only
looks whether worldmap.xml is there, and 42.23 fails on every polygon if it has to read that one. In the XML
the cells are 300 x 300.

Cyrillic letters in a Lua file get mangled, so the names are in a translation file, MapLabel.json."""
import json
import os
import struct

import khrusch_block as KB
import khrusch_farm
import khrusch_places as P
import khrusch_power as Power
import tile_signs as T

CELL, XML_CELL = 256, 300
KINDS = {"hospital": "Medical", "market": "RetailAndCommercial", "services": "RetailAndCommercial",
         "canteen": "RestaurantsAndEntertainment", "club": "RestaurantsAndEntertainment",
         "dormitory": "Hospitality", "rich": "Hospitality", **dict.fromkeys(KB.WORKS, "Industrial"),
         "pool": "RestaurantsAndEntertainment",
         **{place: "Industrial" for place in P.WINGS if place.startswith("plant")}}
PUBLIC, FLATS = "CommunityServices", "Residential"      # every other place; flats and crossings
# In a wing with a place the line of its title and that of its name, in squares from the middle of the wing
TITLE_AT, NAME_AT = -2.6, 4.4
LINE = 48                       # height of a line of text at scale 1, in squares of the map


def rectangles(plan):
    """[(x, y, w, h, property, value)] in squares of the world."""
    ox, oy = plan.origin
    near, far, wide = 6, 12, plan.extent + 24               # the road around the block
    out = [] if plan.endless else [(ox - far, oy - far, wide, far - near, "highway", "tertiary"),
                                   (ox - far, oy + plan.extent + near, wide, far - near, "highway", "tertiary"),
                                   (ox - far, oy - near, far - near, wide - 2 * near, "highway", "tertiary"),
                                   (ox + plan.extent + near, oy - near, far - near, wide - 2 * near, "highway",
                                    "tertiary")]
    for ij in plan.crossings:
        out.append((*plan.crossing_at(*ij), KB.CROSS, KB.CROSS, "building", FLATS))
    whats = {w: place for (w, _), (place, _) in plan.places.items()}
    whats.update((w, kind) for ij, kind in plan.factories.items() for w in KB.court_wings(*ij))
    for w in KB.wing_list(plan.courts):
        size = (KB.CROSS, KB.WING_L) if w[2] else (KB.WING_L, KB.CROSS)
        place = whats.get(w)
        out.append((*plan.wing_at(w), *size, "building", KINDS.get(place, PUBLIC) if place else FLATS))
    for ij, kind in plan.factories.items():
        x, y = plan.crossing_at(*ij)
        out.append((x + KB.CROSS, y + KB.CROSS, KB.WING_L, KB.WING_L, "building", KINDS[kind]))
    for x, y in (plan.court_at(*ij) for ij in plan.plants):
        out.append((x, y, Power.W, Power.DEPTH, "building", KINDS["factory"]))
        for at, size in ((Power.TOWER, 12), (Power.CHIMNEY, 5)):
            out.append((x + at[0], y + at[1], size, size, "building", KINDS["factory"]))
    for farm in plan.farms.values():
        out += [(*r, "building", "yes") for r in farm.buildings()]
    return out


def cells(rects, size=CELL):
    """The rectangles, cut at the borders of cells: (cx, cy) -> [(x1, y1, x2, y2, property, value)]"""
    out = {}
    for x, y, w, h, name, value in rects:
        for cy in range(y // size, (y + h - 1) // size + 1):
            for cx in range(x // size, (x + w - 1) // size + 1):
                left, top = cx * size, cy * size
                out.setdefault((cx, cy), []).append((
                    max(x, left) - left, max(y, top) - top, min(x + w, left + size) - left,
                    min(y + h, top + size) - top, name, value))
    return out


def corners(x1, y1, x2, y2):
    return (x1, y1), (x2, y1), (x2, y2), (x1, y2)


def binary(rects):
    """worldmap.xml.bin, version 2: a table of texts, then the cells row by row, -1 for an empty one."""
    texts = ["Polygon"]

    def text(s):
        if s not in texts:
            texts.append(s)
        return texts.index(s)
    by_cell = cells(rects)
    wide, high = (max(c[k] for c in by_cell) + 1 for k in (0, 1))
    body = b""
    for cy in range(high):
        for cx in range(wide):
            if (cx, cy) not in by_cell:
                body += struct.pack("<i", -1)
                continue
            body += struct.pack("<iii", cx, cy, len(by_cell[cx, cy]))
            for *box, name, value in by_cell[cx, cy]:           # one ring of 4 corners, one property
                body += struct.pack("<hBh8h", text("Polygon"), 1, 4, *sum(corners(*box), ()))
                body += struct.pack("<Bhh", 1, text(name), text(value))
    head = b"IGMB" + struct.pack("<5i", 2, CELL, wide, high, len(texts))
    for s in texts:
        head += struct.pack("<h", len(s.encode())) + s.encode()
    return head + body


def places(plan):
    """[(place, its floors, wing)]. A power plant is named in its courtyard instead."""
    floors = {}
    for (w, lv), (place, _) in sorted(plan.places.items()):
        if place in T.WAYS_TO:
            floors.setdefault((w, place), []).append(lv)
    return [(place, on, w) for (w, place), on in floors.items()]


def title(place, on):
    """What is written on maps: a place that has only some of a wing's floors with their letters"""
    if place in P.WINGS:
        return T.WAYS_TO[place]
    return T.WAYS_TO[place] + " " + "-".join(dict.fromkeys((T.FLOORS[on[0]], T.FLOORS[on[-1]])))


def labels(plan):
    """[(place, its first and last floor or -1, x, y, height of a line in squares, rotation, dark)]"""
    out = []
    for place, on, w in places(plan):
        first, last = (-1, -1) if place in P.WINGS else (on[0], on[-1])
        x, y = plan.wing_at(w)
        across, along = KB.CROSS / 2 + (-TITLE_AT if w[2] else TITLE_AT), KB.WING_L / 2
        out.append((place, first, last, x + (across if w[2] else along), y + (along if w[2] else across),
                    min(7, 80 / len(title(place, on))), 90 if w[2] else 0, True))
    for ij, kind in (*plan.factories.items(), *dict.fromkeys(plan.farms, "farm").items()):
        x, y = plan.crossing_at(*ij)
        middle = KB.CROSS + khrusch_farm.YARD / 2
        size = min(9, 80 / len(T.WAYS_TO[kind]))
        out.append((kind, -1, -1, x + middle, y + middle, size, 0, KINDS.get(kind) != "Industrial"))
    for x, y in (plan.court_at(*ij) for ij in plan.plants):
        out.append(("plant", -1, -1, x + Power.W / 2, y + Power.DEPTH / 2, 9, 0, False))
    return out


# Text layers of the game's map differ in their font and in the zooms where they show. "text-street" is
# there at all the zooms where our letters are big enough to read
ANNOTATIONS = """-- The names of wings and places on the in-game map, written by Tools/world_map.py.
-- The texts are in Translate/EN/MapLabel.json.
local ORIGIN = { %g, %g }       -- the middle of the north-west crossing
local HALF = %g                 -- squares from there to the middle of a wing
local HALLS = %s
local PLACES = {                -- what, first floor, last floor, x, y, scale, rotation, dark letters
%s
}

return function(mapUI)
	local symbols = mapUI.javaObject:getAPIv3():getSymbolsAPIv2()
	local function write(text, x, y, scale, rotation, shade, zoom)
		local symbol = symbols:addTranslatedText(text, "text-street", x, y)
		symbol:setRGBA(shade, shade, shade, 1.0)
		symbol:setScale(scale)
		symbol:setAnchor(0.5, 0.5)
		symbol:setRotation(rotation)
		symbol:setMatchPerspective(true)
		symbol:setApplyZoom(true)
		symbol:setMinZoom(zoom)
		symbol:setMaxZoom(24.0)
		symbol:setUserDefined(false)
	end
	local letters = getText("MapLabel_KhruschFloors")
	local titled = {}                   -- wings with a title: their name stands beside it
	for _, p in ipairs(PLACES) do
		titled[math.floor((p[4] - ORIGIN[1]) / HALF + 1.5) .. "/" .. math.floor((p[5] - ORIGIN[2]) / HALF + 1.5)] = true
		local text = getText("MapLabel_Khrusch_" .. p[1])
		if p[2] >= 0 then
			text = text .. " " .. letters:sub(p[2] + 1, p[2] + 1)
			if p[3] > p[2] then text = text .. "-" .. letters:sub(p[3] + 1, p[3] + 1) end
		end
		write(text, p[4], p[5], p[6], p[7], p[8] and 0.1 or 0.9, %.2f)
	end
	local columns = luautils.split(getText("MapLabel_KhruschColumns"), " ")
	for row, name in ipairs(luautils.split(getText("MapLabel_KhruschRows"), " ")) do
		if HALLS then                   -- only stair halls have names
			for column, number in ipairs(columns) do
				local x, y = ORIGIN[1] + 2 * HALF * (column - 1), ORIGIN[2] + 2 * HALF * (row - 1)
				write(name, x, y - 3, %.3f, 0, 0.1, %.2f)
				write(number, x, y + 3, %.3f, 0, 0.1, %.2f)
			end
		end
		for column, number in ipairs(HALLS and {} or columns) do
			local x, y = ORIGIN[1] + HALF * (column - 1), ORIGIN[2] + HALF * (row - 1)
			if (row + column) %% 2 == 1 then     -- a wing. Its number is odd if it runs west to east
				local scale, zoom, across = %.3f, %.2f, column %% 2 == 0
				if titled[column .. "/" .. row] then
					write(name .. "-" .. number, across and x or x - %g, across and y + %g or y,
						scale * 0.8, across and 0 or 90, 0.1, zoom)
				elseif across then
					write(name .. "-" .. number, x, y, scale, 0, 0.1, zoom)
				else
					write(name, x, y - 3.2, scale, 0, 0.1, zoom)
					write(number, x, y + 3.2, scale, 0, 0.1, zoom)
				end
			end
		end
	end
end
"""
PLACE_ZOOM, WING_ZOOM = 15.75, 16.5                 # from here on the letters are big enough to read
NAME_H = 6                                          # squares: a line of a wing's name


def annotations(plan, shift=0):
    rows = [f'\t{{ "{place}", {first}, {last}, {x + shift:.1f}, {y + shift:.1f}, {height / LINE:.3f}, {turn}, '
            f'{str(dark).lower()} }},' for place, first, last, x, y, height, turn, dark in labels(plan)]
    x, y = plan.origin[0] + shift, plan.origin[1] + shift
    return ANNOTATIONS % (x + KB.CROSS / 2, y + KB.CROSS / 2, KB.MODULE / 2, str(plan.endless).lower(), "\n".join(rows),
                          PLACE_ZOOM, 0.9 * NAME_H / LINE, WING_ZOOM, 0.9 * NAME_H / LINE, WING_ZOOM,
                          NAME_H / LINE, WING_ZOOM, NAME_AT, NAME_AT)


def texts(plan):
    """The translation file. The names of wings are in two lists, from north to south and from west to east,
    one for every half courtyard. ProjectKhrusch_Locks.lua has them from here too."""
    n = range(2 * plan.courts + 1)
    out = {"MapLabel_KhruschFloors": T.FLOORS, "MapLabel_KhruschAlphabet": T.ALPHABET}
    if plan.endless:                    # one for every stair hall
        n = range(plan.courts + 1)
        out.update(MapLabel_KhruschRows=" ".join(plan.hall(0, k)[0] for k in n),
                   MapLabel_KhruschColumns=" ".join(plan.hall(k, 0)[1] for k in n))
    else:
        out.update(MapLabel_KhruschRows=" ".join(plan.name((0, k // 2, bool(k % 2)))[0] for k in n),
                   MapLabel_KhruschColumns=" ".join(plan.name((k // 2, 0, not k % 2))[1] for k in n))
    out.update((f"MapLabel_Khrusch_{place}", text) for place, text in T.WAYS_TO.items())
    return json.dumps(out, ensure_ascii=False, indent=4) + "\n"


def write(plan, folder, translations, shift=0):
    """shift: how far south-east of the map files the place is that the map shows (build_map.py, HOME)"""
    rects = [(x + shift, y + shift, *rest) for x, y, *rest in rectangles(plan)]
    lines = ['<?xml version="1.0" encoding="UTF-8"?>', '<world version="1.0">']
    for (cx, cy), found in sorted(cells(rects, XML_CELL).items()):
        lines.append(f' <cell x="{cx}" y="{cy}">')
        for *box, name, value in found:
            lines += ["  <feature>", '   <geometry type="Polygon">', "    <coordinates>"]
            lines += [f'     <point x="{x}" y="{y}"/>' for x, y in corners(*box)]
            lines += ["    </coordinates>", "   </geometry>", "   <properties>",
                      f'    <property name="{name}" value="{value}"/>', "   </properties>", "  </feature>"]
        lines.append(" </cell>")
    lines.append("</world>")
    for path, text in ((os.path.join(folder, "worldmap.xml"), "\n".join(lines) + "\n"),
                       (os.path.join(folder, "worldmap-annotations.lua"), annotations(plan, shift)),
                       (os.path.join(translations, "MapLabel.json"), texts(plan))):
        with open(path, "w", encoding="utf-8", newline="\n") as fh:
            fh.write(text)
    with open(os.path.join(folder, "worldmap.xml.bin"), "wb") as fh:
        fh.write(binary(rects))
