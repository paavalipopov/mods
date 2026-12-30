-- ProjectKhrusch: doors of prison cells.
--
-- Vanilla locks every barred door. Here most of the cells are unlocked and some stand open: whoever ran the
-- place let people out in the end, but not everybody. The keys that zombies of the block carry open the
-- others.

if isClient() then return end

local UNLOCKED, OPEN = 65, 30       -- percent of the cells
local DOORS = { "location_community_police_01_4", "location_community_police_01_5" }

local function unlock(door)
    local dice = ZombRand(100)
    if not instanceof(door, "IsoDoor") then return end
    if ProjectKhruschBox then           -- a printed door doesn't know its building yet (ProjectKhrusch_Printer.lua)
        local sq = door:getSquare()
        local room = getWorld():getMetaGrid():getRoomAt(sq:getX(), sq:getY(), sq:getZ())
        if room then door:setKeyId(room:getBuilding():getKeyId()) end
    end
    if dice >= UNLOCKED then return end
    local ok, err = pcall(function()
        door:setLocked(false)
        door:setLockedByKey(false)
        if dice < OPEN and not door:IsOpen() then
            door:ToggleDoorSilent()
        end
    end)
    if not ok then
        print("ProjectKhrusch: a cell stays locked: " .. tostring(err))
    end
end

MapObjects.OnNewWithSprite(DOORS, unlock, 5)
