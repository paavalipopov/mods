-- ProjectKhrusch: how many zombies stand in the block, and where.
--
-- The block is one building in each 256 x 256 cell, with thousands of rooms. When a player first sees into a
-- room that isn't explored yet, the game fills the whole building on his floor and the next one: up to 40
-- zombies in every corridor, hundreds at once, some of them right in front of him. And it empties the building
-- a new character starts in. So in the block every room counts as explored, and this script fills them:
--
--   - It fills each chunk of the map when it loads, some 70 squares away from the player. Where he could see
--     zombies appear, it waits until he can't.
--   - Flats and service rooms: some of them, picked by chance. The chunk remembers which rooms are done, in
--     the game's own list of rooms that have had their zombies.
--   - Corridors, stair halls and other large rooms: all of them. How many zombies wait for each is decided
--     when the world begins and kept in its mod data, because hordes (ProjectKhrusch_Hordes.lua) take some
--     along and leave others there while nobody is near.
--   - Around a new character it fills everything at once, except his own flat.

if isClient() then return end

local KEEP_RADIUS = 6       -- rooms this close to a new character stay empty: his flat
local SAFE_RADIUS = 12      -- no zombie is placed closer than this to a player
local IN_VIEW = 45          -- nor closer than this where he could see it appear
local EVERY = 400           -- milliseconds between two looks at what has loaded
local AT_ONCE = 12          -- zombies, and chunks, that one look is content with: so nothing stutters
local CHUNK = 8             -- squares: the game loads the map in pieces this big
local REACH = 10            -- chunks: nothing is loaded farther than this from every player
local GRID = 64             -- rooms still to fill are kept by the 64 x 64 squares they begin in
local LONGEST = 70          -- squares: no room is longer
local BLOCK_ROOMS = 1000    -- a building with more rooms than this is ours
-- Expected zombies per square of floor, before the sandbox population multiplier
local PER_SQUARE = {
    stairwell = 1 / 20,     -- stair halls
    corridor = 1 / 15,      -- wing corridors (internal names "hall" and "hallway", but long)
    factory = 1 / 60,       -- factory halls and galleries, thousands of squares each
    workroom = 1 / 25,      -- any other room larger than a room in a flat (shops, wards, offices)
    cell = 1 / 20,          -- prison cells
    flat = 1 / 35,          -- rooms in flats
    service = 1 / 50,       -- laundries, rubbish rooms, storage, electrical rooms
}
-- Share of small rooms that get any; flats are rolled whole, so some are quite empty
local SHARE = { flat = 0.25, service = 0.5 }
local SPREAD = 0.8          -- large rooms vary by this much around the average
local FLAT = 7              -- squares: rooms this close together count as one flat
local SERVICE = { laundry = true, garbage = true, storageunit = true, janitor = true, post = true,
    lobby = true }
local MEN_ONLY = "KhruschPrison"        -- a zone of ProjectKhrusch_Crowds.lua. Elsewhere half of them are women

local DATA = "ProjectKhrusch_IndoorZombies"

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
    if name == "empty" then return nil end      -- open space above a hall: no floor
    if name == "prisoncells" then return "cell" end
    local squares = area(room)
    if (name == "hall" or name == "hallway") and squares > 40 then return "corridor" end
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

local function populationMultiplier()
    local zc = SandboxVars and SandboxVars.ZombieConfig
    return (zc and tonumber(zc.PopulationMultiplier)) or 1
end

-- A whole number that is this much on average
local function roll(expected)
    local count = math.floor(expected)
    if ZombRandFloat(0, 1) < expected - count then
        count = count + 1
    end
    return count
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

-- ---------------------------------------------------------------------------------------
-- Placing zombies
-- ---------------------------------------------------------------------------------------
-- The part of a room in one chunk: x1, y1, x2, y2 (x2 and y2 are the first squares past it) and its size
local function part(x1, y1, x2, y2, cx, cy)
    x1, y1 = math.max(x1, cx * CHUNK), math.max(y1, cy * CHUNK)
    x2, y2 = math.min(x2, cx * CHUNK + CHUNK), math.min(y2, cy * CHUNK + CHUNK)
    return { x1 = x1, y1 = y1, x2 = x2, y2 = y2, size = (x2 - x1) * (y2 - y1) }
end

local function distance(p, x, y)
    local dx = math.max(p.x1 - x, 0, x - p.x2)
    local dy = math.max(p.y1 - y, 0, y - p.y2)
    return math.sqrt(dx * dx + dy * dy)
end

-- Could a player see zombies appear in this part of a room, or is he right next to it?
local function watched(p, z, people)
    for _, who in ipairs(people) do
        local d = distance(p, who:getX(), who:getY())
        if d < SAFE_RADIUS then return true end
        if d < IN_VIEW then
            local x, y = math.floor((p.x1 + p.x2) / 2), math.floor((p.y1 + p.y2) / 2)
            for _, at in ipairs({ { x, y }, { p.x1, p.y1 }, { p.x2 - 1, p.y1 }, { p.x1, p.y2 - 1 },
                    { p.x2 - 1, p.y2 - 1 } }) do
                local line = LosUtil.lineClear(getCell(), math.floor(who:getX()), math.floor(who:getY()),
                    math.floor(who:getZ()), at[1], at[2], z, false)
                if tostring(line) ~= "Blocked" then return true end
            end
        end
    end
    return false
