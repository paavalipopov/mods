-- ProjectKhrusch: a lamp is as somebody left it.
--
-- The game keeps in a room whether its light is on. The rooms of the endless block are made anew with their part of the
-- map, also whenever a world is loaded (ProjectKhrusch_Printer.lua), and then chance decides: about one in four is on. So
-- this notes what people do with switches, and puts every room right again when its squares are there. Where nobody has
-- touched a switch, chance decides too, but always in the same way.
--
-- It doesn't matter where the power comes from. Rooms without any wait until there is some. Lamps that stand on a table or
-- on the floor need no help: the game saves them with their square.
--
-- Single player only, like the endless block.

if isServer() or isClient() or not ProjectKhruschPlan then return end

require "TimedActions/ISToggleLightAction"

local Plan = ProjectKhruschPlan
local floor, min = math.floor, math.min
local M = 64                            -- squares: a part of the block
local DATA = "ProjectKhrusch_Lamps"
local ON = 25                           -- percent of the rooms where the light was on
local SOON, LATER = 400, 3000           -- milliseconds until it looks again: after something has loaded, and otherwise
local AT_ONCE = 150                     -- rooms in a frame

ProjectKhruschLamps = {}
local Lamps = ProjectKhruschLamps

local all = {}                          -- part of the block -> { room -> is its light on? }, in the world's mod data
local done = {}                         -- rooms that are right since something has loaded
local ours, nextLook, at = false, 0, nil

local function names(def)
    return floor(def:getX() / M) .. "/" .. floor(def:getY() / M),
        def:getX() .. "/" .. def:getY() .. "/" .. def:getX2() .. "/" .. def:getY2() .. "/" .. def:getZ()
end

local function wanted(def)
    local part, id = names(def)
    local noted = all[part] and all[part][id]
    if noted ~= nil then return noted end
    return Plan.chance(def:getX() * 8 + def:getZ(), def:getY(), Plan.seed + 47)(100) < ON
end

-- Somebody has just used this switch. All switches of a room go together
function Lamps.note(switch)
    local sq = switch:getSquare()
    local room = sq and sq:getRoom()
    if not ours or not room or not room:getLightSwitches():contains(switch) then return end
    local part, id = names(room:getRoomDef())
    all[part] = all[part] or {}
    all[part][id] = switch:isActivated()
end

-- For scripts that switch a light on
function Lamps.on(switch)
    switch:setActive(true)
    Lamps.note(switch)
end

-- Goes over the rooms that are there, some in every frame
local function look()
    local rooms = getCell():getRoomList()
    local last = min(rooms:size(), at + AT_ONCE)
    for i = at, last - 1 do
        local room = rooms:get(i)
        if not done[room] and room:hasLightSwitches() then
            local switch = room:getLightSwitches():get(0)
            if switch:canSwitchLight() then
                local on = wanted(room:getRoomDef())
                if switch:isActivated() ~= on then switch:setActive(on) end
                done[room] = true
            end
        end
    end
    at = last < rooms:size() and last or nil
end

-- Whoever uses a switch does it with this action
local complete = ISToggleLightAction.complete
function ISToggleLightAction:complete()
    local result = complete(self)
    Lamps.note(self.object)
    return result
end

local function guarded(f)
    return function(...)
        if not ours then return end
        local ok, err = pcall(f, ...)
        if not ok then
            ours = false
            print("ProjectKhrusch: lamps are up to chance: " .. tostring(err))
        end
    end
end

Events.OnInitGlobalModData.Add(function() all, done, ours, nextLook, at = ModData.getOrCreate(DATA), {}, false, 0, nil end)
Events.OnLoadedMapZones.Add(function() ours = string.find(tostring(getWorld():getMap()), "ProjectKhrusch", 1, true) ~= nil end)
Events.LoadChunk.Add(guarded(function() done, at, nextLook = {}, nil, min(nextLook, getTimestampMs() + SOON) end))
Events.OnTick.Add(guarded(function()
    local now = getTimestampMs()
    if at then
        look()
    elseif now >= nextLook then
        at, nextLook = 0, now + LATER
    end
end))
