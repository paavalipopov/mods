-- ProjectKhrusch: how many zombies stand in the block, and where.
--
-- For the game a crossing of the block and two of its wings are a building with hundreds of rooms. When a player
-- first sees into a room that isn't explored yet, the game fills the whole building on his floor and the next
-- one: up to 40 zombies in every corridor, some of them right in front of him. And it empties the building a
-- new character starts in. So in the block every room counts as explored, and this script fills them:
--
--   - It fills each chunk of the map when it loads, some 70 squares away from the player. Where he could see
--     zombies appear, it waits until he can't.
--   - Flats and service rooms: some of them, picked by chance. The chunk remembers which rooms are done, in
--     the game's own list of rooms that have had their zombies.
--   - Corridors, stair halls and other large rooms: all of them. How many zombies wait for each is decided
--     when somebody comes near for the first time, a player or a horde, and kept in the world's mod data:
--     hordes (ProjectKhrusch_Hordes.lua) take some along and leave others there. So the mod data grows with
--     what people have seen, not with the map.
--   - Around a new character it fills everything at once, except his own flat.

if isClient() then return end

local KEEP_RADIUS = 6       -- rooms this close to a new character stay empty: his flat
local SAFE_RADIUS = 12      -- no zombie is placed closer than this to a player
local IN_VIEW = 45          -- nor closer than this where he could see it appear
local EVERY = 400           -- milliseconds between two looks at what has loaded
local BUDGET = 3            -- milliseconds that a look may take in one frame; the rest waits for the next
local CHUNK = 8             -- squares: the game loads the map in pieces this big
local REACH = 10            -- chunks: nothing is loaded farther than this from every player
local GRID = 64             -- rooms still to fill are kept by the 64 x 64 squares they begin in
local LONGEST = 70          -- squares: no room is longer
local START, MODULE, CROSSING = 64, 64, 15  -- squares: where the block begins, from crossing to crossing, and
                            -- how wide a crossing is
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

-- Is a building part of the block? What stands in its courtyards isn't: it neither begins in a crossing or a
-- wing nor is it bigger than a courtyard. (The factory is one building with the wings around it.)
local function isOurs(building)
    local x, y, yard = building:getX() - START, building:getY() - START, MODULE - CROSSING
    return x >= 0 and y >= 0 and (x % MODULE < CROSSING or y % MODULE < CROSSING
        or building:getX2() - building:getX() > yard or building:getY2() - building:getY() > yard)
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
local around = ArrayList.new()      -- rooms

-- Those that begin in these 64 x 64 squares, and how many zombies wait for each
local function countWaiting(gx, gy)
    local list, mult = {}, populationMultiplier()
    around:clear()
    getWorld():getMetaGrid():getRoomsIntersecting(gx * GRID, gy * GRID, GRID, GRID, around)
    for i = 0, around:size() - 1 do
        local room = around:get(i)
        local x, y = room:getX(), room:getY()
        local what = math.floor(x / GRID) == gx and math.floor(y / GRID) == gy and kind(room)
        if what and not SHARE[what] then
            local waiting = isOurs(room:getBuilding()) and roll(area(room) * PER_SQUARE[what] * mult
                * ZombRandFloat(1 - SPREAD, 1 + SPREAD)) or 0
            if waiting > 0 then
                list[#list + 1] = { x1 = x, y1 = y, x2 = room:getX2(), y2 = room:getY2(), z = room:getZ(),
                    name = room:getName(), count = waiting }
            end
        end
    end
    return list
end

-- Those still to fill that begin in the same 64 x 64 squares as x, y (hordes take from them and add to them)
function ProjectKhruschWaiting(x, y)
    local rooms = ModData.getOrCreate(DATA).rooms
    local gx, gy = math.floor(x / GRID), math.floor(y / GRID)
    local key = gx .. "/" .. gy
    rooms[key] = rooms[key] or countWaiting(gx, gy)
    return rooms[key]
end

-- Fills the parts of a room that have loaded since the last look, as long as there is time. Each zombie that
-- waits for the room goes to any of the parts left, the bigger ones more often. Returns how many it placed,
-- and true once all is done
local function fillLarge(entry, people, start, till)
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
        if getTimestampMs() > till then return placed, false end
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

