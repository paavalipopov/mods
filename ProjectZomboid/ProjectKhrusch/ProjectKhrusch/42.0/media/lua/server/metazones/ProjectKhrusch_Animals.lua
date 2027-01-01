-- ProjectKhrusch: no paths for deer and rabbits through the block that never ends.
--
-- When the first piece of a cell loads, the game lays such paths through all of it and looks for trees in the map
-- files. For the cells of the block there are none, and the world would end. The game reads this table once, right
-- after the Lua files, so this file has to come after vanilla's AnimalsPathConfig.lua.
--
-- That early, getMap() is right for a new world only. Before a saved world it still names the map of the world before,
-- or none if the game has just been started. But the save knows its map.

local function mapName()
    local world = getWorld()
    if not world then return nil end
    local found, info = pcall(getSaveInfo, world:getWorld())
    return found and info and info.mapName or world:getMap()
end

if ProjectKhruschBox and string.find(tostring(mapName()), "ProjectKhrusch", 1, true) then
    animals_path_config = {}
    print("ProjectKhrusch: no paths for deer and rabbits")
end
