-- ProjectKhrusch: the dummies who live on a floor here and there, and in some flats (Tools/khrusch_odd.py).
--
-- They stand in their flats like people. Nobody has ever seen one move. But once you lose sight of a dummy for a
-- moment, it looks at you when you come back.
--
-- Each player's game does this for itself: in multiplayer everybody is the one they look at. It isn't known
-- there which squares have a dummy, so the game looks for them around the player.

if isServer() then return end

local TILES = "khrusch_dummies_01_"         -- four of each dummy: it looks north, east, south, west
local COUNT = 48
local EVERY = 500                           -- milliseconds between two looks at them
local UNSEEN = 3000                         -- milliseconds out of sight before one turns
local NEAR = 14                             -- squares: how far they notice somebody
local FAR = 90                              -- squares: beyond that they may have unloaded, and count as gone
local SEARCH = 4000                         -- milliseconds between two searches, where they are needed

local dummies = {}          -- "x,y,z" -> { x, y, z, seen }
local nextLook, nextSearch = 0, 0

local function add(x, y, z)
    local key = x .. "," .. y .. "," .. z
    dummies[key] = dummies[key] or { x = x, y = y, z = z, seen = getTimestampMs() }
end

local function number(object)
    local sprite = object:getSprite()
    local name = sprite and sprite:getName()
    return name and string.sub(name, 1, #TILES) == TILES and tonumber(string.sub(name, #TILES + 1))
end

-- The dummy on a square, and the first of its four tiles
local function find(square)
    for i = 0, square:getObjects():size() - 1 do
        local object = square:getObjects():get(i)
        local tile = number(object)
        if tile then return object, tile end
    end
end

-- Which of its four tiles looks from a square to a player
local function towards(square, player)
    local dx, dy = player:getX() - square:getX() - 0.5, player:getY() - square:getY() - 0.5
    if math.abs(dx) > math.abs(dy) then return dx > 0 and 1 or 3 end
    return dy > 0 and 2 or 0
end

local function search(player)
    local px, py, z = math.floor(player:getX()), math.floor(player:getY()), math.floor(player:getZ())
    for y = py - NEAR, py + NEAR do
        for x = px - NEAR, px + NEAR do
            local square = getCell():getGridSquare(x, y, z)
            if square and find(square) then add(x, y, z) end
        end
    end
end

local function look()
    local now, players = getTimestampMs(), {}
    for n = 0, getNumActivePlayers() - 1 do
        local player = getSpecificPlayer(n)
        if player and not player:isDead() then players[n] = player end
    end
    if not MapObjects and now > nextSearch then
        nextSearch = now + SEARCH
        for _, player in pairs(players) do search(player) end
    end
    for key, dummy in pairs(dummies) do
        local far = true
        for n, player in pairs(players) do
            local away = math.max(math.abs(player:getX() - dummy.x), math.abs(player:getY() - dummy.y))
            far = far and away > FAR
            if away < NEAR and math.floor(player:getZ()) == dummy.z then
                local square = getCell():getGridSquare(dummy.x, dummy.y, dummy.z)
                if square and square:isCouldSee(n) then
                    dummy.seen = now
                elseif square and now > dummy.seen + UNSEEN then
                    local object, tile = find(square)
                    if not object then dummies[key] = nil break end
                    local turned = tile - tile % 4 + towards(square, player)
                    if turned ~= tile then object:setSprite(getSprite(TILES .. turned)) end
                end
            end
        end
        if far then dummies[key] = nil end
    end
end

if MapObjects then
    for i = 0, COUNT - 1 do
        MapObjects.OnLoadWithSprite(TILES .. i, function(object)
            local square = object:getSquare()
            if square then add(square:getX(), square:getY(), square:getZ()) end
        end, 5)
    end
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
