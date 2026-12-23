-- Spawn lists the server picks from: merged-away items spawn as their kept item, clutter stops
-- spawning (ItemMerge.spawnType, shared/ItemMerge/ItemMergeSpawn.lua). Covers the loot tables,
-- zombies' attached weapons and story clutter, rewritten as the world loads.
require "ItemMerge/ItemMergeSpawn"

local LOOT_TABLES = { "Distributions", "SuburbsDistributions", "ProceduralDistributions",
                      "VehicleDistributions", "ClutterTables", "BagsAndContainers" }

-- Lists name items with or without the "Base." prefix.
local function fullTypeOf(name)
    if string.find(name, ".", 1, true) then
        return name
    end
    return "Base." .. name
end

-- The name to list in place of name, written the same way, or nil to drop it.
local function spawnName(name)
    local fullType = fullTypeOf(name)
    -- The game reads "RumEmpty", which is no item, as a bottle of Rum with nothing in it.
    if string.sub(name, -5) == "Empty" and not getScriptManager():FindItem(fullType) then
        local bottle = spawnName(string.sub(name, 1, -6))
        return bottle and bottle .. "Empty"
    end
    local spawn = ItemMerge.spawnType(fullType)
    if spawn == nil then
        return nil
    end
    if spawn == fullType then
        return name
    end
    if fullType == name then
        return spawn
    end
    return string.sub(spawn, string.len("Base.") + 1)
end

local function replaceContents(list, values)
    for i = #list, 1, -1 do
        list[i] = nil
    end
    for i, value in ipairs(values) do
        list[i] = value
    end
end

-- A loot list alternates item names and chances: { "Hammer", 4, "Saw", 2 }.
local function isLootList(list)
    return type(list[1]) == "string" and type(list[2]) == "number"
end

local function rewriteLootList(list)
    local rewritten = {}
    for i = 1, #list - 1, 2 do
        local name = spawnName(list[i])
        if name then
            table.insert(rewritten, name)
            table.insert(rewritten, list[i + 1])
        end
    end
    replaceContents(list, rewritten)
end

-- Tables are shared between rooms, so each is rewritten once.
local function walk(t, seen)
    if seen[t] then
        return
    end
    seen[t] = true
    if isLootList(t) then
        rewriteLootList(t)
    end
    for _, value in pairs(t) do
        if type(value) == "table" then
            walk(value, seen)
        end
    end
end

-- A plain list of item names, as attached weapons and story clutter use. The game picks one
-- entry at random, so a list that would end up empty is left as it is.
local function rewriteNameList(list)
    local rewritten = {}
    for _, name in ipairs(list) do
        if type(name) ~= "string" then
            return
        end
        local spawn = spawnName(name)
        if spawn then
            table.insert(rewritten, spawn)
        end
    end
    if #rewritten > 0 then
        replaceContents(list, rewritten)
    end
end

-- The game reads these the first time a zombie gets an attached weapon or bag. ensureItem
-- stays as it is: it names clothing the zombie must wear, and zombie clothing keeps its types.
local function rewriteAttachedWeapons()
    if type(AttachedWeaponDefinitions) ~= "table" then
        return
    end
    for _, def in pairs(AttachedWeaponDefinitions) do
        if type(def) == "table" and type(def.weapons) == "table" then
            rewriteNameList(def.weapons)
        end
    end
end

-- The game copies these lists into its own as the server's Lua loads; StoryClutter.Init
-- clears that copy and makes it again.
local function rewriteStoryClutter()
    if type(StoryClutter) ~= "table" then
        return
    end
    for _, list in pairs(StoryClutter) do
        if type(list) == "table" then
            rewriteNameList(list)
        end
    end
    if StoryClutter.Init then
        StoryClutter.Init()
    end
end

local function rewriteSpawnLists()
    if not (ItemMerge.isOn("MergeVariants") or ItemMerge.isOn("RemoveClutter")) then
        return
    end
    local seen = {}
    for _, name in ipairs(LOOT_TABLES) do
        if type(_G[name]) == "table" then
            walk(_G[name], seen)
        end
    end
    rewriteAttachedWeapons()
    rewriteStoryClutter()
end

Events.OnPostDistributionMerge.Add(rewriteSpawnLists)
