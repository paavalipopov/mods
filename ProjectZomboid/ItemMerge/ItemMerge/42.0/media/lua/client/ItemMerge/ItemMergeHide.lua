-- Hiding uses the game's own Unwanted mark (right-click > More > Set Unwanted / Set Wanted):
-- loot windows leave out every item the player marked unwanted, and Loot all already skips them.
-- Each group below is marked unwanted unless the player turns it on in Mod Options; any other
-- item can be hidden or shown again with the vanilla menu.
require "ISUI/ISInventoryPane"
require "ISUI/LootWindow/ISLootWindowContainerControls"
require "ISUI/LootWindow/ISLootWindowObjectControlHandler"
require "ISUI/LootWindow/ISLootWindowFloorControlHandler"
require "ItemMerge/ItemMergeData"

local SWITCHES = {
    { group = "Jewelry", label = "Show jewelry and gems", tooltip = "Rings, necklaces, earrings and loose gems; smelt them for gold, silver and gems." },
    { group = "Cosmetics", label = "Show cosmetics", tooltip = "Makeup, hair dye, gel and spray." },
    { group = "Novelty", label = "Show novelty clothing", tooltip = "Costumes, joke hats, cosmetic glasses and branded novelty wear." },
    { group = "Keepsakes", label = "Show keepsakes", tooltip = "Photos, cards, toys, dice, ornaments and specimen jars." },
    { group = "Clutter", label = "Show clutter", tooltip = "Receipts, razors, business cards and other items with no use." },
}

-- In multiplayer each Unwanted change goes to the server, so they are sent a few per second.
local MP_INTERVAL_MS = 250

local options = PZAPI.ModOptions:create("ItemMerge", "Item Merge and Hide")
for _, switch in ipairs(SWITCHES) do
    options:addTickBox("Show" .. switch.group, switch.label, false, switch.tooltip)
end
-- Saved values are otherwise read only when the Options screen is built.
PZAPI.ModOptions:load()

local function isGroupShown(group)
    local option = options:getOption("Show" .. group)
    return option ~= nil and option:getValue()
end

-- ---------- Unwanted marks ----------

local queue = {}
local lastSent = 0

-- Unwanted is stored per item type and per character; the group is recorded once all its
-- types are done, so an interrupted run is finished on the next login.
local function applyChange(change)
    local item = instanceItem(change.fullType)
    -- Data comes from 42.21 scripts; a later build may have removed a type.
    if item then
        item:setUnwanted(change.player, change.unwanted)
    end
    if change.isLast then
        local applied = change.player:getModData().ItemMergeUnwanted or {}
        applied[change.group] = change.unwanted
        change.player:getModData().ItemMergeUnwanted = applied
        getPlayerLoot(change.player:getPlayerNum()):refreshBackpacks()
    end
end

local function dropQueued(player, group)
    for i = #queue, 1, -1 do
        if queue[i].player == player and queue[i].group == group then
            table.remove(queue, i)
        end
    end
end

-- Marks or clears only the groups whose switch changed since this character last applied them,
-- so the player's own Set Unwanted / Set Wanted choices for other items stay as they are.
local function syncGroups(player)
    local applied = player:getModData().ItemMergeUnwanted or {}
    for group, list in pairs(ItemMerge.HideGroups) do
        local unwanted = not isGroupShown(group)
        dropQueued(player, group)
        if applied[group] ~= unwanted then
            for i, fullType in ipairs(list) do
                local change = { player = player, group = group, fullType = fullType,
                                 unwanted = unwanted, isLast = i == #list }
                if isClient() then
                    table.insert(queue, change)
                else
                    applyChange(change)
                end
            end
        end
    end
end

local function sendQueued()
    if #queue == 0 then
        return
    end
    local now = getTimestampMs()
    if now - lastSent >= MP_INTERVAL_MS then
        lastSent = now
        applyChange(table.remove(queue, 1))
    end
end

function options:apply()
    for i = 0, getNumActivePlayers() - 1 do
        local player = getSpecificPlayer(i)
        if player then
            syncGroups(player)
        end
    end
end

local function onCreatePlayer(playerNum, player)
    syncGroups(player)
end

-- ---------- Loot window ----------

-- Per character; unwanted items are hidden until the player presses Show unwanted.
local function isShowingUnwanted(player)
    return player:getModData().ItemMergeShowUnwanted == true
end

-- Only loot windows: what the character already carries stays visible.
local vanillaRefreshContainer = ISInventoryPane.refreshContainer
function ISInventoryPane:refreshContainer()
    vanillaRefreshContainer(self)
    if self.inventoryPage == nil or self.inventoryPage.onCharacter then
        return
    end
    local player = getSpecificPlayer(self.player)
    if isShowingUnwanted(player) then
        return
    end
    local removedAny = false
    for i = #self.itemslist, 1, -1 do
        if self.itemslist[i].items[1]:isUnwanted(player) then
            table.remove(self.itemslist, i)
            removedAny = true
        end
    end
    if removedAny then
        self:updateScrollbars()
    end
end

local function hasUnwanted(container, player)
    local items = container:getItems()
    for i = 0, items:size() - 1 do
        if items:get(i):isUnwanted(player) then
            return true
        end
    end
    return false
end

-- One button class each for object containers and the floor, which the loot window lists separately.
local function toggleHandler(baseClass, name)
    local Handler = baseClass:derive(name)

    function Handler:shouldBeVisible()
        return isShowingUnwanted(self.playerObj) or hasUnwanted(self.container, self.playerObj)
    end

    function Handler:getControl()
        local title = isShowingUnwanted(self.playerObj) and "Hide unwanted" or "Show unwanted"
        return self:getButtonControl(title)
    end

    function Handler:perform()
        self.playerObj:getModData().ItemMergeShowUnwanted = not isShowingUnwanted(self.playerObj)
        self.lootWindow:refreshBackpacks()
    end

    function Handler:new()
        return baseClass.new(self)
    end

    return Handler
end

ISLootWindowContainerControls.AddHandler(
    toggleHandler(ISLootWindowObjectControlHandler, "ItemMergeShowUnwanted"))
ISLootWindowContainerControls.AddFloorHandler(
    toggleHandler(ISLootWindowFloorControlHandler, "ItemMergeFloorShowUnwanted"))

Events.OnCreatePlayer.Add(onCreatePlayer)
Events.OnTick.Add(sendQueued)
