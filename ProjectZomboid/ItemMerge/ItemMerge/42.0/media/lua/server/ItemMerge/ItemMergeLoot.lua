-- Loot tables: merged-away items spawn as their kept item, clutter stops spawning.
-- Both follow the sandbox page, read when the world loads its loot tables.
require "ItemMerge/ItemMergeSettings"

local LOOT_TABLES = { "Distributions", "SuburbsDistributions", "ProceduralDistributions",
                      "VehicleDistributions", "ClutterTables", "BagsAndContainers" }

local function toSet(list)
    local set = {}
    for _, fullType in ipairs(list) do
        set[fullType] = true
    end
    return set
end

local removed = toSet(ItemMerge.Removed)
local spawnAsIs = toSet(ItemMerge.SpawnAsIs)

-- Loot lists name items with or without the "Base." prefix.
local function fullTypeOf(name)
    if string.find(name, ".", 1, true) then
        return name
    end
    return "Base." .. name
end

local mergeOn, clutterOn = true, true

local function lootName(name)
    local fullType = fullTypeOf(name)
    if clutterOn and removed[fullType] then
        return nil
    end
    local kept = mergeOn and ItemMerge.Merge[fullType]
    if not kept or spawnAsIs[fullType] then
        return name
    end
    if fullType == name then
        return kept
    end
    return string.sub(kept, string.len("Base.") + 1)
end

-- A loot list alternates item names and chances: { "Hammer", 4, "Saw", 2 }.
local function isLootList(list)
    return type(list[1]) == "string" and type(list[2]) == "number"
end

local function rewriteList(list)
    local rewritten = {}
    for i = 1, #list - 1, 2 do
        local name = lootName(list[i])
        if name then
            table.insert(rewritten, name)
            table.insert(rewritten, list[i + 1])
        end
    end
    for i = #list, 1, -1 do
        list[i] = nil
    end
    for i, value in ipairs(rewritten) do
        list[i] = value
    end
end

-- Tables are shared between rooms, so each is rewritten once.
local function walk(t, seen)
    if seen[t] then
        return
    end
    seen[t] = true
    if isLootList(t) then
        rewriteList(t)
    end
    for _, value in pairs(t) do
        if type(value) == "table" then
            walk(value, seen)
        end
    end
end

local function rewriteLoot()
    mergeOn, clutterOn = ItemMerge.isOn("MergeVariants"), ItemMerge.isOn("RemoveClutter")
    if not (mergeOn or clutterOn) then
        return
    end
    local seen = {}
    for _, name in ipairs(LOOT_TABLES) do
        if type(_G[name]) == "table" then
            walk(_G[name], seen)
        end
    end
end

Events.OnPostDistributionMerge.Add(rewriteLoot)