end

local function safe(x, y, people)
    for _, who in ipairs(people) do
        if (x - who:getX()) ^ 2 + (y - who:getY()) ^ 2 <= SAFE_RADIUS ^ 2 then
            return false
        end
    end
    return true
end

local function womenAt(x, y, z)          -- percent
    local zones = getWorld():getMetaGrid():getZonesAt(x, y, z)
    for i = 0, (zones and zones:size() or 0) - 1 do
        if zones:get(i):getName() == MEN_ONLY then return 0 end
    end
    return 50
end

-- Places so many zombies on free squares of a part of a room. Returns how many found one
local function put(p, z, name, count, people)
    local placed = 0
    for _ = 1, count do
        for _ = 1, 8 do
            local x, y = ZombRand(p.x1, p.x2), ZombRand(p.y1, p.y2)
            local sq = getCell():getGridSquare(x, y, z)
            local room = sq and sq:getRoom()
            if room and room:getRoomDef():getName() == name and sq:isFree(false) and safe(x, y, people) then
                addZombiesInOutfit(x, y, z, 1, nil, womenAt(x, y, z))
                placed = placed + 1
                break
            end
        end
    end
    return placed
end

local function isLoaded(cx, cy)
    return getCell():getGridSquare(cx * CHUNK, cy * CHUNK, 0) ~= nil
end

-- ---------------------------------------------------------------------------------------
-- Large rooms
-- ---------------------------------------------------------------------------------------
-- Those still to fill that begin in the same 64 x 64 squares as x, y (hordes take from them and add to them)
function ProjectKhruschWaiting(x, y)
    local data = ModData.getOrCreate(DATA)
    data.rooms = data.rooms or {}
    local key = math.floor(x / GRID) .. "/" .. math.floor(y / GRID)
    data.rooms[key] = data.rooms[key] or {}
    return data.rooms[key]
end

