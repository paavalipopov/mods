"""Write a Lua test that asks the running server which room is where: python check_rooms.py OUT.lua

The server reads every cell's .lotheader at startup, even with nobody connected. The test takes 60
random squares per cell from the built map, looks up their rooms in the game and compares the names.
Start the server with TEST_LUA=OUT.lua and look for "KHRUSCHSRV" in its log.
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
    with open(sys.argv[1], "w", newline="\n") as fh:
        fh.write(TEST % "\n".join('    { %d, %d, %d, "%s" },' % s for s in squares))
    print(f"{len(squares)} squares in {len(by_cell)} cells")


if __name__ == "__main__":
    main()
