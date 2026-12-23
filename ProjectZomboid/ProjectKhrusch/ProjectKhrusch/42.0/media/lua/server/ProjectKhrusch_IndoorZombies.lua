-- ProjectKhrusch: zombies inside the block after a start in a flat.
--
-- The game empties the building a new character starts in, and the whole Khrusch block is one
-- building, so a start in a flat would leave every room of the block empty. Right after a new
-- character starts, this marks some flats and service rooms as not visited again, except the
-- rooms around the start (your own flat), so the game fills them as their chunks load. Rooms
-- that are loaded already get zombies here, away from the start.
--
-- Corridors, stair halls and other large rooms stay marked as visited, and this script fills
-- them when they load: the game puts up to 40 zombies in one corridor, which loaded over 3,000 at
-- once in a 6-floor block. The rooms still to fill are kept in the world's mod data, so they
-- survive a save.

local KEEP_RADIUS = 6       -- rooms this close to the start stay empty: your flat
local SAFE_RADIUS = 12      -- no zombie is placed closer than this to the start
-- Expected zombies per square of floor, before the sandbox population multiplier
local PER_SQUARE = {
    stairwell = 1 / 20,     -- stair halls
    corridor = 1 / 15,      -- wing corridors (internal name "hall", but long)
    factory = 1 / 60,       -- factory halls and galleries, thousands of squares each
    workroom = 1 / 25,      -- any other room larger than a room in a flat (stores, offices)
    flat = 1 / 70,          -- rooms in flats
    service = 1 / 50,       -- laundries, rubbish rooms, storage, electrical rooms
}
-- Share of rooms the game fills; flats are rolled whole, so some are quite empty
local SHARE = { flat = 0.25, service = 0.5 }
local SPREAD = 0.8          -- corridors and stair halls vary by this much around the average
local FLAT = 7              -- squares: rooms this close together count as one flat
local SERVICE = { laundry = true, garbage = true, storageunit = true, janitor = true }

local DATA = "ProjectKhrusch_IndoorZombies"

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
    if name == "metalfabrication" and area(room) > 300 then return "factory" end
    if name == "empty" then return nil end      -- open space above a factory hall: no floor
    if area(room) > 30 then return "workroom" end
    return "flat"
end

local rolls = {}
local function chosen(room, what)
    local key = room:getID()
    if what == "flat" then
        key = math.floor(room:getX() / FLAT) .. "/" .. math.floor(room:getY() / FLAT) .. "/" .. room:getZ()
    end
    if rolls[key] == nil then
        rolls[key] = ZombRandFloat(0, 1) < SHARE[what]
    end
    return rolls[key]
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

-- Places zombies in a room whose squares are all loaded; returns nil if they aren't.
-- `room` holds x1, y1, x2, y2, z and the room's internal name.
local function fill(room, count, px, py)
    local cell = getCell()
    if not cell:getGridSquare(room.x1, room.y1, room.z)
            or not cell:getGridSquare(room.x2 - 1, room.y2 - 1, room.z) then
        return nil
    end
    local placed = 0
    for _ = 1, count do
        for _ = 1, 8 do
            local x, y = ZombRand(room.x1, room.x2), ZombRand(room.y1, room.y2)
            local sq = cell:getGridSquare(x, y, room.z)
            local r = sq and sq:getRoom()
            if r and r:getRoomDef():getName() == room.name and sq:isFree(false)
                    and (x - px) ^ 2 + (y - py) ^ 2 > SAFE_RADIUS ^ 2 then
                addZombiesInOutfit(x, y, room.z, 1, nil, 50)
                placed = placed + 1
                break
            end
        end
    end
    return placed
end

local function countFor(room, what, mult)
    local expected = area(room) * PER_SQUARE[what] * mult
    if not SHARE[what] then
        expected = expected * ZombRandFloat(1 - SPREAD, 1 + SPREAD)
    end
    local count = math.floor(expected)
    if ZombRandFloat(0, 1) < expected - count then
        count = count + 1
    end
    return count
end

-- Fills the corridors and halls that have loaded since the last call
local function fillWaiting()
    local waiting = ModData.getOrCreate(DATA).rooms
    local player = getSpecificPlayer(0)
    if not waiting or not player then
        return 0
    end
    local total = 0
    for i = #waiting, 1, -1 do
        local placed = fill(waiting[i], waiting[i].count, player:getX(), player:getY())
        if placed then
            total = total + placed
            table.remove(waiting, i)
        end
    end
    return total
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
    local waiting = {}
    local visited, released, placed = 0, 0, 0
    for i = 0, rooms:size() - 1 do
        local room = rooms:get(i)
        if room:isExplored() then
            visited = visited + 1
        end
        local what = kind(room)
        local entry = { x1 = room:getX(), y1 = room:getY(), x2 = room:getX2(), y2 = room:getY2(),
            z = room:getZ(), name = room:getName() }
        if not what then
            entry.count = 0
        elseif not SHARE[what] then
            entry.count = countFor(room, what, mult)
            if entry.count > 0 then
                waiting[#waiting + 1] = entry
            end
        elseif chosen(room, what)
                and (room:getZ() ~= pz or distanceToRoom(room, px, py) > KEEP_RADIUS) then
            room:setExplored(false)
            released = released + 1
            placed = placed + (fill(entry, countFor(room, what, mult), px, py) or 0)
        end
    end
    local data = ModData.getOrCreate(DATA)
    data.rooms = data.rooms or waiting      -- a second character keeps the first one's list
    local common = #data.rooms
    placed = placed + fillWaiting()
    print(string.format("ProjectKhrusch: start building has %d rooms, %d marked visited; %d released, "
        .. "%d corridors and halls to fill, %d zombies placed in loaded rooms",
        rooms:size(), visited, released, common, placed))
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

Events.EveryOneMinute.Add(function()
    if not pending then
        fillWaiting()
    end
end)
Events.OnNewGame.Add(schedule)
Events.OnGameStart.Add(schedule)
