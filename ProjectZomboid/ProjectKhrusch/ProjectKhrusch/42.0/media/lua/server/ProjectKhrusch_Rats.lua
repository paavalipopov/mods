-- ProjectKhrusch: the strange floor with the rats.
--
-- They are real animals of the game, and there are some 80 of them. They sit in rings around a dummy under a lamp and
-- look at it. Whoever comes near breaks it up: the closest one runs first, and the others when the news gets to them, so
-- it goes through the rings like a wave. Once they are out of sight they are gone, but for a few, so that they don't
-- fill the block with young ones.
--
-- The map lays a zone over such a floor (khrusch_odd.py). When a player gets to the floor, from the stairs or from the
-- next wing, one rat a frame is put in its place, before he can open a gate. If he leaves without having disturbed them,
-- they go too, and sit there again the next time.

if isClient() or isServer() or not ProjectKhruschBox then return end

local Plan, Box = ProjectKhruschPlan, ProjectKhruschBox
local M = 64
local ZONE, ROOM = "KhruschRats", "khruschrats"
local RINGS = { 10, 16, 22, 28 }        -- how many sit in each
local FIRST, STEP = 2.45, 1.25          -- squares from the middle to the first ring, and from one to the next
local WHITE = 9                         -- one in so many is white
local COMES, LEAVES = 48, 64            -- squares from the middle: closer than that he is there, farther away he has left
local NEAR, SNEAKING, LOUD = 5, 3, 8    -- squares: how close he can come, on foot, sneaking and running
local WAVE = 110                        -- milliseconds for each square that the news of him travels
local OUT_OF_SIGHT = 3500               -- milliseconds that one runs before it can be gone
local REMAIN = 6                        -- how many are never gone
local EVERY = 100                       -- milliseconds between two looks
local SETTLED = 3000                    -- milliseconds: after that a new one is in the world for sure

local floor                             -- where they sit now: key, x, y, z, next, rats
local nextLook = 0

local function done()
    local data = ModData.getOrCreate("ProjectKhrusch_Land")
    data.rats = data.rats or {}         -- floors where they sit or have run: "sit" or "ran"
    return data.rats
end

local function distance(x1, y1, x2, y2) return math.sqrt((x1 - x2) ^ 2 + (y1 - y2) ^ 2) end

-- The middle of the closest such floor on the player's level
local function find(p)
    local px, py, pz = p:getX(), p:getY(), math.floor(p:getZ())
    local mx, my = math.floor(px / M), math.floor(py / M)
    for i = mx - 1, mx + 1 do
        for j = my - 1, my + 1 do
            local bx, by = Plan.brick(i, j)
            for _, zone in ipairs(Box.zones[by * Box.n + bx] or {}) do
                if zone[1] == ZONE and zone[5] == pz then
                    local x, y = i * M + zone[3] + zone[6] / 2, j * M + zone[4] + zone[7] / 2
                    if distance(px, py, x, y) < COMES then return i .. "/" .. j .. "/" .. zone[3] .. "/" .. pz, x, y, pz end
                end
            end
        end
    end
end

local function remove(animal)
    pcall(function() animal:remove() end)
    pcall(function() animal:removeFromWorld() animal:removeFromSquare() end)
end

-- Those of an earlier game, which has only saved where they were
local function clear(z)
    local all = getCell():getAnimals()
    for i = all:size() - 1, 0, -1 do
        local animal = all:get(i)
        local room = math.floor(animal:getZ()) == z and animal:getSquare() and animal:getSquare():getRoom()
        if room and room:getName() == ROOM then remove(animal) end
    end
end

