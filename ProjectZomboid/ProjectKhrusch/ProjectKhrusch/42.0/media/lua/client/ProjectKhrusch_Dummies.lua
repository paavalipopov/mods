-- ProjectKhrusch: the dummies who live on a floor here and there (Tools/khrusch_odd.py).
--
-- They stand in their flats like people. Nobody has ever seen one move. But once you lose sight of a dummy for a
-- moment, it looks at you when you come back.
--
-- Each player's game does this for itself: in multiplayer everybody is the one they look at.

if isServer() then return end

local ZONE = "KhruschDummies"               -- over such a floor (ProjectKhrusch_Crowds.lua)
local TILES = "khrusch_dummies_01_"         -- four of each dummy: it looks north, east, south, west
local EVERY = 500                           -- milliseconds between two looks at them
local UNSEEN = 3000                         -- milliseconds out of sight before one turns
local NEAR = 14                             -- squares: how far they notice somebody
local FORGET = 10000                        -- milliseconds until the floor is searched for them again

local found = {}            -- the zone where a player is -> { dummies = { object, square, first tile, seen }, at }
local nextLook = 0

local function zoneOf(player)
    local zones = getWorld():getMetaGrid():getZonesAt(math.floor(player:getX()), math.floor(player:getY()),
        math.floor(player:getZ()))
    for i = 0, (zones and zones:size() or 0) - 1 do
        if zones:get(i):getName() == ZONE then return zones:get(i) end
    end
end

local function number(object)
    local sprite = object:getSprite()
    local name = sprite and sprite:getName()
    return name and string.sub(name, 1, #TILES) == TILES and tonumber(string.sub(name, #TILES + 1))
end

local function search(zone, before)
    local list, seen = {}, {}
    for _, dummy in ipairs(before or {}) do seen[dummy.square] = dummy.seen end
    for y = zone:getY(), zone:getY() + zone:getHeight() - 1 do
        for x = zone:getX(), zone:getX() + zone:getWidth() - 1 do
            local square = getCell():getGridSquare(x, y, zone:getZ())
            for i = 0, (square and square:getObjects():size() or 0) - 1 do
                local object = square:getObjects():get(i)
                local tile = number(object)
                if tile then
                    list[#list + 1] = { object = object, square = square, first = tile - tile % 4,
                        seen = seen[square] or getTimestampMs() }
                end
            end
        end
    end
    return list
end

-- Which of its four tiles looks from a square to a player
local function towards(square, player)
    local dx, dy = player:getX() - square:getX() - 0.5, player:getY() - square:getY() - 0.5
    if math.abs(dx) > math.abs(dy) then return dx > 0 and 1 or 3 end
    return dy > 0 and 2 or 0
end

local function look()
    local now, here = getTimestampMs(), {}
    for n = 0, getNumActivePlayers() - 1 do
        local player = getSpecificPlayer(n)
        local zone = player and not player:isDead() and zoneOf(player)
        if zone then
            local key = zone:getX() .. "/" .. zone:getY() .. "/" .. zone:getZ()
            here[key] = here[key] or found[key] or { at = 0 }
            if now > here[key].at + FORGET then
                here[key].dummies, here[key].at = search(zone, here[key].dummies), now
            end
            for _, dummy in ipairs(here[key].dummies) do
                local square = dummy.square
                if square:isCouldSee(n) then
                    dummy.seen = now
                elseif now > dummy.seen + UNSEEN and math.abs(player:getX() - square:getX()) < NEAR
                        and math.abs(player:getY() - square:getY()) < NEAR then
                    local tile = dummy.first + towards(square, player)
                    if number(dummy.object) ~= tile then dummy.object:setSprite(getSprite(TILES .. tile)) end
                end
            end
        end
    end
    found = here
end

Events.OnTick.Add(function()
    if getTimestampMs() < nextLook then return end
    nextLook = getTimestampMs() + EVERY
    local ok, err = pcall(look)
    if not ok then
        print("ProjectKhrusch: turning dummies failed: " .. tostring(err))
        nextLook = math.huge
    end
end)
