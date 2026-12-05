-- Per-player hiding: each group can be shown again in Mod Options; Always stays hidden.
-- Hidden items are left out of inventory lists and marked unwanted, so Loot all skips them.
require "ISUI/ISInventoryPane"
require "ItemMerge/ItemMergeData"

local SWITCHES = {
    { group = "Jewelry", label = "Show jewelry and gems", tooltip = "Rings, necklaces, earrings and loose gems; smelt them for gold, silver and gems." },
    { group = "Cosmetics", label = "Show cosmetics", tooltip = "Makeup, hair dye, gel and spray." },
    { group = "Novelty", label = "Show novelty clothing", tooltip = "Costumes, joke hats, cosmetic glasses and branded novelty wear." },
    { group = "Keepsakes", label = "Show keepsakes", tooltip = "Photos, cards, toys, dice, ornaments and specimen jars." },
}

local options = PZAPI.ModOptions:create("ItemMerge", "Item Merge and Hide")
for _, switch in ipairs(SWITCHES) do
    options:addTickBox("Show" .. switch.group, switch.label, false, switch.tooltip)
end
-- Saved values are otherwise read only when the Options screen is built.
PZAPI.ModOptions:load()

local function isGroupHidden(group)
    local option = options:getOption("Show" .. group)
    return not (option and option:getValue())
end

local hidden = {}

local function rebuildHidden()
    hidden = {}
    for group, list in pairs(ItemMerge.HideGroups) do
        if isGroupHidden(group) then
            for _, fullType in ipairs(list) do
                hidden[fullType] = true
            end
        end
    end
end

-- Unwanted is set per item type, so only groups whose state changed are touched;
-- the player's own Unwanted choices for other items stay as they are.
local function applyUnwanted(player)
    local applied = player:getModData().ItemMergeHidden or {}
    for group, list in pairs(ItemMerge.HideGroups) do
        local isHidden = isGroupHidden(group)
        if applied[group] ~= isHidden then
            for _, fullType in ipairs(list) do
                -- Data comes from 42.21 scripts; skip types a later build removed.
                local item = instanceItem(fullType)
                if item then
                    item:setUnwanted(player, isHidden)
                end
            end
            applied[group] = isHidden
        end
    end
    player:getModData().ItemMergeHidden = applied
end

local function refreshLocalPlayers()
    for i = 0, getNumActivePlayers() - 1 do
        local player = getSpecificPlayer(i)
        if player then
            applyUnwanted(player)
            getPlayerInventory(i):refreshBackpacks()
            getPlayerLoot(i):refreshBackpacks()
        end
    end
end

function options:apply()
    rebuildHidden()
    refreshLocalPlayers()
end

local function onCreatePlayer(playerNum, player)
    rebuildHidden()
    applyUnwanted(player)
end

local vanillaRefreshContainer = ISInventoryPane.refreshContainer
function ISInventoryPane:refreshContainer()
    vanillaRefreshContainer(self)
    local player = getSpecificPlayer(self.player)
    local removedAny = false
    for i = #self.itemslist, 1, -1 do
        local item = self.itemslist[i].items[1]
        -- Worn and held items stay visible so they can be taken off.
        if hidden[item:getFullType()] and not item:isEquipped() and not player:isAttachedItem(item) then
            table.remove(self.itemslist, i)
            removedAny = true
        end
    end
    if removedAny then
        self:updateScrollbars()
    end
end

Events.OnCreatePlayer.Add(onCreatePlayer)