local function begin(key, x, y, z)
    floor = { key = key, x = x, y = y, z = z, next = 1, rats = {}, spots = {}, here = 0 }
    for ring, n in ipairs(RINGS) do
        for k = 1, n do
            local a, r = 2 * math.pi * (k + ring * 0.37) / n, FIRST + (ring - 1) * STEP
            floor.spots[#floor.spots + 1] = { x + math.cos(a) * r, y + math.sin(a) * r }
        end
    end
    if done()[key] then clear(z) end
    done()[key] = "sit"
end

local function sitDown()
    local k, spot = floor.next, floor.spots[floor.next]
    floor.next = k + 1
    if done()[floor.key] == "ran" then return end
    local x, y = math.floor(spot[1]), math.floor(spot[2])
    local sq = getCell():getGridSquare(x, y, floor.z)
    if not sq or not sq:isFree(false) then return end
    local breed = AnimalDefinitions.getDef("rat"):getBreedByName(k % WHITE == 4 and "white" or "grey")
    local rat = addAnimal(getCell(), x, y, floor.z, k % 2 == 0 and "rat" or "ratfemale", breed)
    rat:addToWorld()
    rat:setX(spot[1]) rat:setY(spot[2])
    rat:faceLocationF(floor.x, floor.y)
    rat:getBehavior():setBlockMovement(true)
    floor.rats[#floor.rats + 1] = { animal = rat, x = spot[1], y = spot[2], born = getTimestampMs() }
    floor.here = floor.here + 1
end

-- Telling an animal to stay lasts a second or two. So they are stopped in every frame, which costs less than 1 ms. (Taken
-- off the cell's list of moving things they would sit still too, but the game doesn't draw them then.)
local function hold()
    for _, rat in ipairs(floor.rats) do
        local animal = rat.animal
        if not rat.runs and not animal:isDead() then
            animal:stopAllMovementNow()
            if animal:getX() ~= rat.x or animal:getY() ~= rat.y then animal:setX(rat.x) animal:setY(rat.y) end
        end
    end
end

-- One has seen somebody. The rest runs when the news gets there
local function startle(first, now)
    done()[floor.key] = "ran"
    for _, rat in ipairs(floor.rats) do
        if not rat.at then rat.at = now + distance(first.x, first.y, rat.x, rat.y) * WAVE + ZombRand(WAVE) end
    end
end

local function watch(p, now)
    local px, py, near = p:getX(), p:getY(), p:isSneaking() and SNEAKING or (p:isRunning() or p:isSprinting()) and LOUD or NEAR
    local gone = false
    for _, rat in ipairs(floor.rats) do
        if not rat.at and distance(px, py, rat.x, rat.y) < near then startle(rat, now) end
    end
    for k = #floor.rats, 1, -1 do
        local rat = floor.rats[k]
        local animal = rat.animal
        if animal:isDead() or now - rat.born > SETTLED and not animal:isExistInTheWorld() then
            if not rat.at then startle(rat, now) end
            table.remove(floor.rats, k)
            floor.here = floor.here - 1
        elseif rat.at and now >= rat.at and not rat.runs then
            rat.runs = now
            animal:getBehavior():setBlockMovement(false)
            animal:getBehavior():forceFleeFromChr(p)
        elseif rat.runs and now - rat.runs > OUT_OF_SIGHT and floor.here > REMAIN and not gone then
            local sq = animal:getSquare()
            if not sq or not sq:isCanSee(0) then
                gone = true                     -- one at a look
                remove(animal)
                table.remove(floor.rats, k)
                floor.here = floor.here - 1
            end
        end
    end
end

local function leave()
    local sat = done()[floor.key] == "sit"
    for k, rat in ipairs(floor.rats) do
        if sat or k > REMAIN then remove(rat.animal) end
    end
    if sat then done()[floor.key] = nil end
    floor = nil
end

local function look()
    local p = getPlayer()
    if not p or p:isDead() or ProjectKhruschMoving then return end
    if floor then
        if floor.spots[floor.next] then sitDown() end
        hold()
    end
    local now = getTimestampMs()
    if now < nextLook then return end
    nextLook = now + EVERY
    if floor then
        if math.floor(p:getZ()) ~= floor.z or distance(p:getX(), p:getY(), floor.x, floor.y) > LEAVES then leave() return end
        watch(p, now)
    else
        local key, x, y, z = find(p)
        if key and done()[key] ~= "ran" and getCell():getGridSquare(math.floor(x), math.floor(y), z) then begin(key, x, y, z) end
    end
end

Events.OnGameStart.Add(function() floor, nextLook = nil, 0 end)
Events.OnTick.Add(function()
    local ok, err = pcall(look)
    if not ok then
        print("ProjectKhrusch: rats stopped: " .. tostring(err))
        nextLook = math.huge
        floor = nil
    end
end)
