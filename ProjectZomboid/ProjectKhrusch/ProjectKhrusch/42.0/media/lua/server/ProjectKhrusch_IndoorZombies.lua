-- ProjectKhrusch: how many zombies stand in the block, and where.
--
-- For the game a crossing of the block and two of its wings are a building with hundreds of rooms. When a player
-- first sees into a room that isn't explored yet, the game fills the whole building on his floor and the next
-- one: up to 40 zombies in every corridor, some of them right in front of him. And it empties the building a
-- new character starts in. So in the block every room counts as explored, and this script fills them:
--
--   - It fills each chunk of the map once it has loaded, some 50 squares away from the player. Where he could
--     see zombies appear, it waits until he can't.
--   - Flats and service rooms: some of them, picked by chance. The chunk remembers which of those are done, in
--     the game's own list of rooms that have had their zombies.
--   - Corridors, stair halls and other large rooms: all of them. How many zombies wait for each is decided
--     when somebody comes near for the first time, a player or a horde, and kept in the world's mod data:
--     hordes (ProjectKhrusch_Hordes.lua) take some along and leave others there. So the mod data grows with
--     what people have seen, not with the map.
--   - Around a new character it fills everything at once, except his own flat.
--   - In the strangest parts of the block there are no zombies. Mannequins stand there instead.

if isClient() then return end

local KEEP_RADIUS = 6       -- rooms this close to a new character stay empty: his flat
local SAFE_RADIUS = 12      -- no zombie is placed closer than this to a player
local IN_VIEW = 45          -- nor closer than this where he could see it appear
local EVERY = 500           -- milliseconds between two looks at what has loaded
local LATER = 2000          -- milliseconds until the next try where a player could see zombies appear
local BUDGET = 3            -- milliseconds that this may take in one frame; the rest waits for the next
local CHUNK = 8             -- squares: the game loads the map in pieces this big
local REACH = 10            -- chunks: nothing is loaded farther than this from every player
local GRID = 64             -- rooms still to fill are kept by the 64 x 64 squares they begin in
local INSTEAD = 2           -- in the strangest places, so many zombies make one mannequin
local START, MODULE, CROSSING = ProjectKhruschOrigin or 64, 64, 15  -- squares: where the block begins, from crossing to crossing, and
                            -- how wide a crossing is
-- Expected zombies per square of floor, before the sandbox population multiplier
local PER_SQUARE = {
    stairwell = 1 / 20,     -- stair halls
    corridor = 1 / 15,      -- wing corridors (internal names "hall" and "hallway", but long)
    yard = 1 / 40,          -- a floor that is one big room: a street, a courtyard, a building site
    closet = 1 / 45,        -- far too many doors, and kitchens that lead into kitchens
    lone = 1 / 490,         -- somebody in a living room as big as the floor (735 squares)
    factory = 1 / 60,       -- factory halls and galleries, thousands of squares each
    sewing = 1 / 150,       -- sewing halls, six on top of each other
    food = 1 / 100,         -- the big rooms of a food plant, four on each of its six floors
    pool = 1 / 90,          -- the hall of a swimming pool, and its bottom; the footways in a water station
    workroom = 1 / 25,      -- any other room larger than a room in a flat (shops, wards, offices)
    cell = 1 / 20,          -- prison cells
    flat = 1 / 35,          -- rooms in flats
    service = 1 / 50,       -- laundries, rubbish rooms, storage, electrical rooms
}
-- Share of small rooms that get any; flats are rolled whole, so some are quite empty
local SHARE = { flat = 0.25, service = 0.5 }
local SPREAD = 0.8          -- large rooms vary by this much around the average
local FLAT = 7              -- squares: rooms this close together count as one flat
local KINDS = { stairwell = "stairwell", prisoncells = "cell", khruschroom = "flat", khruschhall = "flat",
    laundry = "service", garbage = "service", storageunit = "service", janitor = "service", post = "service",
    lobby = "service", construction = "yard", khruschkitchens = "closet",
    khruschlone = "lone", khruschfeast = "lone",
    khruschpool = "pool", khruschwater = "pool",
    khruschbasin = false,   -- water
    khruschfreight = "food", khruschbread = "food", khruschmeat = "food", khruschsausage = "food", khruschdairy = "food",
    khruschrats = false,    -- the rats have it to themselves
    empty = false }         -- open space above a hall: no floor
local MEN_ONLY, WOMEN = "KhruschPrison", "KhruschSewing"        -- zones of ProjectKhrusch_Crowds.lua
local MEN_THERE = 10        -- percent of men where mostly women work

local DATA = "ProjectKhrusch_IndoorZombies"