-- Fills the parts of a room that have loaded since the last look. Each zombie that waits for the room goes to
-- any of the parts left, the bigger ones more often. Returns how many it placed, and true once all is done
local function fillLarge(entry, people, start)
    local done, ready, left, missing = entry.done or {}, {}, 0, false
    for cy = math.floor(entry.y1 / CHUNK), math.floor((entry.y2 - 1) / CHUNK) do
        for cx = math.floor(entry.x1 / CHUNK), math.floor((entry.x2 - 1) / CHUNK) do
            local key = cx .. "/" .. cy
            if not done[key] then
                local p = part(entry.x1, entry.y1, entry.x2, entry.y2, cx, cy)
                left = left + p.size
                if isLoaded(cx, cy) and (start or not watched(p, entry.z, people)) then
                    p.key = key
                    ready[#ready + 1] = p
                else
                    missing = true
                end
            end
        end
    end
    local placed = 0
    for _, p in ipairs(ready) do
        local count = 0
        for _ = 1, entry.count do
            if ZombRandFloat(0, 1) <= p.size / left then count = count + 1 end
        end
        placed = placed + put(p, entry.z, entry.name, count, people)
        entry.count, left, done[p.key] = entry.count - count, left - p.size, true
        entry.done = done
    end
    return placed, not missing or entry.count <= 0
end

local function lookAtLargeRooms(rooms, people, start)
    local placed, seen = 0, {}
    local reach = REACH * CHUNK
    for _, who in ipairs(people) do
        local x, y = who:getX(), who:getY()
        for gy = math.floor((y - reach - LONGEST) / GRID), math.floor((y + reach) / GRID) do
            for gx = math.floor((x - reach - LONGEST) / GRID), math.floor((x + reach) / GRID) do
                local key = gx .. "/" .. gy
                local list = not seen[key] and rooms[key] or {}
                seen[key] = true
                for i = #list, 1, -1 do
                    local n, done = fillLarge(list[i], people, start)
                    placed = placed + n
                    if done then
                        list[i] = list[#list]      -- their order doesn't matter
                        list[#list] = nil
                    end
                    if placed >= AT_ONCE and not start then return placed end
                end
            end
        end
    end
    return placed
end

-- ---------------------------------------------------------------------------------------
-- Flats and service rooms
-- ---------------------------------------------------------------------------------------
local nextTry = {}                  -- chunk -> when to look at it again: never, once it is finished
local LATER = 2000                  -- milliseconds, if a player could see zombies appear there now
local here = ArrayList.new()        -- the rooms of a chunk

-- Returns how many zombies it placed, and whether the chunk is finished
local function fillSmall(cx, cy, people, mult, start)
    local chunk = getCell():getGridSquare(cx * CHUNK, cy * CHUNK, 0):getChunk()
    local placed, done = 0, true
    here:clear()
    getWorld():getMetaGrid():getRoomsIntersecting(cx * CHUNK, cy * CHUNK, CHUNK, CHUNK, here)
    for i = 0, here:size() - 1 do
        local room = here:get(i)
        local what = kind(room)
        if what and SHARE[what] and not chunk:isSpawnedRoom(room:getID()) then
            local p, z = part(room:getX(), room:getY(), room:getX2(), room:getY2(), cx, cy), room:getZ()
            if not chosen(room, what) then
                chunk:addSpawnedRoom(room:getID())
            elseif start or not watched(p, z, people) then
                chunk:addSpawnedRoom(room:getID())
                if not (start and z == math.floor(start:getZ())
                        and distance(p, start:getX(), start:getY()) <= KEEP_RADIUS) then
                    placed = placed + put(p, z, room:getName(), roll(p.size * PER_SQUARE[what] * mult), people)
                end
            else
                done = false
            end
        end
    end
    return placed, done
end

local function lookAtSmallRooms(people, start)
    local placed, chunks, mult, now = 0, 0, populationMultiplier(), getTimestampMs()
    for _, who in ipairs(people) do
        local x, y = math.floor(who:getX() / CHUNK), math.floor(who:getY() / CHUNK)
        for cy = y - REACH, y + REACH do
            for cx = x - REACH, x + REACH do
                local key = cx * 100000 + cy
                if (nextTry[key] or 0) <= now and isLoaded(cx, cy) then
                    local n, done = fillSmall(cx, cy, people, mult, start)
                    placed, chunks = placed + n, chunks + 1
                    nextTry[key] = done and math.huge or now + LATER
                    if (placed >= AT_ONCE or chunks >= AT_ONCE) and not start then return placed end
                end
            end
        end
    end
    return placed
end

-- ---------------------------------------------------------------------------------------
-- When
-- ---------------------------------------------------------------------------------------
-- Fills what has loaded. start: a new character, who gets everything around him at once
local function look(start)
    local data, people = ModData.getOrCreate(DATA), players()
    if not data.rooms then return 0 end                         -- another world
    local placed = lookAtLargeRooms(data.rooms, people, start)
    if data.flats then                                          -- not in worlds from before this version
        placed = placed + lookAtSmallRooms(people, start)
    end
    return placed
end

-- Goes over the whole block before its chunks load. In a new world it decides how many zombies wait for each
-- of the large rooms
local function prepare(new)
    local started, buildings = getTimestampMs(), getWorld():getMetaGrid():getBuildings()
    local mult, blocks, waiting = populationMultiplier(), 0, 0
    for b = 0, buildings:size() - 1 do
        local def = buildings:get(b)
        local rooms = def:getRooms()
        if rooms:size() > BLOCK_ROOMS then
            blocks = blocks + 1
            def:setAlarmed(false)
            for i = 0, rooms:size() - 1 do
                local room = rooms:get(i)
                room:setExplored(true)
                local what = new and kind(room)
                if what and not SHARE[what] then
                    local count = roll(area(room) * PER_SQUARE[what] * mult
                        * ZombRandFloat(1 - SPREAD, 1 + SPREAD))
                    if count > 0 then
                        local list = ProjectKhruschWaiting(room:getX(), room:getY())
                        list[#list + 1] = { x1 = room:getX(), y1 = room:getY(), x2 = room:getX2(),
                            y2 = room:getY2(), z = room:getZ(), name = room:getName(), count = count }
                        waiting = waiting + 1
                    end
                end
            end
        end
    end
    if blocks > 0 then
        if new then ModData.getOrCreate(DATA).flats = true end
        print(string.format("ProjectKhrusch: went over %d buildings in %d ms%s", blocks, getTimestampMs() - started,
            new and "; zombies wait for " .. waiting .. " corridors, halls and other large rooms" or ""))
    end
end

local function guarded(what, f, ...)
    local ok, result = pcall(f, ...)
    if not ok then
        print("ProjectKhrusch: " .. what .. " failed: " .. tostring(result))
    end
    return ok and result
end

local starting, nextLook = false, 0

local function onTick()
    if starting then                -- the first tick of a new character: the game has emptied the building by now
        starting = false
        local player = getSpecificPlayer(0)
        if player and not player:isDead() then
            local placed = guarded("filling the start", look, player)
            if placed and placed > 0 then
                print("ProjectKhrusch: " .. placed .. " zombies placed around a new character")
            end
        end
    elseif getTimestampMs() >= nextLook then
        nextLook = getTimestampMs() + EVERY
        guarded("filling rooms", look)
    end
end

local function schedule()
    local player = getSpecificPlayer(0)
    if not player or player:getHoursSurvived() > 1 or player:getModData().KhruschRoomsReleased then
        return
    end
    player:getModData().KhruschRoomsReleased = true
    starting = true
end

-- The first event says whether the world is new, but the game is still reading the map then. By the
-- second one it has all the buildings, and no chunk is loaded yet
local newWorld = false
Events.OnInitGlobalModData.Add(function(isNewGame)
    newWorld = isNewGame
end)
Events.OnLoadedMapZones.Add(function()
    guarded("preparing rooms", prepare, newWorld)
    newWorld = false
end)
Events.OnTick.Add(onTick)
Events.OnNewGame.Add(schedule)
Events.OnGameStart.Add(schedule)
