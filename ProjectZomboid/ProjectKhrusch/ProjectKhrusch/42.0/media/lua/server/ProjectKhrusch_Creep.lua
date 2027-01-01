-- ProjectKhrusch: what creeps into the block where it gets strange, and goes away again where people make it calm.
--
-- ProjectKhrusch_Plan.lua says which corridors have what, and how far it has come (symptom). This puts it there:
--   - Cold: first some rime at the foot of the walls. Then ice on the floor, icicles, and frost in the flats.
--   - Hot: first streaks of water. Then the paint comes off, and pipes leak steam. How it feels is in client/
--     ProjectKhrusch_Air.lua.
--   - Plaster: patches, then a crust that reaches halfway up the wall and onto the floor, then all over, with hands in it.
--   - Mannequins: one, then up to four. And marks that somebody has drawn on the floor.
--   - And one thing that doesn't belong there (ProjectKhrusch_Things.lua).
-- The pictures (Tools/tile_frost.py, tile_steam.py, tile_growth.py, tile_marks.py) become part of the wall or the floor, so
-- the game keeps them. Everything follows from the place, so the same steps backwards take it all off again. We only see
-- walls in the north and in the west, so there is nothing on the others.
--
-- One rule: nothing changes while somebody can see it. So this goes through what is loaded, a few pieces of 8 x 8 squares in
-- every frame. A piece remembers what it has on.
--
-- Single player only, like the endless block.

if isServer() or isClient() or not ProjectKhruschPlan then return end

local Plan = ProjectKhruschPlan
local M, C, PIECES, HALL = 64, 8, 8, 15 -- squares of a part of the block and of a piece, pieces of a part, its stair hall
local NEW = "KhruschNew"                -- the printer hasn't opened a piece with this yet
local WORN = "KhruschCreep"             -- in the mod data of a piece's first square: "3E" -> "cold2"
local PER_FRAME = 4                     -- pieces to look at in a frame
local SIGHT = 45                        -- squares: farther than that nobody sees anything
local STEPS = { cold = 2, hot = 2, plaster = 3, figures = 4, marks = 1 }
local floor, abs = math.floor, math.abs

-- Chance that is the same every time for a place
local function throw(x, y, z, n) return Plan.dice(x, y, Plan.seed + 100 + z)(n) end

-- ---------------------------------------------------------------------------------------
-- Walls and floors
-- ---------------------------------------------------------------------------------------
local FROST_FLOOR, FROST, JET, HEAT = "khrusch_frost_01_", "khrusch_frost_02_", "khrusch_steam_01_", "khrusch_steam_02_"
local CRUST_FLOOR, CRUST, MARKS = "khrusch_growth_01_", "khrusch_growth_02_", "khrusch_marks_01_"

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

-- Two things to do with a picture on a wall or a floor
local function put(object, tile) object:addAttachedAnimSpriteByName(tile) end
local function take(object, tile)
    local on = object:getAttachedAnimSprite()
    for k = (on and on:size() or 0) - 1, 0, -1 do
        local sprite = on:get(k):getParentSprite()
        if sprite and sprite:getName() == tile then
            object:RemoveAttachedAnim(k)
            return
        end
    end
end

-- Which square of a strip that repeats after four, eastwards or northwards
local function square(north, x, y) return north and x % 4 or (4 - y % 4) % 4 end

-- The first tile of each kind. They come in pairs, for west and north walls
local THIN, THICK, DOOR, WINDOW, ICICLES, PUDDLE = 0, 8, 16, 18, 24, 9

local dress = {}                        -- what -> how to put it on a square, or take it off

function dress.cold(sq, x, y, z, step, act, corridor, outer)
    if corridor and step > 1 then
        act(sq:getFloor(), FROST_FLOOR .. x % 3 + 3 * (y % 3))
    elseif throw(x, y, z, corridor and 15 or 45) == 0 then
        act(sq:getFloor(), FROST_FLOOR .. PUDDLE + x % 2)
    end
    for side = 0, 1 do                  -- west, north
        local north = side == 1
        local o, what, half = sideOf(sq, north)
        if o and (corridor or step > 1 and outer == side) then
            if what == "wall" then
                act(o, FROST .. (corridor and step > 1 and THICK or THIN) + 2 * square(north, x, y) + side)
            elseif what == "door" and step > 1 then
                act(o, FROST .. DOOR + side)
            elseif half and half < 3 then
                act(o, FROST .. WINDOW + 2 * half + side)
            end
            if step > 1 and what ~= "window" and throw(x, y, z, 5) < 2 then
                act(o, FROST .. ICICLES + 2 * throw(x, y, z + 50, 2) + side)
            end
        end
    end