local function kind(room)
    local name = room:getName()
    if KINDS[name] ~= nil then return KINDS[name] end
    local squares = room:getArea()
    if (name == "hall" or name == "hallway") and squares > 40 then return squares > 300 and "yard" or "corridor" end
    if name == "metalfabrication" and squares > 300 then return "factory" end
    if name == "tailoringworkshop" and squares > 300 then return "sewing" end
    if squares > 1000 then return "factory" end             -- whole floors of a radio plant or a printing house
    if squares > 30 then return "workroom" end
    return "flat"
end

-- Does a small room get any? By chance, but always the same for one room in one world
local function chosen(x, y, z, what, seed)
    if what == "flat" then x, y = math.floor(x / FLAT), math.floor(y / FLAT) end
    local n = (x * 4096 + y) * 8 + z
    local prime = 67108859                      -- its square is as big as Lua's numbers get without rounding
    local h = (n * 7919 + seed) % prime
    h = (h * h + n) % prime
    h = (h * h + seed) % prime
    return h / prime < SHARE[what]
end

-- The sandbox lets the number of zombies grow from the first day to a peak, usually by half in four weeks. Outdoors the
-- game does that. Here it makes places fuller that somebody comes to later, and hordes bigger (ProjectKhrusch_Hordes.lua)
function ProjectKhruschGrowth()
    local zc = SandboxVars and SandboxVars.ZombieConfig
    if not zc then return 1 end
    local first, peak = tonumber(zc.PopulationStartMultiplier) or 1, tonumber(zc.PopulationPeakMultiplier) or 1
    local hours = ProjectKhruschPlan and ProjectKhruschPlan.hours() or getGameTime():getWorldAgeHours()
    local days = hours / 24 + 30 * ((tonumber(SandboxVars.TimeSinceApo) or 1) - 1)
    return first + (peak - first) * math.min(1, days / math.max(1, tonumber(zc.PopulationPeakDay) or 28))
end

local function populationMultiplier()
    local zc = SandboxVars and SandboxVars.ZombieConfig
    return (zc and tonumber(zc.PopulationMultiplier) or 1) * ProjectKhruschGrowth()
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
-- wing nor is it bigger than a courtyard. (The factory is one building with the wings around it.) In the block that
-- never ends all rooms are explored, so this script fills the sheds in the courtyards as well
local function isOurs(building)
    if ProjectKhruschBox then return true end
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

-- Woman, man, or nil where it doesn't matter
local function isWoman(x, y, z)
    local zones = getWorld():getMetaGrid():getZonesAt(x, y, z)
    for i = 0, (zones and zones:size() or 0) - 1 do
        local name = zones:get(i):getName()
        if name == MEN_ONLY then return false end
        if name == WOMEN then return ZombRand(100) >= MEN_THERE end
    end
end

-- A man or a woman in the clothes that people wore there. The game has addZombiesInOutfit for this too, but that
-- takes twice as long and writes a line to console.txt for each of them
function ProjectKhruschZombie(x, y, z)
    local zombie = createZombie(x + 0.5, y + 0.5, z, nil, 0, IsoDirections.getRandom())
    local woman = isWoman(x, y, z)
    if zombie and woman ~= nil then zombie:setFemaleEtc(woman) end
    return zombie
end

-- Him, or in the strangest places a mannequin instead of some
local function someone(x, y, z)
    local Plan = ProjectKhruschPlan
    if not Plan or Plan.strangeness(math.floor(x / 64), math.floor(y / 64)) <= 1 then
        ProjectKhruschZombie(x, y, z)
    elseif ZombRand(INSTEAD) == 0 and ProjectKhruschMannequins then
        ProjectKhruschMannequins.new(x, y, z)
    end
end

-- Zombies still to make, some of them for one part of a room each time: { p, z, name, count }. Making one takes
-- the game about a millisecond, so they come one by one
local births, first, last = {}, 1, 0

local function bear(p, z, name, count)
    if count > 0 then
        last = last + 1
        births[last] = { p = p, z = z, name = name, count = count }
    end
end

-- Makes the next one, on a free square of the room it is for. Returns 1 if there was one, else 0
local function birth(people)
    local one = births[first]
    one.count = one.count - 1
    if one.count == 0 then
        births[first] = nil
        first = first + 1
    end
    local p, z = one.p, one.z
    for _ = 1, 8 do
        local x, y = ZombRand(p.x1, p.x2), ZombRand(p.y1, p.y2)
        local sq = getCell():getGridSquare(x, y, z)
        local room = sq and sq:getRoom()
        if room and room:getRoomDef():getName() == one.name and sq:isFree(false) and safe(x, y, people) then
            someone(x, y, z)
            return 1
        end
    end
    return 0
