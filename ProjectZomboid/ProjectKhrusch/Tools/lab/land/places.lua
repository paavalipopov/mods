-- Goes to LAB.stops one after the other, switches lights on and takes pictures: { name, x, y, z }
LAB.safe(true)
LAB.hide()
getGameTime():setTimeOfDay(12)
local function stop(i)
    local s = LAB.stops[i]
    if not s then LAB.say("over") return end
    if ProjectKhruschPrintAround then ProjectKhruschPrintAround(s[2], s[3]) end
    LAB.go(s[2], s[3], s[4])
    LAB.after(LAB.wait or 3200, function()
        local n = LAB.lights(26)
        LAB.after(1500, function()
            local sq = getPlayer():getCurrentSquare()
            LAB.say(s[1] .. ": at " .. tostring(sq and sq:getX()) .. "," .. tostring(sq and sq:getY()) .. "," .. tostring(sq and sq:getZ()) .. " in " .. tostring(sq and sq:getRoom() and sq:getRoom():getName()) .. ", lamps switched on " .. n)
            LAB.shot("e_" .. s[1])
            LAB.after(700, function() stop(i + 1) end)
        end)
    end)
end
stop(1)
