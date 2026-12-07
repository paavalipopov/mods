-- When old copies of merged-away items are converted in the world: as loot spawns and as
-- map areas load. What players carry is converted when their client asks (multiplayer)
-- or directly by the client code (single player); see client/ItemMerge/ItemMergeCarried.lua.
require "ItemMerge/ItemMergeConvert"
require "ItemMerge/ItemMergeSettings"

-- In multiplayer only the server changes items; clients receive the result.
local function mayConvert()
    return not isClient() and ItemMerge.isOn("MergeVariants")
end

-- A multiplayer corpse rolls its loot on the server when a player first opens it, and clients
-- already have what the body wears and carries. Right after this event the game sends them
-- every item in the corpse, which brings the kept items; the swaps tell them to dress the body
-- in those and drop their old copies (client/ItemMerge/ItemMergeCorpse.lua).
local function convertCorpse(container)
    local swaps = {}
    ItemMerge.convertContainer(container, nil, false, swaps)
    local body = container:getParent()
    local square = #swaps > 0 and body and body:getSquare()
    if square then
        sendServerCommand("ItemMerge", "corpseSwaps",
            { x = square:getX(), y = square:getY(), z = square:getZ(), swaps = swaps })
    end
end

-- For a bag rolled inside a container the game passes the bag's loot table, not a container.
-- That bag is converted with the container it lands in, whose event comes after it is filled.
local function onFillContainer(roomType, containerType, container)
    if not (mayConvert() and instanceof(container, "ItemContainer")) then
        return
    end
    if isServer() and container:isCorpse() then
        convertCorpse(container)
    else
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
