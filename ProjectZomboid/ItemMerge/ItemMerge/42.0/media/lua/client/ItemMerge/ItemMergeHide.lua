-- Two separate ways to leave items out of loot windows, each with its own button there:
--   filtered: the groups below, switched per player in Mod Options (all on by default);
--   unwanted: the game's own mark (right-click > Set Unwanted), which stays the player's own.
-- An item shows only while each mark it carries is shown, and Loot all skips what is hidden.
-- What the character carries always shows. Nothing here changes items, so clients may differ.
require "ISUI/ISInventoryPane"
require "ISUI/LootWindow/ISLootWindowContainerControls"
require "ISUI/LootWindow/ISLootWindowObjectControlHandler"
require "ISUI/LootWindow/ISLootWindowFloorControlHandler"
require "ISUI/LootWindow/Handlers/TakeAll"
require "ISUI/LootWindow/Handlers/FloorTakeAll"
require "ItemMerge/ItemMergeData"

local GROUPS = {
    { key = "Jewelry", label = "Hide jewelry and gems", tooltip = "Rings, necklaces, earrings and loose gems; scrap them for silver and gems." },
    { key = "Underwear", label = "Hide underwear", tooltip = "Bras, underpants, boxers, briefs, corsets, stockings, tights, garters and swimwear." },
    { key = "Cosmetics", label = "Hide cosmetics", tooltip = "Makeup, hair dye, gel, spray, perfume and mirrors." },
    { key = "Novelty", label = "Hide novelty clothing", tooltip = "Costumes, joke hats, cosmetic glasses, ties, aprons, work hats and other clothes with no effect." },
    { key = "Keepsakes", label = "Hide keepsakes", tooltip = "Photos, cards, wallets, toys, balls, dice, ornaments, trophies, decorations and specimen jars." },
    { key = "Clutter", label = "Hide clutter", tooltip = "Receipts, razors, business cards, ID cards and other items with no use." },
}

local options = PZAPI.ModOptions:create("ItemMerge", "Item Merge and Hide")
for _, group in ipairs(GROUPS) do
    options:addTickBox("Hide" .. group.key, group.label, true, group.tooltip)
end
-- Saved values are otherwise read only when the Options screen is built.
PZAPI.ModOptions:load()

-- ---------- Marks ----------

-- Full types left out of loot windows, from the groups switched on.
local filtered = {}

local function rebuildFilter()
    filtered = {}
    for _, group in ipairs(GROUPS) do
        local option = options:getOption("Hide" .. group.key)
        if option and option:getValue() then
            for _, fullType in ipairs(ItemMerge.Filters[group.key]) do
                filtered[fullType] = true
            end
        end
    end
end

-- What each local player shows right now, toggled by the loot window buttons.
-- Both start hidden in every session.
local shown = {}

local function isShown(playerNum, mark)
    return shown[playerNum] ~= nil and shown[playerNum][mark] == true
end

local function isFilteredOut(item, playerNum)
    return filtered[item:getFullType()] == true and not isShown(playerNum, "filtered")
end

local function isHidden(item, player, playerNum)
    return isFilteredOut(item, playerNum) or (item:isUnwanted(player) and not isShown(playerNum, "unwanted"))
end

local function refreshLootWindows()
    for playerNum = 0, getNumActivePlayers() - 1 do
        local loot = getPlayerLoot(playerNum)
        if loot then
            loot:refreshBackpacks()
        end
    end
end

function options:apply()
    rebuildFilter()
    refreshLootWindows()
end

rebuildFilter()

-- ---------- Loot window list ----------

-- What the shown container holds, worked out once per refresh: the buttons below are
-- checked every frame.
local function summarize(container, player, playerNum)
    local marks = { container = container, filtered = false, unwanted = false, lootable = false }
    local items = container:getItems()
    for i = 0, items:size() - 1 do
        local item = items:get(i)
        local isFiltered = filtered[item:getFullType()] == true
        local isUnwanted = item:isUnwanted(player)
        marks.filtered = marks.filtered or isFiltered
        marks.unwanted = marks.unwanted or isUnwanted
        marks.lootable = marks.lootable or not (isUnwanted or (isFiltered and not isShown(playerNum, "filtered")))
    end
    return marks
end

-- Only loot windows: what the character already carries stays visible.
local vanillaRefreshContainer = ISInventoryPane.refreshContainer
function ISInventoryPane:refreshContainer()
    vanillaRefreshContainer(self)
    if self.inventoryPage == nil or self.inventoryPage.onCharacter then
        return
    end
    local player = getSpecificPlayer(self.player)
    if player == nil then
        return
    end
    self.itemMergeMarks = summarize(self.inventory, player, self.player)
    local removedAny = false
    -- Entries stack items by display name, which different types can share: an entry goes
    -- only when every item in it is hidden.
    for i = #self.itemslist, 1, -1 do
        local allHidden = true
        for _, item in ipairs(self.itemslist[i].items) do
            if not isHidden(item, player, self.player) then
                allHidden = false
                break
            end
        end
        if allHidden then
            table.remove(self.itemslist, i)
            removedAny = true
        end
    end
    if removedAny then
        self:updateScrollbars()
    end
