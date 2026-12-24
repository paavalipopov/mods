"""Write a Lua test that asks the running server which room is where: python check_rooms.py OUT.lua

The server reads every cell's .lotheader and objects.lua at startup, even with nobody connected. The test
takes 60 random squares per cell from the built map, looks up their rooms in the game and compares the
names; it does the same with the zones, and checks that every crowd (ProjectKhrusch_Crowds.lua) wears
outfits that exist. Start the server with TEST_LUA=OUT.lua and look for "KHRUSCHSRV" in its log.
"""
import glob
import os
import random
import re
import sys
from collections import defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, ".."))
import lotfile as L   # noqa: E402

MAP = os.path.join(HERE, "..", "..", "ProjectKhrusch", "common", "media", "maps", "ProjectKhrusch")
PER_CELL = 60

TEST = """-- Server test, written by Tools/server/check_rooms.py
local SQUARES = {
%s
}
local ZONES = {
%s
}
local function outfits()
    local wrong, known = 0, {}
    for _, female in ipairs({ true, false }) do
        local all = getAllOutfits(female)
        for i = 0, all:size() - 1 do known[all:get(i)] = true end
    end
    for name, crowd in pairs(ZombiesZoneDefinition) do
        for _, entry in pairs(string.find(name, "Khrusch", 1, true) == 1 and crowd or {}) do
            if type(entry) == "table" and not known[entry.name] then
                wrong = wrong + 1
                print("KHRUSCHSRV: no outfit " .. tostring(entry.name) .. " for " .. name)
            end
        end
    end
    print("KHRUSCHSRV: " .. wrong .. " unknown outfits")
end
local function zones(grid)
    local right = 0
    for _, s in ipairs(ZONES) do
        local list, found = grid:getZonesAt(s[1], s[2], s[3]), false
        for i = 0, list and list:size() - 1 or -1 do
            local zone = list:get(i)
            found = found or zone:getType() == s[4] and (zone:getName() or "") == s[5]
        end
        right = right + (found and 1 or 0)
        if not found then
            print("KHRUSCHSRV: no zone " .. s[4] .. " " .. s[5] .. " at " .. s[1] .. "," .. s[2] .. "," .. s[3])
        end
        if s[4] == "ZombiesType" and s[5] ~= "Factory" and s[5] ~= "Farm" and not ZombiesZoneDefinition[s[5]] then
            print("KHRUSCHSRV: nobody belongs to zone " .. s[5])
        end
    end
    print("KHRUSCHSRV: " .. right .. " of " .. #ZONES .. " zones are there")
end
Events.OnServerStarted.Add(function()
    local grid = getWorld():getMetaGrid()
    local buildings, sizes = grid:getBuildings(), {}
    for i = 0, buildings:size() - 1 do
        sizes[#sizes + 1] = buildings:get(i):getRooms():size()
    end
    print("KHRUSCHSRV: buildings " .. buildings:size() .. ", rooms " .. table.concat(sizes, " "))
    local right = 0
    for _, s in ipairs(SQUARES) do
        local room = grid:getRoomAt(s[1], s[2], s[3])
        if room and room:getName() == s[4] then
            right = right + 1
        else
            print("KHRUSCHSRV: wrong room at " .. s[1] .. "," .. s[2] .. "," .. s[3] .. ": "
                .. tostring(room and room:getName()) .. ", not " .. s[4])
        end
    end
    print("KHRUSCHSRV: " .. right .. " of " .. #SQUARES .. " squares have the right room")
    zones(grid)
    outfits()
end)
"""


def main():
    by_cell = defaultdict(list)
    for path in glob.glob(os.path.join(MAP, "*.lotheader")):
        cx, cy = map(int, re.match(r"(\d+)_(\d+)", os.path.basename(path)).groups())
        with open(path, "rb") as fh:
            rooms = L.read_header(fh.read()).rooms
        for r in rooms:
            x, y, w, d = random.choice(r.rects)
            x, y = cx * L.CELL + random.randrange(x, x + w), cy * L.CELL + random.randrange(y, y + d)
            by_cell[x // L.CELL, y // L.CELL].append((x, y, r.level, r.name))
    squares = [s for c in sorted(by_cell) for s in random.sample(by_cell[c], min(PER_CELL, len(by_cell[c])))]
    zones = []
    with open(os.path.join(MAP, "objects.lua")) as fh:
        for line in fh:
            m = re.search(r'name = "(.*?)", type = "(\w+)", x = (\d+), y = (\d+), z = (\d+)', line)
            if m:
                zones.append((int(m[3]) + 1, int(m[4]) + 1, int(m[5]), m[2], m[1]))
    lines = ["\n".join('    { ' + ", ".join(f'"{v}"' if isinstance(v, str) else str(v) for v in s) + ' },'
                       for s in table) for table in (squares, zones)]
    with open(sys.argv[1], "w", newline="\n") as fh:
        fh.write(TEST % tuple(lines))
    print(f"{len(squares)} squares in {len(by_cell)} cells, {len(zones)} zones")


if __name__ == "__main__":
    main()
