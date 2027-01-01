-- Days at home, as fast as the game can: who comes near, and does anything break? She stands in her flat, nothing hurts
-- her, and zombies see her as usual. LAB.days: how many. The lines of hordes in console.txt have the gates they try
LAB.safe(true)
LAB.guard = nil
local p, Plan, say = getPlayer(), ProjectKhruschPlan, LAB.say
p:getModData().KhruschTest = { god = true, unseen = false }
local X, Y, Z = p:getX(), p:getY(), p:getZ()
local mx, my = math.floor(X / 64), math.floor(Y / 64)
local DAYS, NEAR = LAB.days or 7, 40
local t0, first, hour, close, frames = getTimestampMs(), Plan.hours(), 0, 0, 0
local most, reached, wasReached = 0, 0, false
say(string.format("days at %d, %d, %d, part %d/%d", X, Y, Z, mx, my))
local function hurry()
    setGameSpeed(4)
    getGameTime():setMultiplier(40)
end
hurry()
LAB.eachTick = function()
    frames = frames + 1
    if frames % 30 == 0 then hurry() end                    -- the game slows down when it thinks that she is in danger
    local hours = Plan.hours() - first
    if frames % 10 == 0 then
        local list, n, at = getCell():getZombieList(), 0, false
        for i = 0, list:size() - 1 do
            local z = list:get(i)
            local d = math.max(math.abs(z:getX() - X), math.abs(z:getY() - Y))
            if d < NEAR and math.abs(z:getZ() - Z) < 0.5 then n = n + 1 end
            at = at or d < 1.5 and math.abs(z:getZ() - Z) < 0.5
        end
        most = math.max(most, n)
        if at and not wasReached then reached = reached + 1 end
        wasReached = at
    end
    if hours >= hour + 12 then
        hour = hour + 12
        say(string.format("day %.1f after %d s: calm %.2f, strange %.2f, most zombies on her floor within %d squares %d, %d times one beside her, %d loaded, hordes %d, growth %.2f",
            hours / 24, (getTimestampMs() - t0) / 1000, Plan.calm(mx, my), Plan.strangeness(mx, my), NEAR, most, reached, getCell():getZombieList():size(),
            #(ModData.getOrCreate("ProjectKhrusch_Hordes").list or {}), ProjectKhruschGrowth()))
        most = 0
    end
    if p:isDead() then LAB.eachTick = nil say("failed: she died on day " .. hours / 24) return end
    if hours < DAYS * 24 then return end
    LAB.eachTick = nil
    setGameSpeed(1)
    getGameTime():setMultiplier(1)
    say("over: " .. DAYS .. " days in " .. math.floor((getTimestampMs() - t0) / 1000) .. " s")
end
