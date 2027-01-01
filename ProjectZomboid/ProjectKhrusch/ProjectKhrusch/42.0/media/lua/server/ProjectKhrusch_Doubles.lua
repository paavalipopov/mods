-- ProjectKhrusch: doubles. A mannequin in somebody's clothes that leads a horde.
--
-- Where the block is strangest, a mannequin that touches a player turns into one (ProjectKhrusch_Mannequins.lua):
--   - After tier 3 it wears what he wears and has his backpack, and he wakes up far away.
--   - After tier 4 he is dead, and it has everything he had.
-- And whoever dies in the block, whatever killed him, gets one as well. It leads a horde in the world where it
-- happened or in the next one, with his clothes and his passport, but not his things.
--
-- What it does:
--   - It goes with its horde (ProjectKhrusch_Hordes.lua), and that horde never leaves the part of the block where the
--     player is. Its touch is like tier 2, with the curse on the eyes.
--   - Like all mannequins it only moves while he can't see it. Its zombies don't care.
--   - Nothing hurts it as long as it has followers. After that, one blow with something blunt breaks it, and all the
--     things are in the heap.
--   - Three of them walk at a time. Others stand where they were made until it is their turn.
--   - The more of them walk, the more other mannequins are awake.
--
-- How it works:
--   - Its body is the game's own mannequin, because that one can wear clothes. The game draws it as bright as by day
--     everywhere, so a highlight in the colour of the light on its square darkens it.
--   - The things are in a store: a piece of the world in the save that nobody ever comes to, one for each double, with a
--     mannequin in it that wears and holds everything. Bodies in the world are only for show and hold nothing. So nothing
--     gets lost or is there twice, whenever the game is closed or a place is unloaded.
--
-- Single player only, like the endless block.

if isServer() or isClient() or not ProjectKhruschPlan then return end

local D = {}
ProjectKhruschDoubles = D

local MOST = 3                          -- how many walk at a time
local READY = 0.5                       -- hours of the game's clock until a new one sets out. That is almost two minutes
local EVERY, STEP, HUNT = 150, 1000, 500        -- milliseconds: between two looks at them; for a step; for one in a hunt
local REST = 30000                      -- milliseconds until it can touch him again
local NEAR = 16                         -- squares: from here on it goes for the player instead of with its horde
local SUMMON = 45                       -- squares: how far away it begins for the test window, at most
local CALMS = 0.5                       -- how much calmer the place gets where somebody breaks one
local STORE = { 2, 2 }                  -- pieces of 8 x 8 squares: the first store is the next one to the east
local WOMAN, MAN = "location_shop_mall_01_65", "location_shop_mall_01_68"
local DATA, KEY = "ProjectKhrusch_Doubles", "khruschDouble"
local FILE = "ProjectKhrusch_Dead.txt"  -- in Zomboid/mod_storage, for all worlds: the last one who died in the block

local looks = {}                        -- every double that stands in the loaded world
local bared = {}                        -- those that have just been loaded: the game has saved them without clothes
local bodies = {}                       -- of those that lead: number -> { object, where its horde is, ... }
local busy = false                      -- something waits for the printer
local dead                              -- what is in FILE
local nextLook, nextWake = 0, 0

local function log(text, ...) print("ProjectKhrusch: double " .. string.format(text, ...)) end

-- What is saved: { list = { { id, leads, x, y, z: where it was made, from: the hour it can set out, stamp: which dead
-- one it is } }, dead = the stamp of the last one who died that is in this world already }
local function saved()
    local data = ModData.getOrCreate(DATA)
    data.list = data.list or {}
    return data
end

local function find(id)
    for k, it in ipairs(saved().list) do if it.id == id then return it, k end end
end

function D.leading()
    local n = 0
    for _, it in ipairs(saved().list) do if it.leads then n = n + 1 end end
    return n
end

-- ---------------------------------------------------------------------------------------
-- The store
-- ---------------------------------------------------------------------------------------
-- Reads a piece. There is nothing in it if the game was reading one at the same time after all: then nil
local function piece(px, py, toX, toY)
    local data, chunk = IsoChunk.SafeRead(px, py, nil), IsoChunk.new(getCell())
    chunk:assignLoadID()
    chunk:LoadFromBuffer(toX, toY, data)
    return chunk:getGridSquare(0, 0, 0) and chunk or nil
