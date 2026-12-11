-- What spawns in place of a merged-away or clutter item. The lists the game picks spawns from
-- are rewritten with it as the world loads: loot, zombies' attached weapons and story clutter
-- (server/ItemMerge/ItemMergeLoot.lua) and foraging (below). Items spawned from those lists
-- are the kept ones from the start, so nothing has to be converted later.
require "ItemMerge/ItemMergeSettings"

local function toSet(list)
    local set = {}
    for _, fullType in ipairs(list) do
        set[fullType] = true
    end
    return set
end

local removed = toSet(ItemMerge.Removed)
local spawnAsIs = toSet(ItemMerge.SpawnAsIs)

-- The full type to spawn in place of fullType: its kept item, itself, or nil for nothing.
-- A later game build may drop a kept type; its merged-away items then spawn as themselves.
function ItemMerge.spawnType(fullType)
    if removed[fullType] and ItemMerge.isOn("RemoveClutter") then
        return nil
    end
    local kept = ItemMerge.Merge[fullType]
    if kept and not spawnAsIs[fullType] and ItemMerge.isOn("MergeVariants")
            and getScriptManager():FindItem(kept) then
        return kept
    end
    return fullType
end

-- Foraging picks items by their definitions, keyed by full type; the game builds its foraging
-- tables from them right after this event. A merged-away item's definition passes to its kept
-- item, unless the kept item has one of its own.
local function rewriteForaging(system)
    local defs = system.itemDefs
    local changes = {}
    for fullType in pairs(defs) do
        local spawn = ItemMerge.spawnType(fullType)
        if spawn ~= fullType then
            table.insert(changes, { from = fullType, to = spawn })
        end
    end
    for _, change in ipairs(changes) do
        local def = defs[change.from]
        defs[change.from] = nil
        if change.to and not defs[change.to] then
            def.type = change.to
            defs[change.to] = def
        end
    end
end

Events.onAddForageDefs.Add(rewriteForaging)
