-- ProjectKhrusch: locked flats, locked wings, and who has the keys.
--
-- About half of the flats are locked. Now and then a whole floor of a wing is: the gates at both ends of its
-- corridor. Without the key, people get in the way zombies do, by breaking the door.
--
-- The game never keeps anybody out of a room from inside the same building, and wings are big buildings. These
-- doors do, because their tiles say so ("forceLocked", tile_props.py).
--
--   - A key opens one flat, or both gates of one floor of a wing. Its label says which.
--   - Other corridors have no lock, but one of their gates has a steel bar across (ProjectKhrusch_Bars.lua). Mostly it
--     is on the inside: one gets in at the other end and opens the short way from there.
--   - Zombies carry them. Whoever dies in a corridor or a stair hall may have the key to a door nearby. The
--     fewer zombies there are in the world, the more of them have one.
--   - Others lie in drawers and on key rings. The game cuts the keys it puts there for the whole building, so
--     they would open nothing. Here they become keys to flats nearby.
--   - In a prison they have the key to its cells (ProjectKhrusch_Cells.lua), the guards always.
--   - A new character lives where he starts: his flat and the gates of his corridor are open, and he has the
--     key to the flat.
--
-- Which doors are locked depends on a number that the world gets when it begins, so both ends of a wing agree
-- however far apart they load.

if isClient() then return end

local FLATS_LOCKED, WINGS_LOCKED, WINGS_BARRED = 50, 15, 12     -- percent; sandbox options too
local INSIDE = 70               -- percent of the bars that are on a corridor's own side of its gate
local WITH_KEYS, MOST = 20, 60  -- percent of the zombies that have a key, at population 1, and at the most.
                                -- That comes to one to three of them in a corridor and its flats
local NEW = 0.5                 -- hours: how long a character counts as a new one

local START, MODULE, CROSSING = ProjectKhruschOrigin or 64, 64, 15      -- squares: where the block begins, from crossing to crossing,
                                                -- and how wide a crossing is
local FLAT, PER_SIDE = 7, 7                     -- squares, and flats on each side of a corridor
local MIDDLE = 7                                -- a corridor's middle row; its gates are there
local NEAR, FAR = 6, 9          -- the rows of squares whose edges have the doors of flats: north or west side
                                -- of the corridor, and south or east
local WING = 15                 -- what stands in a wing's number where flats have theirs, 0-13

