-- ProjectKhrusch: things that don't belong where they are, and the rubbish room as the place for them.
--
-- Wherever something has crept into a corridor (Plan.symptom, ProjectKhrusch_Creep.lua), a thing lies in it: a clock that has
-- stopped where it is cold, a kettle where it is hot, a hand of plaster, a doll where mannequins stand, somebody's shoes where
-- there are marks on the floor. In the dark it has a pale light. Pavel's idea: take it out with the rubbish.
--
--   - There is a rubbish room in every stair hall, on every floor. What lies there doesn't count any more, on the floor, in
--     a bin or in a bag. The corridor that it came from gets back to normal and stays so for a month, and the whole part of
--     the block gets calmer.
--   - The boilers of a power plant do as well, and one of them burns for a day (client/ProjectKhrusch_Plant.lua).
--   - A mannequin that breaks leaves a hand (ProjectKhrusch_Mannequins.lua).
--   - While somebody carries one, more mannequins are awake.
--   - None is lost for good. If one doesn't get there, another one lies in its corridor after a week.
--
-- Single player only, like the endless block.

if isServer() or isClient() or not ProjectKhruschPlan then return end

local Plan = ProjectKhruschPlan
local M, C, HALL = 64, 8, 15            -- squares: a part of the block, a piece of it, its stair hall
local floor = math.floor

local KINDS = { cold = "StoppedClock", hot = "HotKettle", plaster = "PlasterHand", figures = "OldDoll", marks = "LostShoes" }
local CALMS = 0.1                       -- how much calmer a part of the block gets with each
local WEEK = 7 * 24                     -- hours
local ROOM = "garbage"                  -- what the game calls a rubbish room
local EVERY = 1000                      -- milliseconds
local PALE, SHINES, SEEN = { 0.10, 0.17, 0.22 }, 3, 24   -- its light, how many squares that shines, and how near he has to be
local FROM = "KhruschFrom"              -- in the mod data of one that still counts: its corridor, "mx/my/3E", or its part, "mx/my"

ProjectKhruschThings = {}
local Things = ProjectKhruschThings

-- Where it lies in a corridor: always at the same place, in one of the three rows in the middle
local places = {}
local function placeOf(id, mx, my, z, way)
    if not places[id] then
        local dice = Plan.dice(mx * 10 + z, my * 2 + (way == "E" and 0 or 1), Plan.seed + 31)
        local along, across = HALL + 5 + dice(M - HALL - 10), 6 + dice(3)
        places[id] = { mx * M + (way == "E" and along or across), my * M + (way == "E" and across or along) }
    end
    return places[id]
end

local function thingOn(sq)
    local all = sq:getWorldObjects()
    for i = 0, all:size() - 1 do
        local item = all:get(i):getItem()
        if item and item:getModData()[FROM] then return item end
    end
end

-- For ProjectKhrusch_Creep.lua, again and again: a piece of a corridor is loaded, and something is in that corridor ("cold2").
-- seen: tells whether somebody sees this floor of the piece
function Things.look(piece, z, way, what, seen)
    local mx, my = floor(piece[1] * C / M), floor(piece[2] * C / M)
    local id = mx .. "/" .. my .. "/" .. z .. way
    local at, since, now = placeOf(id, mx, my, z, way), Plan.things()[id], Plan.hours()
    if floor(at[1] / C) ~= piece[1] or floor(at[2] / C) ~= piece[2] or since and now - since < WEEK then return end
    local sq = getCell():getGridSquare(at[1], at[2], z)
    if not sq or seen(piece, z) then return end
    if not thingOn(sq) then
        if not sq:isFree(false) then                            -- something else is there: the next square, then
            local k = way == "E" and 1 or 2
            at[k] = at[k] + 1
            return
        end
        local item = sq:AddWorldInventoryItem("ProjectKhrusch." .. KINDS[string.match(what, "^%a+")], 0.5, 0.5, 0)
        item:getModData()[FROM] = id
    end
    Plan.things()[id] = now
end

-- One that belongs to a whole part of the block
function Things.mark(item, x, y)
    item:getModData()[FROM] = floor(x / M) .. "/" .. floor(y / M)
end

