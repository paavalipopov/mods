-- In the main menu: goes on with the latest world
Events.OnGameStart.Add(function() LAB.safe(true) LAB.say("SAFE") LAB.where() end)
local save = getLatestSave()
LAB.say("over: the latest world, " .. tostring(save[1]) .. ", " .. tostring(save[2]))
if DebugScenarios.instance then DebugScenarios.instance:setVisible(false) end
MainScreen.continueLatestSave(save[2], save[1])
