-- Pictures of places, Zomboid/Screenshots/khrusch_<name>.png, with the lamps on. Put in what you want to see:
-- { name, x, y, level, and which way to look }
local PLACES = {
    { "hall", 1032, 1227, 1 },                          -- a stair hall beside a police station
    { "police_1", 1031, 1234, 1 }, { "police_2", 1031, 1277, 1 },
    { "defense", 1031, 1255, 2 }, { "cells", 1031, 1255, 4 },
    { "roof", 1031, 1228, 6 }, { "entrance", 1097, 2194, 0 },
}
LAB.safe(true)
getGameTime():setTimeOfDay(13)
LAB.hide()
LAB.zoom(1.5)
local k = 0
local function next()
    k = k + 1
    local place = PLACES[k]
    if not place then LAB.say("over") return end
    LAB.go(place[2], place[3], place[4])
    LAB.after(4500, function()
        LAB.lights(14)
        if place[5] then getPlayer():setDir(IsoDirections[place[5]]) end
    end)
    LAB.after(7000, function() LAB.shot(place[1]) LAB.where() end)
    LAB.after(8500, next)
end
next()
