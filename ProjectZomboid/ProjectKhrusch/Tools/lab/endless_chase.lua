-- After endless.lua: six zombies behind a player who walks across the line where one stretch ends and the next begins
-- (x = 896). Says every five seconds where they are and who is after him.
LAB.guard = nil
local say = LAB.say
local START, Y, Z, SPEED, SECONDS = 880, 199, 3, 1.1, 45
LAB.clear(60)
LAB.go(START, Y, Z)
LAB.after(5000, function()
    LAB.clear(60)
    local p = getPlayer()
    local group = {}
    for i = 1, 6 do
        local list = addZombiesInOutfit(START - 6 - i, Y + (i % 3) - 1, Z, 1, "Generic01", 50)
        for k = 0, list:size() - 1 do group[#group + 1] = list:get(k) end
    end
    say(#group .. " zombies")
    p:setGodMod(true) p:setInvisible(false) p:setGhostMode(false)
    local t0, nextSay = getTimestampMs(), 0
    LAB.eachTick = function()
        local now = getTimestampMs()
        local way = (now - t0) / 1000 * SPEED
        LAB.put(START + way, Y, Z)
        if now > nextSay then
            nextSay = now + 5000
            local out = {}
            for _, z in ipairs(group) do
                out[#out + 1] = string.format("%.0f,%.0f,%d%s", z:getX(), z:getY(), z:getZ(), z:getTarget() and " after him" or (z:isDead() and " dead" or ""))
            end
            say(string.format("player at %.0f: ", p:getX()) .. table.concat(out, "; "))
        end
        if now - t0 > SECONDS * 1000 then
            LAB.eachTick = nil
            LAB.shot("chase")
            LAB.after(1500, function() LAB.safe(true) LAB.guard = nil say("over") end)
        end
    end
end)
