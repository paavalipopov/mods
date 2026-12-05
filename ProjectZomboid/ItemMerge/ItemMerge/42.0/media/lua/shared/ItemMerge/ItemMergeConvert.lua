-- Turns old copies of merged-away items into their kept item.
require "ItemMerge/ItemMergeData"

-- Mod data key holding the original item type, so an unmerge pass can restore it.
ItemMerge.MERGED_FROM = "ItemMergeFrom"

-- The data comes from one game build; a later one may drop a kept type.
local keptExists = {}

local function exists(fullType)
    if keptExists[fullType] == nil then
        keptExists[fullType] = getScriptManager():FindItem(fullType) ~= nil
    end
    return keptExists[fullType]
end

-- Worn, held and belt items keep their type until the character puts them away.
local function isInUse(item, owner)
    return owner ~= nil and (item:isEquipped() or owner:isAttachedItem(item))
end

-- The kept type this item would turn into now, or nil.
-- Food is left alone: a half-eaten or aged meal would come back fresh.
function ItemMerge.convertsTo(item, owner)
    local kept = ItemMerge.Merge[item:getFullType()]
    if kept == nil or instanceof(item, "Food") or isInUse(item, owner) or not exists(kept) then
        return nil
    end
    return kept
end

-- Whether a container, or a bag inside it, holds something convertsTo would change.
function ItemMerge.hasConvertible(container, owner)
    local items = container:getItems()
    for i = 0, items:size() - 1 do
        local item = items:get(i)
        if ItemMerge.convertsTo(item, owner) then
            return true
        end
        if item:IsInventoryContainer() and ItemMerge.hasConvertible(item:getItemContainer(), owner) then
            return true
        end
    end
    return false
end

local function copyClothing(old, new)
    local visual, newVisual = old:getVisual(), new:getVisual()
    newVisual:copyDirt(visual)
    newVisual:copyBlood(visual)
    newVisual:copyHoles(visual)
    newVisual:copyPatches(visual)
    old:copyPatchesTo(new)
    new:setWetness(old:getWetness())
    new:synchWithVisual()
end

local function copyState(old, new)
    new:setCondition(old:getCondition())
    new:setFavorite(old:isFavorite())
    new:copyBloodLevelFrom(old)
    if old:hasModData() then
        new:copyModData(old:getModData())
    end
    if old:hasSharpness() and new:hasSharpness() then
        new:setSharpnessFrom(old)
    end
    if old:hasHeadCondition() and new:hasHeadCondition() then
        new:setHeadCondition(old:getHeadCondition())
    end
    if old:IsDrainable() and new:IsDrainable() then
        new:setUsedDelta(old:getCurrentUsesFloat())
    end
    if old:getFluidContainer() and new:getFluidContainer() then
        new:getFluidContainer():copyFluidsFrom(old:getFluidContainer())
    end
    if old:IsInventoryContainer() and new:IsInventoryContainer() then
        new:getItemContainer():takeItemsFrom(old:getItemContainer())
    end
    if old:IsClothing() and new:IsClothing() then
        copyClothing(old, new)
    end
    new:getModData()[ItemMerge.MERGED_FROM] = old:getFullType()
end

-- Converts merged-away items in a container and in the bags inside it; returns how many.
-- owner: the character carrying the container, whose worn and held items are left alone.
-- sync: tell clients about the change (multiplayer, for containers they already have).
function ItemMerge.convertContainer(container, owner, sync)
    local items = container:getItems()
    local converted = 0
    -- Backwards, so removing an item keeps the indexes still to visit.
    for i = items:size() - 1, 0, -1 do
        local item = items:get(i)
        if item:IsInventoryContainer() then
            converted = converted + ItemMerge.convertContainer(item:getItemContainer(), owner, sync)
        end
        local kept = ItemMerge.convertsTo(item, owner)
        local new = kept and instanceItem(kept)
        if new then
            copyState(item, new)
            container:Remove(item)
            container:AddItem(new)
            if sync then
                sendRemoveItemFromContainer(container, item)
                sendAddItemToContainer(container, new)
            end
            converted = converted + 1
        end
    end
    return converted
end
