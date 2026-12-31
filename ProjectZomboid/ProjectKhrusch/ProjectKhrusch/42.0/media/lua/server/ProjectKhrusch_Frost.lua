-- ProjectKhrusch: what floors look like that are freezing, or far too hot (client/ProjectKhrusch_Air.lua).
--
-- When a piece of such a floor loads for the first time, the printer calls this for its squares:
--   - Cold: ice on the floor of the corridor, rime on its wall and around its doors, icicles, and in the flats rime on the
--     outer wall and around the windows, and a frozen puddle here and there.
--   - Hot: on the wall of the corridor paint that has come off or streaks of water, and pipes with steam. In rooms there
--     are only streaks, and fewer pipes.
-- The pictures (Tools/tile_frost.py, Tools/tile_steam.py) become part of the wall or the floor, so the game keeps them.
-- We only see walls in the north and in the west, so there are none on the others.
--
-- Steam moves: its tile has eight pictures, and a script goes through them for the pipes around the player.
--
-- Single player only, like the endless block.

if isServer() or isClient() or not ProjectKhruschPlan then return end

local Plan = ProjectKhruschPlan
local FLOOR, WALL, JET, DAMAGE = "khrusch_frost_01_", "khrusch_frost_02_", "khrusch_steam_01_", "khrusch_steam_02_"
-- The first tile of each kind. They come in pairs, for west and north walls. Strips are four squares long
local THIN, THICK, DOOR, WINDOW, ICICLES, PUDDLE = 0, 8, 16, 18, 24, 9
local M, HALL = 64, 15                  -- squares: a part of the block, and its stair hall
local CORRIDORS = { hall = true, hallway = true }       -- rooms that are one, with a straight way and without
local RUN, STREAKS = 4, 2               -- strips of a hot corridor with the same damage; the kind that rooms get too
local PIPES = 11                        -- one square in so many of a corridor has a pipe
local FRAMES, EACH = 8, 110             -- pictures of the steam, and milliseconds of each
local NEAR = 22                         -- squares: how far away steam moves
local floor = math.floor

-- Chance that is the same every time for a square
local function throw(x, y, z, n) return Plan.dice(x, y, Plan.seed + 100 + z)(n) end

-- What stands on the north or the west side of a square: the wall, "wall", "door" or "window" for what is in it, and which
-- of our windows that is: the left half of a wide one, its right half, or a narrow one
local function sideOf(sq, north)
    local way, wall, what, half = north and "N" or "W", nil, nil, nil
    local objects = sq:getObjects()
    for i = 0, objects:size() - 1 do
        local o = objects:get(i)
        local props = o:getProperties()
        if instanceof(o, "IsoWindow") then
            local n = o:getNorth() == north and string.match(o:getSprite():getName() or "", "^khrusch_windows_0[12]_(%d+)$")
            half = n and floor(tonumber(n) / 8) or half
        elseif not props then                                   -- nothing that a wall would be
        elseif props:has(IsoFlagType["DoorWall" .. way]) then
            wall, what = o, "door"
        elseif props:has(IsoFlagType["Window" .. way]) then
            wall, what = o, "window"
        elseif not wall and (props:has(IsoFlagType["Wall" .. way]) or props:has(IsoFlagType.WallNW)) then
            wall, what = o, "wall"
        end
    end
    return wall, what, half
end

local function put(object, sheet, tile) object:addAttachedAnimSpriteByName(sheet .. tile) end

-- Which square of a strip
local function square(north, x, y) return north and x % 4 or (4 - y % 4) % 4 end

local jets = {}                         -- pipe -> true

local function freeze(sq, x, y, z, corridor, outer)
    if corridor then
        put(sq:getFloor(), FLOOR, x % 3 + 3 * (y % 3))
    elseif throw(x, y, z, 45) == 0 and sq:isFree(false) then
        put(sq:getFloor(), FLOOR, PUDDLE + x % 2)
    end
    for side = 0, 1 do                  -- west, north
        local north = side == 1
        local o, what, half = sideOf(sq, north)
        if o and (corridor or outer == side) then
            if what == "wall" then
                put(o, WALL, (corridor and THICK or THIN) + 2 * square(north, x, y) + side)
            elseif what == "door" then
                put(o, WALL, DOOR + side)
            elseif half and half < 3 then
                put(o, WALL, WINDOW + 2 * half + side)
            end
            if what ~= "window" and throw(x, y, z, 5) < 2 then put(o, WALL, ICICLES + 2 * throw(x, y, z + 50, 2) + side) end
        end
    end
end