-- It is where it belongs, or burnt: it doesn't count any more. Returns false if it didn't anyway
function Things.dispose(item)
    local id = item:getModData()[FROM]
    if not id then return false end
    item:getModData()[FROM] = nil
    item:setTooltip("Tooltip_KhruschRubbish")
    local mx, my, z, way = string.match(id, "^(%-?%d+)/(%-?%d+)/?(%d*)(%a*)$")
    mx, my = tonumber(mx), tonumber(my)
    if way ~= "" then
        Plan.things()[id] = nil
        Plan.hush(mx, my, tonumber(z), way)
    end
    Plan.soothe(mx, my, CALMS, 1)
    return true
end

-- All that are in a container, and in the bags in it
local function sweep(container)
    local items, any = container:getItems(), false
    for i = 0, items:size() - 1 do
        local item = items:get(i)
        any = Things.dispose(item) or any
        if instanceof(item, "InventoryContainer") then any = sweep(item:getInventory()) or any end
    end
    return any
end

local function sweepRoom(room)
    local squares, any = room:getSquares(), false
    for i = 0, squares:size() - 1 do
        local sq = squares:get(i)
        local lying, objects = sq:getWorldObjects(), sq:getObjects()
        for k = 0, lying:size() - 1 do
            local item = lying:get(k):getItem()
            if item then
                any = Things.dispose(item) or any
                if instanceof(item, "InventoryContainer") then any = sweep(item:getInventory()) or any end
            end
        end
        for k = 0, objects:size() - 1 do
            for n = 0, objects:get(k):getContainerCount() - 1 do any = sweep(objects:get(k):getContainerByIndex(n)) or any end
        end
    end
    return any
end

-- The light of those that lie where they have turned up, on his floor and not too far away
local lights = {}                       -- corridor -> its light
local function shine(p)
    local cell, things, z, near = getCell(), Plan.things(), math.floor(p:getZ() + 0.01), {}
    for mx = floor((p:getX() - SEEN) / M), floor((p:getX() + SEEN) / M) do
        for my = floor((p:getY() - SEEN) / M), floor((p:getY() + SEEN) / M) do
            for _, way in ipairs({ "E", "S" }) do
                local id = mx .. "/" .. my .. "/" .. z .. way
                local at = things[id] and placeOf(id, mx, my, z, way)
                local sq = at and math.max(math.abs(at[1] - p:getX()), math.abs(at[2] - p:getY())) < SEEN and cell:getGridSquare(at[1], at[2], z)
                if sq and thingOn(sq) then
                    near[id] = true
                    if not lights[id] then
                        lights[id] = IsoLightSource.new(at[1], at[2], z, PALE[1], PALE[2], PALE[3], SHINES)
                        cell:addLamppost(lights[id])
                    end
                end
            end
        end
    end
    for id, light in pairs(lights) do
        if not near[id] then
            cell:removeLamppost(light)
            lights[id] = nil
        end
    end
end

local carried = false
function Things.carried() return carried end    -- does somebody carry one that still counts?

local nextLook = 0
local function tick()
    local now = getTimestampMs()
    if now < nextLook then return end
    nextLook = now + EVERY
    local p = getSpecificPlayer(0)
    local sq = p and not p:isDead() and p:getCurrentSquare()
    if not sq then return end
    carried = p:getInventory():getFirstEvalRecurse(function(item) return item:getModData()[FROM] ~= nil end) ~= nil
    shine(p)
    -- He is in such a room, or has just thrown something in from its door
    for _, to in ipairs({ { 0, 0 }, { 2, 0 }, { -2, 0 }, { 0, 2 }, { 0, -2 } }) do
        local at = getCell():getGridSquare(sq:getX() + to[1], sq:getY() + to[2], sq:getZ())
        local room = at and at:getRoom()
        if room and room:getRoomDef():getName() == ROOM then
            if sweepRoom(room) and ProjectKhruschFlicker then ProjectKhruschFlicker(false) end     -- the red lamps nearby show it
            return
        end
    end
end

Events.OnGameStart.Add(function()
    places, lights, carried, nextLook = {}, {}, false, 0
    Events.OnTick.Remove(tick)
    if string.find(tostring(getWorld():getMap()), "ProjectKhrusch", 1, true) then Events.OnTick.Add(tick) end
end)
