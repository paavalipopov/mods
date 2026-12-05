-- When old copies of merged-away items are converted: as loot spawns, as map areas
-- load, and every ten in-game minutes for what players carry.
require "ItemMerge/ItemMergeConvert"
require "ItemMerge/ItemMergeSettings"

-- In multiplayer only the server changes items; clients receive the result.
local function mayConvert()
    return not isClient() and ItemMerge.isOn("MergeVariants")
end

local function onFillContainer(roomType, containerType, container)
    if mayConvert() then
        ItemMerge.convertContainer(container, nil, false)
    end
end

-- Containers in a freshly loaded square have not been sent to any client yet.
local function onLoadGridsquare(square)
    if not mayConvert() then
        return
    end
    local objects = square:getObjects()
    for i = 0, objects:size() - 1 do
        local object = objects:get(i)
        for c = 0, object:getContainerCount() - 1 do
            ItemMerge.convertContainer(object:getContainerByIndex(c), nil, false)
        end
    end
end

local function convertPlayers()
    if not mayConvert() then
        return
    end
    if isServer() then
        local players = getOnlinePlayers()
        for i = 0, players:size() - 1 do
            local player = players:get(i)
            ItemMerge.convertContainer(player:getInventory(), player, true)
        end
        return
    end
    for i = 0, getNumActivePlayers() - 1 do
        local player = getSpecificPlayer(i)
        if player then
            ItemMerge.convertContainer(player:getInventory(), player, false)
        end
    end
end

Events.OnFillContainer.Add(onFillContainer)
Events.LoadGridsquare.Add(onLoadGridsquare)
Events.EveryTenMinutes.Add(convertPlayers)
