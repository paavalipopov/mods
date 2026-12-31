-- How long the game's own lists are
local c, out = getCell(), {}
for _, name in ipairs({ "getRoomList", "getBuildingList", "getLamppostPositions", "getObjectList", "getObjectListForLua", "getProcessIsoObjects",
        "getProcessIsoObjectRemove", "getProcessItems", "getProcessItemsRemove", "getProcessWorldItems", "getStaticUpdaterObjectList", "getZombieList",
        "getPushableObjectList", "getWindowList", "getAddList", "getRemoveList", "getZoneStack", "getHeatSources", "getVehicles", "getSurvivorList", "getStackedList" }) do
    local ok, n = pcall(function() local l = c[name](c) return l:size() end)
    out[#out + 1] = name .. " " .. (ok and tostring(n) or "-")
end
LAB.say(table.concat(out, ", "))
local g = getWorld():getMetaGrid()
LAB.say("buildings " .. g:getBuildings():size())
local rooms = c:getRoomList()
local sq, empty = 0, 0
for i = 0, rooms:size() - 1 do
    local r = rooms:get(i)
    local k = r:getSquares() and r:getSquares():size() or 0
    sq = sq + k
    if k == 0 then empty = empty + 1 end
end
LAB.say(rooms:size() .. " rooms hold " .. sq .. " squares, " .. empty .. " none")
local m = 0
for _ in pairs(ModData.getOrCreate("ProjectKhrusch_IndoorZombies").rooms) do m = m + 1 end
LAB.say("modules with waiting zombies " .. m)
LAB.say("over")
