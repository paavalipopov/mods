-- The building never ends (decision 035), as a test for a map built with "build_map.py --courts 7". That map ends at
-- x = 527. From x = 640 on, this fills the wilderness with the middle of the block (x and y from 128 to 383), again and
-- again, a few moments before the player gets near. Rooms are made for 4 x 4 courtyards at a time.
--
-- Send this first; it goes to (700, 199) on level 3. Then endless_walk.lua walks on, and endless_chase.lua lets zombies
-- follow. LAB.noRooms = true leaves the rooms out, LAB.stay = true doesn't move the player.
-- The land stays in the save, but its rooms don't: after loading such a world again, squares there have no room.
LAB.safe(true)
LAB.guard = nil
local say = LAB.say
local grid = getWorld():getMetaGrid()
local LOW, SIZE, EDGE = 128, 256, 640
local S = { n = 0, hit = 0, late = 0, err = 0, load = 0, loads = 0, move = 0, worst = 0, rooms = 0, roomMs = 0, gone = 0, spells = {} }
LAB.stream = S
local ready, made, src, waiting = {}, {}, {}, 0
local floor = math.floor
local function endless(X, Y) return X >= EDGE and Y >= LOW and Y < LOW + SIZE end
local function pattern(w) return LOW / 8 + (w - LOW / 8) % (SIZE / 8) end
local function key(wx, wy) return wx * 10000 + wy end
local function guard(name, f, ...)
    local ok, r = pcall(f, ...)
    if ok then return r end
    S.err = S.err + 1
    if S.err < 6 then say(name .. ": " .. tostring(r):sub(1, 300)) end
end

