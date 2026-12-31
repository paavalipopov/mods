-- ProjectKhrusch: a crowbar opens a locked door of the block, a flat's or a gate, for somebody without the key.
--
-- It takes a while, everybody hears it, and the lock is broken for good. It is no use against a bar on the other side.
-- Not tried in multiplayer.

require "TimedActions/ISBaseTimedAction"
require "TimedActions/WalkToTimedAction"

local SHEET = "khrusch_doors_01_"               -- Tools/tile_props.py
local LONGEST, STRONGER = 1100, 45              -- how long it takes, and how much less with every level of strength.
                                                -- 1,100 is some 23 seconds
local EVERY, NOISE = 2500, 22                   -- milliseconds between two bangs, and how many squares one hears them

local function isLocked(object)
    if not instanceof(object, "IsoDoor") or object:IsOpen() or not object:isLockedByKey() then return false end
    local name, bars = object:getSprite() and object:getSprite():getName() or "", object:getModData()
    return string.sub(name, 1, #SHEET) == SHEET and not bars.KhruschBarNear and not bars.KhruschBarFar
end

local function whole(item) return not item:isBroken() end
local function crowbarOf(player) return player:getInventory():getFirstTagEvalRecurse(ItemTag.CROWBAR, whole) end

-- ---------------------------------------------------------------------------------------
ISKhruschForce = ISBaseTimedAction:derive("ISKhruschForce")

function ISKhruschForce:isValid()
    return self.door:getObjectIndex() ~= -1 and isLocked(self.door) and self.character:isPrimaryHandItem(self.crowbar)
end

function ISKhruschForce:waitToStart()
    self.character:faceThisObject(self.door)
    return self.character:shouldBeTurning()
end

function ISKhruschForce:bang()
    local sq = self.door:getSquare()
    sq:playSound("BeginRemoveBarricadePlankCrowbar")
    addSound(self.character, sq:getX(), sq:getY(), sq:getZ(), NOISE, NOISE)
    self.next = getTimestampMs() + EVERY
end

function ISKhruschForce:start()
    self:setActionAnim("RemoveBarricade")
    self:setAnimVariable("RemoveBarricade", "CrowbarMid")
    self:setOverrideHandModels(self.crowbar, nil)
    self:bang()
end

function ISKhruschForce:update()
    self.character:faceThisObject(self.door)
    self.character:setMetabolicTarget(Metabolics.HeavyWork)
    if getTimestampMs() >= self.next then self:bang() end
end

function ISKhruschForce:complete()
    self.door:setLocked(false)
    self.door:setLockedByKey(false)
    self.door:getSquare():playSound("RemoveBarricadeMetal")
    if ZombRand(3) == 0 then self.crowbar:setCondition(self.crowbar:getCondition() - 1) end
    return true
end

function ISKhruschForce:getDuration()
    if self.character:isTimedActionInstant() then return 1 end
    return LONGEST - STRONGER * self.character:getPerkLevel(Perks.Strength)
end

function ISKhruschForce:new(character, door, crowbar)
    local o = ISBaseTimedAction.new(self, character)
    o.door, o.crowbar, o.next = door, crowbar, 0
    o.maxTime = o:getDuration()
    return o
end

-- ---------------------------------------------------------------------------------------
local function force(player, door, crowbar)
    if luautils.walkAdjWindowOrDoor(player, door:getSquare(), door) then
        ISWorldObjectContextMenu.equip(player, player:getPrimaryHandItem(), crowbar, true, true)
        ISTimedActionQueue.add(ISKhruschForce:new(player, door, crowbar))
    end
end

Events.OnFillWorldObjectContextMenu.Add(function(n, context, objects, test)
    local player = getSpecificPlayer(n)
    if not player or player:getVehicle() then return end
    for _, door in ipairs(objects) do
        if isLocked(door) then
            local crowbar = crowbarOf(player)
            if not crowbar then return end
            if test then return ISWorldObjectContextMenu.setTest() end
            context:addOption(getText("ContextMenu_KhruschForce"), player, force, door, crowbar)
            return
        end
    end
end)
