"""The block on the game's own map (the M key): worldmap.xml has the buildings, in the colours the game uses
for their kind, and worldmap-annotations.lua the names of crossings and places.

The format is vanilla's: polygons of whole squares, in cells of 300 x 300 squares whatever the lots' cells
are, clockwise with y down, each with one property that decides its colour."""
import os

import khrusch_block as KB
import khrusch_farm
import khrusch_places as P
import tile_signs as T

CELL = 300
KINDS = {"hospital": "Medical", "market": "RetailAndCommercial", "services": "RetailAndCommercial",
         "canteen": "RestaurantsAndEntertainment", "club": "RestaurantsAndEntertainment",
         "dormitory": "Hospitality", "factory": "Industrial"}
PUBLIC, FLATS = "CommunityServices", "Residential"      # every other place; flats and crossings
LINE = 48                       # height of a line of text at scale 1, in squares of the map


def rectangles(plan):
    """[(x, y, w, h, property, value)] in squares of the world."""
    ox, oy = plan.origin
    near, far, wide = 6, 12, plan.extent + 24               # the road around the block
    out = [(ox - far, oy - far, wide, far - near, "highway", "tertiary"),
           (ox - far, oy + plan.extent + near, wide, far - near, "highway", "tertiary"),
           (ox - far, oy - near, far - near, wide - 2 * near, "highway", "tertiary"),
           (ox + plan.extent + near, oy - near, far - near, wide - 2 * near, "highway", "tertiary")]
    for ij in plan.crossings:
        out.append((*plan.crossing_at(*ij), KB.CROSS, KB.CROSS, "building", FLATS))
    whats = {w: place for (w, _), (place, _) in plan.places.items()}
    for w in KB.wing_list(plan.courts):
        size = (KB.CROSS, KB.WING_L) if w[2] else (KB.WING_L, KB.CROSS)
        place = whats.get(w) or (None if w in plan.wings else "factory")
        out.append((*plan.wing_at(w), *size, "building", KINDS.get(place, PUBLIC) if place else FLATS))
    for ij in plan.factories:
        x, y = plan.crossing_at(*ij)
        out.append((x + KB.CROSS, y + KB.CROSS, KB.WING_L, KB.WING_L, "building", KINDS["factory"]))
    for farm in plan.farms.values():
        out += [(*r, "building", "yes") for r in farm.buildings()]
    return out


def cells(rects):
    """The rectangles, cut at the borders of cells: (cx, cy) -> [(x1, y1, x2, y2, property, value)]"""
    out = {}
    for x, y, w, h, name, value in rects:
        for cy in range(y // CELL, (y + h - 1) // CELL + 1):
            for cx in range(x // CELL, (x + w - 1) // CELL + 1):
                left, top = cx * CELL, cy * CELL
                out.setdefault((cx, cy), []).append((
                    max(x, left) - left, max(y, top) - top, min(x + w, left + CELL) - left,
                    min(y + h, top + CELL) - top, name, value))
    return out


def labels(plan):
    """[(text, x, y, height of a line in squares, rotation, dark)]: the names of crossings and places."""
    out = []
    for i, j in plan.crossings:
        x, y = plan.crossing_at(i, j)
        out.append(("<br>".join(plan.name(i, j)), x + KB.CROSS / 2, y + KB.CROSS / 2, 6, 0, True))
    floors = {}
    for (w, lv), (place, _) in sorted(plan.places.items()):
        floors.setdefault((w, place), []).append(lv)
    for (w, place), on in floors.items():
        text = T.WAYS_TO[place]
        if place not in P.WINGS:
            text += " " + "-".join(dict.fromkeys((T.FLOORS[on[0]], T.FLOORS[on[-1]])))
        x, y = plan.wing_at(w)
        across, along = KB.CROSS / 2, KB.WING_L / 2
        out.append((text, x + (across if w[2] else along), y + (along if w[2] else across),
                    min(7, 80 / len(text)), 90 if w[2] else 0, True))
    for kind, courts in (("factory", plan.factories), ("farm", plan.farms)):
        for ij in courts:
            x, y = plan.crossing_at(*ij)
            middle = KB.CROSS + khrusch_farm.YARD / 2
            out.append((T.WAYS_TO[kind], x + middle, y + middle, 9, 0, kind != "factory"))
    return out


ANNOTATIONS = """-- The names of crossings and places on the in-game map, written by Tools/world_map.py
local LABELS = {
%s
}
return function(mapUI)
	local symbols = mapUI.javaObject:getAPIv3():getSymbolsAPIv2()
	for _, l in ipairs(LABELS) do
		local symbol = symbols:addTranslatedText(l[1], "text-building", l[2], l[3])
		local shade = l[6] and 0.1 or 0.9
		symbol:setRGBA(shade, shade, shade, 1.0)
		symbol:setScale(l[4])
		symbol:setAnchor(0.5, 0.5)
		symbol:setRotation(l[5])
		symbol:setMatchPerspective(true)
		symbol:setApplyZoom(true)
		symbol:setMinZoom(%.2f)
		symbol:setMaxZoom(24.0)
		symbol:setUserDefined(false)
	end
end
"""
MIN_ZOOM = 16.0                 # from here on the letters are big enough to read


def write(plan, folder):
    lines = ['<?xml version="1.0" encoding="UTF-8"?>', '<world version="1.0">']
    for (cx, cy), rects in sorted(cells(rectangles(plan)).items()):
        lines.append(f' <cell x="{cx}" y="{cy}">')
        for x1, y1, x2, y2, name, value in rects:
            lines += ["  <feature>", '   <geometry type="Polygon">', "    <coordinates>"]
            lines += [f'     <point x="{x}" y="{y}"/>' for x, y in ((x1, y1), (x2, y1), (x2, y2), (x1, y2))]
            lines += ["    </coordinates>", "   </geometry>", "   <properties>",
                      f'    <property name="{name}" value="{value}"/>', "   </properties>", "  </feature>"]
        lines.append(" </cell>")
    lines.append("</world>")
    rows = [f'\t{{ "{text}", {x:g}, {y:g}, {height / LINE:.3f}, {turn}, {str(dark).lower()} }},'
            for text, x, y, height, turn, dark in labels(plan)]
    for name, text in (("worldmap.xml", "\n".join(lines) + "\n"),
                       ("worldmap-annotations.lua", ANNOTATIONS % ("\n".join(rows), MIN_ZOOM))):
        with open(os.path.join(folder, name), "w", encoding="utf-8", newline="\n") as fh:
            fh.write(text)