local DOORS = {}                -- the first tile of each kind of door that can be locked, and the one after it
for _, tile in ipairs({ 0, 4, 8, 12, 16, 28 }) do       -- four for flats, the gate, the one for better flats
    DOORS[#DOORS + 1] = "khrusch_doors_01_" .. tile
    DOORS[#DOORS + 1] = "khrusch_doors_01_" .. tile + 1
end
local NUMBERS = "khrusch_signs_01_"             -- its first tiles are flat numbers on a wall: 1, 1, 3, 3 ... 13, 13

local DATA = "ProjectKhrusch_Locks"

local function world()
    local data = ModData.getOrCreate(DATA)
    if not data.seed then
        data.seed = ZombRand(1, 60000000)
        data.keys = ZombRand(1000000000, 1800000000)    -- the game's own keys have smaller numbers
        data.given = {}                                 -- doors whose key somebody has or had
        data.open = {}                                  -- doors that stay open for a new character
    end
    return data
end

local function option(name, default)
    local page = SandboxVars and SandboxVars.ProjectKhrusch
    return page and tonumber(page[name]) or default
end

-- ---------------------------------------------------------------------------------------
-- Where things are. A wing is { i, j, way, z }: a floor of the wing that leads east ("E") or south ("S") from
-- crossing i, j. Along it go x or y, across it the other one
-- ---------------------------------------------------------------------------------------
local function locate(x, y)
    local i, j = math.floor((x - START) / MODULE), math.floor((y - START) / MODULE)
    return i, j, x - START - MODULE * i, y - START - MODULE * j
end

local function place(wing, along, across)
    local x, y = START + MODULE * wing.i, START + MODULE * wing.j
    if wing.way == "E" then
        return x + along, y + across
    end
    return x + across, y + along
end

local function roomAt(wing, along, across)
    local x, y = place(wing, along, across)
    return getWorld():getMetaGrid():getRoomAt(x, y, wing.z)
end

local function squareAt(wing, along, across)
    local x, y = place(wing, along, across)
    return getCell():getGridSquare(x, y, wing.z)
end

-- Every floor of a wing has a number, and so has each flat on it
local ROWS = ProjectKhruschBox and 1024 or 64       -- more than there are stair halls from north to south
local function number(wing, n)
    return (((wing.i * ROWS + wing.j) * 2 + (wing.way == "S" and 1 or 0)) * 8 + wing.z) * 16 + (n or WING)
end

local function exists(wing)
    local room = roomAt(wing, CROSSING + 24, MIDDLE)
    return room and room:getName() == "hall"
end

-- The flats of a wing are 0-13: twice how many come before it on its side, plus 1 on the south or east side.
-- The number on its door is one more. Better flats take the room of two, some floors have none
local FLATS = 2 * PER_SIDE

local function hallOf(wing, n)
    local room = roomAt(wing, CROSSING + FLAT * math.floor(n / 2) + 3, n % 2 == 0 and NEAR - 1 or FAR)
    return room and room:getName() == "khruschhall" and room or nil
end

local function isFlat(wing, n)
    local hall, before = hallOf(wing, n), n > 1 and hallOf(wing, n - 2)
    return hall and not (before and before:getID() == hall:getID())
end

-- The wing that a place is in, and how far along and across it; nil in a crossing or a courtyard
local function wingAt(x, y, z)
    local i, j, lx, ly = locate(x, y)
    if lx >= CROSSING and ly < CROSSING then
        return { i = i, j = j, way = "E", z = z }, lx, ly
    elseif ly >= CROSSING and lx < CROSSING then
        return { i = i, j = j, way = "S", z = z }, ly, lx
    end
end

-- The wings that meet in a crossing
local function wingsAround(i, j, z)
    return { { i = i, j = j, way = "E", z = z }, { i = i, j = j, way = "S", z = z },
        { i = i - 1, j = j, way = "E", z = z }, { i = i, j = j - 1, way = "S", z = z } }
end

-- ---------------------------------------------------------------------------------------
-- Doors
-- ---------------------------------------------------------------------------------------
-- By chance, 0 to 100, but always the same for one door in one world. salt: another number for the same door
local function roll(n, salt)
    local seed = world().seed + (salt or 0) * 15485863
    local prime = 67108859                      -- its square is as big as Lua's numbers get without rounding
    local h = (n * 7919 + seed) % prime
    h = (h * h + n) % prime
    h = (h * h + seed) % prime
    return h / prime * 100
end

local function locked(n, percent) return not world().open[n] and roll(n) < percent end

local function flatLocked(n) return locked(n, option("LockedFlats", FLATS_LOCKED)) end
local function wingLocked(n) return locked(n, option("LockedWings", WINGS_LOCKED)) end

-- The gate of a wing that has a bar across: 1 where the corridor begins, 2 where it ends, nil if none. And is the bar
-- on the corridor's side of it?
local function barredGate(n)
    if world().open[n] or wingLocked(n) or roll(n, 1) >= option("BarredWings", WINGS_BARRED) then return end
    return roll(n, 2) < 50 and 1 or 2, roll(n, 3) < INSIDE
end

-- The flat that a door belongs to: its number, or nil for a room that everybody shares
local function flatBehind(door, sq)
    local wing, along, across = wingAt(sq:getX(), sq:getY(), sq:getZ())
    if wing and door:getNorth() == (wing.way == "E") and (across == NEAR or across == FAR) then
        local room = roomAt(wing, along, across == NEAR and NEAR - 1 or FAR)
        if room and room:getName() == "khruschhall" then
            return number(wing, 2 * math.floor((along - CROSSING) / FLAT) + (across == NEAR and 0 or 1))
        end
    end
end

-- The wing that a gate belongs to: its number, or nil for a way into the block and the like. And is it the one where
-- the corridor begins, 1, or where it ends, 2?
local function wingBehind(door, sq)
    local way = door:getNorth() and "S" or "E"
    local i, j, along, across = locate(sq:getX(), sq:getY())
    if way == "S" then along, across = across, along end
    if across == MIDDLE and (along == CROSSING or along == 0) then
        if along == 0 then                      -- the far end of the wing before this crossing
            i, j = i - (way == "E" and 1 or 0), j - (way == "S" and 1 or 0)
        end
        local wing = { i = i, j = j, way = way, z = sq:getZ() }
        return exists(wing) and number(wing) or nil, along == 0 and 2 or 1
    end
end

-- On some strange floors everybody has left the door open. The hall behind it goes by another name there
-- (Tools/khrusch_odd.py)
local function standsOpen(door, sq)
    local wing, along, across = wingAt(sq:getX(), sq:getY(), sq:getZ())
    if not wing or door:getNorth() ~= (wing.way == "E") or across ~= NEAR and across ~= FAR then return false end
    local room = roomAt(wing, along, across == NEAR and NEAR - 1 or FAR)
    return room ~= nil and room:getName() == "khruschroom"
end

local function setLock(door, on)
    door:setLocked(on)
    door:setLockedByKey(on)
end

-- Runs once for every door, when it loads for the first time. By then the game has locked some by chance
local function onNewDoor(door)
    if not instanceof(door, "IsoDoor") then return end
    local sq = door:getSquare()
    local flat, wing, which = flatBehind(door, sq), wingBehind(door, sq)
    if flat or wing then
        door:setKeyId(world().keys + (flat or wing))
    end
    setLock(door, flat and flatLocked(flat) or wing and wingLocked(wing) or false)
    if wing and ProjectKhruschBars then
        local gate, inside = barredGate(wing)
        if gate == which then ProjectKhruschBars.set(door, (which == 1) == inside and "Near" or "Far", true) end
    elseif not flat and standsOpen(door, sq) and not door:IsOpen() then
        door:ToggleDoorSilent()
    end
end

MapObjects.OnNewWithSprite(DOORS, onNewDoor, 5)

local function doorBetween(a, b)
    local door = a and b and a:getDoorTo(b)
    return door and instanceof(door, "IsoDoor") and door or nil
end

-- The door of a flat, if it is loaded and still there. The second result: is the place loaded?
local function doorOf(wing, n)
    local row = n % 2 == 0 and NEAR or FAR
    local from = CROSSING + FLAT * math.floor(n / 2)
    if not squareAt(wing, from, row) or not squareAt(wing, from + FLAT - 1, row) then return nil, false end
    for along = from, from + FLAT - 1 do
        local door = doorBetween(squareAt(wing, along, row), squareAt(wing, along, row - 1))
        if door then return door, true end
    end
    return nil, true
end

local function gatesOf(wing)
    local list, loaded = {}, false
    for _, along in ipairs({ CROSSING, MODULE }) do
        local a, b = squareAt(wing, along, MIDDLE), squareAt(wing, along - 1, MIDDLE)
        loaded = loaded or a ~= nil and b ~= nil
        list[#list + 1] = doorBetween(a, b)
    end
    return list, loaded
end

-- ---------------------------------------------------------------------------------------
-- Keys
-- ---------------------------------------------------------------------------------------
-- On a floor where all flats are the same, every door has the same number; the wall says which. Returns false
-- for other floors, and nothing if none of it is loaded
local function readNumber(wing)
    local loaded
    for k = 0, PER_SIDE - 1 do
        local sq = squareAt(wing, CROSSING + FLAT * k + 3, NEAR)
        loaded = loaded or sq
        for i = 0, (sq and sq:getObjects():size() or 0) - 1 do
            local signs = sq:getObjects():get(i):getAttachedAnimSprite()    -- signs are part of the wall
            for s = 0, (signs and signs:size() or 0) - 1 do
                local sprite = signs:get(s):getParentSprite()
                local name = sprite and sprite:getName() or ""
                local tile = string.sub(name, 1, #NUMBERS) == NUMBERS and tonumber(string.sub(name, #NUMBERS + 1))
                local painted = tile and tile - tile % 2 + 1
                if painted and painted <= FLATS and painted ~= 2 * k + 1 then
                    return painted
                end
            end
        end
    end
    if loaded then return false end
end

local paintedNumbers = {}               -- floor of a wing -> what readNumber has found
local function paintedNumber(wing)
    local key = number(wing)
    if paintedNumbers[key] == nil then paintedNumbers[key] = readNumber(wing) end
    return paintedNumbers[key]
end

local textsThere = false
local function text(name, ...)
    if not textsThere and not getTextOrNull(name) then
        Translator.loadFiles()                  -- a server starts without the texts of mods
    end
    textsThere = true
    return getText(name, ...)
end

-- The part of a name that differs from the one before it: "6" after "175", "80" after "179"
local function change(before, after)
    local k = 1
    while k < #after and string.sub(before, k, k) == string.sub(after, k, k) do k = k + 1 end
    return string.sub(after, k)
end

-- Where a wing is: by the stair halls at both its ends, "ХРУЩ 175-6" or "ХРУЩ-Э 175". On the map without the endless
-- block, what is painted on its walls, "ХРУЧ-379": letters and numbers count half courtyards (Tools/world_map.py)
local rows, columns
local function nameOf(wing)
    if ProjectKhruschHall then
        local letters, number = ProjectKhruschHall(wing.i, wing.j)
        local next, after = ProjectKhruschHall(wing.i + (wing.way == "E" and 1 or 0), wing.j + (wing.way == "S" and 1 or 0))
        if wing.way == "E" then return letters .. " " .. number .. "-" .. change(number, after) end
        return letters .. "-" .. change(letters, next) .. " " .. number
    end
    rows = rows or luautils.split(text("MapLabel_KhruschRows"), " ")
    columns = columns or luautils.split(text("MapLabel_KhruschColumns"), " ")
    local east = wing.way == "E"
    return tostring(rows[2 * wing.j + (east and 1 or 2)]) .. "-" .. tostring(columns[2 * wing.i + (east and 2 or 1)])
end

local function floorOf(wing)
    return string.sub(text("MapLabel_KhruschFloors"), wing.z + 1, wing.z + 1)
end

-- Makes an item the key to a flat, or without n to the gates of a wing, and writes the label
local function cut(item, wing, n, label)
    if n then
        label = text(label or "IGUI_KhruschKey_Flat",
            nameOf(wing), string.format("%02d", paintedNumber(wing) or n + 1) .. floorOf(wing))
    else
        label = text("IGUI_KhruschKey_Wing", nameOf(wing), floorOf(wing))
    end
    item:setKeyId(world().keys + number(wing, n))
    item:setName(label)
    item:setCustomName(true)
    world().given[number(wing, n)] = true
    return label
end

-- Is a flat, or without n one of the gates of a wing, there and shut, as far as anybody can tell?
local function isShut(wing, n)
    if n then
        if not isFlat(wing, n) then return false end
        local door, loaded = doorOf(wing, n)
        return not loaded or door ~= nil and door:isLockedByKey()
    end
    if not exists(wing) then return false end
    local gates, loaded = gatesOf(wing)
    local shut = not loaded
    for _, door in ipairs(gates) do shut = shut or door:isLockedByKey() end
    return shut
end

-- Picks a locked door near a place whose key nobody has: a flat in the same corridor or in those around the
-- same stair hall, or the gates of a wing at its ends. Returns the wing and the flat, or nothing
local function pick(x, y, z)
    local data, found = world(), {}
    local here = wingAt(x, y, z)
    local i, j, lx, ly = locate(x, y)
    local open, around                          -- wings to look for flats in, and for shut gates
    if here then
        open = exists(here) and { here } or {}
        around = wingsAround(i, j, z)
        for _, wing in ipairs(wingsAround(i + (here.way == "E" and 1 or 0), j + (here.way == "S" and 1 or 0), z)) do
            around[#around + 1] = wing
        end
    elseif lx < CROSSING and ly < CROSSING then
        open, around = {}, wingsAround(i, j, z)
        for _, wing in ipairs(around) do
            if exists(wing) and not wingLocked(number(wing)) then open[#open + 1] = wing end
        end
    else
        return nil                              -- a courtyard
    end
    for _, wing in ipairs(open) do
        for n = 0, FLATS - 1 do
            if not data.given[number(wing, n)] and flatLocked(number(wing, n)) then found[#found + 1] = { wing, n } end
        end
    end
    local seen = {}
    for _, wing in ipairs(around) do
        local n = number(wing)
        if not seen[n] and not data.given[n] and wingLocked(n) then found[#found + 1] = { wing } end
        seen[n] = true
    end
    while #found > 0 do                         -- most of them are shut, so it looks at one after the other
        local k = ZombRand(#found) + 1
        local wing, n = found[k][1], found[k][2]
        if isShut(wing, n) then return wing, n end
        found[k] = found[#found]
        found[#found] = nil
    end
end

local function buildingKey(x, y, z)
    local room = getWorld():getMetaGrid():getRoomAt(x, y, z)
    return room and room:getBuilding():getKeyId()
end

local function isPrison(wing)
    local room = roomAt(wing, CROSSING + 4, 2)
    return room and room:getName() == "prisoncells"
end

local function isBelowPrison(wing)
    for z = wing.z, 7 do
        if isPrison({ i = wing.i, j = wing.j, way = wing.way, z = z }) then return true end
    end
    return false
end

local function chance()
    local zc = SandboxVars and SandboxVars.ZombieConfig
    local population = zc and tonumber(zc.PopulationMultiplier) or 1
    return math.min(MOST, WITH_KEYS / math.max(0.01, population))
end

-- Keys that the game has just put somewhere, in a drawer or a pocket or on a key ring in there
local function relabel(container, x, y, z)
    local keys = container:getAllTypeRecurse("Key1")
    for i = 0, keys:size() - 1 do
        local key = keys:get(i)
        if key:getKeyId() == buildingKey(x, y, z) then
            local wing, n = pick(x, y, z)
            if wing then
                cut(key, wing, n)
            else
                local inside = wingAt(x, y, z)          -- in a police wing it opens the cells on the upper floors
                key:setName(inside and isBelowPrison(inside) and text("IGUI_KhruschKey_Cells", nameOf(inside))
                    or text("IGUI_HouseKey"))           -- or it says "Movie Theatre", after some room of the block
                key:setCustomName(true)
            end
        end
    end
end

local function onZombieDead(zombie)
    local x, y, z = math.floor(zombie:getX()), math.floor(zombie:getY()), math.floor(zombie:getZ())
    relabel(zombie:getInventory(), x, y, z)
    local has, inside = ZombRandFloat(0, 100) < chance(), wingAt(x, y, z)
    if inside and isPrison(inside) then
        if has or zombie:getOutfitName() == "PrisonGuard" then
            local key = instanceItem("Base.Key1")
            key:setKeyId(buildingKey(x, y, z) or -1)
            key:setName(text("IGUI_KhruschKey_Cells", nameOf(inside)))
            key:setCustomName(true)
            zombie:getInventory():AddItem(key)
        end
    elseif has then
        local wing, n = pick(x, y, z)
        if wing then
            local key = instanceItem("Base.Key1")
            cut(key, wing, n)
            zombie:getInventory():AddItem(key)
        end
    end
end

-- Hundreds of containers are filled every few steps, and nearly all without a key
local function onFillContainer(_, _, container)
    if instanceof(container, "ItemContainer")           -- sometimes it is a list of things, not a real drawer
            and container:containsTypeRecurse("Key1") then
        local parent = container:getParent()
        local sq = container:getSourceGrid() or parent and parent:getSquare()
        if sq then relabel(container, sq:getX(), sq:getY(), sq:getZ()) end
    end
end

-- ---------------------------------------------------------------------------------------
-- New characters
-- ---------------------------------------------------------------------------------------
local function unlock(door)
    setLock(door, false)
    if isServer() then door:syncIsoObject(false, 0, nil, nil) end
end

local function moveIn(player)
    local x, y, z = math.floor(player:getX()), math.floor(player:getY()), math.floor(player:getZ())
    local wing, along, across = wingAt(x, y, z)
    if not wing or not exists(wing) then return end
    local data, home = world(), nil
    data.open[number(wing)] = true
    for _, gate in ipairs(gatesOf(wing)) do
        if ProjectKhruschBars then ProjectKhruschBars.set(gate, nil, false) end
        unlock(gate)
    end
    if across < NEAR or across >= FAR then
        local at = 2 * math.floor((along - CROSSING) / FLAT) + (across < NEAR and 0 or 1)
        for n = at % 2, at, 2 do
            if isFlat(wing, n) then home = n end                    -- the last one that begins before him
        end
    end
    if not home then return end
    data.open[number(wing, home)] = true
    local door = doorOf(wing, home)
    if door then unlock(door) end
    -- A key to the whole building, which is what the game gives some people, opens nothing here
    local inventory, key = player:getInventory(), nil
    if not isServer() then
        local keys = inventory:getAllTypeRecurse("Key1")
        for i = 0, keys:size() - 1 do
            if keys:get(i):getKeyId() == buildingKey(x, y, z) then key = keys:get(i) end
        end
    end
    local new = not key
    key = key or instanceItem("Base.Key1")
    print("ProjectKhrusch: a new character has a key: " .. cut(key, wing, home, "IGUI_KhruschKey_Home"))
    if new then
        local ring = inventory:getFirstTagRecurse(ItemTag.KEY_RING)
        local container = ring and ring:getItemContainer() or inventory
        container:AddItem(key)
        if isServer() then sendAddItemToContainer(container, key) end
    end
end

local function newcomers()
    if ProjectKhruschMoving then return end             -- he isn't at home yet (ProjectKhrusch_Printer.lua)
    local online = isServer() and getOnlinePlayers()
    for i = 0, (online and online:size() or getNumActivePlayers()) - 1 do
        local player = online and online:get(i) or getSpecificPlayer(i)
        if player and not player:isDead() and player:getHoursSurvived() < NEW
                and not player:getModData().KhruschHome then
            player:getModData().KhruschHome = true
            moveIn(player)
        end
    end
end

-- ---------------------------------------------------------------------------------------
-- An error here must not stop the game's own handlers
local function guarded(what, f)
    return function(...)
        local ok, err = pcall(f, ...)
        if not ok then print("ProjectKhrusch: " .. what .. " failed: " .. tostring(err)) end
    end
end

local check = guarded("handing out a key to a new character", newcomers)
local function firstTick()
    if ProjectKhruschMoving then return end
    Events.OnTick.Remove(firstTick)
    check()
end

Events.OnZombieDead.Add(guarded("a zombie's key", onZombieDead))
Events.OnFillContainer.Add(guarded("a spare key", onFillContainer))
Events.OnGameStart.Add(function() Events.OnTick.Add(firstTick) end)
Events.EveryOneMinute.Add(check)