local all = grid:getBuildings()
for i = 0, all:size() - 1 do
    local b = all:get(i)
    if b:getX() >= LOW and b:getX() < LOW + SIZE and b:getY() >= LOW and b:getY() < LOW + SIZE then src[#src + 1] = b end
end

-- Copies the pattern's buildings into stretch k, 256 squares each
function LAB.rooms(k)
    if LAB.noRooms or made[k] or k < 2 then return end
    made[k] = true
    local t, n = getTimestampMs(), 0
    local q = grid:getRoomAt(LOW + k * SIZE + 60, 199, 3)
    if q then say("stretch " .. k .. " has its rooms already") return end
    BuildingRoomsEditor.Reset()
    local ed = BuildingRoomsEditor.getInstance()
    ed:init(LOW + k * SIZE + 100, 200)
    for _, b in ipairs(src) do
        local d = BuildingDef.new()
        for i = 0, b:getRooms():size() - 1 do
            local r = b:getRooms():get(i)
            local c = RoomDef.new(-1, r:getName())
            c:copyFrom(r)
            c:offset(k * SIZE, 0)
            c:setBuilding(d)
            c:CalculateBounds()
            d:getRooms():add(c)
            n = n + 1
        end
        d:CalculateBounds(ArrayList.new())
        ed:copyExistingBuilding(d):setEdited(true)
    end
    ed:applyChanges(true)
    BuildingRoomsEditor.Reset()
    -- Rooms made by a player's own building make the game crash here, so these must count as ordinary ones
    for i = 0, all:size() - 1 do
        local d = all:get(i)
        if d:isUserDefined() then
            d:setUserDefined(false)
            d:setAllExplored(true)
            for j = 0, d:getRooms():size() - 1 do d:getRooms():get(j):setExplored(true) end
        end
    end
    say(n .. " rooms for stretch " .. k .. " in " .. (getTimestampMs() - t) .. " ms")
end

-- Reads a piece of our map files into a chunk that isn't part of the world
local function read(wx, wy)
    local t = getTimestampMs()
    local c = guard("read", function()
        local c = IsoChunk.new(getCell())
        c:assignLoadID()
        c:setMinMaxLevel(0, 7)
        c:LoadChunk(pattern(wx), pattern(wy), nil)
        return c
    end)
    S.loads, S.load = S.loads + 1, S.load + getTimestampMs() - t
    return c
end

-- Moves its squares into the piece of wilderness that the game has just made
local function move(c, ch, wx, wy)
    local top = 0
    for z = 7, 1, -1 do
        for i = 0, 63 do if c:getGridSquare(i % 8, floor(i / 8), z) then top = z break end end
        if top > 0 then break end
    end
    ch:setMinMaxLevel(0, top)
    for z = 0, top do for y = 0, 7 do for x = 0, 7 do
        local q = c:getGridSquare(x, y, z)
        if q then
            q:setX(wx * 8 + x)
            q:setY(wy * 8 + y)
            ch:setSquare(x, y, z, q)
        end
    end end end
end

-- Tells every square which room it is in. Pieces that come from the save need that too.
local function number(ch, X, Y)
    for z = 0, ch:getMaxLevel() do for y = 0, 7 do for x = 0, 7 do
        local q = ch:getGridSquare(x, y, z)
        if q then
            local r = not LAB.noRooms and grid:getRoomAt(X + x, Y + y, z)
            q:setRoomID(r and r:getID() or -1)
        end
    end end end
end

function LAB.onChunk(ch)
    waiting = waiting - 1
    S.last = getTimestampMs()
    local sq = ch:getGridSquare(0, 0, 0)
    if not sq or not endless(sq:getX(), sq:getY()) then return end
    local X, Y = sq:getX(), sq:getY()
    local wx, wy = floor(X / 8), floor(Y / 8)
    local t = getTimestampMs()
    if ch:isNewChunk() then
        local k = key(wx, wy)
        local c = ready[k]
        ready[k] = nil
        S.n = S.n + 1
        if c then S.hit = S.hit + 1 else S.late = S.late + 1 c = read(wx, wy) end
        local t1 = getTimestampMs()
        if c then guard("move", move, c, ch, wx, wy) end
        S.move = S.move + getTimestampMs() - t1
    else S.saved = (S.saved or 0) + 1 end
    local t2 = getTimestampMs()
    guard("number", number, ch, X, Y)
    S.rooms, S.roomMs = S.rooms + 1, S.roomMs + getTimestampMs() - t2
    S.worst = math.max(S.worst, getTimestampMs() - t)
end
Events.LoadChunk.Add(LAB.onChunk)

-- Ahead of the player: the next two rows on the side he moves to, nearest first
local px, py, mx, my = nil, nil, 1, 0
function LAB.ahead()
    local p = getPlayer()
    if not p then return end
    local now = getTimestampMs()
    local cx, cy = floor(p:getX() / 8), floor(p:getY() / 8)
    LAB.rooms(floor((p:getX() + 100 - LOW) / SIZE))
    LAB.rooms(floor((p:getX() - 100 - LOW) / SIZE))
    if cx ~= px or cy ~= py then
        if px then
            waiting = math.max(0, waiting) + math.min(169, 13 * (math.abs(cx - px) + math.abs(cy - py)))
            if cx ~= px then mx, my = cx > px and 1 or -1, 0 else mx, my = 0, cy > py and 1 or -1 end
        end
        px, py, S.last = cx, cy, now
        for k, c in pairs(ready) do                     -- what is far away by now
            local wx, wy = floor(k / 10000), k % 10000
            if math.abs(wx - cx) > 12 or math.abs(wy - cy) > 12 then ready[k] = nil S.gone = S.gone + 1 end
        end
    end
    -- Only while the game isn't loading anything itself, or pieces can come out incomplete
    if waiting > 0 and now - (S.last or 0) < 1500 then return end
    for d = 7, 9 do
        for r = 0, 12 do
            local o = (r % 2 == 0 and 1 or -1) * floor((r + 1) / 2)
            local wx, wy = cx + mx * d + my * o, cy + my * d + mx * o
            if endless(wx * 8, wy * 8) and not ready[key(wx, wy)] then
                ready[key(wx, wy)] = read(wx, wy)
                return
            end
        end
    end
end
Events.OnTick.Add(LAB.ahead)
function LAB.streamed()
    return string.format("%d pieces, %d read ahead, %d late, %d from the save, %d unused, %d errors; reading %.1f ms, moving %.1f ms, rooms %.1f ms each, worst %d; %d MB",
        S.n, S.hit, S.late, S.saved or 0, S.gone, S.err, S.load / math.max(1, S.loads), S.move / math.max(1, S.n), S.roomMs / math.max(1, S.rooms), S.worst, collectgarbage("count") / 1024)
end
say(#src .. " buildings in the pattern")
if not LAB.stay then
    LAB.go(560, 199, 0)
    LAB.after(8000, function() LAB.go(700, 199, 3) end)
    LAB.after(18000, function() LAB.where() say(LAB.streamed()) say("over") end)
else say("over") end
