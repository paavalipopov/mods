-- ProjectKhrusch: puts the block together while somebody walks through it (ProjectKhrusch_Plan.lua says how).
--
-- It works like a printer. The map files hold the box of bricks. A few rows before the game loads a piece of the
-- world (8 x 8 squares), this script writes it into the save, as if somebody had been there before. The game then
-- loads it by itself, in the usual way, without a jump and without waiting for a script.
--
--   - Once in every world, a piece of the box is read from the map files and kept in the save, at its own place
--     (keep). Once in every session it is read from there into memory (warm). From then on, putting a copy of it
--     anywhere is just writing a file (write).
--   - The rooms have to be on the game's list before (build), and the cell needs the header of a map file, or the
--     squares don't get their rooms.
--   - The game loads pieces in a thread of its own. While it does, this script may only write files: if both read
--     a piece at the same time, one of them fails (resting).
--   - Nobody may get to a place that isn't printed, or the world breaks. If the printer can't keep up, people run
--     against a wall for a moment (wall).
--   - The game's list of rooms holds only what is near somebody. It writes that list every few steps, the tool that
--     makes rooms goes through all of it every time, and it takes memory.
--   - The game forgets these rooms when it is closed. They are made again when a world is loaded.
--
-- DECISIONS.md, 035, has the reasons and the traps. Single player only.

if isClient() or isServer() or not ProjectKhruschBox then return end

local Plan, Box = ProjectKhruschPlan, ProjectKhruschBox
local M, C, PIECES, CELL = 64, 8, 8, 256        -- squares of a brick and of a piece, pieces along a brick, a cell
local HALL = 15                                 -- squares: how wide a stair hall and a wing are
local HALF = 9                  -- the most rows of pieces that the game loads on each side of somebody. How many it
                                -- does depends on the screen, and that can change from one session to the next
local AHEAD = 1                 -- rows beyond them that have to be there before he goes on
local WISH = 4                  -- more rows in the direction somebody walks
local FAR = 8                   -- rows all around beyond AHEAD that are done when there is nothing else to do
local OPENING = 3               -- milliseconds of a frame after which no other new piece is opened
local BUDGET, HASTE = 4, 12     -- milliseconds of a frame after which no new step begins, for rows of WISH and of AHEAD
local REST = 1500               -- milliseconds before a piece that was just kept is read again. Right after it was
                                -- written, the virus scanner of Windows makes that slow
local WARM = 400                -- pieces in memory, 64 KB each: between this many and twice as many
local EDGE = 0.4                -- squares: how close to an unfinished row somebody can get
local NIGH = 3                  -- squares: from here on there is no time to wait for the virus scanner
local ANCHOR = 60               -- the cell of the two rooms that the block has of its own
local NAMES = 62                -- and that of one room of every kind, while a world is loading (callRooms)
local REACH = 192               -- squares: how far the block reaches around everybody, at least half of that
local DATA = "ProjectKhrusch_Land"
local MARK = "KhruschNew"       -- on the first square of a piece where nobody has been yet
local THERE = "there"
local CORNER = (math.floor((math.max(Box.x, Box.y) + Box.n * M) / CELL) + 9) * CELL / C      -- the first piece printed,
                                -- from west to east and from north to south: eight cells beyond the box. In a cell
                                -- close to the box, the game looks for the trees of the box, and stops with an error

local floor, now, max, abs = math.floor, getTimestampMs, math.max, math.abs
local MODULES = CELL / M        -- along a cell
local grid
local active = false
local newWorld = false

local function key(a, b) return a * 100000 + b end
local function log(text, ...) print("ProjectKhrusch: " .. string.format(text, ...)) end

-- What it did, and the milliseconds of each kind of step (for tests)
ProjectKhruschPrinter = { held = 0, broken = 0, opened = 0, clashes = 0, mended = 0 }
local S = ProjectKhruschPrinter
local function count(what, started)
    local t = S[what] or { n = 0, ms = 0, worst = 0 }
    S[what] = t
    local ms = now() - started
    t.n, t.ms, t.worst = t.n + 1, t.ms + ms, max(t.worst, ms)
