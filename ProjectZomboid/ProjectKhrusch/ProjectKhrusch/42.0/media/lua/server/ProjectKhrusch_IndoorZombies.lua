-- ProjectKhrusch: zombies inside the block after a start in a flat.
--
-- The game empties the building a new character starts in, and the whole Khrusch block is one
-- building, so a start in a flat would leave every room of the block empty. Right after a new
-- character starts, this marks the block's rooms as not visited again, except the rooms around
-- the start (your own flat), so the game fills them as their chunks load. Rooms that are loaded
-- already get zombies here, away from the start.

local KEEP_RADIUS = 6       -- rooms this close to the start stay empty: your flat
local SAFE_RADIUS = 12      -- no zombie is placed closer than this to the start
-- Expected zombies per square of floor, before the sandbox population multiplier
local PER_SQUARE = {
    stairwell = 1 / 30,     -- stair halls
    corridor = 1 / 40,      -- wing corridors (internal name "hall", but long)
    flat = 1 / 70,          -- rooms in flats
    service = 1 / 50,       -- laundries, rubbish rooms, storage, electrical rooms
}
local SERVICE = { laundry = true, garbage = true, storageunit = true, janitor = true }

local pending = false

local function area(room)
    local ok, a = pcall(function() return room:getArea() end)
    if ok and a then
        return a
    end
    return (room:getX2() - room:getX()) * (room:getY2() - room:getY())
end

local function kind(room)
    local name = room:getName()
    if name == "stairwell" then return "stairwell" end
    if SERVICE[name] then return "service" end
    if name == "hall" and area(room) > 40 then return "corridor" end
    return "flat"
end

local function distanceToRoom(room, x, y)
    local dx = math.max(room:getX() - x, 0, x - room:getX2())
    local dy = math.max(room:getY() - y, 0, y - room:getY2())
    return math.sqrt(dx * dx + dy * dy)
end

local function populationMultiplier()
    local zc = SandboxVars and SandboxVars.ZombieConfig
    return (zc and tonumber(zc.PopulationMultiplier)) or 1
end

-- Zombies for a room whose squares are loaded now; the game does the others when they load
local function fillLoadedRoom(room, px, py, mult)
    local cell = getCell()
    local z = room:getZ()
    local x1, y1, x2, y2 = room:getX(), room:getY(), room:getX2(), room:getY2()
    if not cell:getGridSquare(x1, y1, z) or not cell:getGridSquare(x2 - 1, y2 - 1, z) then
        return 0
    end
    local expected = area(room) * PER_SQUARE[kind(room)] * mult
    local count = math.floor(expected)
    if ZombRandFloat(0, 1) < expected - count then
        count = count + 1
    end
    local placed = 0
    for _ = 1, count do
        for _ = 1, 8 do
            local x, y = ZombRand(x1, x2), ZombRand(y1, y2)
            local sq = cell:getGridSquare(x, y, z)
            local r = sq and sq:getRoom()
            if r and r:getRoomDef():getID() == room:getID() and sq:isFree(false)
                    and (x - px) ^ 2 + (y - py) ^ 2 > SAFE_RADIUS ^ 2 then
                addZombiesInOutfit(x, y, z, 1, nil, 50)
                placed = placed + 1
                break
            end
        end
    end
    return placed
end

local function release(player)
    local sq = player:getCurrentSquare()
    local building = sq and sq:getBuilding()
    if not building then
        return
    end
    local rooms = building:getDef():getRooms()
    if rooms:size() < 1000 then
        return      -- not the Khrusch block: leave the game's start rules alone
    end
    local px, py, pz = player:getX(), player:getY(), math.floor(player:getZ())
    local mult = populationMultiplier()
    local visited, released, placed = 0, 0, 0
    for i = 0, rooms:size() - 1 do
        local room = rooms:get(i)
        if room:isExplored() then
            visited = visited + 1
        end
        if room:getZ() ~= pz or distanceToRoom(room, px, py) > KEEP_RADIUS then
            room:setExplored(false)
            released = released + 1
            placed = placed + fillLoadedRoom(room, px, py, mult)
        end
    end
    print(string.format("ProjectKhrusch: start building has %d rooms, %d marked visited; "
        .. "%d released, %d zombies placed in loaded rooms", rooms:size(), visited, released, placed))
end

local function onTick()
    Events.OnTick.Remove(onTick)
    pending = false
    local player = getSpecificPlayer(0)
    if not player or player:isDead() then
        return
    end
    local ok, err = pcall(release, player)
    if not ok then
        print("ProjectKhrusch: indoor zombies failed: " .. tostring(err))
    end
end

-- Run once, on the first tick after a character starts (the game has emptied the building by then)
local function schedule()
    if pending then
        return
    end
    local player = getSpecificPlayer(0)
    if not player or player:getHoursSurvived() > 1 then
        return
    end
    local md = player:getModData()
    if md.KhruschRoomsReleased then
        return
    end
    md.KhruschRoomsReleased = true
    pending = true
    Events.OnTick.Add(onTick)
end

Events.OnNewGame.Add(schedule)
Events.OnGameStart.Add(schedule)
