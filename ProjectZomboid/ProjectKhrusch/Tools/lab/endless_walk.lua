-- After endless.lua: walks 300 squares east from where the player stands, at 5 squares a second, and says how long the
-- frames took. LAB.len changes the distance.
LAB.guard = nil
local X, Y, Z, LEN, SPEED = math.floor(getPlayer():getX()), 199, 3, LAB.len or 300, 5
LAB.stream.worst = 0
local t0, last, all, worst = getTimestampMs(), getTimestampMs(), {}, {}
LAB.eachTick = function()
    local now = getTimestampMs()
    local ms = now - last
    last = now
    local way = (now - t0) / 1000 * SPEED
    all[#all + 1] = ms
    local seg = math.floor(way / 16) + 1
    worst[seg] = math.max(worst[seg] or 0, ms)
    if way < LEN then
        local at = (X + way) % 64
        LAB.put(X + way, at > 4 and at < 11 and Y - 2 or Y, Z)
        return
    end
    LAB.eachTick = nil
    table.sort(all)
    local over = { 0, 0, 0, 0 }
    for _, v in ipairs(all) do for i, lim in ipairs({ 40, 60, 80, 120 }) do if v > lim then over[i] = over[i] + 1 end end end
    LAB.say(string.format("%d frames, median %d, worst %d, over 40/60/80/120: %d %d %d %d", #all, all[math.floor(#all / 2)], all[#all], over[1], over[2], over[3], over[4]))
    LAB.say("   worst per 16 squares: " .. table.concat(worst, " "))
    LAB.where()
    local sq = getPlayer():getCurrentSquare()
    LAB.say("floor " .. tostring(sq and sq:getFloor() and sq:getFloor():getSprite():getName()) .. ", room " .. tostring(sq and sq:getRoom() and sq:getRoom():getName()))
    LAB.say(LAB.streamed())
    LAB.shot("q2")
    LAB.after(1500, function() LAB.say("over") end)
end