end
function S.text()
    local list = {}
    for _, what in ipairs({ "build", "keep", "warm", "write", "open", "plan", "reach", "tick" }) do
        local t = S[what]
        if t and type(t) == "table" then
            list[#list + 1] = string.format("%s %d (%.1f ms, worst %d)", what, t.n, t.ms / max(1, t.n), t.worst)
        end
    end
    return table.concat(list, ", ") .. "; held " .. S.held .. ", broken " .. S.broken .. ", clashes " .. S.clashes
        .. ", mended " .. S.mended
end

-- ---------------------------------------------------------------------------------------
-- Rooms
-- ---------------------------------------------------------------------------------------
local parts = {}                -- brick -> the rooms of its hall, its two wings and its courtyard
local cells = {}                -- cells with rooms of ours: { cx, cy, how many modules are made, all of them are }
local built = {}                -- modules whose rooms are made

-- Goes through the rooms of the map files once, and takes them off the game's list for good
local function unpack()
    local started, all, n = now(), grid:getBuildings(), 0
    parts = {}
    for i = 0, all:size() - 1 do
        local rooms = all:get(i):getRooms()
        for j = 0, rooms:size() - 1 do
            local room = rooms:get(j)
            local x, y = room:getX() - Box.x, room:getY() - Box.y
            local bx, by = floor(x / M), floor(y / M)
            if bx >= 0 and by >= 0 and bx < Box.n and by < Box.n then
                local k = by * Box.n + bx
                parts[k] = parts[k] or { hall = {}, east = {}, south = {}, yard = {} }
                local u, v = x % M, y % M
                local way = u < HALL and (v < HALL and "hall" or "south") or (v < HALL and "east" or "yard")
                local part = parts[k][way]
                part[#part + 1] = room
                n = n + 1
            end
        end
    end
    -- Hordes walk where a room called "hall" goes along the middle of a wing (check_map.py)
    for k = 0, Box.n * Box.n - 1 do
        local x, y = Box.x + k % Box.n * M, Box.y + floor(k / Box.n) * M
        for z = 0, Box.floors - 1 do
            local east, south = grid:getRoomAt(x + 40, y + 7, z), grid:getRoomAt(x + 7, y + 40, z)
            Plan.corridors[k * 16 + z * 2] = east and east:getName() == "hall"
            Plan.corridors[k * 16 + z * 2 + 1] = south and south:getName() == "hall"
        end
    end
    for cx = 0, floor((Box.x + Box.n * M) / CELL) do
        for cy = 0, floor((Box.y + Box.n * M) / CELL) do
            if grid:hasCell(cx - grid:getMinX(), cy - grid:getMinY()) then
                grid:setCellData(cx, cy, IsoMetaCell.new(cx, cy))
            end
        end
    end
    all:clear()                         -- the tool that makes rooms goes through all buildings every time
    log("%d rooms in the box, sorted in %d ms", n, now() - started)
end

local function copyRooms(def, mx, my, part)
    local bx, by = Plan.brick(mx, my)
    local dx, dy = (mx - bx) * M - Box.x, (my - by) * M - Box.y
    for _, room in ipairs(parts[by * Box.n + bx][part]) do
        local copy = RoomDef.new(-1, room:getName())
        copy:copyFrom(room)
        copy:offset(dx, dy)
        copy:setBuilding(def)
        copy:CalculateBounds()
        def:getRooms():add(copy)
    end
end

-- A cell of ours, on the game's list
local function cellAt(cx, cy)
    local k = key(cx, cy)
    if not cells[k] then
        grid:getCellOrCreate(cx - grid:getMinX(), cy - grid:getMinY())
        cells[k] = { cx, cy, bricks = 0, whole = false }
        IsoLot.InfoHeaders:put(cx .. "_" .. cy .. ".lotheader", IsoLot.InfoHeaders:get(Box.header))
    end
    return cells[k]
end

local block                     -- the building that all halls and wings belong to (found)

-- Rooms go onto the list through the tool that the game has for houses that players build. It looks at every room on
-- the list, which takes long, and it throws away rooms at the rim of what is loaded. So all other cells leave the list
-- meanwhile. -> the new buildings
local function enlist(cx, cy, defs)
    local others = {}
    local function leave(x, y)
        if x == cx and y == cy then return end
        others[#others + 1] = { x, y, grid:getCellData(x, y) }
        grid:setCellData(x, y, IsoMetaCell.new(x, y))
    end
    for _, c in pairs(cells) do leave(c[1], c[2]) end
    if block then
        leave(ANCHOR, ANCHOR)
        grid:getBuildings():remove(block)
    end
    BuildingRoomsEditor.Reset()
    local editor = BuildingRoomsEditor.getInstance()
    editor:init(cx * CELL + CELL / 2, cy * CELL + CELL / 2)
    for _, def in ipairs(defs) do
        if def:getRooms():size() > 0 then
            def:CalculateBounds(ArrayList.new())
            editor:copyExistingBuilding(def):setEdited(true)
        end
    end
    editor:applyChanges(true)
    BuildingRoomsEditor.Reset()
    for _, c in ipairs(others) do grid:setCellData(c[1], c[2], c[3]) end
    if block then grid:getBuildings():add(block) end
    -- They must not count as built by a player, or the game ends. And they are explored: our own script fills
    -- them with zombies
    local new, all = {}, grid:getBuildings()
    for i = all:size() - 1, 0, -1 do
        local def = all:get(i)
        if def:isUserDefined() then
            def:setUserDefined(false)
            def:setAlarmed(false)
            def:setAllExplored(true)
            for j = 0, def:getRooms():size() - 1 do def:getRooms():get(j):setExplored(true) end
            new[#new + 1] = def
        end
    end
    return new
end

-- The game hides what is above somebody only where his building reaches. So all halls and wings belong to one
-- building, the block. The game makes the rooms on a building's own list all at once, so there are just two on it,
-- in a cell where nobody goes. They have a common name, because the game looks up all of them when it makes loot.
-- Where a building reaches goes by the size of its rooms: the lower one is as big as the
-- land around the players (reach), the upper one is there because the block has a roof. Both must be near them:
-- whenever a zombie breaks a door, the game goes through every square between the ends of the building to wake
-- people up. With the upper one still in its cell, it stood still for eight seconds on the laptop
local where = {}                -- player -> { px, py, the direction of his last steps, which rows are done }
local reached                   -- where they were when the size was set

local function found()
    local low, high
    for _, part in pairs(parts) do
        for _, room in ipairs(part.hall) do
            if not low or room:getZ() < low:getZ() then low = room end
            if not high or room:getZ() > high:getZ() then high = room end
        end
    end
    grid:getCellOrCreate(ANCHOR - grid:getMinX(), ANCHOR - grid:getMinY())
    local def = BuildingDef.new()
    for _, room in ipairs({ low, high }) do
        local copy = RoomDef.new(-1, "hall")
        copy:copyFrom(room)
        copy:setName("hall")
        copy:getRects():clear()
        copy:getRects():add(RoomDef.RoomRect.new(ANCHOR * CELL + 8, ANCHOR * CELL + 8, 8, 8))
        copy:setBuilding(def)
        copy:CalculateBounds()
        def:getRooms():add(copy)
    end
    block = enlist(ANCHOR, ANCHOR, { def })[1]
    block:setKeyId(ModData.getOrCreate(DATA).key)       -- doors of prison cells and their keys have it
    reached = nil
end

-- While a world loads, the game notes the names of all rooms on its list. It picks loot by them, and later it writes a
-- line to console.txt for every container in a room that it doesn't know. By then the rooms of the box are off the list,
-- so there is one small room with every name in a cell of its own, until the world is loaded
local function callRooms()
    local def, seen, n = BuildingDef.new(), {}, 0
    for _, part in pairs(parts) do
        for _, rooms in pairs(part) do
            for _, room in ipairs(rooms) do
                local name = room:getName()
                if not seen[name] then
                    seen[name] = true
                    local copy = RoomDef.new(-1, name)
                    copy:copyFrom(room)
                    copy:setName(name)
                    copy:getRects():clear()
                    copy:getRects():add(RoomDef.RoomRect.new(NAMES * CELL + 8 + n % 30 * 8, NAMES * CELL + 8 + floor(n / 30) * 8, 4, 4))
                    copy:setBuilding(def)
                    copy:CalculateBounds()
                    def:getRooms():add(copy)
                    n = n + 1
                end
            end
        end
    end
    grid:getCellOrCreate(NAMES - grid:getMinX(), NAMES - grid:getMinY())
    enlist(NAMES, NAMES, { def })
end

local function dismissRooms()
    if not grid then return end
    local all = grid:getBuildings()
    for i = all:size() - 1, 0, -1 do
        local def = all:get(i)
        if floor(def:getX() / CELL) == NAMES and floor(def:getY() / CELL) == NAMES then all:remove(def) end
    end
    grid:setCellData(NAMES, NAMES, IsoMetaCell.new(NAMES, NAMES))
end

local function reach()
    local far = not reached
    for n, w in pairs(where) do
        local r = reached and reached[n]
        far = far or not r or max(abs(w[1] - r[1]), abs(w[2] - r[2])) * C > REACH / 2
    end
    if not far or not block then return end
    local started = now()
    reached = {}
    for n, w in pairs(where) do reached[n] = { w[1], w[2] } end
    for i = 0, 1 do
        local room = block:getRooms():get(i)
        local size = room:getZ() > 0 and C / 2 or REACH
        room:getRects():clear()
        for _, r in pairs(reached) do
            room:getRects():add(RoomDef.RoomRect.new(r[1] * C - size, r[2] * C - size, 2 * size, 2 * size))
        end
        room:CalculateBounds()
    end
    block:CalculateBounds(ArrayList.new())
    count("reach", started)
end

-- The clothes of zombies go by zones. The map files have them for the box only. Those of the type "Ranch" are for animals,
-- which ProjectKhrusch_Herds.lua brings
local function mark(mx, my)
    local bx, by = Plan.brick(mx, my)
    for _, zone in ipairs(Box.zones[by * Box.n + bx] or {}) do
        local x, y, z, there = mx * M + zone[3], my * M + zone[4], zone[5], zone[2] == "Ranch"
        local found = grid:getZonesAt(x + 1, y + 1, z)          -- from an earlier session
        for i = 0, (found and found:size() or 0) - 1 do there = there or found:get(i):getName() == zone[1] end
        if not there then getWorld():registerZone(zone[1], zone[2], x, y, z, zone[6], zone[7]) end
    end
end

-- The game saves pieces and the player as it goes along, but what a world knows only when somebody sleeps or leaves. So
-- after a crash it wouldn't know any more where he is and which bricks stand there. That is why a file of its own
-- (in Zomboid/mod_storage) says it too: a line for every brick before anything of it is printed ("504 492 272;": the
-- module and its brick), and one whenever a cell is made or forgotten ("+ 126 123;", "- 126 123;")
local noted = {}                -- modules that are in the save or in that file
local lately = {}               -- cells that were there when the world was left, in whatever way

-- The block must go on if something is wrong with the file
local function careful(f)
    return function(...)
        local ok, err = pcall(f, ...)
        if not ok then log("its file failed: %s", tostring(err)) end
    end
end

local function fileName()
    local name, sum = tostring(getWorld():getGameMode()) .. "-" .. tostring(getWorld():getWorld()), 0
    for i = 1, #name do sum = (sum * 31 + string.byte(name, i)) % 1000000007 end
    return "ProjectKhrusch_Bricks_" .. string.gsub(name, "[^%w%-_]", "_") .. "_" .. sum .. ".txt"
end

local writeLines = careful(function(lines, more)
    local file = #lines > 0 and getFileWriter(fileName(), true, more)
    if not file then return end
    for _, line in ipairs(lines) do file:writeln(line) end
    file:close()
end)

local function note(cx, cy)
    local lines = {}
    for mx = cx * MODULES, cx * MODULES + MODULES - 1 do
        for my = cy * MODULES, cy * MODULES + MODULES - 1 do
            local k, bx, by = key(mx, my), Plan.brick(mx, my)
            if not noted[k] then lines[#lines + 1] = mx .. " " .. my .. " " .. by * Box.n + bx .. ";" end
            noted[k] = true
        end
    end
    lines[#lines + 1] = "+ " .. cx .. " " .. cy .. ";"
    writeLines(lines, true)
end

-- At the beginning. If a brick is in both, the save is right. If the save has all of them, the file begins anew
local readNotes = careful(function(data)
    local head, n, taken = data.version .. " " .. data.seed .. " " .. data.key, 0, data.taken
    local file = not newWorld and getFileReader(fileName(), false) or nil
    local isMine = file and file:readLine() == head
    local line = isMine and file:readLine()
    lately = {}
    while line do
        local mx, my, brick = string.match(line, "^(%d+) (%d+) (%d+);$")
        local k = mx and key(tonumber(mx), tonumber(my))
        if k and not taken[k] and tonumber(brick) < Box.n * Box.n then taken[k], n = tonumber(brick), n + 1 end
        local sign, cx, cy = string.match(line, "^([%+%-]) (%d+) (%d+);$")
        if sign then lately[key(tonumber(cx), tonumber(cy))] = sign == "+" and { tonumber(cx), tonumber(cy) } or nil end
        line = file:readLine()
    end
    if file then file:close() end
    if n == 0 then writeLines({ head }, false) end
    noted = {}
    for k in pairs(taken) do noted[k] = true end
    if n > 0 then log("the save doesn't know %d bricks, so the game must have crashed. Its file knows them", n) end
end)

-- Makes the rooms of a brick. Whenever rooms are added to a cell, the ones that it already has are made anew, with other
-- numbers. So all of a cell must be there before the game loads the first square of it (unbuilt), and they can join
-- the block only then. Sheds and the like in a courtyard stay buildings of their own, but a factory is open to its wings
local isFactory = {}            -- bricks with the courtyard of one
for _, big in ipairs(Box.big) do
    for _, brick in ipairs(big.kind ~= "plant" and big.bricks or {}) do isFactory[brick] = true end
end

local function build(mx, my)
    local started = now()
    built[key(mx, my)] = true
    Plan.settle(mx, my)
    local cx, cy = floor(mx / MODULES), floor(my / MODULES)
    local cell = cellAt(cx, cy)
    if not block then found() end
    local house, yard = BuildingDef.new(), BuildingDef.new()
    local bx, by = Plan.brick(mx, my)
    copyRooms(house, mx, my, "hall")
    copyRooms(house, mx, my, "east")
    copyRooms(house, mx, my, "south")
    copyRooms(isFactory[by * Box.n + bx] and house or yard, mx, my, "yard")
    enlist(cx, cy, { house, yard })
    mark(mx, my)
    cell.bricks = cell.bricks + 1
    if cell.bricks == MODULES * MODULES then
        local all = grid:getBuildings()
        for i = all:size() - 1, 0, -1 do
            local def = all:get(i)
            local x, y = def:getX(), def:getY()
            if floor(x / CELL) == cx and floor(y / CELL) == cy and x % M == 0 and y % M == 0 then
                for j = 0, def:getRooms():size() - 1 do def:getRooms():get(j):setBuilding(block) end
                all:remove(def)
            end
        end
        cell.whole = true
        note(cx, cy)
    end
    count("build", started)
end

S.test, S.cellAt = build, function(cx, cy) return cellAt(cx, cy) end
function S.isBlock(building) return building:getDef() == block end      -- for client/ProjectKhrusch_Fumes.lua

function S.size()
    local n = 0
    for _ in pairs(cells) do n = n + 1 end
    return n .. " cells, " .. grid:getBuildings():size() .. " buildings"
end

-- The next module whose rooms are missing in the cell of this one, nil if all are there
local function unbuilt(mx, my)
    local k = key(floor(mx / MODULES), floor(my / MODULES))
    if cells[k] and cells[k].whole then return end
    local x, y = floor(mx / MODULES) * MODULES, floor(my / MODULES) * MODULES
    for dx = 0, MODULES - 1 do
        for dy = 0, MODULES - 1 do
            if not built[key(x + dx, y + dy)] then return x + dx, y + dy end
        end
    end
end

-- All rooms of the cell that this module is in. -> how many buildings it took
local function complete(mx, my)
    local n, a, b = 0, unbuilt(mx, my)
    while a do
        build(a, b)
        n = n + 1
        a, b = unbuilt(mx, my)
    end
    return n
end

-- ---------------------------------------------------------------------------------------
-- Pieces
-- ---------------------------------------------------------------------------------------
local done = {}                 -- pieces of the world that are in the save. THERE: from an earlier session, not looked at yet
local ready = {}                -- those whose rooms are there as well
local kept = {}                 -- pieces of the box that are, and when they got there
local warm, cool = {}, {}       -- pieces of the box in memory, ready to be written. The cool ones go next
local warmth = 0                -- how many are in the first

local function source(px, py)
    local mx, my = floor(px / PIECES), floor(py / PIECES)
    local bx, by = Plan.brick(mx, my)
    return Box.x / C + bx * PIECES + px % PIECES, Box.y / C + by * PIECES + py % PIECES
end

local isTall = {}               -- modules of the map files with a chimney
for _, at in ipairs(ProjectKhruschPlants) do isTall[floor(at[1] / M) * 1000 + floor(at[2] / M)] = true end

-- If the game reads a piece at the same time after all, there is nothing in this one. The game writes the error to
-- console.txt, and the script goes on. So look before using it
local function clashed(chunk)
    if chunk:getGridSquare(0, 0, 0) then return false end
    S.clashes = S.clashes + 1
    local till = now() + 5                      -- let the game finish
    while now() < till do end
    return true
end

-- Reads a piece of the box from the map files and keeps it in the save. Its containers are empty and unexplored:
-- the game fills them when somebody opens one
local function keep(sx, sy)
    local started = now()
    if IsoChunk.FileExists(sx, sy) then
        kept[key(sx, sy)] = 0
        return
    end
    local chunk = IsoChunk.new(getCell())
    chunk:assignLoadID()
    chunk:setMinMaxLevel(0, isTall[floor(sx * C / M) * 1000 + floor(sy * C / M)] and Box.tallest - 1 or 7)
    chunk:LoadChunk(sx, sy, nil)
    if clashed(chunk) then return end
    chunk:getGridSquare(0, 0, 0):getModData()[MARK] = true
    chunk:Save(false)
    kept[key(sx, sy)] = now()
    count("keep", started)
end

local function remember(k, data)
    if warmth >= WARM then warm, cool, warmth = {}, warm, 0 end
    warm[k], warmth = data, warmth + 1
end

local function recall(k)
    local data = warm[k]
    if not data and cool[k] then
        data = cool[k]
        cool[k] = nil
        remember(k, data)
    end
    return data
end

-- Reads it from the save into memory
local function heat(sx, sy)
    local started = now()
    local data = IsoChunk.SafeRead(sx, sy, nil)
    local chunk = IsoChunk.new(getCell())
    chunk:assignLoadID()
    chunk:LoadFromBuffer(sx, sy, data)              -- after that it stands at its end, as writing needs it
    if clashed(chunk) then return end
    remember(key(sx, sy), data)
    count("warm", started)
end

local function write(px, py, data)
    local started = now()
    IsoChunk.SafeWrite(px, py, data)
    done[key(px, py)] = true
    count("write", started)
end

local function isDone(px, py)
    local k = key(px, py)
    if ready[k] then return true end
    if done[k] == nil then done[k] = IsoChunk.FileExists(px, py) and THERE end
    ready[k] = done[k] == true and not unbuilt(floor(px / PIECES), floor(py / PIECES)) or nil
    return ready[k]
end

-- Until version 0.5, clashes left empty files. The game can't read them, and there would be a hole in the building
local function check(px, py)
    local good = IsoChunk.validateByteBufferHeader(IsoChunk.SafeRead(px, py, nil)) == true
    done[key(px, py)] = good
    if not good then
        S.mended = S.mended + 1
        log("the piece at %d, %d was empty and is made again", px * C, py * C)
    end
end

-- One step towards a piece of the world. Returns true when there is nothing left to do, false when it has to wait.
-- calm: the game isn't loading. hurry: don't wait for a virus scanner
local function step(px, py, calm, hurry)
    local mx, my = unbuilt(floor(px / PIECES), floor(py / PIECES))
    if mx then
        if not calm then return false end
        build(mx, my)
        return
    end
    if isDone(px, py) then return true end
    if done[key(px, py)] == THERE then return check(px, py) end
    local sx, sy = source(px, py)
    local k = key(sx, sy)
    local data = recall(k)
    if data then
        write(px, py, data)
        return true
    end
    if not calm then return false end
    if not kept[k] then
        keep(sx, sy)
    elseif hurry or now() - kept[k] > REST then
        heat(sx, sy)
    else return false end
end

-- ---------------------------------------------------------------------------------------
-- When
-- ---------------------------------------------------------------------------------------
local near, more, far = {}, {}, {}      -- pieces to do: those that have to be there, wishes, and the rest (nil: not
                                        -- planned yet)
local maps = {}                 -- player -> { from px, py, everything is loaded }

-- Is this a piece of a courtyard? There is nothing above the ground
local function isYard(px, py)
    return px % PIECES >= 2 and py % PIECES >= 2
end

-- Has the loader read all pieces that the game wants? The last square that it makes of each has to be there. Pieces
-- wait for a while then, until the game puts them into the world one by one
local function allRead()
    local list = ArrayList.new()
    list:addAll(IsoChunkMap.SharedChunks:values())
    for i = 0, list:size() - 1 do
        local chunk = list:get(i)
        local sq = chunk:getGridSquare(7, 7, 0)
        if not sq then return false end
        if not isYard(floor(sq:getX() / C), floor(sq:getY() / C)) and not chunk:getGridSquare(7, 7, 6) then return false end
    end
    return true
end

-- Has the area moved that the game loads around somebody? This has to be asked in every frame: whoever steps over the
-- line between two pieces and right back again leaves the area as it was, but the game reads two rows for it
local function watch()
    for n = 0, getNumActivePlayers() - 1 do
        local map = getCell():getChunkMap(n)
        local x, y, m = map:getWorldXMin(), map:getWorldYMin(), maps[n]
        if not m or m[1] ~= x or m[2] ~= y then maps[n], maps.read = { x, y, false }, 0 end
    end
end

-- Is the game's loader at rest? It is when no piece is missing around anybody, or when it has read the missing ones
-- since the last frame at the latest. It gets new work only when the area moves, and that doesn't happen while a script
-- runs
local function resting()
    if getNumActivePlayers() == 0 then return allRead() end
    local missing = false
    for n = 0, getNumActivePlayers() - 1 do
        local map, m = getCell():getChunkMap(n), maps[n]
        if not m[3] then
            local wide = floor(map:getWidthInTiles() / C)
            m[3] = true
            for i = 0, wide - 1 do
                for j = 0, wide - 1 do
                    if m[3] and not map:getChunk(i, j) then m[3] = false end
                end
            end
        end
        missing = missing or not m[3]
    end
    if not missing then return true end
    if maps.read < 2 then maps.read = allRead() and maps.read + 1 or 0 end
    return maps.read >= 2
end

-- Calls f for the pieces on the rim of a square of 2 r + 1 pieces
local function ring(w, r, f)
    if r == 0 then f(w[1], w[2]) return end
    for d = -r, r - 1 do
        f(w[1] + d, w[2] - r)
        f(w[1] + r, w[2] + d)
        f(w[1] - d, w[2] + r)
        f(w[1] - r, w[2] - d)
    end
end

local seen = {}

-- -> a function that puts pieces on a list, unless they are finished or on a list already
local function want(list)
    return function(px, py)
        local k = key(px, py)
        if ready[k] or seen[k] or px < CORNER or py < CORNER then return end
        seen[k] = true
        if not isDone(px, py) then list[#list + 1] = { px, py } end
    end
end

local function plan()
    near, more, far, seen = {}, {}, nil, {}
    local rim, add = HALF + AHEAD, want(near)
    for r = 0, rim do
        for _, w in pairs(where) do ring(w, r, add) end
    end
    add = want(more)
    for r = rim + 1, rim + WISH do
        for _, w in pairs(where) do
            for d = -rim, rim do
                add(w[1] + (w[3] ~= 0 and w[3] * r or d), w[2] + (w[3] ~= 0 and d or w[4] * r))
            end
        end
    end
end

-- The rest can wait until there is nothing else to do
local function planFar()
    far = {}
    local add = want(far)
    for r = HALF + AHEAD + 1, HALF + AHEAD + FAR do
        for _, w in pairs(where) do ring(w, r, add) end
    end
end

-- A cell has more than ten thousand rooms, 10 MB. So it is forgotten when nobody is near, and made again when
-- somebody comes back
local function forget(c)
    local cx, cy, all = c[1], c[2], grid:getBuildings()
    cells[key(cx, cy)] = nil
    grid:setCellData(cx, cy, IsoMetaCell.new(cx, cy))
    for i = all:size() - 1, 0, -1 do
        local def = all:get(i)
        if floor(def:getX() / CELL) == cx and floor(def:getY() / CELL) == cy then all:remove(def) end
    end
    for dx = 0, MODULES - 1 do
        for dy = 0, MODULES - 1 do built[key(cx * MODULES + dx, cy * MODULES + dy)] = nil end
    end
    for px = cx * CELL / C, (cx + 1) * CELL / C - 1 do
        for py = cy * CELL / C, (cy + 1) * CELL / C - 1 do ready[key(px, py)] = nil end
    end
end

-- The game keeps every room that it has ever made on another list. Those without squares go
local function clearRooms()
    local all, live = getCell():getRoomList(), ArrayList.new()
    for i = 0, all:size() - 1 do
        local room = all:get(i)
        if not room:getSquares():isEmpty() then live:add(room) end
    end
    all:clear()
    all:addAll(live)
end

local function park()
    local gone = {}
    for _, c in pairs(cells) do
        local close = false
        for _, w in pairs(where) do
            local d = max(c[1] * CELL - w[1] * C, w[1] * C - c[1] * CELL - CELL,
                c[2] * CELL - w[2] * C, w[2] * C - c[2] * CELL - CELL)
            close = close or d < (HALF + AHEAD + FAR + 2) * C + M
        end
        if not close then gone[#gone + 1] = c end
    end
    local lines = {}
    for i, c in ipairs(gone) do
        forget(c)
        lines[i] = "- " .. c[1] .. " " .. c[2] .. ";"
    end
    if #gone > 0 then clearRooms() end
    writeLines(lines, true)
end

-- Everything that the game loads around a place, at once. First all pieces of the box, then the copies: by then the
-- virus scanner is through with the first
function ProjectKhruschPrintAround(x, y)
    local started, w, calm = now(), { floor(x / C), floor(y / C) }, true
    while active and not allRead() and now() - started < 5000 do end    -- the game may be reading something just now
    for pass = 1, 2 do
        for r = 0, HALF + AHEAD do
            ring(w, r, function(px, py)
                if pass == 1 then
                    complete(floor(px / PIECES), floor(py / PIECES))
                    local sx, sy = source(px, py)
                    if not isDone(px, py) and done[key(px, py)] == THERE then check(px, py) end
                    if not isDone(px, py) and not kept[key(sx, sy)] then keep(sx, sy) end
                else
                    while not step(px, py, calm, true) do end
                end
            end)
        end
    end
    log("printed around %d, %d in %d ms: %s", x, y, now() - started, S.text())
end

-- Notes where people are. Returns true if somebody has come to another piece
local function look()
    local moved = false
    for n = 0, getNumActivePlayers() - 1 do
        local p = getSpecificPlayer(n)
        if p and not p:isDead() then
            local px, py, w = floor(p:getX() / C), floor(p:getY() / C), where[n]
            if not w or w[1] ~= px or w[2] ~= py then
                local dx, dy = w and px - w[1] or 1, w and py - w[2] or 0
                if max(abs(dx), abs(dy)) > 3 then ProjectKhruschPrintAround(p:getX(), p:getY()) end    -- not on foot
                if abs(dx) >= abs(dy) then dx, dy = dx > 0 and 1 or -1, 0 else dx, dy = 0, dy > 0 and 1 or -1 end
                where[n], moved = { px, py, dx, dy, {} }, true
                if n == 0 then ModData.getOrCreate(DATA).at = { floor(p:getX()), floor(p:getY()) } end
            end
        end
    end
    return moved
end

-- Is everything there that the game loads when somebody comes to the next piece in this direction? Some 27,000 squares
-- north or west of the home region he comes to the end of the world after all, before the box
local function open(w, dx, dy)
    local d = dx * 2 + dy
    if not w[5][d] then
        local rim = HALF + AHEAD
        if w[1] + math.min(0, dx) * (rim + 1) < CORNER or w[2] + math.min(0, dy) * (rim + 1) < CORNER then return false end
        for i = -rim, rim do
            if not isDone(w[1] + (dx ~= 0 and dx * rim or i), w[2] + (dy ~= 0 and dy * rim or i)) then return false end
        end
        w[5][d] = true
    end
    return true
end

-- Where somebody may be: not beyond an unfinished row
local function wall(n, x, y)
    local w = where[n]
    if not active or not w then return x, y end
    local x1, y1 = w[1] * C, w[2] * C
    local nx = max(x1 + (open(w, -1, 0) and -C or 0) + EDGE, math.min(x1 + C + (open(w, 1, 0) and C or 0) - EDGE, x))
    local ny = max(y1 + (open(w, 0, -1) and -C or 0) + EDGE, math.min(y1 + C + (open(w, 0, 1) and C or 0) - EDGE, y))
    return nx, ny
end
S.wall = wall

local function keepInside(player)
    if not active then return end
    local x, y = player:getX(), player:getY()
    local w = where[player:getPlayerNum()]
    if not w or max(abs(floor(x / C) - w[1]), abs(floor(y / C) - w[2])) > 3 then return end    -- he has jumped
    local nx, ny = wall(player:getPlayerNum(), x, y)
    if nx ~= x or ny ~= y then
        player:setX(nx)
        player:setY(ny)
        S.held = S.held + 1
    end
end

-- A piece that the game couldn't read is missing for good. It is written again, for the next time that somebody comes
-- near. Pieces that have been read aren't in the world at once, so it has to be missing three times in a row
local holes = {}                -- piece -> how often
local function mend()
    local found, read = {}, allRead()
    for n = 0, getNumActivePlayers() - 1 do
        local map, m = getCell():getChunkMap(n), maps[n]
        local wide = read and not m[3] and floor(map:getWidthInTiles() / C) or 0
        for i = 0, wide - 1 do
            for j = 0, wide - 1 do
                if not map:getChunk(i, j) then
                    local px, py = m[1] + i, m[2] + j
                    local k = key(px, py)
                    found[k] = (holes[k] or 0) + 1
                    if found[k] == 3 then
                        done[k], ready[k], S.broken = false, nil, S.broken + 1
                        near[#near + 1] = { px, py }
                        log("the game couldn't read the piece at %d, %d. It is made again", px * C, py * C)
                    end
                end
            end
        end
    end
    holes = found
end

-- Goes through a list until the time is up. Returns what is left of it
local function work(list, calm, until_, hurry)
    local left = 0
    for i = 1, #list do
        local p = list[i]
        local result = step(p[1], p[2], calm, hurry)
        while result == nil and now() < until_ do result = step(p[1], p[2], calm, hurry) end
        if result then p.done = true else left = left + 1 end
        if now() >= until_ then
            left = left + 1
            break
        end
    end
    if left > 0 then
        local rest = {}
        for i = 1, #list do if not list[i].done then rest[#rest + 1] = list[i] end end
        return rest
    end
    return {}
end

-- Is somebody about to run against the wall?
local function pressed()
    for n = 0, getNumActivePlayers() - 1 do
        local p, w = getSpecificPlayer(n), where[n]
        if not p or not w then return false end
        local x, y = p:getX() - w[1] * C, p:getY() - w[2] * C
        if x < NIGH and not open(w, -1, 0) or x > C - NIGH and not open(w, 1, 0)
            or y < NIGH and not open(w, 0, -1) or y > C - NIGH and not open(w, 0, 1) then return true end
    end
    return false
end

-- Makes what is around a place while the game goes on, some 15 seconds, and then calls f. For somebody who is taken
-- there. Returns false if that can't be
local guest
function S.prepare(x, y, f)
    local px, py = floor(x / C), floor(y / C)
    if not active or guest or math.min(px, py) < CORNER + HALF + AHEAD + 2 then return false end
    guest, where.guest = f, { px, py, 1, 0, {} }
    plan()
    return true
end

-- For scripts that read or write a piece themselves: calls f as soon as the game isn't loading, mostly in the next
-- frame. Returns false if that can't be
local errands = {}
function S.atRest(f)
    if not active then return false end
    errands[#errands + 1] = f
    return true
end

local beat = 0
local function tick()
    if not active then return end
    local started, calm = now(), nil
    watch()
    beat = beat + 1
    if beat % 300 == 0 then mend() end
    if #errands > 0 then
        calm = resting()
        if calm then
            local ok, err = pcall(table.remove(errands, 1))
            if not ok then log("an errand failed: %s", tostring(err)) end
        end
    end
    if guest and #near == 0 then
        local f = guest
        guest = nil
        f()
        where.guest = nil
    end
    if look() then
        plan()
        park()
        count("plan", started)
        reach()
    end
    if #near == 0 and #more == 0 then
        if beat % 2 ~= 0 then return end
        if not far then planFar() end
        if #far == 0 then return end
    end
    if calm == nil then calm = resting() end
    if #near > 0 then
        near = work(near, calm, started + HASTE)
        if #near > 0 and calm and now() < started + HASTE and pressed() then near = work(near, calm, started + HASTE, true) end
    elseif #more > 0 then
        more = work(more, calm, started + BUDGET)
    elseif calm then
        far = work(far, calm, started + 1)
    end
    count("tick", started)
end

-- ---------------------------------------------------------------------------------------
-- Pieces that somebody comes to for the first time
-- ---------------------------------------------------------------------------------------
local fresh = {}

local function onLoadChunk(chunk)
    if not active then return end
    local sq = chunk:getGridSquare(0, 0, 0)
    if not sq then return end
    local px, py = floor(sq:getX() / C), floor(sq:getY() / C)
    if not isYard(px, py) and chunk:getMaxLevel() < 5 then                  -- grass
        S.broken = S.broken + 1
        log("the game was faster than the printer at %d, %d: written %s, there %s, levels to %d", sq:getX(), sq:getY(),
            tostring(done[key(px, py)]), tostring(IsoChunk.FileExists(px, py)), chunk:getMaxLevel())
    end
    if sq:hasModData() and sq:getModData()[MARK] then fresh[#fresh + 1] = { sq:getX(), sq:getY() } end
end

-- The game puts zombies out of doors by the map files, and there are none for the block
local IN_YARDS = 0.1            -- zombies on 8 x 8 squares of a courtyard, before the sandbox setting
local function haunt(x, y)
    local zc = SandboxVars and SandboxVars.ZombieConfig
    if ZombRandFloat(0, 1) >= IN_YARDS * (zc and tonumber(zc.PopulationMultiplier) or 1) then return end
    local sq = getCell():getGridSquare(x + ZombRand(C), y + ZombRand(C), 0)
    if sq and sq:isOutside() and sq:isFree(false) then ProjectKhruschZombie(sq:getX(), sq:getY(), 0) end
end

-- What the game does with new squares only: crops grow, doors get their locks... And the names go onto the walls
local signed = {}               -- piece of the box -> its squares with names, once somebody has looked
local function openPiece(at)
    local started = now()
    local first = getCell():getGridSquare(at[1], at[2], 0)
    if not first or not first:getModData()[MARK] then return end        -- it has unloaded again
    first:getModData()[MARK] = nil
    local px, py = floor(at[1] / C), floor(at[2] / C)
    local from = key(source(px, py))
    local signs = signed[from]
    signed[from] = signs or {}
    for z = 0, 7 do
        for k = 0, 63 do
            local sq = getCell():getGridSquare(at[1] + k % 8, at[2] + floor(k / 8), z)
            if sq then
                MapObjects.newGridSquare(sq)
                if signs then
                    if signs[z * 64 + k] then ProjectKhruschPaint(sq) end
                elseif ProjectKhruschPaint(sq) then
                    signed[from][z * 64 + k] = true
                end
            end
        end
    end
    if isYard(px, py) then haunt(at[1], at[2]) end
    count("open", started)
end

-- The one nearest to somebody comes first
local function openPieces()
    local till = now() + OPENING
    while #fresh > 0 do
        local best, distance
        for i, at in ipairs(fresh) do
            for _, w in pairs(where) do
                local d = max(abs(at[1] / C - w[1]), abs(at[2] / C - w[2]))
                if not best or d < distance then best, distance = i, d end
            end
        end
        if not best then return end
        local at = fresh[best]
        fresh[best] = fresh[#fresh]
        fresh[#fresh] = nil
        openPiece(at)
        if now() >= till then return end
    end
end

-- ---------------------------------------------------------------------------------------
-- The beginning
-- ---------------------------------------------------------------------------------------
-- The game loads the place where somebody starts in a thread of its own, before a script can print it. So a new
-- character begins somewhere in the wilderness. Behind the loading screen his real place is printed, and he is
-- taken there before he sees anything.
local WAIT = { Box.home * M - 3000, Box.home * M - 3000 }
local outdated = false          -- the world was made with another map
local target                    -- where a new character has to go: { x, y, z }

ProjectKhruschMoving = false    -- true until he is there (for the other scripts)

Events.OnInitGlobalModData.Add(function(isNewGame) newWorld = isNewGame end)

local function isOurs()
    return string.find(tostring(getWorld():getMap()), "ProjectKhrusch", 1, true) ~= nil
end

-- When the first piece of a cell loads, the game lays paths for deer and rabbits through all of it and looks for trees
-- in the map files. For our cells there are none, and the world would end
local function noPaths()
    if isOurs() then animals_path_config = {} end
end
Events.OnInitWorld.Add(noPaths)
Events.OnLoadMapZones.Add(noPaths)

-- By now the game has read the map files, and it doesn't load any piece yet. A new character has chosen a place in the
-- box, because that is what the start screen shows
local function begin()
    active, target, ProjectKhruschMoving, outdated = false, nil, false, false
    if not isOurs() then return end
    grid = getWorld():getMetaGrid()
    parts, cells, built, done, ready, kept, where, maps, fresh = {}, {}, {}, {}, {}, {}, {}, {}, {}
    guest, errands = nil, {}
    near, more, far, warm, cool, warmth, block, reached = {}, {}, {}, {}, {}, 0, nil, nil
    local data, world = ModData.getOrCreate(DATA), getWorld()
    if newWorld then data.version = Box.version end
    outdated = data.version ~= Box.version
    if outdated then return end                         -- its places don't fit the rooms of this map
    data.seed, data.key = data.seed or ZombRand(1, 60000000), data.key or ZombRand(1, 100000000)
    Plan.reset(data.seed, data)
    readNotes(data)
    unpack()
    local x, y, z = world:getLuaPosX(), world:getLuaPosY(), world:getLuaPosZ()
    log("%s world, start %s, %s, %s, last seen at %s", newWorld and "new" or "old", tostring(x), tostring(y), tostring(z),
        data.at and data.at[1] .. ", " .. data.at[2] or "nowhere")
    if newWorld or not data.at or not checkSavePlayerExists() then
        local hx, hy = Plan.homeOf(x, y)
        Plan.start(hx, hy)
        Plan.live(floor(hx / M), floor(hy / M), 1)
        target, ProjectKhruschMoving = { hx, hy, z }, true
        world:setLuaPosX(WAIT[1])
        world:setLuaPosY(WAIT[2])
        world:setLuaPosZ(0)
    else
        -- All pieces around him are in the save. Only their rooms are missing. After a crash he isn't where the world saw
        -- him last, but he can't be far from the cells that were there
        local started, n = now(), 0
        local r = (HALF + AHEAD) * C
        for mx = floor((data.at[1] - r) / M), floor((data.at[1] + r) / M) do
            for my = floor((data.at[2] - r) / M), floor((data.at[2] + r) / M) do n = n + complete(mx, my) end
        end
        for _, c in pairs(lately) do n = n + complete(c[1] * MODULES, c[2] * MODULES) end
        log("made %d buildings again in %d ms", n, now() - started)
        active = true
    end
    callRooms()
end

-- Behind the loading screen, once the game has loaded the place where he waits
local function printHome()
    if not isOurs() or outdated then return end
    dismissRooms()
    if target then ProjectKhruschPrintAround(target[1], target[2]) end
end

local function moveIn()
    if not target then return end
    getPlayer():teleportTo(target[1] + 0.5, target[2] + 0.5, target[3])
    ModData.getOrCreate(DATA).at = { target[1], target[2] }
    target, active = nil, true
end

local function tellOutdated()
    if not outdated then return end
    log("this world was made with another version of the map. Nothing is printed in it")
    ProjectKhruschTell("IGUI_KhruschOldWorld")
end

-- Whoever goes on with a new character in the running game chooses a place in the box as well. This time the script comes
-- before the game loads it. If he hasn't chosen any, he starts where the last one was
local function goOn()
    if not isOurs() or not CoopCharacterCreation then return end
    local accept = CoopCharacterCreation.accept1
    function CoopCharacterCreation:accept1()
        local ok, world = accept(self), getWorld()
        if ok and active then
            local x, y = world:getLuaPosX() - Box.x, world:getLuaPosY() - Box.y
            if x >= 0 and y >= 0 and x < Box.n * M and y < Box.n * M then
                x, y = Plan.homeOf(x + Box.x, y + Box.y)
                Plan.start(x, y)
                Plan.live(floor(x / M), floor(y / M), 1)
            else
                local at = ModData.getOrCreate(DATA).at
                x, y = at[1], at[2]
            end
            world:setLuaPosX(x)
            world:setLuaPosY(y)
            ProjectKhruschPrintAround(x, y)
        end
        return ok
    end
end

local function guarded(what, f)
    return function(...)
        local ok, err = pcall(f, ...)
        if not ok then
            log("%s failed: %s", what, tostring(err))
            active = false
        end
    end
end

-- He has arrived once the place is loaded
local function arrive()
    if not ProjectKhruschMoving or target then return end
    local p = getPlayer()
    local sq = p and p:getCurrentSquare()
    if sq and math.abs(p:getX() - ModData.getOrCreate(DATA).at[1]) < 20 and sq:getZ() == floor(p:getZ()) then
        ProjectKhruschMoving = false
        log("a new character is at home")
    end
end

Events.OnLoadedMapZones.Add(guarded("putting the block together", begin))
Events.OnGameTimeLoaded.Add(guarded("printing the first pieces", printHome))
Events.OnGameStart.Add(guarded("taking a new character home", moveIn))
Events.OnGameStart.Add(guarded("being ready for the next one", goOn))
Events.OnGameStart.Add(guarded("telling about an old world", tellOutdated))
Events.LoadChunk.Add(guarded("a new piece", onLoadChunk))
Events.OnTick.Add(guarded("printing", tick))
Events.OnTick.Add(guarded("opening pieces", openPieces))
Events.OnPlayerUpdate.Add(guarded("the wall", keepInside))
Events.OnTick.Add(guarded("arriving", arrive))
