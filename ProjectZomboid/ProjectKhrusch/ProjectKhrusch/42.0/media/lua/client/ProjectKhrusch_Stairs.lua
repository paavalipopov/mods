-- ProjectKhrusch: stairs that go in circles, and the board that says which ones don't.
--
-- Flights of stairs lie above each other on every second floor, and all stair halls look alike. So halfway
-- down from floor Б to the ground floor, this moves a player up four floors, onto the flight from Е to Д,
-- and he walks on. Halfway up from Е to the roof it moves him down four floors, and he comes out on В. Only
-- the floor's letter on the wall gives it away. The way back isn't the way he came: to try again, he has
-- three floors to walk.
--
-- Staircases that lead out today (shared/ProjectKhrusch_OpenStairs.lua) are ordinary stairs. So is every
-- staircase to somebody who comes from the ground floor or from the roof. Zombies aren't moved.
--
-- The player's own computer moves him. Nobody has tried this in multiplayer yet.

require "ISUI/ISModalRichText"
require "TimedActions/WalkToTimedAction"

local START, MODULE = 64, 64            -- squares: where the block begins, from crossing to crossing
local COLUMN = { [0] = 6, [1] = 8 }     -- where flights are in a crossing, up from even and odd floors
local FIRST_ROW, LAST_ROW = 6, 8
local LAST = 5                          -- the last floor under the roof; the ground floor is 0
local LOOP = 4                          -- floors: flights this far apart lie above each other

-- ---------------------------------------------------------------------------------------
-- Stairs
-- ---------------------------------------------------------------------------------------
local from = {}                         -- player number -> the last floor he stood on
local moving = {}                       -- player number -> the floor of the flight he is being moved to
local remarks = {}                      -- player number -> what he will say when he steps off

-- The crossing a square's stairs belong to, or nil: markets and prisons have stairs of their own
local function staircase(sq)
    local x, y = sq:getX() - START, sq:getY() - START
    local row = y % MODULE
    if x % MODULE == COLUMN[sq:getZ() % 2] and row >= FIRST_ROW and row <= LAST_ROW then
        return math.floor(x / MODULE), math.floor(y / MODULE)
    end
end

local function move(player, floors)
    local action = ISTimedActionQueue.getTimedActionQueue(player).queue[1]
    if action and action.Type == "ISWalkToTimedAction" then
        ISTimedActionQueue.clear(player)        -- the way he was going isn't there any more
    end
    local x, y, z = player:getX(), player:getY(), player:getZ() + floors
    player:setZ(z)
    player:setLastZ(z)
    player:setCurrent(getCell():getGridSquare(math.floor(x), math.floor(y), math.floor(z)))
    moving[player:getPlayerNum()] = math.floor(z)
end

Events.OnPlayerUpdate.Add(function(player)
    local sq = player:getCurrentSquare()
    if not sq or not player:isLocalPlayer() then
        return
    end
    local n, z, floor = player:getPlayerNum(), player:getZ(), sq:getZ()
    if moving[n] then                           -- did it work?
        if floor ~= moving[n] or math.floor(z) ~= floor then
            print("ProjectKhrusch: the stairs didn't take a player from " .. z .. " to " .. moving[n])
            player:teleportTo(player:getX(), player:getY(), moving[n])
        end
        moving[n] = nil
        return
    end
    if not sq:HasStairs() then
        from[n] = floor
        if remarks[n] then
            player:Say(getText(remarks[n]))
            remarks[n] = nil
        end
        return
    end
    local down = from[n] == 1 and floor == 0 and z < 0.5
    local up = from[n] == LAST and floor == LAST and z > LAST + 0.5
    if not down and not up then
        return
    end
    from[n] = nil                               -- the middle of a flight: decided until he steps off
    local i, j = staircase(sq)
    if not i or ProjectKhruschStairs.open(i, j, down and "down" or "up") then
        return
    end
    move(player, down and LOOP or -LOOP)
    local key = down and "IGUI_KhruschStairs_Down" or "IGUI_KhruschStairs_Up"
    if not player:getModData()[key] then        -- he wonders about it once
        player:getModData()[key] = true
        remarks[n] = key
    end
end)

