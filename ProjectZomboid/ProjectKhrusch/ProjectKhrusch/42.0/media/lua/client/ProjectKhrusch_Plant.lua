-- ProjectKhrusch: what a player does with his hands in a power plant, and where he gets the parts for it.
--
-- server/ProjectKhrusch_Power.lua knows what is broken and what works. This adds the rest to the right-click menus:
--   - The feed pump, the turbines and the boards in the relay room take a new part.
--   - The boilers burn whatever a campfire burns, with the game's own menus for it, and coal from the heaps.
--   - The log of the last shift, and the control board (ProjectKhrusch_Board.lua).
--   - Machines elsewhere have the parts: a sewing machine has a belt, a lathe a coupling and a transmitter a relay. Each
--     of them has one.
--
-- Single player only, like the endless block.

if isServer() or isClient() or not ProjectKhruschPlan then return end

require "TimedActions/ISBaseTimedAction"
require "TimedActions/WalkToTimedAction"
require "Camping/ISCampingMenu"

local floor, max, min = math.floor, math.max, math.min

-- Where the machines of a plant are: floor, first and last column, first and last row (Tools/khrusch_power.py)
local MACHINES = {
    { "boiler", 0, 3, 9, 4, 11 }, { "boiler", 0, 14, 20, 4, 11 }, { "boiler", 0, 25, 31, 4, 11 },
    { "belt", 0, 29, 29, 21, 24 }, { "belt", 0, 32, 32, 21, 22 },           -- the pumps beside the coal mills
    { "coupling", 1, 3, 14, 31, 33 }, { "coupling", 1, 19, 30, 31, 33 },
    { "relay", 1, 25, 32, 20, 20 }, { "relay", 1, 25, 32, 22, 22 },
    { "log", 1, 16, 16, 28, 28 }, { "log", 2, 10, 10, 22, 22 }, { "log", 2, 16, 16, 22, 22 },
    { "board", 2, 10, 23, 22, 22 }, { "board", 2, 7, 26, 20, 20 }, { "board", 2, 7, 7, 21, 22 },
}

-- What fits where, and what it takes to do that
local PARTS = {
    belt = { item = "ProjectKhrusch.DriveBelt" },
    coupling = { item = "ProjectKhrusch.Coupling", tool = "Base.Wrench", tag = ItemTag.WRENCH, sound = "RepairWithWrench" },
    relay = { item = "ProjectKhrusch.Relay", tool = "Base.Screwdriver", tag = ItemTag.SCREWDRIVER, sound = "Screwdriver" },
}
local FIT, TAKE, FEED, LIGHT, SHOVEL = 350, 250, 50, 120, 170   -- how long things take: 100 is some two seconds
local TIRING = 0.006                    -- what a shovelful takes out of somebody

-- Machines with a part that fits: tile -> which one, and how many squares it is from the machine's first one
local SOURCES = { khrusch_radio_01_5 = { "relay", 0, 0 } }
for n = 0, 6, 2 do SOURCES["khrusch_sewing_01_" .. n] = { "belt", 0, 0 } end
for _, colour in ipairs({ 0, 32 }) do   -- lathes are three squares long and look four ways
    for k = 0, 2 do
        for side, first in ipairs({ 0, 8, 3, 11 }) do
            SOURCES["industry_03_" .. colour + first + k] = { "coupling", side > 2 and k or 0, side < 3 and k or 0 }
        end
    end
end
local TAKEN = "KhruschTaken"            -- on its first square: somebody has the part already

-- ---------------------------------------------------------------------------------------
-- All the work is one kind of action
-- ---------------------------------------------------------------------------------------
-- how: { x, y = the square he looks at, time, anim, low, tool, sound, hard, needs = items that he must have, can = is it
-- still possible?, done = what it is good for }
ISKhruschWork = ISBaseTimedAction:derive("ISKhruschWork")

function ISKhruschWork:isValid()
    for _, item in ipairs(self.how.needs or {}) do
        if not self.character:getInventory():contains(item) then return false end
    end
    return not self.how.can or self.how.can()
end

function ISKhruschWork:face() self.character:faceLocation(self.how.x, self.how.y) end

function ISKhruschWork:waitToStart()
    self:face()
    return self.character:shouldBeTurning()
end

function ISKhruschWork:start()
    local how = self.how
    self:setActionAnim(how.anim or "Loot")
    if not how.anim then self.character:SetVariable("LootPosition", how.low and "Low" or "Mid") end
    if how.tool then self:setOverrideHandModels(how.tool, nil) end
    self.sound = how.sound and self.character:playSound(how.sound)
end

function ISKhruschWork:update()
    self:face()
    self.character:setMetabolicTarget(self.how.hard or Metabolics.LightWork)
    if self.how.again and self.sound and not self.character:getEmitter():isPlaying(self.sound) then
        self.sound = self.character:playSound(self.how.sound)
    end
