-- ProjectKhrusch: whoever falls into water climbs out again.
--
-- The basins of a water station (Tools/khrusch_water.py) are real water for the game: one can fill bottles there, but
-- nobody who stands in it can walk out. One gets there over the railing of a bridge, up to two floors above. So the
-- water breaks the fall, everything goes dark for a moment, and he finds himself on the nearest edge, unhurt and soaked.
-- Zombies that fall in go under. Single player only so far.

if isServer() or isClient() then return end

local floor, min = math.floor, math.min
local DARK = 0.7                        -- seconds until he is out
local REACH = 14                        -- squares to the nearest edge, at the most
local NEAR, SLOW = 0.35, 1.5            -- so close to the water his fall gets slow: floors, and floors a second
local EVERY = 700                       -- milliseconds between two looks for zombies

local rescues = {}                      -- player number -> { when he is out, where }
local nextLook = 0

local function isWater(sq)
    return sq and sq:getFloor() and sq:isWaterSquare()
end

local function splash(sq)
    getSoundManager():PlayWorldSound("KhruschSplash", sq, 0, 20, 1, false)
    addSound(nil, sq:getX(), sq:getY(), sq:getZ(), 20, 20)
end

-- The nearest square on the same floor where he can stand, and from which there is a way on
local function edge(sq)
    local x, y, z = sq:getX(), sq:getY(), sq:getZ()
    for r = 1, REACH do
        local best, far
        for dx = -r, r do
            for dy = -r, r do
                if math.max(math.abs(dx), math.abs(dy)) == r then
                    local one = getCell():getGridSquare(x + dx, y + dy, z)
                    local d = dx * dx + dy * dy
                    if one and (not far or d < far) and one:getFloor() and not isWater(one) and one:isFree(false)
                            and not one:isSolidTrans() and one:getRoom() and one:getRoom():getBuilding() == sq:getRoom():getBuilding()
                            and one:getRoom():getName() == "khruschwater" then
                        best, far = one, d
                    end
                end
            end
        end
        if best then return best end
    end
end

local function soak(p)
    local stats, body, worn = p:getStats(), p:getBodyDamage(), p:getWornItems()
    stats:set(CharacterStat.WETNESS, CharacterStat.WETNESS:getMaximumValue())
    for i = 0, body:getBodyParts():size() - 1 do body:getBodyParts():get(i):setWetness(100) end
    for i = 0, worn:size() - 1 do
        local item = worn:get(i):getItem()
        if instanceof(item, "Clothing") then item:setWetness(100) end
    end
end

local function put(p, sq)
    local x, y, z = sq:getX() + 0.5, sq:getY() + 0.5, sq:getZ()
    p:setX(x) p:setY(y) p:setZ(z)
    p:setLastX(x) p:setLastY(y) p:setLastZ(z)
    p:setCurrentSquareFromPosition()
end

local function update(p, n, now)
    local rescue = rescues[n]
    if rescue then
        if now < rescue[1] then return end
        rescues[n] = nil
        ISTimedActionQueue.clear(p)
        put(p, rescue[2])
        soak(p)
        UIManager.FadeIn(n, 1)
        return
    end
    local sq = p:getCurrentSquare()
    if not sq or p:getVehicle() then return end
    local speed = p:getLastFallSpeed()
    if speed > 0 then
        local z = p:getZ()
        if z - floor(z) < NEAR and isWater(getCell():getGridSquare(p:getX(), p:getY(), floor(z))) then
            p:setLastFallSpeed(min(speed, SLOW))
        end
    elseif isWater(sq) and sq:getRoom() then
        local out = edge(sq)
        if not out then return end
        splash(sq)
        UIManager.setFadeBeforeUI(n, false)
        UIManager.FadeOut(n, DARK)
        rescues[n] = { now + DARK * 1000, out }
    end
end

-- Zombies climb over railings too, when they come for somebody
local function sink(p)
    local room = p:getCurrentSquare() and p:getCurrentSquare():getRoom()
    if not room or room:getName() ~= "khruschwater" then return end
    local zombies = getCell():getZombieList()
    for i = zombies:size() - 1, 0, -1 do
        local zombie = zombies:get(i)
        local sq = zombie:getCurrentSquare()
        if isWater(sq) then
            splash(sq)
            zombie:removeFromWorld()
            zombie:removeFromSquare()
        end
    end
end

local function onTick()
    local now = getTimestampMs()
    for n = 0, getNumActivePlayers() - 1 do
        local p = getSpecificPlayer(n)
        if p and not p:isDead() then
            update(p, n, now)
            if now >= nextLook then sink(p) end
        end
    end
    if now >= nextLook then nextLook = now + EVERY end
end

Events.OnGameStart.Add(function()
    Events.OnTick.Remove(onTick)
    rescues = {}
    if string.find(tostring(getWorld():getMap()), "ProjectKhrusch", 1, true) then Events.OnTick.Add(onTick) end
end)