local function heat(sq, x, y, z, corridor)
    for side = 0, 1 do
        local north = side == 1
        local o, what = sideOf(sq, north)
        if o and what == "wall" then
            local strip, line = north and floor(x / 4) or floor((y + 3) / 4), north and y or x
            local kind = corridor and throw(floor(strip / RUN), line, z, 3) or throw(strip, line, z, 3) == 0 and STREAKS
            if kind then put(o, DAMAGE, 8 * kind + 2 * square(north, x, y) + side) end
            -- in rooms where nothing but the floor and the wall is
            if corridor and sq:isFree(false) and throw(x, y, z, PIPES) == 0 or
                    not corridor and sq:getObjects():size() == 2 and throw(x, y, z, 2 * PIPES) == 0 then
                local pipe = IsoObject.new(getCell(), sq, JET .. side)
                sq:AddTileObject(pipe)
                jets[pipe] = true
            end
        end
    end
end

-- Dresses one square, if it belongs to a floor that is hot or cold. kind: whatever floor it is
function ProjectKhruschFrost(sq, kind)
    local x, y, z = sq:getX(), sq:getY(), sq:getZ()
    local u, v = x % M, y % M
    local way = v < HALL and u >= HALL and "E" or u < HALL and v >= HALL and "S"
    if not way or not sq:getFloor() then return end
    if not kind then
        local air = Plan.air(floor(x / M), floor(y / M))
        if not air or air[1] ~= z or air[2] ~= way then return end
        kind = air[3]
    end
    local room = sq:getRoom()
    local corridor = room ~= nil and CORRIDORS[room:getRoomDef():getName()]
    local outer = way == "E" and v == 0 and 1 or way == "S" and u == 0 and 0 or nil
    if kind == "cold" then freeze(sq, x, y, z, corridor, outer) else heat(sq, x, y, z, corridor) end
end

-- Takes everything off again
local function strip(sq)
    for i = sq:getObjects():size() - 1, 0, -1 do
        local o = sq:getObjects():get(i)
        local name = o:getSprite() and o:getSprite():getName() or ""
        if string.sub(name, 1, #JET) == JET then
            jets[o] = nil
            sq:RemoveTileObject(o)
        else
            local on = o:getAttachedAnimSprite()
            for k = (on and on:size() or 0) - 1, 0, -1 do
                local sprite = on:get(k):getParentSprite()
                local what = sprite and sprite:getName() or ""
                if string.find(what, "^khrusch_frost_") or string.find(what, "^khrusch_steam_") then o:RemoveAttachedAnim(k) end
            end
        end
    end
end

-- For the test window: a floor of a wing, as far as it is loaded. kind: nil makes it an ordinary one again
function ProjectKhruschFrostFloor(mx, my, z, way, kind)
    for along = HALL, M - 1 do
        for across = 0, HALL - 1 do
            local x, y = way == "E" and along or across, way == "E" and across or along
            local sq = getCell():getGridSquare(mx * M + x, my * M + y, z)
            if sq then
                strip(sq)
                if kind then ProjectKhruschFrost(sq, kind) end
            end
        end
    end
end

-- ---------------------------------------------------------------------------------------
-- Steam
-- ---------------------------------------------------------------------------------------
for tile = 0, 2 * FRAMES - 1 do
    MapObjects.OnLoadWithSprite(JET .. tile, function(pipe) jets[pipe] = true end, 5)
end

local frame = -1
local function steam()
    local now = floor(getTimestampMs() / EACH) % FRAMES
    if now == frame then return end
    frame = now
    local p, gone = getSpecificPlayer(0), nil
    if not p then return end
    local px, py, pz = p:getX(), p:getY(), floor(p:getZ())
    for pipe in pairs(jets) do
        local q = pipe:getSquare()
        if not q or pipe:getObjectIndex() < 0 or getCell():getGridSquare(q:getX(), q:getY(), q:getZ()) ~= q then
            gone = gone or {}
            gone[#gone + 1] = pipe
        elseif q:getZ() == pz and math.abs(q:getX() - px) < NEAR and math.abs(q:getY() - py) < NEAR then
            local name = pipe:getSprite():getName()
            local side = tonumber(string.sub(name, #JET + 1)) % 2
            -- not all at the same time
            pipe:setSprite(getSprite(JET .. (2 * ((frame + q:getX() + q:getY()) % FRAMES) + side)))
        end
    end
    for _, pipe in ipairs(gone or {}) do jets[pipe] = nil end
end

local function tick()
    local ok, err = pcall(steam)
    if not ok then
        Events.OnTick.Remove(tick)
        print("ProjectKhrusch: steam stopped: " .. tostring(err))
    end
end

Events.OnInitGlobalModData.Add(function() jets = {} end)
Events.OnGameStart.Add(function()
    Events.OnTick.Remove(tick)
    if string.find(tostring(getWorld():getMap()), "ProjectKhrusch", 1, true) then Events.OnTick.Add(tick) end
end)