end

function ISKhruschWork:quiet() if self.sound then self.character:stopOrTriggerSound(self.sound) end end
function ISKhruschWork:stop()
    self:quiet()
    ISBaseTimedAction.stop(self)
end
function ISKhruschWork:perform()
    self:quiet()
    ISBaseTimedAction.perform(self)
end

function ISKhruschWork:complete()
    self.how.done()
    return true
end

function ISKhruschWork:getDuration() return self.character:isTimedActionInstant() and 1 or self.how.time end

function ISKhruschWork:new(character, how)
    local o = ISBaseTimedAction.new(self, character)
    o.how, o.stopOnWalk, o.stopOnRun = how, true, true
    o.maxTime = o:getDuration()
    return o
end

-- ---------------------------------------------------------------------------------------
-- Helpers
-- ---------------------------------------------------------------------------------------
local function whole(item) return not item:isBroken() end
local function nameOf(type) return getItemNameFromFullType(type) end

-- An option that doesn't work, and why
local function refuse(option, text)
    option.notAvailable = true
    option.toolTip = ISWorldObjectContextMenu.addToolTip()
    option.toolTip.description = text
end

-- The tool for a part -> the one that he has, and what he lacks
local function toolFor(player, part)
    if not part.tag then return nil end
    local tool = player:getInventory():getFirstTagEvalRecurse(part.tag, whole)
    return tool, not tool and nameOf(part.tool) or nil
end

local function take(player, tool, both) ISWorldObjectContextMenu.equip(player, player:getPrimaryHandItem(), tool, true, both == true) end

-- Sends him to the nearest free square beside a machine, and says whether there is one
local function goBeside(player, x1, x2, y1, y2, z)
    local cell, best, near = getCell(), nil, nil
    local function try(x, y, ix, iy)
        local sq, at = cell:getGridSquare(x, y, z), cell:getGridSquare(ix, iy, z)
        if sq and at and sq:isFree(false) and not at:isWallTo(sq) then
            local d = (x + 0.5 - player:getX()) ^ 2 + (y + 0.5 - player:getY()) ^ 2
            if not best or d < near then best, near = sq, d end
        end
    end
    for x = x1, x2 do
        try(x, y1 - 1, x, y1)
        try(x, y2 + 1, x, y2)
    end
    for y = y1, y2 do
        try(x1 - 1, y, x1, y)
        try(x2 + 1, y, x2, y)
    end
    ISTimedActionQueue.clear(player)
    if not best then return false end
    if best ~= player:getCurrentSquare() then ISTimedActionQueue.add(ISWalkToTimedAction:new(player, best)) end
    return true
end

-- ---------------------------------------------------------------------------------------
-- Spare parts
-- ---------------------------------------------------------------------------------------
local function takeOff(player, kind, sq, first, tool)
    local part = PARTS[kind]
    if not luautils.walkAdj(player, sq) then return end
    if tool then take(player, tool) end
    ISTimedActionQueue.add(ISKhruschWork:new(player, { x = sq:getX(), y = sq:getY(), time = TAKE, sound = part.sound,
        anim = tool and "VehicleWorkOnMid", tool = tool, needs = { tool }, again = true,
        can = function() return not first:getModData()[TAKEN] end,
        done = function()
            first:getModData()[TAKEN] = true
            player:getInventory():AddItem(part.item)
        end }))
end

local function sourceMenu(player, context, object, test)
    local sprite, sq = object:getSprite(), object:getSquare()
    local from = sprite and sprite:getName() and SOURCES[sprite:getName()]
    local room = from and sq:getRoom()
    if room and room:getRoomDef():getName() == "khruschroom" then return false end     -- a seamstress's own is too small
    local first = from and getCell():getGridSquare(sq:getX() - from[2], sq:getY() - from[3], sq:getZ())
    if not first or first:getModData()[TAKEN] then return false end
    if test then return true end
    local kind = from[1]
    local tool, lacks = toolFor(player, PARTS[kind])
    local option = context:addOption(getText("ContextMenu_KhruschTake_" .. kind), player, takeOff, kind, sq, first, tool)
    if lacks then refuse(option, getText("ContextMenu_KhruschNeeds", lacks)) end
    return true
end

local function fit(player, key, kind, item, tool, sq, x1, x2, y1, y2)
    if not goBeside(player, x1, x2, y1, y2, sq:getZ()) then return end
    ISInventoryPaneContextMenu.transferIfNeeded(player, item)
    if tool then take(player, tool) end
    ISTimedActionQueue.add(ISKhruschWork:new(player, { x = sq:getX(), y = sq:getY(), time = FIT, sound = PARTS[kind].sound,
        anim = tool and "VehicleWorkOnMid", tool = tool, needs = { item, tool }, again = true,
        can = function() return not ProjectKhruschPower.get(key)[kind] end,
        done = function()
            player:getInventory():Remove(item)
            ProjectKhruschPower.fit(key, kind)
        end }))