-- ---------------------------------------------------------------------------------------
-- The board
-- ---------------------------------------------------------------------------------------
local BOARD, FIRST_TILE, LAST_TILE = "khrusch_posters_01_", 16, 19
local AROUND = 4                        -- how far the crossings on a board are
local LISTED = { down = 5, up = 3 }     -- how many it lists

-- "way" -> names of open staircases, the nearest first
local function openNear(x, y)
    local rows = luautils.split(getText("MapLabel_KhruschRows"), " ")
    local columns = luautils.split(getText("MapLabel_KhruschColumns"), " ")
    local ci, cj = (x - START - 7) / MODULE, (y - START - 7) / MODULE
    local found = {}
    for i = 0, #columns - 1 do
        for j = 0, #rows - 1 do
            local far = math.max(math.abs(i - ci), math.abs(j - cj))
            if far <= AROUND then
                found[#found + 1] = { i = i, j = j, far = math.abs(i - ci) + math.abs(j - cj),
                    name = rows[j + 1] .. "-" .. columns[i + 1] }
            end
        end
    end
    table.sort(found, function(a, b) return a.far < b.far or a.far == b.far and a.name < b.name end)
    local open = { down = {}, up = {} }
    for way, names in pairs(open) do
        for _, c in ipairs(found) do
            if #names < LISTED[way] and ProjectKhruschStairs.open(c.i, c.j, way) then
                names[#names + 1] = c.name
            end
        end
    end
    return open
end

local function read(player, sq)
    local open = openNear(sq:getX(), sq:getY())
    local function list(names)
        return #names > 0 and table.concat(names, " <LINE> ") or getText("IGUI_KhruschExits_None")
    end
    local text = " <CENTRE> <SIZE:large> " .. getText("IGUI_KhruschExits_Title") ..
        " <LINE> <SIZE:medium> " .. getText("IGUI_KhruschExits_Today") ..
        " <LINE> <LINE> <RGB:0.6,0.8,0.6> " .. getText("IGUI_KhruschExits_Down") ..
        " <LINE> <RGB:1,1,1> " .. list(open.down) ..
        " <LINE> <LINE> <RGB:0.6,0.8,0.6> " .. getText("IGUI_KhruschExits_Up") ..
        " <LINE> <RGB:1,1,1> " .. list(open.up)
    local w, h, n = 420, 200, player:getPlayerNum()
    local window = ISModalRichText:new(getPlayerScreenLeft(n) + (getPlayerScreenWidth(n) - w) / 2,
        getPlayerScreenTop(n) + (getPlayerScreenHeight(n) - h) / 2, w, h, text, false, nil, nil, n)
    window:initialise()
    window:addToUIManager()
end

local function isBoard(object)
    local sprites = object:getAttachedAnimSprite()          -- things on a wall are part of it
    for i = 0, (sprites and sprites:size() or 0) - 1 do
        local sprite = sprites:get(i):getParentSprite()
        local name = sprite and sprite:getName() or ""
        local tile = string.sub(name, 1, #BOARD) == BOARD and tonumber(string.sub(name, #BOARD + 1))
        if tile and tile >= FIRST_TILE and tile <= LAST_TILE then
            return true
        end
    end
    return false
end

local function onRead(player, sq)
    if player:DistToSquared(sq:getX() + 0.5, sq:getY() + 0.5) < 4 then
        read(player, sq)
    else
        local walk = ISWalkToTimedAction:new(player, sq)
        walk:setOnComplete(read, player, sq)
        ISTimedActionQueue.clear(player)
        ISTimedActionQueue.add(walk)
    end
end

Events.OnFillWorldObjectContextMenu.Add(function(n, context, objects, test)
    local seen = {}
    for _, object in ipairs(objects) do
        local sq = object:getSquare()
        if sq and not seen[sq] then
            seen[sq] = true
            for i = 0, sq:getObjects():size() - 1 do
                if isBoard(sq:getObjects():get(i)) then
                    if test then
                        return ISWorldObjectContextMenu.setTest()
                    end
                    context:addOption(getText("ContextMenu_KhruschExits"), getSpecificPlayer(n), onRead, sq)
                    return
                end
            end
        end
    end
end)
