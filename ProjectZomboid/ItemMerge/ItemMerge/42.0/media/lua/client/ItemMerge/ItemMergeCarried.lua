-- Converts what each local player carries shortly after old copies of merged-away items
-- arrive (looted, picked up, handed over), once the player is idle: a queued wear, equip or
-- read action keeps the item it was given, and nothing changes under an open menu or a drag.
-- Single player converts here; in multiplayer the server does it on request.
require "ItemMerge/ItemMergeConvert"
require "ItemMerge/ItemMergeSettings"
require "TimedActions/ISTimedActionQueue"

local CHECK_EVERY_MS = 1000
-- Multiplayer: how long to wait for the server before asking again. The wait doubles while
-- the server leaves the items as they are (it may see them as worn), up to the maximum.
local FIRST_RETRY_MS = 5000
local MAX_RETRY_MS = 60000

local lastCheck = 0
local asked = {}  -- [playerNum] = { at = time of the last request, gap = wait before the next }

local function isBusy(player, playerNum)
    if ISTimedActionQueue.isPlayerDoingAction(player) then
        return true
    end
    local queue = ISTimedActionQueue.queues[player]
    if queue and #queue.queue > 0 then
        return true
    end
    if ISMouseDrag and ISMouseDrag.dragging ~= nil then
        return true
    end
    local menu = getPlayerContextMenu(playerNum)
    return menu ~= nil and menu:isAnyVisible()
end

local function askServer(player, playerNum, now)
    local state = asked[playerNum]
    if state and now - state.at < state.gap then
        return
    end
    local gap = state and math.min(state.gap * 2, MAX_RETRY_MS) or FIRST_RETRY_MS
    asked[playerNum] = { at = now, gap = gap }
    sendClientCommand(player, "ItemMerge", "convertCarried", {})
end

local function check()
    local now = getTimestampMs()
    if now - lastCheck < CHECK_EVERY_MS or not ItemMerge.isOn("MergeVariants") then
        return
    end
    lastCheck = now
    for playerNum = 0, getNumActivePlayers() - 1 do
        local player = getSpecificPlayer(playerNum)
        if player and not player:isDead() then
            if not ItemMerge.hasConvertible(player:getInventory(), player) then
                asked[playerNum] = nil
            elseif not isBusy(player, playerNum) then
                if isClient() then
                    askServer(player, playerNum, now)
                elseif ItemMerge.convertContainer(player:getInventory(), player, false) > 0 then
                    ISInventoryPage.renderDirty = true
                end
            end
        end
    end
end

Events.OnTick.Add(check)