end

local RUN, STREAKS = 4, 2               -- strips of a hot corridor with the same damage; the kind that comes first
local PIPES = 11                        -- one square in so many of a corridor has a pipe
local jets = {}                         -- pipe -> true

function dress.hot(sq, x, y, z, step, act, corridor)
    for side = 0, 1 do
        local north = side == 1
        local o, what = sideOf(sq, north)
        if o and what == "wall" then
            local strip, line = north and floor(x / 4) or floor((y + 3) / 4), north and y or x
            local kind
            if step > 1 and corridor then kind = throw(floor(strip / RUN), line, z, 3)
            elseif throw(strip, line, z, 3) < (corridor and 2 or step - 1) then kind = STREAKS end
            if kind then act(o, HEAT .. 8 * kind + 2 * square(north, x, y) + side) end
            -- in rooms where nothing but the floor and the wall is
            if act == put and step > 1 and (corridor and sq:isFree(false) and throw(x, y, z, PIPES) == 0 or
                    not corridor and sq:getObjects():size() == 2 and throw(x, y, z, 2 * PIPES) == 0) then
                local pipe = IsoObject.new(getCell(), sq, JET .. side)
                sq:AddTileObject(pipe)
                jets[pipe] = true
            end
        end
    end
    for i = act == take and sq:getObjects():size() - 1 or -1, 0, -1 do
        local o = sq:getObjects():get(i)
        if string.sub(o:getSprite() and o:getSprite():getName() or "", 1, #JET) == JET then
            jets[o] = nil
            sq:RemoveTileObject(o)
        end
    end
end

-- Plaster grows around one place in a corridor. Its tiles: patches, halfway up, all over, each with its two ends, and with
-- hands in it, and around a door
local PATCHES, LOW, HIGH, ALIVE, AROUND = 0, 1, 4, 7, 8
local GROWS = { { 11, 0, 0 }, { 19, 9, 0 }, { 32, 20, 11 } }    -- squares to where each kind ends, by steps
local WIDTH = 49                        -- squares: how long a corridor is
local THICK_FLOOR = 9

local function crustAt(mx, my, z, way, along, step)
    if along < 0 or along >= WIDTH then return 0 end
    local source = 8 + Plan.dice(mx * 10 + z, my * 2 + (way == "E" and 0 or 1), Plan.seed + 21)(WIDTH - 16)
    local far = abs(along - source) + throw(mx * M + floor(along / 3), my, z, 5) - 2       -- it doesn't end evenly
    local reach = GROWS[step]
    return far < reach[3] and 3 or far < reach[2] and 2 or far < reach[1] and 1 or 0
end

function dress.plaster(sq, x, y, z, step, act, corridor)
    if not corridor then return end
    local mx, my, u, v = floor(x / M), floor(y / M), x % M, y % M
    local north = v < HALL
    local way, along, across = north and "E" or "S", (north and u or v) - HALL, north and v or u
    local have = crustAt(mx, my, z, way, along, step)
    if have > 1 and across < (have == 3 and 8 or 7) then
        act(sq:getFloor(), CRUST_FLOOR .. (have == 3 and THICK_FLOOR or 0) + x % 3 + 3 * (y % 3))
    end
    local o, what = sideOf(sq, north)
    if not o or have == 0 then return end
    local before, after = crustAt(mx, my, z, way, along - 1, step), crustAt(mx, my, z, way, along + 1, step)
    if not north then before, after = after, before end         -- as one looks at it, a west wall begins in the south
    local q = 2 * (north and x % 4 or 3 - y % 4) + (north and 1 or 0)
    if what ~= "wall" then
        if what == "door" and have == 3 and math.min(before, after) == 3 then act(o, CRUST .. 8 * AROUND + q) end
    elseif have == 1 then
        if throw(x, y, z, 4) > 0 then act(o, CRUST .. 8 * PATCHES + q) end
    else
        local first = have == 3 and HIGH or LOW
        if have == 3 and math.min(before, after) < 3 then act(o, CRUST .. 8 * LOW + q) end      -- under its end
        local kind = before < have and first + 1 or after < have and first + 2 or first
        if kind == HIGH and throw(x, y, z, 2) == 0 then kind = ALIVE end
        act(o, CRUST .. 8 * kind + q)
    end
end

-- Tools/khrusch_odd.py draws the same on the map. Tiles: 49 boxes, two words, and three things that look four ways. Each box
-- and word is there for corridors to the east and to the south
local HERE, LETTER, WALK, STAND, ARROW = 98, 100, 102, 106, 110
function dress.marks(sq, x, y, z, _, act, corridor)
    if not corridor then return end
    local mx, my, u, v = floor(x / M), floor(y / M), x % M, y % M
    local east = v < HALL
    local along, across = (east and u or v) - HALL, east and v or u
    if across ~= 7 and across ~= 6 then return end
    local dice, turn = Plan.dice(mx * 10 + z, my * 2 + (east and 0 or 1), Plan.seed + 23), east and 0 or 1
    local kind, spot, back = dice(5), 7 * (2 + dice(3)) + 6, dice(2) == 0      -- there is no door
    local function lay(tile) act(sq:getFloor(), MARKS .. tile) end
    if across == 6 then
        -- up to the wall. They look north, east, south and west; in a corridor to the south, west, south, east, north
        if kind == 1 and along == spot then lay(STAND + (east and 0 or 3)) end
    elseif kind == 0 then
        if along > 0 and along < WIDTH - 1 then lay(2 * ((east and along or WIDTH - 1 - along) - 1) + turn) end
    elseif kind == 1 then                                       -- footprints that end at a wall
        if along == spot then lay(WALK + (east and 0 or 3))
        elseif back and along > spot then lay(WALK + (east and 3 or 0))
        elseif not back and along < spot then lay(WALK + (east and 1 or 2)) end
    elseif kind == 2 then
        if along == spot then lay(ARROW + (east and 0 or 3)) end
    elseif kind == 3 then
        if along == spot then lay(HERE + turn) end
    elseif along == (back and 2 or WIDTH - 3) then lay(LETTER + turn) end
end

-- ---------------------------------------------------------------------------------------
-- Mannequins
-- ---------------------------------------------------------------------------------------
-- They stand along the wall, or across from it. One that has been broken doesn't come back until the place has been calm
local FIGURE = "KhruschCrept"
local function figures(at, z, way, from, to)
    local Q = ProjectKhruschMannequins
    local mx, my = floor(at[1] / PIECES), floor(at[2] / PIECES)
    local dice = Plan.dice(mx * 10 + z, my * 2 + (way == "E" and 0 or 1), Plan.seed + 29)
    for k = 1, STEPS.figures do
        local along, across = HALL + 5 + dice(WIDTH - 10), 6 + 2 * dice(2)
        local x, y = mx * M + (way == "E" and along or across), my * M + (way == "E" and across or along)
        if k > from and k <= to and floor(x / C) == at[1] and floor(y / C) == at[2] then
            local sq = getCell():getGridSquare(x, y, z)
            -- not in front of a door. The far wall belongs to the next square
            local wall = sq and across == 8 and getCell():getGridSquare(way == "E" and x or x + 1, way == "E" and y + 1 or y, z) or sq
            if sq and Q.vacant(sq) and select(2, sideOf(wall, way == "E")) ~= "door" then
                Q.new(x, y, z):getModData()[FIGURE] = true
            end
        end
    end
end

-- Those that have crept in go again when the place is calm, and one that hunted in a yard when it doesn't any more. For
-- ProjectKhrusch_Dummies.lua
function ProjectKhruschOverstays(object)
    local data = object:getModData()
    if data.khruschHunter then return object ~= ProjectKhruschHunter end
    if not data[FIGURE] then return false end
    local sq = object:getSquare()
    local u, v = sq:getX() % M, sq:getY() % M
    return Plan.symptom(floor(sq:getX() / M), floor(sq:getY() / M), sq:getZ(), v < HALL and u >= HALL and "E" or "S") ~= "figures"
end

-- ---------------------------------------------------------------------------------------
-- When
-- ---------------------------------------------------------------------------------------
local CORRIDORS = { hall = true, hallway = true }       -- rooms that are one, with a straight way and without
local loaded, last = {}, 0              -- pieces with a bit of a wing: { px, py }
local listed = {}                       -- which ones are
local hurry = 0                         -- until then things change before one's eyes (test window)

-- Which wings a piece has a bit of
local function wings(px, py)
    local u, v = px % PIECES, py % PIECES
    return v < 2 and u > 0, u < 2 and v > 0
end

local function change(at, z, way, was, new)
    if (was or new) == nil then return end
    local wasWhat, wasStep = string.match(was or "", "^(%a+)(%d)$")
    local newWhat, newStep = string.match(new or "", "^(%a+)(%d)$")
    if newWhat == "figures" then
        figures(at, z, way, wasWhat == "figures" and tonumber(wasStep) or 0, tonumber(newStep))
        newWhat = nil
    end
    for k = 0, C * C - 1 do
        local sq = getCell():getGridSquare(at[1] * C + k % C, at[2] * C + floor(k / C), z)
        local x, y = at[1] * C + k % C, at[2] * C + floor(k / C)
        local u, v = x % M, y % M
        if sq and sq:getFloor() and (way == "E" and v < HALL and u >= HALL or way == "S" and u < HALL and v >= HALL) then
            local room = sq:getRoom()
            local corridor = room ~= nil and CORRIDORS[room:getRoomDef():getName()]
            local outer = way == "E" and v == 0 and 1 or way == "S" and u == 0 and 0 or nil
            if dress[wasWhat] then dress[wasWhat](sq, x, y, z, tonumber(wasStep), take, corridor, outer) end
            if dress[newWhat] then dress[newWhat](sq, x, y, z, tonumber(newStep), put, corridor, outer) end
        end
    end
end

-- Can somebody see this floor of a piece?
local function seen(at, z)
    if getTimestampMs() < hurry then return false end
    for n = 0, getNumActivePlayers() - 1 do
        local p = getSpecificPlayer(n)
        local x, y = at[1] * C, at[2] * C
        if p and floor(p:getZ()) == z and abs(p:getX() - x - 4) < SIGHT and abs(p:getY() - y - 4) < SIGHT then
            for k = 0, C * C - 1, 3 do
                local sq = getCell():getGridSquare(x + k % C, y + floor(k / C), z)
                if sq and sq:isCanSee(n) then return true end
            end
        end
    end
    return false
end

-- What should be in the corridors of a part of the block, worked out again now and then
local AGAIN = 2000                      -- milliseconds
local wants = {}                        -- part -> { till, "3E" -> "cold2" }
local function wanted(mx, my)
    local k, now = mx * 100000 + my, getTimestampMs()
    if not wants[k] or now >= wants[k].till then
        local new = { till = now + AGAIN }
        for z = 1, 5 do
            for _, way in ipairs({ "E", "S" }) do
                local what, far = Plan.symptom(mx, my, z, way)
                if what then new[z .. way] = what .. math.min(STEPS[what], 1 + floor(far / Plan.STEP)) end
            end
        end
        wants[k] = new
    end
    return wants[k]
end

local FLOORS = { E = {}, S = {} }       -- the names of the corridors in a part, by the way they lead
for z = 1, 5 do FLOORS.E[z], FLOORS.S[z] = z .. "E", z .. "S" end

-- One look at a piece. Returns false when it isn't loaded any more, and true as the second result if something has changed
local function look(at)
    local first = getCell():getGridSquare(at[1] * C, at[2] * C, 0)
    if not first then return false end
    local data = first:hasModData() and first:getModData() or nil
    if data and data[NEW] then return true end
    local worn = data and data[WORN] or nil
    local new = wanted(floor(at[1] / PIECES), floor(at[2] / PIECES))
    local east, south = wings(at[1], at[2])
    for _, way in ipairs({ east and "E" or "S", east and south and "S" or nil }) do
        for z, name in ipairs(FLOORS[way]) do
            local was = worn and worn[name] or nil
            if was ~= new[name] and not seen(at, z) then
                change(at, z, way, was, new[name])
                data = first:getModData()
                data[WORN] = worn or {}
                data[WORN][name] = new[name]
                return true, true               -- the rest can wait for the next round
            end
            if new[name] and ProjectKhruschThings then
                ProjectKhruschThings.look(at, z, way, new[name], seen)
            end
        end
    end
    return true
end

-- Somebody who lives in a place makes it calm, and what is around it a bit as well. Out in the yard it doesn't work
local HOME = 36                         -- hours until it is as calm as can be
local hour
local function live()
    local now = Plan.hours()
    local gone = hour and now - hour or 0
    hour = now
    if gone <= 0 or gone > 24 then return end
    for n = 0, getNumActivePlayers() - 1 do
        local p = getSpecificPlayer(n)
        local sq = p and not p:isDead() and p:getCurrentSquare()
        if sq and sq:getRoom() and math.min(sq:getX() % M, sq:getY() % M) < HALL then
            Plan.live(floor(sq:getX() / M), floor(sq:getY() / M), gone / HOME)
        end
    end
end

-- ---------------------------------------------------------------------------------------
-- Steam moves: its tile has eight pictures, and this goes through them for the pipes around the player
-- ---------------------------------------------------------------------------------------
local FRAMES, EACH, NEAR = 8, 110, 22   -- pictures; milliseconds of each; squares: how far away it moves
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
        elseif q:getZ() == pz and abs(q:getX() - px) < NEAR and abs(q:getY() - py) < NEAR then
            local side = tonumber(string.sub(pipe:getSprite():getName(), #JET + 1)) % 2
            -- not all at the same time
            pipe:setSprite(getSprite(JET .. (2 * ((frame + q:getX() + q:getY()) % FRAMES) + side)))
        end
    end
    for _, pipe in ipairs(gone or {}) do jets[pipe] = nil end
end

-- ---------------------------------------------------------------------------------------
local nextLive = 0
local function tick()
    if ProjectKhruschMoving then return end
    local now = getTimestampMs()
    steam()
    if now >= nextLive then
        nextLive = now + 1000
        live()
    end
    for _ = 1, now < hurry and #loaded or math.min(PER_FRAME, #loaded) do
        last = last % #loaded + 1
        local there, changed = look(loaded[last])
        if not there then
            listed[loaded[last][1] .. "/" .. loaded[last][2]] = nil
            loaded[last] = loaded[#loaded]
            loaded[#loaded] = nil
            if #loaded == 0 then return end
        end
        if changed then return end              -- one change in a frame
    end
end

local function onLoadChunk(chunk)
    local sq = chunk:getGridSquare(0, 0, 0)
    if not sq then return end
    local px, py = floor(sq:getX() / C), floor(sq:getY() / C)
    local east, south = wings(px, py)
    if (east or south) and not listed[px .. "/" .. py] then
        listed[px .. "/" .. py] = true
        loaded[#loaded + 1] = { px, py }
    end
end

-- For the test window: everything changes at once, whoever looks
function ProjectKhruschCreepNow() hurry, wants = getTimestampMs() + 3000, {} end

local ours = false
local function guarded(f)
    return function(...)
        if not ours then return end
        local ok, err = pcall(f, ...)
        if not ok then
            ours = false
            print("ProjectKhrusch: nothing creeps any more: " .. tostring(err))
        end
    end
end
Events.OnInitGlobalModData.Add(function()
    jets, loaded, listed, wants, last, hour, ours = {}, {}, {}, {}, 0, nil, false
end)
Events.OnLoadedMapZones.Add(function() ours = string.find(tostring(getWorld():getMap()), "ProjectKhrusch", 1, true) ~= nil end)
Events.LoadChunk.Add(guarded(onLoadChunk))
Events.OnTick.Add(guarded(tick))