end

-- The summary for a loot window button's container; worked out now if the list has not
-- been refreshed for it yet.
local function marksFor(handler)
    local pane = handler.lootWindow.inventoryPane
    local marks = pane and pane.itemMergeMarks
    if marks == nil or marks.container ~= handler.container then
        marks = summarize(handler.container, handler.playerObj, handler.playerNum)
        if pane then
            pane.itemMergeMarks = marks
        end
    end
    return marks
end

-- ---------- Loot all ----------

-- Vanilla Loot all already skips unwanted items; this leaves hidden filtered ones behind too.
local lootingPlayer = nil

local vanillaLootAll = ISInventoryPane.lootAll
function ISInventoryPane:lootAll()
    lootingPlayer = self.player
    local ok, err = pcall(vanillaLootAll, self)
    lootingPlayer = nil
    if not ok then
        error(err)
    end
end

local vanillaTransferItemsByWeight = ISInventoryPane.transferItemsByWeight
function ISInventoryPane:transferItemsByWeight(items, container)
    if lootingPlayer ~= nil then
        local kept = {}
        for _, item in ipairs(items) do
            if not isFilteredOut(item, lootingPlayer) then
                table.insert(kept, item)
            end
        end
        items = kept
    end
    return vanillaTransferItemsByWeight(self, items, container)
end

-- The Loot all button shows only while it would take something.
for _, handler in ipairs({ ISLootWindowObjectControlHandler_TakeAll, ISLootWindowFloorControlHandler_TakeAll }) do
    local vanillaShouldBeVisible = handler.shouldBeVisible
    handler.shouldBeVisible = function(self)
        return vanillaShouldBeVisible(self) and marksFor(self).lootable
    end
end

-- ---------- Show / Hide buttons ----------

local TITLES = {
    filtered = { show = "Show filtered", hide = "Hide filtered" },
    unwanted = { show = "Show unwanted", hide = "Hide unwanted" },
}

-- One button class per mark for object containers and one for the floor, which the loot
-- window lists separately.
local function toggleHandler(baseClass, name, mark)
    local Handler = baseClass:derive(name)

    function Handler:shouldBeVisible()
        return isShown(self.playerNum, mark) or marksFor(self)[mark]
    end

    function Handler:getControl()
        local titles = TITLES[mark]
        return self:getButtonControl(isShown(self.playerNum, mark) and titles.hide or titles.show)
    end

    function Handler:perform()
        shown[self.playerNum] = shown[self.playerNum] or {}
        shown[self.playerNum][mark] = not isShown(self.playerNum, mark) or nil
        self.lootWindow:refreshBackpacks()
    end

    function Handler:new()
        return baseClass.new(self)
    end

    return Handler
end

for _, mark in ipairs({ "filtered", "unwanted" }) do
    ISLootWindowContainerControls.AddHandler(
        toggleHandler(ISLootWindowObjectControlHandler, "ItemMergeToggle_" .. mark, mark))
    ISLootWindowContainerControls.AddFloorHandler(
        toggleHandler(ISLootWindowFloorControlHandler, "ItemMergeFloorToggle_" .. mark, mark))
end

-- ---------- Leftovers from version 0.1 ----------

-- 0.1 hid the groups with the game's Unwanted mark. In single player, clear the marks it set
-- on a character once. Multiplayer test characters keep them: there the mod data that records
-- them may not reach the server, and clearing on every login would also clear the player's own.
local OLD_GROUPS_KEY, OLD_SHOW_KEY = "ItemMergeUnwanted", "ItemMergeShowUnwanted"

local function onCreatePlayer(playerNum, player)
    local modData = player:getModData()
    local marked = modData[OLD_GROUPS_KEY]
    if isClient() or marked == nil then
        return
    end
    modData[OLD_GROUPS_KEY], modData[OLD_SHOW_KEY] = nil, nil
    for group, wasMarked in pairs(marked) do
        local types = wasMarked and ItemMerge.Filters[group] or {}
        for _, fullType in ipairs(types) do
            local item = instanceItem(fullType)
            if item then
                item:setUnwanted(player, false)
            end
        end
        -- Garter was in Novelty then; it is in Underwear now.
        local garter = wasMarked and group == "Novelty" and instanceItem("Base.Garter")
        if garter then
            garter:setUnwanted(player, false)
        end
    end
end

Events.OnCreatePlayer.Add(onCreatePlayer)
