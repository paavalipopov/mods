-- ProjectKhrusch: how many zombies stand in the block, and where.
--
-- The block is one building in each 256 x 256 cell, with thousands of rooms. Left alone, the game
-- would put up to 40 zombies in every corridor, over 3,000 at once around a player, and it empties
-- the whole building a new character starts in. So this script decides:
--
--   - In a new world, before anything loads, it picks some flats and service rooms and leaves them
--     for the game to fill as their chunks load. The other rooms are marked as visited: empty.
--   - Corridors, stair halls and other large rooms are filled by this script when they load. The
--     ones still to fill are kept in the world's mod data, so they survive a save.
--   - When a new character starts, the picked rooms of the start building are given back, except
--     those around the start: your own flat stays empty.

if isClient() then return end

local KEEP_RADIUS = 6       -- rooms this close to the start stay empty: your flat
local SAFE_RADIUS = 12      -- no zombie is placed closer than this to a player
local BLOCK_ROOMS = 1000    -- a building with more rooms than this is ours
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
local SERVICE = { laundry = true, garbage = true, storageunit = true, janitor = true, post = true,
    lobby = true }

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
    if name == "empty" then return nil end      -- open space above a factory hall: no floor
    local squares = area(room)
    if name == "hall" and squares > 40 then return "corridor" end
    if name == "metalfabrication" and squares > 300 then return "factory" end
    if squares > 30 then return "workroom" end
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

local function entryFor(room, count)
    return { x1 = room:getX(), y1 = room:getY(), x2 = room:getX2(), y2 = room:getY2(),
        z = room:getZ(), name = room:getName(), count = count }
end

local function players()
    local list = {}
    if isServer() then
        local online = getOnlinePlayers()
        for i = 0, online:size() - 1 do
            list[#list + 1] = online:get(i)
        end
    else
        for i = 0, getNumActivePlayers() - 1 do
            list[#list + 1] = getSpecificPlayer(i)
        end
    end
    return list
end

local function safe(x, y, people)
    for _, p in ipairs(people) do
        if (x - p:getX()) ^ 2 + (y - p:getY()) ^ 2 <= SAFE_RADIUS ^ 2 then
            return false
        end
    end
    return true
end

-- Places an entry's zombies if all its room's squares are loaded; returns nil if they aren't
local function fill(entry, people)
    local cell = getCell()
    if not cell:getGridSquare(entry.x1, entry.y1, entry.z)
            or not cell:getGridSquare(entry.x2 - 1, entry.y2 - 1, entry.z) then
        return nil
    end
    local placed = 0
    for _ = 1, entry.count do
        for _ = 1, 8 do
            local x, y = ZombRand(entry.x1, entry.x2), ZombRand(entry.y1, entry.y2)
            local sq = cell:getGridSquare(x, y, entry.z)
            local r = sq and sq:getRoom()
            if r and r:getRoomDef():getName() == entry.name and sq:isFree(false) and safe(x, y, people) then
                addZombiesInOutfit(x, y, entry.z, 1, nil, 50)
                placed = placed + 1
                break
            end
        end
    end
    return placed
end

-- Fills the corridors and halls that have loaded since the last call
local function fillWaiting()
    local waiting = ModData.getOrCreate(DATA).rooms
    local people = players()
    if not waiting or #people == 0 then
        return 0
    end
    local total = 0
    for i = #waiting, 1, -1 do
        local placed = fill(waiting[i], people)
        if placed then
            total = total + placed
            table.remove(waiting, i)
        end
    end
    return total
end

-- Goes over one building of the block. Large rooms go to `waiting`; the other rooms are kept for
-- the game or marked as visited.
local function prepareBuilding(def, waiting, mult)
    def:setAlarmed(false)
    local rooms, kept = def:getRooms(), 0
    for i = 0, rooms:size() - 1 do
        local room = rooms:get(i)
        local what = kind(room)
        if what and SHARE[what] and chosen(room, what) then
            kept = kept + 1
        else
            room:setExplored(true)
            local count = what and not SHARE[what] and countFor(room, what, mult) or 0
            if count > 0 then
                waiting[#waiting + 1] = entryFor(room, count)
            end
        end
    end
    return kept
end

-- A new world: goes over the whole block before its chunks load
local function prepare()
    local started = getTimestampMs()
    local buildings = getWorld():getMetaGrid():getBuildings()
    local waiting, mult = {}, populationMultiplier()
    local found, kept = 0, 0
    for i = 0, buildings:size() - 1 do
        local def = buildings:get(i)
        if def:getRooms():size() > BLOCK_ROOMS then
            found = found + 1
            kept = kept + prepareBuilding(def, waiting, mult)
        end
    end
    if found == 0 then
        return
    end
    ModData.getOrCreate(DATA).rooms = waiting
    print(string.format("ProjectKhrusch: prepared %d buildings in %d ms: %d rooms left to the game, "
        .. "%d corridors and halls to fill", found, getTimestampMs() - started, kept, #waiting))
end

-- A new character: gives the picked rooms of the start building back to the game
local function release(player)
    local sq = player:getCurrentSquare()
    local building = sq and sq:getBuilding()
    local rooms = building and building:getDef():getRooms()
    if not rooms or rooms:size() <= BLOCK_ROOMS then
        return      -- not the block: leave the game's start rules alone
    end
    local px, py, pz = player:getX(), player:getY(), math.floor(player:getZ())
    local people, mult = players(), populationMultiplier()
    local released, placed = 0, 0
    for i = 0, rooms:size() - 1 do
        local room = rooms:get(i)
        local what = kind(room)
        if what and SHARE[what] and chosen(room, what)
                and (room:getZ() ~= pz or distanceToRoom(room, px, py) > KEEP_RADIUS) then
            room:setExplored(false)
            released = released + 1
            placed = placed + (fill(entryFor(room, countFor(room, what, mult)), people) or 0)
        end
    end
    placed = placed + fillWaiting()
    print(string.format("ProjectKhrusch: start building has %d rooms; %d given back to the game, "
        .. "%d zombies placed in loaded rooms", rooms:size(), released, placed))
end

local function guarded(what, f, ...)
    local ok, err = pcall(f, ...)
    if not ok then
        print("ProjectKhrusch: " .. what .. " failed: " .. tostring(err))
    end
end

local function onTick()
    Events.OnTick.Remove(onTick)
    pending = false
    local player = getSpecificPlayer(0)
    if player and not player:isDead() then
        guarded("releasing rooms", release, player)
    end
end

-- Run once, on the first tick after a character starts (the game has emptied the building by then)
local function schedule()
    local player = getSpecificPlayer(0)
    if pending or not player or player:getHoursSurvived() > 1 then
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

-- The first event says whether the world is new, but the game is still reading the map then. By the
-- second one it has all the buildings, and no chunk is loaded yet
local newWorld = false
Events.OnInitGlobalModData.Add(function(isNewGame)
    newWorld = isNewGame
end)
Events.OnLoadedMapZones.Add(function()
    if newWorld then
        newWorld = false
        guarded("preparing rooms", prepare)
    end
end)
Events.EveryOneMinute.Add(function()
    if not pending then
        guarded("filling rooms", fillWaiting)
    end
end)
Events.OnNewGame.Add(schedule)
Events.OnGameStart.Add(schedule)
