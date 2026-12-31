-- Moves the character along x or y through the block, as fast as LAB.speed squares a second, and respects the wall
LAB.safe(true)
local DX, DY, LEN, SPEED = LAB.dx or 1, LAB.dy or 0, LAB.len or 200, LAB.speed or 5
local S = ProjectKhruschPrinter
local p = getPlayer()
local Z = LAB.z or math.floor(p:getZ())
-- She begins in the middle of a corridor and goes past the holes in the stair halls: whoever falls into one dies
local mx, my = math.floor(p:getX() / 64) * 64, math.floor(p:getY() / 64) * 64
local x, y = mx + (DX ~= 0 and 30 or 7.9), my + (DX ~= 0 and 7.9 or 30)
if LAB.from then x, y = LAB.from[1] * 64 + (DX ~= 0 and 30 or 7.9), LAB.from[2] * 64 + (DX ~= 0 and 7.9 or 30) end
local function beside(v) v = v % 64 return v > 3.5 and v < 11 and 2.2 or 0 end
ProjectKhruschPrintAround(x, y)
LAB.go(math.floor(x), math.floor(y), Z)
LAB.after(4000, function()
local t0, last, all, worst, held, way = getTimestampMs(), getTimestampMs(), {}, {}, 0, 0
for _, k in ipairs({ "build", "keep", "warm", "write", "open", "plan", "reach", "tick" }) do S[k] = nil end
local broken, sweep = S.broken, 0
-- Nobody may bite her: outside debug mode, no cheat helps against a crowd
local function clear()
    local list, n = getCell():getZombieList(), 0
    for i = list:size() - 1, 0, -1 do
        local z = list:get(i)
        if math.abs(z:getX() - p:getX()) < 16 and math.abs(z:getY() - p:getY()) < 16 then
            z:removeFromWorld()
            z:removeFromSquare()
            n = n + 1
        end
    end
    return n
end
LAB.eachTick = function()
    local now = getTimestampMs()
    if p:isDead() then
        LAB.eachTick = nil
        LAB.say("failed: she died after " .. math.floor(way) .. " squares")
        return
    end
    if now > sweep then
        sweep = now + 300
        clear()
    end
    local ms = now - last
    last = now
    all[#all + 1] = ms
    local step = math.min(ms, 200) / 1000 * SPEED
    local seg = math.floor(way / 32) + 1
    worst[seg] = math.max(worst[seg] or 0, ms)
    if way < LEN then
        local nx, ny = S.wall(0, x + DX * step, y + DY * step)
        -- not across a border sideways, which the first step to the middle could do
        local went = math.abs(nx - x) + math.abs(ny - y)
        if went < step * 0.5 then held = held + ms end
        way = way + went
        x, y = nx, ny
        pcall(function() p:setFallTime(0) end)
        if p.setLastFallSpeed then pcall(function() p:setLastFallSpeed(0) end) end
        -- put() adds half a square
        LAB.put(x - 0.5 - (DY ~= 0 and beside(y) or 0), y - 0.5 - (DX ~= 0 and beside(x) or 0), Z)
        return
    end
    LAB.eachTick = nil
    table.sort(all)
    local over = { 0, 0, 0, 0 }
    for _, v in ipairs(all) do for i, lim in ipairs({ 40, 60, 80, 120 }) do if v > lim then over[i] = over[i] + 1 end end end
    LAB.say(string.format("%d squares in %.1f s, held for %.1f s; %d frames, median %d, worst %d, over 40/60/80/120: %d %d %d %d", way, (now - t0) / 1000, held / 1000, #all, all[math.floor(#all / 2)], all[#all], over[1], over[2], over[3], over[4]))
    LAB.say("   worst per 32 squares: " .. table.concat(worst, " "))
    LAB.say("   " .. S.text())
    if S.broken > broken then LAB.say("   " .. (S.broken - broken) .. " pieces were not printed!") end
    LAB.where()
    LAB.say("over")
end
end)