end

local function isLoaded(cell, cx, cy)
    return cell:getGridSquare(cx * CHUNK, cy * CHUNK, 0) ~= nil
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
        local what = kind(room)
        if what and not SHARE[what] then
            local x, y = room:getX(), room:getY()
            local waiting = math.floor(x / GRID) == gx and math.floor(y / GRID) == gy and isOurs(room:getBuilding())
                and roll(room:getArea() * PER_SQUARE[what] * mult * ZombRandFloat(1 - SPREAD, 1 + SPREAD)) or 0
            if waiting > 0 then
                list[#list + 1] = { x1 = x, y1 = y, x2 = room:getX2(), y2 = room:getY2(), z = room:getZ(),
                    name = room:getName(), count = waiting }
            end
        end
    end
    return list
end

-- The rooms still to fill that begin in the same 64 x 64 squares as x, y: { x1, y1, x2, y2, z, name, count, and
-- once some of it is filled, done: the chunks, and left: how many squares there are in the others }
local function waitingAt(x, y)
    local rooms = ModData.getOrCreate(DATA).rooms
    local gx, gy = math.floor(x / GRID), math.floor(y / GRID)
    local key = gx .. "/" .. gy
    rooms[key] = rooms[key] or countWaiting(gx, gy)
    return rooms[key]
end

