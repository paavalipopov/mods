-- ProjectKhrusch: stairs that go in circles, a stairwell without a bottom, and the board that says which
-- stairs lead out.
--
-- All stair halls look alike. So when a player sets foot on the flight from Б down to the ground floor, this
-- moves him to the flight down to В, Г or Д, and he walks on. When he comes up on the roof, it moves him to
-- the head of the flight up to В, Г or Д. Chance picks the floor each time. Only the letter on the wall gives
-- it away, and on Г the stairwell is on his other side, because flights change sides with every floor.
--
-- It happens at the moment when the game changes to the next floor anyway, before it draws that floor. The
-- game needs 0.2 seconds to light a floor nobody has looked at; going down, that is so on ordinary stairs
-- too.
--
-- Whoever climbs over the railing falls past more floors than there are. Each time he comes to the ground
-- floor, this moves him up to another one, a few times over. Then he hits the ground as hard as somebody who
-- fell there straight from where he jumped.
--
-- Staircases that lead out today (shared/ProjectKhrusch_OpenStairs.lua) are ordinary stairs with an ordinary
-- stairwell. To somebody who comes from the ground floor or from the roof, all stairs are ordinary ones.
-- Zombies aren't moved.
--
-- The player's own computer moves him. Nobody has tried this in multiplayer yet.

require "ISUI/ISModalRichText"
require "TimedActions/WalkToTimedAction"

local START, MODULE = 64, 64            -- squares: where the block begins, from crossing to crossing
local COLUMN = { [0] = 6, [1] = 8 }     -- where flights are in a crossing, up from even and odd floors
local WELL = 7                          -- the open well between them
local FIRST_ROW, LAST_ROW = 6, 8
local LAST = 5                          -- the last floor under the roof; the ground floor is 0
local OUT = { 2, 3, 4 }                 -- floors where stairs that go in circles let people out

local remarks = {}                      -- player number -> what he will say when he stands on a floor

-- Which crossing a place belongs to, and where in its 64 x 64 squares
local function locate(x, y)
    x, y = math.floor(x) - START, math.floor(y) - START
    return math.floor(x / MODULE), math.floor(y / MODULE), x % MODULE, y % MODULE
end

local function move(player, columns, floors)
    local x, y, z = player:getX() + columns, player:getY(), player:getZ() + floors
    player:setX(x)
    player:setLastX(x)
    player:setZ(z)
    player:setLastZ(z)
    player:setCurrent(getCell():getGridSquare(math.floor(x), math.floor(y), math.floor(z)))
    return { x = x, y = y, z = math.floor(z) }
end

local function wonder(player, remark)           -- he wonders about it once
    if not player:getModData()[remark] then
        player:getModData()[remark] = true
        remarks[player:getPlayerNum()] = remark
    end
end

-- ---------------------------------------------------------------------------------------
-- Stairs
-- ---------------------------------------------------------------------------------------
local from = {}                         -- player number -> the last floor he stood on
local under = {}                        -- player number -> the square of the last flight he is on, if any
local moving = {}                       -- player number -> where he is being moved to

-- Where the flight from this floor up to the next one is
local function column(floor)
    return COLUMN[floor % 2]
end

-- Does this square of a flight go in circles for somebody who takes it now? Not if it isn't in a crossing:
-- markets and prisons have stairs of their own
local function loops(sq, way)
    local i, j, x, y = locate(sq:getX(), sq:getY())
    if x ~= column(sq:getZ()) or y < FIRST_ROW or y > LAST_ROW then
        return false
    end
    return not ProjectKhruschStairs.open(i, j, way) and not ProjectKhruschStairs.luck()
end

local function moveOnStairs(player, n, columns, floors)
    local action = ISTimedActionQueue.getTimedActionQueue(player).queue[1]
    if action and action.Type == "ISWalkToTimedAction" then
        ISTimedActionQueue.clear(player)        -- the way he was going isn't there any more
    end
    moving[n] = move(player, columns, floors)
end

local function onStairs(player, n, sq)
    local floor, to = sq:getZ(), moving[n]
    if to then                                  -- did it work?
        moving[n] = nil
        if floor ~= to.z or math.floor(player:getZ()) ~= to.z then
            print("ProjectKhrusch: the stairs didn't take a player from " .. player:getZ() .. " to " .. to.z)
            player:teleportTo(to.x, to.y, to.z)
            return
        end
    end
    if sq:HasStairs() then
        if from[n] == 1 and floor == 0 then     -- the first step down
            from[n] = nil
            if loops(sq, "down") then
                local out = OUT[ZombRand(#OUT) + 1]
                moveOnStairs(player, n, column(out) - column(floor), out - floor)
                wonder(player, "IGUI_KhruschStairs_Down")
            end
        end
        under[n] = floor == LAST and from[n] == LAST and sq or nil
        return
    end
    if under[n] and floor == LAST + 1 and loops(under[n], "up") then      -- the last step up
        local out = OUT[ZombRand(#OUT) + 1]
        moveOnStairs(player, n, column(out - 1) - column(LAST), out - floor)
        wonder(player, "IGUI_KhruschStairs_Up")
        floor = out
    end
    from[n], under[n] = floor, nil
end

-- ---------------------------------------------------------------------------------------
-- The stairwell
-- ---------------------------------------------------------------------------------------
local UP = { 2, 5 }                     -- floors he is moved up to: from В to Е
local PASSED = { 8, 12 }                -- how many floors he falls past, at least
local FASTEST = 3.5                     -- floors a second. Faster, and none of them is lit in time to be seen
local GRAVITY = 5                       -- floors a second, each second: the game's own
local falls = {}                        -- player number -> { left, height } while he falls

-- Is the player falling down a stairwell? Then this does it, and the game does the rest: how badly somebody
-- is hurt depends on how fast he hits the ground
local function onFall(player, n)
    local i, j, x, y = locate(player:getX(), player:getY())
    local z, speed = player:getZ(), player:getLastFallSpeed()
    if speed <= 0 or x ~= WELL or y < FIRST_ROW or y > LAST_ROW then
        falls[n] = nil
        return false
    end
    local fall = falls[n]
    if not fall then
        local ends = ProjectKhruschStairs.open(i, j, "down")
        fall = { left = not ends and ZombRand(PASSED[1], PASSED[2] + 1), height = math.ceil(z) }
        falls[n] = fall
    end
    if not fall.left then
        return true
    end
    if z < 1 and fall.left > 0 then
        local up = ZombRand(UP[1], UP[2] + 1)
        fall.left = fall.left - up
        move(player, 0, up)
        wonder(player, "IGUI_KhruschStairs_Fall")
    elseif z < 0.3 and fall.left <= 0 then      -- the ground: as fast as straight from where he jumped
        speed = math.sqrt(2 * GRAVITY * math.max(0, fall.height - z))
        player:setLastFallSpeed(speed)
        return true
    end
    if speed > FASTEST then
        player:setLastFallSpeed(FASTEST)
    end
    return true
end

local function update(player, n)
    local sq = player:getCurrentSquare()
    if onFall(player, n) or not sq then
        return
    end
    if remarks[n] and not sq:HasStairs() then
        player:Say(getText(remarks[n]))
        remarks[n] = nil
    end
    onStairs(player, n, sq)
end

-- Not OnPlayerUpdate: that comes before the player's step, so the game would draw the wrong floor once
Events.OnTick.Add(function()
    for n = 0, getNumActivePlayers() - 1 do
        local player = getSpecificPlayer(n)
        if player and not player:isDead() then
            update(player, n)
        end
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