-- Adds the rooms to look at to a list of things to do: those that begin near a player
local function listLargeRooms(todo, rooms, people)
    local seen, reach = {}, REACH * CHUNK
    for _, who in ipairs(people) do
        local x, y = who:getX(), who:getY()
        for gy = math.floor((y - reach - LONGEST) / GRID), math.floor((y + reach) / GRID) do
            for gx = math.floor((x - reach - LONGEST) / GRID), math.floor((x + reach) / GRID) do
                local key = gx .. "/" .. gy
                if not rooms[key] then
                    todo[#todo + 1] = { count = true, x = gx * GRID, y = gy * GRID }
                elseif not seen[key] then
                    for _, entry in ipairs(rooms[key]) do
                        if distance(entry, x, y) < reach then
                            todo[#todo + 1] = { room = entry, among = rooms[key] }
                        end
                    end
                end
                seen[key] = true
            end
        end
    end
end

-- Their order in the list doesn't matter
local function forget(list, entry)
    for i = 1, #list do
        if list[i] == entry then
            list[i] = list[#list]
            list[#list] = nil
            return
        end
    end
end

-- ---------------------------------------------------------------------------------------
-- Flats and service rooms
-- ---------------------------------------------------------------------------------------
local nextTry = {}                  -- chunk -> when to look at it again: never, once it is finished
local LATER = 2000                  -- milliseconds, if a player could see zombies appear there now
local here = ArrayList.new()        -- the rooms of a chunk

-- Returns how many zombies it placed, and whether the chunk is finished
local function fillSmall(cx, cy, people, start)
    local chunk = getCell():getGridSquare(cx * CHUNK, cy * CHUNK, 0):getChunk()
    local placed, done, mult = 0, true, populationMultiplier()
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

local function listSmallRooms(todo, people)
    local now = getTimestampMs()
    for _, who in ipairs(people) do
        local x, y = math.floor(who:getX() / CHUNK), math.floor(who:getY() / CHUNK)
        for cy = y - REACH, y + REACH do
            for cx = x - REACH, x + REACH do
                if (nextTry[cx * 100000 + cy] or 0) <= now and isLoaded(cx, cy) then
                    todo[#todo + 1] = { cx = cx, cy = cy }
                end
            end
        end
    end
end

-- ---------------------------------------------------------------------------------------
-- When
-- ---------------------------------------------------------------------------------------
local todo, at                      -- what a look has found to do, and how far it has come

local function list(people)
    local data = ModData.getOrCreate(DATA)
    todo, at = {}, 1
    if not data.rooms then return end                           -- another world
    listLargeRooms(todo, data.rooms, people)
    if data.flats then listSmallRooms(todo, people) end         -- not in worlds from before this version
end

-- Lists what there is to fill, or goes on with it, until it is out of time. Returns how many zombies it placed.
-- start: a new character, who gets everything around him at once
local function look(till, start)
    local people, placed = players(), 0
    if not todo then list(people) end
    while todo[at] do
        if getTimestampMs() > till then return placed end
        local job, n, done = todo[at], 0, nil
        at = at + 1
        if job.count then
            ProjectKhruschWaiting(job.x, job.y)
        elseif job.room then
            n, done = fillLarge(job.room, people, start, till)
            if done then forget(job.among, job.room) end
        elseif isLoaded(job.cx, job.cy) then
            n, done = fillSmall(job.cx, job.cy, people, start)
            nextTry[job.cx * 100000 + job.cy] = done and math.huge or getTimestampMs() + LATER
        end
        placed = placed + n
    end
    todo = nil
    return placed
end

-- Goes over the whole block before its chunks load
local function prepare(new)
    if not string.find(tostring(getWorld():getMap()), "ProjectKhrusch", 1, true) then return end
    local started, buildings = getTimestampMs(), getWorld():getMetaGrid():getBuildings()
    local blocks, count = 0, 0
    for b = 0, buildings:size() - 1 do
        local def = buildings:get(b)
        local rooms = def:getRooms()
        if isOurs(def) then
            blocks, count = blocks + 1, count + rooms:size()
            def:setAlarmed(false)
            for i = 0, rooms:size() - 1 do
                rooms:get(i):setExplored(true)
            end
        end
    end
    local data = ModData.getOrCreate(DATA)
    data.rooms = data.rooms or {}
    if new then data.flats = true end
    print(string.format("ProjectKhrusch: went over %d buildings with %d rooms in %d ms", blocks, count,
        getTimestampMs() - started))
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
            local placed = guarded("counting around the start", look, math.huge, player) or 0
            placed = placed + (guarded("filling the start", look, math.huge, player) or 0)
            if placed > 0 then
                print("ProjectKhrusch: " .. placed .. " zombies placed around a new character")
            end
        end
    elseif todo or getTimestampMs() >= nextLook then
        guarded("filling rooms", look, getTimestampMs() + BUDGET)
        nextLook = getTimestampMs() + EVERY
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
