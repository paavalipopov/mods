-- ProjectKhrusch: animals for the farms in the block that never ends.
--
-- The map files lay a zone of the type "Ranch" over the yard of each herd, and usually the game fills it when the first
-- piece of it loads. In the block, whose pieces come row by row, about every second yard stayed empty that way. So the
-- printer leaves these zones out, and this script fills each yard once, as soon as all of it is there: with as many
-- animals as the game would take (RanchZoneDefinitions), and with a livestock zone, so that they use the troughs.

if isClient() or isServer() or not ProjectKhruschBox then return end

local Plan, Box = ProjectKhruschPlan, ProjectKhruschBox
local M = 64
local EVERY = 1000              -- milliseconds between two looks

local nextLook = 0

-- Is all of the yard loaded? It is on the ground floor
local function isThere(x, y, w, h)
    for i = 0, w + 7, 8 do
        for j = 0, h + 7, 8 do
            if not getCell():getGridSquare(x + math.min(i, w - 1), y + math.min(j, h - 1), 0) then return false end
        end
    end
    return true
end

local function add(kind, breed, x, y, w, h)
    for _ = 1, 30 do
        local sq = getCell():getGridSquare(x + ZombRand(w), y + ZombRand(h), 0)
        if sq and sq:isOutside() and sq:isFree(false) then
            local animal = addAnimal(getCell(), sq:getX(), sq:getY(), 0, kind, breed)
            animal:addToWorld()
            animal:randomizeAge()
            return animal
        end
    end
end

local function fill(name, x, y, w, h)
    local def = RanchZoneDefinitions.type[name]
    local breeds = AnimalDefinitions.getDef(def.femaleType):getBreeds()
    local breed, n = breeds:get(ZombRand(breeds:size())), 0
    DesignationZoneAnimal.new("Ranch " .. string.upper(string.sub(name, 1, 1)) .. string.sub(name, 2) .. " " ..
        ZombRand(1000, 10000), x, y, 0, x + w, y + h, true)
    for _ = 1, ZombRand(def.minFemaleNb, def.maxFemaleNb + 1) do
        local animal = add(def.femaleType, breed, x, y, w, h)
        n = n + (animal and 1 or 0)
        if animal and ZombRand(100) < def.chanceForBaby then animal:addBaby() end
    end
    if ZombRand(100) < def.maleChance then
        local same = AnimalDefinitions.getDef(def.maleType):getBreedByName(breed:getName())
        for _ = 1, ZombRand(def.minMaleNb, def.maxMaleNb + 1) do
            n = n + (add(def.maleType, same, x, y, w, h) and 1 or 0)
        end
    end
    print("ProjectKhrusch: " .. n .. " animals (" .. name .. ") for the yard at " .. x .. ", " .. y)
end

local function look()
    local now, p = getTimestampMs(), getPlayer()
    if now < nextLook or ProjectKhruschMoving or not p then return end
    nextLook = now + EVERY
    local data = ModData.getOrCreate("ProjectKhrusch_Land")
    data.herds = data.herds or {}               -- the yards that are done
    local px, py = math.floor(p:getX() / M), math.floor(p:getY() / M)
    for mx = px - 1, px + 1 do
        for my = py - 1, py + 1 do
            local bx, by = Plan.brick(mx, my)
            for k, zone in ipairs(Box.zones[by * Box.n + bx] or {}) do
                local yard = mx .. "/" .. my .. "/" .. k
                if zone[2] == "Ranch" and not data.herds[yard] then
                    local x, y, w, h = mx * M + zone[3], my * M + zone[4], zone[6], zone[7]
                    if isThere(x, y, w, h) then
                        data.herds[yard] = true
                        fill(zone[1], x, y, w, h)
                        return                  -- one yard at a time
                    end
                end
            end
        end
    end
end

-- The game reads the movements of zombies that crawl, some 125 small files, when the first one moves. That can take a
-- second, in the middle of a walk. So one moves behind the loading screen
local function meetCrawler(x, y)
    local started, zombie = getTimestampMs(), createZombie(x + 0.5, y + 0.5, 0, nil, 0, IsoDirections.N)
    if not zombie then return end
    zombie:setCrawler(true)
    zombie:update()
    zombie:removeFromWorld()
    zombie:removeFromSquare()
    print("ProjectKhrusch: has seen a zombie crawl in " .. getTimestampMs() - started .. " ms")
end

-- The game reads the model of an animal when it needs the first one of its kind, and everything stands still for up to
-- 0.7 seconds. With a ewe, a ram and a lamb in one yard that was a second and a half in the middle of a walk. So one of
-- each kind that the block has is made behind the loading screen, and taken away again
local function meet()
    if not string.find(tostring(getWorld():getMap()), "ProjectKhrusch", 1, true) then return end
    local started, kinds, n = getTimestampMs(), { rat = true, ratfemale = true }, 0
    for _, zones in pairs(Box.zones) do
        for _, zone in ipairs(zones) do
            local def = zone[2] == "Ranch" and RanchZoneDefinitions.type[zone[1]]
            for _, kind in ipairs(def and { def.femaleType, def.maleType } or {}) do
                kinds[kind] = true
                local baby = AnimalDefinitions.animals[kind] and AnimalDefinitions.animals[kind].babyType
                if baby then kinds[baby] = true end
            end
        end
    end
    local at = ModData.getOrCreate("ProjectKhrusch_Land").at or { getWorld():getLuaPosX(), getWorld():getLuaPosY() }
    local x, y = math.floor(at[1]), math.floor(at[2])
    for kind in pairs(kinds) do
        local def = AnimalDefinitions.getDef(kind)
        local animal = def and getCell():getGridSquare(x, y, 0) and addAnimal(getCell(), x, y, 0, kind, def:getBreeds():get(0))
        if animal then
            animal:remove()
            n = n + 1
        end
    end
    print("ProjectKhrusch: has seen " .. n .. " kinds of animals in " .. getTimestampMs() - started .. " ms")
    if getCell():getGridSquare(x, y, 0) then meetCrawler(x, y) end
end

Events.OnGameTimeLoaded.Add(function()
    local ok, err = pcall(meet)
    if not ok then print("ProjectKhrusch: meeting the animals failed: " .. tostring(err)) end
end)
Events.OnTick.Add(function()
    local ok, err = pcall(look)
    if not ok then
        print("ProjectKhrusch: herds stopped: " .. tostring(err))
        nextLook = math.huge
    end
end)
