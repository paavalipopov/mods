-- ProjectKhrusch: no paths for deer and rabbits through the block.
--
-- When the first piece of a cell loads, the game lays such paths through all of it and looks for trees in the map
-- files. For the cells of the block that never ends there are none, and the world would end. The game reads this
-- table once, right after the Lua files, so this file has to come after vanilla's AnimalsPathConfig.lua.

print("ProjectKhrusch: the map is " .. tostring(getWorld() and getWorld():getMap()))
if string.find(tostring(getWorld() and getWorld():getMap()), "ProjectKhrusch", 1, true) then
    animals_path_config = {}
end
