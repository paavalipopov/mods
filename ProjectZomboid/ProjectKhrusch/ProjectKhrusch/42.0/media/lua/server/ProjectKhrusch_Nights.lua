-- ProjectKhrusch: what mannequins do while a player sleeps. Nobody sees them then, for hours.
--
-- Where it is strange, those near him that are awake come as far as they can without opening a door:
--   - If one is shut, they stand in front of it in the morning.
--   - If none is, they stand around his bed. They do nothing else for a while, so he can get away or smash them. But where it
--     is very strange, one of them touches him in his sleep.
-- At least one comes if there are any. In ordinary places none does. At night more of them are awake everywhere
-- (ProjectKhrusch_Mannequins.lua).
--
-- Single player only, like the endless block.

if isServer() or isClient() or not ProjectKhruschPlan then return end

local Plan, M = ProjectKhruschPlan, ProjectKhruschMannequins
local floor, max, abs = math.floor, math.max, math.abs
local DEEP = 1.5                        -- hours of sleep until they come
local STILL = 0.5                       -- hours that they stand still beside his bed
local FAR = 45                          -- squares: how far away they can be
local LAND = 1000                       -- squares to go through, from his bed
local BESIDE, MOST = 4, 6               -- how many come to his bed, and to each door
local NEAR, WIDE = 1.8, 3.7             -- squares: how close they stand to the bed, and how far from it
local TOUCHES = 0.9                     -- how strange a place has to be for that
local EVERY = 500                       -- milliseconds

local guests = {}                       -- those beside his bed

local function apart(a, b) return ((a:getX() - b:getX()) ^ 2 + (a:getY() - b:getY()) ^ 2) ^ 0.5 end

-- All squares on his floor from where he lies, and what is behind shut doors too. -> the region of each: { its squares,
-- the nearest ones first; from = the square in front of the door to it, on his side }
local function regions(start)
    local first = { start }
    local of, waiting, n = { [start] = first }, { first }, 1
    while #waiting > 0 and n < LAND do
        local region, k = table.remove(waiting, 1), 1
        while region[k] and n < LAND do
            local q = region[k]
            k = k + 1
            for _, to in ipairs({ { 1, 0 }, { -1, 0 }, { 0, 1 }, { 0, -1 } }) do
                local t = getCell():getGridSquare(q:getX() + to[1], q:getY() + to[2], q:getZ())
                if t and not of[t] then
                    if M.clear(q, t) then
                        of[t], n = region, n + 1
                        region[#region + 1] = t
                    else
                        local door = q:getDoorTo(t)
                        if door and not door:IsOpen() then
                            of[t], n = { t, from = q }, n + 1
                            waiting[#waiting + 1] = of[t]
                        end
                    end
                end
            end
        end
    end
    return of, first
end

-- Puts one on the first square that fits
local function stand(object, squares, fits, p)
    for _, t in ipairs(squares) do
        if fits(t) and M.vacant(t) then
            M.move(object, t)
            M.face(object, p)
            return t
        end
    end
end

-- -> how many stand beside his bed, and how many at doors
function ProjectKhruschNight(p)
    local bed = p:getCurrentSquare()
    local strange = bed and Plan.strangeness(floor(bed:getX() / 64), floor(bed:getY() / 64)) or 0
    if strange <= 0 then return 0, 0 end
    local near, awake = {}, false
    for _, object in ipairs(M.all()) do
        local q = object:getSquare()
        if q and q:getZ() == bed:getZ() and max(abs(q:getX() - bed:getX()), abs(q:getY() - bed:getY())) <= FAR
                and not object:getModData().khruschHunter then
            local comes = M.mode(object) == "follow"
            awake = awake or comes
            near[#near + 1] = { object, apart(q, bed), comes }
        end
    end
    if #near == 0 then return 0, 0 end
    table.sort(near, function(a, b) return a[2] < b[2] end)
    local of, his = regions(bed)
    -- Around the bed, but not all in one corner, and rather not in a flower pot
    local around, order = {}, {}
    for _, t in ipairs(his) do
        if t:getRoom() == bed:getRoom() and apart(t, bed) >= NEAR and apart(t, bed) <= WIDE then
            around[#around + 1], order[t] = t, t:getObjects():size() * 10 + ZombRandFloat(0, 9)
        end
    end
    table.sort(around, function(a, b) return order[a] < order[b] end)
    local beside, atDoors, there = {}, 0, {}
    for _, it in ipairs(near) do
        local region = of[it[1]:getSquare()]
        if region and (it[3] or not awake) then
            if region == his and #beside < BESIDE then
                local t = stand(it[1], around, function(t)
                    for _, other in ipairs(beside) do if apart(t, other:getSquare()) < NEAR then return false end end
                    return true
                end, p)
                if t then beside[#beside + 1] = it[1] end
            elseif region ~= his and (there[region] or 0) < MOST then
                if stand(it[1], region, function(t) return apart(t, region.from) >= NEAR end, p) then
                    there[region], atDoors = (there[region] or 0) + 1, atDoors + 1
                end
            end
            awake = true                                        -- one is enough, if none is awake
        end
    end
    guests = beside
    if strange >= TOUCHES and beside[1] then
        p:forceAwake()
        M.strike(beside[1], p)
    end
    return #beside, atDoors
end

-- He is awake. For a while they only stand there (M.mode)
local function still()
    for _, object in ipairs(guests) do
        if object:getSquare() and object:getObjectIndex() >= 0 then
            object:getModData().khruschStill = Plan.hours() + STILL
            M.watch(object)
        end
    end
    guests = {}
end

-- ---------------------------------------------------------------------------------------
local since, came, nextLook = nil, false, 0
local function tick()
    local now = getTimestampMs()
    if now < nextLook then return end
    nextLook = now + EVERY
    local p = getSpecificPlayer(0)
    if not p or p:isDead() or not p:isAsleep() then
        still()
        since, came = nil, false
        return
    end
    since = since or Plan.hours()
    if came or Plan.hours() - since < DEEP then return end
    came = true
    local ok, beside, atDoors = pcall(ProjectKhruschNight, p)
    if not ok then
        print("ProjectKhrusch: nobody comes at night: " .. tostring(beside))
        Events.OnTick.Remove(tick)
    elseif beside + atDoors > 0 then
        print("ProjectKhrusch: " .. beside .. " mannequins came to the bed, and " .. atDoors .. " to doors")
    end
end

Events.OnGameStart.Add(function()
    since, came, nextLook, guests = nil, false, 0, {}
    Events.OnTick.Remove(tick)
    if string.find(tostring(getWorld():getMap()), "ProjectKhrusch", 1, true) then Events.OnTick.Add(tick) end
end)