-- Their order in the list doesn't matter
local function forget(list, i)
    list[i] = list[#list]
    list[#list] = nil
end

-- Fills the part of a room in one chunk. Each zombie that waits for the room goes to any of the parts left, the
-- bigger ones more often. Returns false if it has to wait
local function fillLarge(entry, cx, cy, people, start)
    local key, done = cx .. "/" .. cy, entry.done or {}
    if done[key] then return true end
    local p = part(entry.x1, entry.y1, entry.x2, entry.y2, cx, cy)
    if not start and watched(p, entry.z, people) then return false end
    if not entry.left then
        entry.left = (entry.x2 - entry.x1) * (entry.y2 - entry.y1)
        for other in pairs(done) do             -- from a world that didn't count them yet
            local ox, oy = string.match(other, "(%d+)/(%d+)")
            entry.left = entry.left - part(entry.x1, entry.y1, entry.x2, entry.y2, tonumber(ox), tonumber(oy)).size
        end
    end
    local count = 0
    for _ = 1, entry.count do
        if ZombRandFloat(0, 1) <= p.size / entry.left then count = count + 1 end
    end
    bear(p, entry.z, entry.name, count)
    entry.count, entry.left, done[key] = entry.count - count, entry.left - p.size, true
    entry.done = done
    return true
end

-- ---------------------------------------------------------------------------------------
-- Chunks
-- ---------------------------------------------------------------------------------------
local nextTry = {}                  -- chunk -> when to look at it: 0 for at once, never when it is filled
local queue, at = {}, 1             -- those to fill now, and how far this has come
local here = ArrayList.new()        -- the rooms of a chunk

local function keyOf(cx, cy) return cx * 100000 + cy end

-- Flats and service rooms are filled when the chunk is, large rooms when it is their turn there.
-- Returns whether all of it is done
local function fill(cx, cy, people, start)
    local chunk = getCell():getGridSquare(cx * CHUNK, cy * CHUNK, 0):getChunk()
    local data, done, mult, large = ModData.getOrCreate(DATA), true, populationMultiplier(), {}
    here:clear()
    getWorld():getMetaGrid():getRoomsIntersecting(cx * CHUNK, cy * CHUNK, CHUNK, CHUNK, here)
    for i = 0, here:size() - 1 do
        local room = here:get(i)
        local what = kind(room)
        if what and not SHARE[what] then
            local x, y = room:getX(), room:getY()
            large[math.floor(x / GRID) .. "/" .. math.floor(y / GRID)] = waitingAt(x, y)
        elseif what and data.flats then         -- not in very old worlds
            local x, y, z = room:getX(), room:getY(), room:getZ()
            if chosen(x, y, z, what, data.seed) and not chunk:isSpawnedRoom(room:getID()) then
                local p = part(x, y, room:getX2(), room:getY2(), cx, cy)
                if start or not watched(p, z, people) then
                    chunk:addSpawnedRoom(room:getID())
                    if not (start and z == math.floor(start:getZ())
                            and distance(p, start:getX(), start:getY()) <= KEEP_RADIUS) then
                        bear(p, z, room:getName(), roll(p.size * PER_SQUARE[what] * mult))
                    end
                else
                    done = false
                end
            end
        end
    end
    local x, y = cx * CHUNK, cy * CHUNK
    for _, list in pairs(large) do
        for i = #list, 1, -1 do
            local entry = list[i]
            if entry.x1 < x + CHUNK and entry.x2 > x and entry.y1 < y + CHUNK and entry.y2 > y then
                done = fillLarge(entry, cx, cy, people, start) and done
                if entry.count <= 0 or entry.left and entry.left <= 0 then forget(list, i) end
            end
        end
    end
    return done
end

-- Queues the chunks around the players that have loaded and aren't filled. Those that are far away again it
-- forgets: they are looked at once more when somebody comes back, for what hordes have left there
local function scan(people)
    local now, tries, cell, reach = getTimestampMs(), {}, getCell(), REACH
    if not isServer() then
        reach = math.min(reach, math.ceil(cell:getChunkMap(0):getWidthInTiles() / CHUNK / 2))
    end
    for _, who in ipairs(people) do
        local x, y = math.floor(who:getX() / CHUNK), math.floor(who:getY() / CHUNK)
        for cy = y - reach, y + reach do
            for cx = x - reach, x + reach do
                local key = keyOf(cx, cy)
                if not tries[key] then
                    tries[key] = nextTry[key] or 0
                    if tries[key] <= now and isLoaded(cell, cx, cy) then
                        tries[key] = math.huge
                        queue[#queue + 1] = { cx, cy }
                    end
                end
            end
        end
    end
    nextTry = tries
end

-- For hordes: one of them takes a share of the zombies that wait for a room, no more than most, and leaves some
-- there. Returns how many it has taken
function ProjectKhruschTrade(room, share, most, leave)
    local x, y, z, name = room:getX(), room:getY(), room:getZ(), room:getName()
    local list, entry, i = waitingAt(x, y), nil, nil
    for k = 1, #list do
        local e = list[k]
        if e.x1 == x and e.y1 == y and e.z == z and e.name == name then
            entry, i = e, k
            break
        end
    end
    local taken = entry and math.min(math.ceil(entry.count * share), most) or 0
    if entry then entry.count = entry.count - taken end
    if leave > 0 then           -- to any part of the room, also to those that are filled
        list[#list + 1] = { x1 = x, y1 = y, x2 = room:getX2(), y2 = room:getY2(), z = z, name = name,
            count = leave + (entry and entry.count or 0) }
        if entry then entry.count = 0 end
        for cy = math.floor(y / CHUNK), math.floor((room:getY2() - 1) / CHUNK) do
            for cx = math.floor(x / CHUNK), math.floor((room:getX2() - 1) / CHUNK) do
                nextTry[keyOf(cx, cy)] = nil
            end
        end
    end
    if entry and entry.count <= 0 then forget(list, i) end
    return taken
end

-- ---------------------------------------------------------------------------------------
-- When
-- ---------------------------------------------------------------------------------------
local nextScan = 0

-- Goes on until all is done or the time is up. Returns how many zombies it has made.
-- start: a new character, who gets everything around him at once
local function work(till, start)
    if not ModData.getOrCreate(DATA).rooms then return 0 end        -- another world
    local people, made = players(), 0
    if start or getTimestampMs() >= nextScan then
        scan(people)
        nextScan = getTimestampMs() + EVERY
    end
    while first <= last or queue[at] do
        if getTimestampMs() > till then return made end
        if first <= last then
            made = made + birth(people)
        else
            local cx, cy = queue[at][1], queue[at][2]
            at = at + 1
            if isLoaded(getCell(), cx, cy) then
                nextTry[keyOf(cx, cy)] = fill(cx, cy, people, start) and math.huge or getTimestampMs() + LATER
            end
        end
    end
    queue, at = {}, 1
    return made
end

-- Goes over the whole block before its chunks load
local function prepare(new)
    if not string.find(tostring(getWorld():getMap()), "ProjectKhrusch", 1, true) then return end
    local started, buildings = getTimestampMs(), getWorld():getMetaGrid():getBuildings()
    local blocks, count = 0, 0
    for b = 0, ProjectKhruschBox and -1 or buildings:size() - 1 do      -- or the printer does it with every new one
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
    data.seed = data.seed or ZombRand(1, 60000000)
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

local starting = false

local function onTick()
    if starting and not ProjectKhruschMoving then   -- the first tick of a new character: the game has emptied the
                                                    -- building by now, and he has been taken home (Printer.lua)
        starting = false
        local player = getSpecificPlayer(0)
        if player and not player:isDead() then
            local made = guarded("filling the start", work, math.huge, player)
            print("ProjectKhrusch: " .. (made or "no") .. " zombies placed around a new character")
        end
    elseif not starting and (first <= last or queue[at] or getTimestampMs() >= nextScan) then
        guarded("filling rooms", work, getTimestampMs() + BUDGET)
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