end

-- ---------------------------------------------------------------------------------------
-- The boilers
-- ---------------------------------------------------------------------------------------
-- How long something lasts, in the game's own words: "3 days, 4 hours"
function ProjectKhruschTime(hours)
    local function some(n, one, many) return n .. " " .. getText(n == 1 and "IGUI_Gametime_" .. one or "IGUI_Gametime_" .. many) end
    local days, rest = floor(hours / 24), floor(hours % 24)
    if days == 0 then return some(rest, "hour", "hours") end
    return some(days, "day", "days") .. (rest > 0 and ", " .. some(rest, "hour", "hours") or "")
end

-- The game's menus for campfires make actions with these
local Feed, Tinder, Petrol = {}, {}, {}

local function useUp(player, item)              -- as ISAddFuelAction does
    if item:IsDrainable() and not item:hasTag(ItemTag.IS_FIRE_FUEL_SINGLE_USE) then
        item:UseAndSync()
    else
        player:removeFromHands(item)
        player:getInventory():Remove(item)
    end
end

function Feed:new(player, boiler, item, minutes)
    local Power = ProjectKhruschPower
    return ISKhruschWork:new(player, { x = boiler.x, y = boiler.y, time = FEED, low = true, sound = "FireplaceAddFuel", needs = { item },
        can = function() return Power.get(boiler.key).fuel + minutes / 60 <= Power.FULL end,
        done = function()
            if ProjectKhruschThings then ProjectKhruschThings.dispose(item) end
            useUp(player, item)
            Power.feed(boiler.key, minutes / 60)
        end })
end

local function lightWith(player, boiler, lighter, other, done)
    return ISKhruschWork:new(player, { x = boiler.x, y = boiler.y, time = LIGHT, low = true, sound = "FireplaceLight", needs = { lighter, other },
        can = function() return not ProjectKhruschPower.get(boiler.key).lit end,
        done = function()
            lighter:UseAndSync()
            done()
            ProjectKhruschPower.light(boiler.key, true)
        end })
end

function Tinder:new(player, item, lighter, boiler, minutes)
    return lightWith(player, boiler, lighter, item, function()
        player:removeFromHands(item)
        player:getInventory():Remove(item)
        ProjectKhruschPower.feed(boiler.key, minutes / 60)
    end)
end

function Petrol:new(player, boiler, lighter, petrol)
    return lightWith(player, boiler, lighter, petrol, function()
        petrol:getFluidContainer():adjustAmount(petrol:getFluidContainer():getAmount() - ZomboidGlobals.LightFromPetrolAmount)
    end)
end

local function shovelIn(player, boiler, tool)
    local Power = ProjectKhruschPower
    local it = Power.get(boiler.key)
    if not ISCampingMenu.walkToCampfire(player, boiler:getSquare()) then return end
    take(player, tool, true)
    for _ = 1, math.ceil(min(it.coal, Power.FULL - it.fuel) / Power.SHOVEL) do
        ISTimedActionQueue.add(ISKhruschWork:new(player, { x = boiler.x, y = boiler.y, time = SHOVEL, sound = "Shoveling", tool = tool,
            anim = BuildingHelper.getShovelAnim(tool), hard = Metabolics.DiggingSpade, needs = { tool },
            can = function() return Power.canShovel(it) end,
            done = function()
                Power.shovel(boiler.key)
                player:getStats():remove(CharacterStat.ENDURANCE, TIRING)
            end }))
    end
end

local function putOut(player, boiler)
    if not ISCampingMenu.walkToCampfire(player, boiler:getSquare()) then return end
    ISTimedActionQueue.add(ISKhruschWork:new(player, { x = boiler.x, y = boiler.y, time = 60, low = true,
        done = function() ProjectKhruschPower.light(boiler.key, false) end }))
end

