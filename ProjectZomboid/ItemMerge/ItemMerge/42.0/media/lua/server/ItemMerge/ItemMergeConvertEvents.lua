-- When old copies of merged-away items are converted in the world: as loot spawns and as
-- map areas load. What players carry is converted when their client asks (multiplayer)
-- or directly by the client code (single player); see client/ItemMerge/ItemMergeCarried.lua.
require "ItemMerge/ItemMergeConvert"
require "ItemMerge/ItemMergeSettings"

-- In multiplayer only the server changes items; clients receive the result.
local function mayConvert()
    return not isClient() and ItemMerge.isOn("MergeVariants")
end

-- For a bag rolled inside a container the game passes the bag's loot table, not a container.
-- That bag is converted with the container it lands in, whose event comes after it is filled.
-- Corpses are left alone. A corpse's container already holds what the body wears and
-- carries, and in multiplayer nearby clients have those items before its loot rolls, so
-- swapping them here would leave clients with both copies. Its loot and attached weapons
-- already spawn as kept items (ItemMergeLoot.lua); its clothes, which the game ties to their
-- own item types, convert once a player carries them.
local function onFillContainer(roomType, containerType, container)
    if mayConvert() and instanceof(container, "ItemContainer") and not container:isCorpse() then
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

-- A client asks once its character carries old copies and is not busy.
local MIN_REQUEST_GAP_MS = 1000
local lastRequest = {}

local function onClientCommand(module, command, player, args)
    if module ~= "ItemMerge" or command ~= "convertCarried" or not isServer() or not mayConvert() then
        return
    end
    local id = player:getOnlineID()
    local now = getTimestampMs()
    if lastRequest[id] and now - lastRequest[id] < MIN_REQUEST_GAP_MS then
        return
    end
    lastRequest[id] = now
    ItemMerge.convertContainer(player:getInventory(), player, true)
end

Events.OnFillContainer.Add(onFillContainer)
Events.LoadGridsquare.Add(onLoadGridsquare)
Events.OnClientCommand.Add(onClientCommand)