end

-- Puts one away. The piece is a copy of one that is there: the middle of the courtyard, because it is almost empty
local function keep(id, m, p)
    local px, py = math.floor(p:getX() / 8), math.floor(p:getY() / 8)
    local yx, yy = px - px % 8 + 4, py - py % 8 + 4
    if IsoChunk.FileExists(yx, yy) then px, py = yx, yy end
    local chunk = piece(px, py, STORE[1] + id, STORE[2])
    if not chunk then error("the game was reading") end
    local sq = chunk:getGridSquare(0, 0, 0)
    m:setSquare(sq)
    sq:getObjects():add(m)
    chunk:Save(false)
end

-- Makes a new copy of it, with everything. nil if there is none, false if it has to be tried again
local function fetch(id)
    local x, y = STORE[1] + id, STORE[2]
    if not IsoChunk.FileExists(x, y) then return end
    local chunk = piece(x, y, x, y)
    if not chunk then return false end
    local objects = chunk:getGridSquare(0, 0, 0):getObjects()
    for i = objects:size() - 1, 0, -1 do
        local m = objects:get(i)
        if instanceof(m, "IsoMannequin") then
            objects:remove(m)
            return m
        end
    end
end

-- ---------------------------------------------------------------------------------------
-- Clothes and things
-- ---------------------------------------------------------------------------------------
local function bare(woman)
    local m = IsoMannequin.new(getCell(), nil, getSprite(woman and WOMAN or MAN))
    m:setMannequinScriptName(woman and "FemaleWhite01" or "MaleWhite01")
    m:getWornItems():clear()            -- the game has dressed it in something
    m:getContainer():clear()
    m:setDir(IsoDirections.S)
    return m
end