local function boilerMenu(player, context, objects, key, sq, x1, x2, y2)
    local Power = ProjectKhruschPower
    local it = Power.get(key)
    -- He stands in front of it, where its doors are
    local x = max(x1, min(x2, sq:getX()))
    local front = getCell():getGridSquare(x, y2, 0)
    local boiler = { key = key, x = x, y = y2, getSquare = function() return front end }
    local option = context:addOption(getText("ContextMenu_KhruschBoiler"), objects, nil)
    local menu = ISContextMenu:getNew(context)
    context:addSubMenu(option, menu)
    menu:addOption(getText("IGUI_BBQ_FuelAmount", ProjectKhruschTime(Power.lasts(it))) .. " (" ..
        getText(it.lit and "IGUI_Fireplace_Burning" or "IGUI_Fireplace_Unlit") .. ")", objects, nil)
    -- The game's menu counts in minutes and up to what fits into a campfire. So it gets what is missing there
    local fuel = ISCampingMenu.getNearbyFuelInfo(player)
    fuel.percedWood = nil
    ISCampingMenu.doAddFuelOption(menu, objects, getCampingFuelMax() - (Power.FULL - it.fuel) * 60, fuel, boiler, Feed, player)
    local tool = player:getInventory():getFirstTagEvalRecurse(ItemTag.DIG_GRAVE, whole)
    option = menu:addOption(getText("ContextMenu_KhruschCoal"), player, shovelIn, boiler, tool)
    if it.coal <= 0 then refuse(option, getText("ContextMenu_KhruschNoCoal"))
    elseif not Power.canShovel(it) then refuse(option, getText("ContextMenu_Fuel_Full"))
    elseif not tool then refuse(option, getText("ContextMenu_KhruschNeeds", nameOf("Base.Shovel")))
    else
        option.toolTip = ISWorldObjectContextMenu.addToolTip()
        option.toolTip.description = getText("ContextMenu_KhruschCoalLeft", ProjectKhruschTime(it.coal))
    end
    if it.lit then
        menu:addOption(campingText.putOutCampfire, player, putOut, boiler)
    elseif not it.belt then
        refuse(menu:addOption(campingText.lightCampfire, objects, nil), getText("ContextMenu_KhruschNoWater"))
    else
        ISCampingMenu.doLightFireOption(player, menu, objects, it.fuel > 0, fuel, boiler, Petrol, Tinder, nil)
    end
end

-- ---------------------------------------------------------------------------------------
-- Menus
-- ---------------------------------------------------------------------------------------
local function readLog(player)
    ProjectKhruschPaper(player, "IGUI_KhruschShift_Title", "IGUI_KhruschShift_Text", "IGUI_KhruschShift_Pencil")
end

local function useBoard(player, key) ISKhruschBoard.open(player, key) end

local function afterWalking(player, sq, x1, x2, y1, y2, what, key)
    if not goBeside(player, x1, x2, y1, y2, sq:getZ()) then return end
    ISTimedActionQueue.add(ISKhruschWork:new(player, { x = sq:getX(), y = sq:getY(), time = 1, done = function() what(player, key) end }))
end

local function plantMenu(player, context, objects, sq, test)
    local key, px, py = ProjectKhruschPower.at(sq:getX(), sq:getY())
    local his = player:getCurrentSquare()
    if not key or not his or his:getZ() ~= sq:getZ() then return false end
    for _, m in ipairs(MACHINES) do
        if m[2] == sq:getZ() and px >= m[3] and px <= m[4] and py >= m[5] and py <= m[6] then
            local kind, dx, dy = m[1], sq:getX() - px, sq:getY() - py
            local x1, x2, y1, y2 = m[3] + dx, m[4] + dx, m[5] + dy, m[6] + dy
            local part = PARTS[kind]
            if part and ProjectKhruschPower.get(key)[kind] then return false end
            if test then return true end
            if kind == "boiler" then
                boilerMenu(player, context, objects, key, sq, x1, x2, y2)
            elseif kind == "log" then
                context:addOption(getText("ContextMenu_KhruschShift"), player, afterWalking, sq, x1, x2, y1, y2, readLog)
                if sq:getZ() == 2 then
                    context:addOption(getText("ContextMenu_KhruschBoard"), player, afterWalking, sq, x1, x2, y1, y2, useBoard, key)
                end
            elseif kind == "board" then
                context:addOption(getText("ContextMenu_KhruschBoard"), player, afterWalking, sq, x1, x2, y1, y2, useBoard, key)
            else
                local item = player:getInventory():getFirstTypeRecurse(part.item)
                local tool, lacks = toolFor(player, part)
                local option = context:addOption(getText("ContextMenu_KhruschFit_" .. kind), player, fit, key, kind, item, tool, sq, x1, x2, y1, y2)
                local missing = {}
                if not item then missing[1] = nameOf(part.item) end
                if lacks then missing[#missing + 1] = lacks end
                if #missing > 0 then refuse(option, getText("ContextMenu_KhruschNeeds", table.concat(missing, ", "))) end
            end
            return true
        end
    end
    return false
end

Events.OnFillWorldObjectContextMenu.Add(function(n, context, objects, test)
    local player = getSpecificPlayer(n)
    if not player or player:getVehicle() or not ProjectKhruschPower or not ProjectKhruschPower.isOurs() then return end
    local seen, done = {}, false
    for _, object in ipairs(objects) do
        local sq = object:getSquare()
        if sq and not done then
            done = sourceMenu(player, context, object, test)
            if not done and not seen[sq] then
                seen[sq] = true
                done = plantMenu(player, context, objects, sq, test)
            end
        end
    end
    if done and test then return ISWorldObjectContextMenu.setTest() end
end)
