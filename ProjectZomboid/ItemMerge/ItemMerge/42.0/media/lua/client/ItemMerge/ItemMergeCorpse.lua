-- Multiplayer: the server converts a corpse's old items as its loot rolls and sends the swaps
-- here (server/ItemMerge/ItemMergeConvertEvents.lua). This client still has the old copies,
-- which the server no longer does: left alone they would show twice and could not be taken.
-- So once the kept items arrive, the body is dressed in them and the old copies go.
require "ItemMerge/ItemMergeConvert"

-- The kept items come in the game's own packet, which can land after the swaps. Past this
-- wait the old copies go anyway.
local WAIT_MS = 10000

local pending = {}

local function findCorpseContainer(square, swaps)
    local objects = square:getStaticMovingObjects()
    for i = 0, objects:size() - 1 do
        local body = objects:get(i)
        local container = instanceof(body, "IsoDeadBody") and body:getContainer()
        if container then
            for _, swap in ipairs(swaps) do
                if container:containsID(swap.old) or container:containsID(swap.new) then
                    return container
                end
            end
        end
    end
end

-- Applies what it can; returns true once nothing is left to do for this corpse.
local function apply(entry, now)
    local square = getCell():getGridSquare(entry.x, entry.y, entry.z)
    if not square then
        return true -- not loaded here: the corpse will arrive as the server has it
    end
    local container = findCorpseContainer(square, entry.swaps)
    if not container then
        return now >= entry.deadline
    end
    local left = {}
    for _, swap in ipairs(entry.swaps) do
        local old = container:getItemWithID(swap.old)
        local new = container:getItemWithID(swap.new)
        if old and (new or now >= entry.deadline) then
            ItemMerge.retireItem(container, old, new)
            ISInventoryPage.renderDirty = true
        elseif old then
            table.insert(left, swap)
        end
    end
    entry.swaps = left
    return #left == 0
end

local function onServerCommand(module, command, args)
    if module ~= "ItemMerge" or command ~= "corpseSwaps" then
        return
    end
    local now = getTimestampMs()
    local entry = { x = args.x, y = args.y, z = args.z, swaps = {}, deadline = now + WAIT_MS }
    for _, swap in pairs(args.swaps) do
        table.insert(entry.swaps, { old = swap.old, new = swap.new })
    end
    if not apply(entry, now) then
        table.insert(pending, entry)
    end
end

local function onTick()
    if #pending == 0 then
        return
    end
    local now = getTimestampMs()
    for i = #pending, 1, -1 do
        if apply(pending[i], now) then
            table.remove(pending, i)
        end
    end
end

Events.OnServerCommand.Add(onServerCommand)
Events.OnTick.Add(onTick)