local function contents(container)
    local out, items = {}, container:getItems()
    for i = 0, items:size() - 1 do out[#out + 1] = items:get(i) end
    return out
end

-- Everything it wears and holds goes into another container
local function empty(m, into)
    local from = m:getContainer()
    from:setParent(nil)                 -- or the game undresses it piece by piece, and it can't do that outside the world
    for _, item in ipairs(contents(from)) do
        from:Remove(item)
        into:AddItem(item)
    end
end

local function wornBy(p)
    local out, worn = {}, p:getWornItems()
    for i = 0, worn:size() - 1 do out[#out + 1] = worn:get(i):getItem() end
    return out
end

local function wear(m, item, p)
    if not item then return end
    m:getContainer():AddItem(item)
    m:wearItem(item, p)
end

local function copyOf(item)
    local copy = instanceItem(item:getFullType())
    local from, to = item:getVisual(), copy and copy:getVisual()
    if from and to then
        to:copyFrom(from)
        copy:synchWithVisual()
    end
    return copy
end

-- A mannequin that looks like him. takes: "all" that he has, his "pack", or "nothing". What it doesn't take it wears a copy of
local function mould(p, takes)
    local m, mine, pack = bare(p:isFemale()), p:getInventory(), p:getClothingItem_Back()
    if takes == "all" then
        p:setPrimaryHandItem(nil)
        p:setSecondaryHandItem(nil)
    end
    for _, item in ipairs(wornBy(p)) do
        if takes == "all" or takes == "pack" and item == pack then
            p:removeWornItem(item)
            mine:Remove(item)
            wear(m, item, p)
        else
            wear(m, copyOf(item), p)
        end
    end
    for _, item in ipairs(takes == "all" and contents(mine) or {}) do
        if item:getAttachedSlot() > -1 then
            p:removeAttachedItem(item)
            item:setAttachedSlot(-1)
            item:setAttachedSlotType(nil)
            item:setAttachedToModel(nil)
        end
        mine:Remove(item)
        m:getContainer():AddItem(item)
    end
    triggerEvent("OnClothingUpdated", p)
    return m
end

-- ---------------------------------------------------------------------------------------
-- The last one who died in the block, in any world
-- ---------------------------------------------------------------------------------------
local LINE = "^(.-);(.-);(.-);(.-);(.-);(.-);(.-)$"    -- type; red, green, blue; the numbers of two textures; hue

local function remember(p)
    local who, out = p:getDescriptor(), getModStorage():writer(FILE)
    dead = { stamp = getTimestamp(), woman = p:isFemale(), name = who:getForename() .. " " .. who:getSurname(), wear = {} }
    for _, item in ipairs(wornBy(p)) do
        local v = item:getVisual()
        local tint = v and v:getTint()
        if tint then
            dead.wear[#dead.wear + 1] = string.format("%s;%.3f;%.3f;%.3f;%d;%d;%.3f", item:getFullType(), tint:getRedFloat(),
                tint:getGreenFloat(), tint:getBlueFloat(), v:getBaseTexture(), v:getTextureChoice(), v:getHue())
        else
            dead.wear[#dead.wear + 1] = item:getFullType() .. ";;;;;;"
        end
    end
    out:write(string.format("%d\r\n%s\r\n%s\r\n", dead.stamp, dead.woman and "woman" or "man", dead.name))
    for _, line in ipairs(dead.wear) do out:write(line .. "\r\n") end
    out:close()
    p:getModData()[KEY] = dead.stamp
    log("of %s: remembered", dead.name)
    return dead.stamp
end

local function recall()
    dead = nil
    local file = getModStorage():reader(FILE)
    if not file then return end
    local lines, line = {}, file:readLine()
    while line do
        lines[#lines + 1] = line
        line = file:readLine()
    end
    file:close()
    if not lines[3] or not tonumber(lines[1]) then return end
    dead = { stamp = tonumber(lines[1]), woman = lines[2] == "woman", name = lines[3], wear = {} }
    for k = 4, #lines do dead.wear[#dead.wear + 1] = lines[k] end
end

-- Once his double is broken he doesn't come back
local function forget(stamp)
    if not dead or dead.stamp ~= stamp then return end
    dead = nil
    getModStorage():delete(FILE)
end

local function mouldOfDead()
    local m, p = bare(dead.woman), getPlayer()
    for _, line in ipairs(dead.wear) do
        local kind, r, g, b, base, choice, hue = string.match(line, LINE)
        local item = kind and instanceItem(kind)
        local v = item and item:getVisual()
        if v and tonumber(r) then
            v:setTint(ImmutableColor.new(tonumber(r), tonumber(g), tonumber(b), 1))
            v:setBaseTexture(tonumber(base))
            v:setTextureChoice(tonumber(choice))
            v:setHue(tonumber(hue))
            item:synchWithVisual()
        end
        wear(m, item, p)
    end
    local pass = m:getContainer():AddItem("Base.Passport")
    if pass then pass:setName(getText("IGUI_KhruschPassport", dead.name)) pass:setCustomName(true) end
    return m
end

-- ---------------------------------------------------------------------------------------
-- In the world
-- ---------------------------------------------------------------------------------------
local function there(o)
    local q = o:getSquare()
    return q and o:getObjectIndex() >= 0 and getCell():getGridSquare(q:getX(), q:getY(), q:getZ()) == q
end

local function away(o)
    if there(o) then o:getSquare():RemoveTileObject(o) end
    looks[o] = nil
end

local function put(o, q)
    away(o)
    o:setSquare(q)
    q:AddTileObject(o)
    looks[o] = true
end

local function roomOf(q)
    local room = q and q:getRoom()
    return room and room:getRoomDef():getName()
end

local function seen(q)
    for n = 0, getNumActivePlayers() - 1 do
        if getSpecificPlayer(n) and q:isCanSee(n) then return true end
    end
    return false
end

local function free(x, y, z)
    local q = getCell():getGridSquare(x, y, z)
    return q and ProjectKhruschMannequins.vacant(q) and not seen(q) and q or nil
end

local FACES = { "E", "SE", "S", "SW", "W", "NW", "N", "NE" }
local function face(o, x, y)
    local q = o:getSquare()
    local dx, dy = x - q:getX() - 0.5, y - q:getY() - 0.5
    if dx * dx + dy * dy < 0.3 then return end
    local dir = IsoDirections[FACES[(math.floor(math.atan2(dy, dx) / (math.pi / 4) + 0.5) + 8) % 8 + 1]]
    if o:getDir() ~= dir then o:setDir(dir) end
end

local SHINE = 1.5                       -- how much brighter than the light on its square, so that it looks like people do
local shine = ColorInfo.new(1, 1, 1, 1)
local function light(o)
    local l = o:getSquare():getLightInfo(0)
    if not l then return end                    -- a square that nobody has been near yet
    shine:set(math.min(1, l:getR() * SHINE), math.min(1, l:getG() * SHINE), math.min(1, l:getB() * SHINE), 1)
    o:setHighlightColor(0, shine)
    o:setHighlighted(0, true, false)
end

-- Those that a place brings back when it loads. One that waits is still there; one that leads is wherever its horde is
MapObjects.OnLoadWithSprite({ WOMAN, MAN }, function(o)
    local id, q = o:getModData()[KEY], o:getSquare()
    if not id then return end
    local it = find(id)
    if it and not it.leads and it.x == q:getX() and it.y == q:getY() and it.z == q:getZ() then
        o:removeAllContainers()
        looks[o], bared[o] = true, id
    else
        q:RemoveTileObject(o)
    end
end, 5)

-- ---------------------------------------------------------------------------------------
-- Making one, and breaking it
-- ---------------------------------------------------------------------------------------
-- Does something as soon as it can read and write pieces. One thing at a time: returns false while another one waits
local function errand(f)
    if busy or not ProjectKhruschPrinter then return false end
    busy = ProjectKhruschPrinter.atRest(function()
        busy = false
        f()
    end)
    return busy
end

-- Puts a new one into the store and on the list. After that it holds nothing any more, it only looks like it
local function enlist(m, p, x, y, z, stamp)
    local id = 1
    while find(id) do id = id + 1 end
    m:getModData()[KEY] = id
    local ok, err = pcall(keep, id, m, p)
    if not ok then
        empty(m, p:getInventory())
        error(err)
    end
    m:removeAllContainers()
    local it = { id = id, leads = false, x = x, y = y, z = z, from = getGameTime():getWorldAgeHours() + READY, stamp = stamp }
    table.insert(saved().list, it)
    return it
end

-- Turns the mannequin at a square into a double of him. all: it takes everything, and he dies. Otherwise it takes his
-- backpack. object: the mannequin, if there is one. Returns false if that can't be now
function D.make(p, q, all, object)
    local x, y, z = q:getX(), q:getY(), q:getZ()
    return errand(function()
        if p:isDead() then return end
        local stamp = all and remember(p) or nil
        local it
        local m = mould(p, all and "all" or "pack")
        it = enlist(m, p, x, y, z, stamp)
        if stamp then saved().dead = stamp end
        if object and there(object) then object:getSquare():RemoveTileObject(object) end
        local at = getCell():getGridSquare(x, y, z)
        if at then
            put(m, at)
            face(m, p:getX(), p:getY())
            ProjectKhruschMannequins.puff(at)
        end
        log("%d is made at %d, %d, %d", it.id, x, y, z)
        if all then p:Kill(nil) end
    end)
end

local function smash(id, object, p)
    errand(function()
        local it, k = find(id)
        if not it or not there(object) then return end
        local m, q = fetch(id), object:getSquare()
        if m == false then return end
        away(object)
        ProjectKhruschMannequins.crumble(q, p, true, function(inside) if m then empty(m, inside) end end)
        table.remove(saved().list, k)
        bodies[id] = nil
        ProjectKhruschHordes.dismiss(id)
        if it.stamp then forget(it.stamp) end
        log("%d is broken", id)
    end)
end

-- Somebody hits it with something blunt
function D.strike(object, p)
    local q, id = object:getSquare(), object:getModData()[KEY]
    local b = bodies[id]
    if b and b.object == object and b.count > 0 then
        q:playSound("BlockHit")
        addSound(p, q:getX(), q:getY(), q:getZ(), 20, 20)
    else
        smash(id, object, p)
        ProjectKhruschPlan.live(math.floor(p:getX() / 64), math.floor(p:getY() / 64), CALMS)
    end
end

-- ---------------------------------------------------------------------------------------
-- What those do that lead
-- ---------------------------------------------------------------------------------------
-- Its horde says twice a second where it is (ProjectKhrusch_Hordes.lua)
function D.led(id, h, near, hunting, member, count)
    local b = bodies[id] or { next = 0, rest = 0 }
    bodies[id] = b
    b.x, b.y, b.z, b.near, b.hunting, b.member, b.count = h.x, h.y, h.z, near, hunting, member, count
    if near and not b.object then
        errand(function()
            if b.object or not b.near or bodies[id] ~= b then return end
            local m = fetch(id)
            if m == false then return end
            if not m then
                log("%d is not in its store", id)
                local _, k = find(id)
                if k then table.remove(saved().list, k) end
                ProjectKhruschHordes.dismiss(id)
                return
            end
            m:removeAllContainers()
            b.object, b.placed = m, false
        end)
    end
end

-- A free square beside its horde's point, unless it is there already
local function besidePoint(b, q)
    if q and q:getZ() == b.z and math.max(math.abs(q:getX() - b.x), math.abs(q:getY() - b.y)) <= 1 then return end
    local from = ZombRand(9)
    for k = 0, 8 do
        local i = (from + k) % 9
        local at = free(b.x + i % 3 - 1, b.y + math.floor(i / 3) - 1, b.z)
        if at then return at end
    end
end

-- A free square beside one of its zombies: the one closest to him, if it is closer than some distance. They know their
-- way around corners and through doors. But some are shut up in a flat, so only those in the hall, the stairs or his
-- room count
local function besideZombie(b, p, nearest)
    local best
    local his = roomOf(p:getSquare())
    for o in pairs(b.member or {}) do
        local d = math.sqrt((o:getX() - p:getX()) ^ 2 + (o:getY() - p:getY()) ^ 2)
        if d < nearest and d >= 3 and math.floor(o:getZ()) == math.floor(p:getZ()) then
            local x, y, z = math.floor(o:getX()), math.floor(o:getY()), math.floor(o:getZ())
            local at = free(x + 1, y, z) or free(x - 1, y, z) or free(x, y + 1, z) or free(x, y - 1, z)
            local room = roomOf(at)
            if at and (room == "hall" or room == "stairwell" or room == his) then best, nearest = at, d end
        end
    end
    return best
end

local function act(b, now)
    local o = b.object
    if not o then return end
    if b.placed and not there(o) then           -- the place where it stood isn't loaded any more
        looks[o], b.object, b.placed = nil, nil, false
        return
    end
    local M, q = ProjectKhruschMannequins, b.placed and o:getSquare() or nil
    local p, far
    if q then
        p, far = M.owner(q)
        if p and now >= b.rest and M.reaches(b, q, p, far, now) then
            b.rest = now + REST
            face(o, p:getX(), p:getY())
            M.punish(p, 2)
            if ProjectKhruschCurse then ProjectKhruschCurse(p) end
        end
        if now < b.rest or seen(q) then return end
        far = p and math.sqrt(far)
        if not b.near then
            away(o)
            b.object, b.placed = nil, false
            return
        end
    end
    if now < b.next then return end
    local chase = p and (b.hunting or far <= NEAR)
    b.next = now + (chase and HUNT or STEP)
    local to
    if chase then
        to = besideZombie(b, p, far - 2)
        if not to then M.step(b, q, p, now) end
    else
        to = besidePoint(b, q)
        if not to and not q and b.hunting then to = besideZombie(b, getSpecificPlayer(0), 1000) end
    end
    if to then
        put(o, to)
        b.placed = true
    end
    if not b.placed then return end
    if chase then face(o, p:getX(), p:getY()) else face(o, b.x + 0.5, b.y + 0.5) end
end

-- One that waited while the world was closed gets its looks back from the store
local function dress()
    for o, id in pairs(bared) do
        errand(function()
            local m
            if there(o) then m = fetch(id) end
            if m == false then return end                       -- the game was reading: another time
            bared[o] = nil
            if not m then return end
            local q, dir = o:getSquare(), o:getDir()
            m:removeAllContainers()
            away(o)
            put(m, q)
            m:setDir(dir)
            if bodies[id] and bodies[id].object == o then bodies[id].object = m end
        end)
        return
    end
end

-- Those whose turn it is set out, and the last one who died
local function wake()
    local data, n, hour = saved(), D.leading(), getGameTime():getWorldAgeHours()
    for _, it in ipairs(data.list) do
        if n >= MOST then return end
        if not it.leads and hour >= it.from then
            it.leads, n = true, n + 1
            bodies[it.id] = nil
            for o in pairs(looks) do
                if o:getModData()[KEY] == it.id then
                    bodies[it.id] = { object = o, placed = true, next = 0, rest = 0, count = 0 }
                end
            end
            ProjectKhruschHordes.lead(it.id, it.x, it.y, it.z)
            log("%d sets out", it.id)
        end
    end
    if n < MOST and dead and dead.stamp ~= data.dead and ProjectKhruschHordes.waits() then
        errand(function()
            if not dead then return end
            local it = enlist(mouldOfDead(), getPlayer(), 0, 0, 0, dead.stamp)
            it.leads, data.dead = true, dead.stamp
            ProjectKhruschHordes.lead(it.id)
            log("%d is %s, who died before", it.id, dead.name)
        end)
    end
end

-- For the test window: one of them comes from the next corridor, with its horde
function D.summon(p)
    local far = math.min(SUMMON, getCell():getChunkMap(0):getWidthInTiles() / 2 - 22)      -- where it is loaded
    local x, y, z = math.floor(p:getX() + far), math.floor(p:getY()), math.floor(p:getZ())
    for _, it in ipairs(saved().list) do
        if it.leads then return ProjectKhruschHordes.lead(it.id, x, y, z, p) end
    end
    errand(function()
        local it = enlist(mould(p, "nothing"), p, x, y, z)
        it.leads = true
        ProjectKhruschHordes.lead(it.id, x, y, z, p)
    end)
end

-- For tests: where they are
function D.text()
    local out = {}
    for _, it in ipairs(saved().list) do
        local b = bodies[it.id]
        local q = b and b.placed and b.object:getSquare()
        out[#out + 1] = string.format("%d %s, made at %d, %d, %d", it.id, it.leads and "leads" or "waits", it.x, it.y, it.z)
            .. (q and string.format(", stands at %d, %d, %d, %s, faces %s", q:getX(), q:getY(), q:getZ(), seen(q) and "seen" or "unseen",
            tostring(b.object:getDir())) or "") .. (b and b.count and ", followers " .. b.count or "")
    end
    return #out > 0 and table.concat(out, "; ") or "none"
end

local function run()
    for o in pairs(looks) do if o:getSquare() then light(o) end end
    local now = getTimestampMs()
    if now < nextLook then return end
    nextLook = now + EVERY
    local gone = {}
    for o in pairs(looks) do if not there(o) then gone[#gone + 1] = o end end
    for _, o in ipairs(gone) do looks[o] = nil end
    for _, b in pairs(bodies) do act(b, now) end
    if now >= nextWake and ProjectKhruschHordes and not ProjectKhruschMoving then
        nextWake = now + 1000
        dress()
        wake()
    end
end

local function tick()
    local ok, err = pcall(run)
    if not ok then
        Events.OnTick.Remove(tick)
        print("ProjectKhrusch: doubles stopped: " .. tostring(err))
    end
end

local function isOurs() return string.find(tostring(getWorld():getMap()), "ProjectKhrusch", 1, true) ~= nil end

-- Before the first place loads
Events.OnInitGlobalModData.Add(function() looks, bared, bodies, busy = {}, {}, {}, false end)

Events.OnGameStart.Add(function()
    Events.OnTick.Remove(tick)
    if not isOurs() then return end
    recall()
    Events.OnTick.Add(tick)
end)

Events.OnPlayerDeath.Add(function(p)
    if not isOurs() or p:getModData()[KEY] then return end
    local ok, err = pcall(remember, p)
    if not ok then log("not remembered: %s", tostring(err)) end
end)

-- Nobody can pick one up, turn it, or take it apart
Events.OnGameStart.Add(function()
    local function isDouble(o) return o and instanceof(o, "IsoMannequin") and o:getModData()[KEY] ~= nil end
    local function never(class, name, at)
        local old = class and class[name]
        if not old or class[name .. "Khrusch"] then return end
        class[name .. "Khrusch"] = true
        class[name] = function(self, ...)
            if isDouble((select(at, ...))) then return false end
            return old(self, ...)
        end
    end
    never(ISMoveableSpriteProps, "canPickUpMoveable", 3)
    never(ISMoveableSpriteProps, "canRotateMoveable", 2)
    never(ISMoveableSpriteProps, "canScrapObjectInternal", 2)
    never(ISDestroyCursor, "canDestroy", 1)
end)
