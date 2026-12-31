-- In the main menu of a game started with debug mode (KhruschTest.bat does that): makes a new Apocalypse world of the
-- block and goes in, without the menus. The character starts at PLACE. When "Click to Start" appears, it still takes
-- a click, which nothing but a mouse can give.
local PLACE = { posX = 1034, posY = 794, posZ = 4 }      -- in the box: a square of spawnpoints*.lua
Events.OnGameStart.Add(function() LAB.safe(true) LAB.say("SAFE") LAB.where() end)

local main, worlds, found = MainScreen.instance, WorldSelect.instance, nil
if not main or main.inGame then LAB.say("failed: this is not the main menu") return end
ActiveMods.getById("currentGame"):copyFrom(ActiveMods.getById("default"))
main.createWorld = true
getWorld():setGameMode(GameMode.APOCALYPSE)
main:setDefaultSandboxVars()
main:setSandboxPreset(main.sandOptions:getSandboxPreset("Apocalypse"))
getWorld():setPreset("Apocalypse")
getWorld():setMap("DEFAULT")
worlds:hasChoices()
worlds:fillList()
for _, it in ipairs(worlds.listbox.items) do
    local dirs = it.item.mapDirs
    for j = 0, dirs:size() - 1 do
        if dirs:get(j) == "ProjectKhrusch" then found = it.item.world end
    end
end
if not found then LAB.say("failed: the map is not there") return end
worlds.mapGroups:setWorld(found - 1)
worlds:saveGenParams()
MapSpawnSelect.instance.selectedRegion = { name = "lab", points = { unemployed = { PLACE } } }

local name = "lab-" .. getTimestamp()
getWorld():setWorld(name)
createWorld(name)
LAB.say("over: a new world, " .. name)
GameWindow.doRenderEvent(false)
if DebugScenarios.instance then DebugScenarios.instance:setVisible(false) end   -- or it takes that click for a scenario
forceChangeState(LoadingQueueState.new())
