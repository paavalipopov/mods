-- Moves the character along x or y through the block, as fast as LAB.speed squares a second, and respects the wall
LAB.safe(true)
local DX, DY, LEN, SPEED = LAB.dx or 1, LAB.dy or 0, LAB.len or 200, LAB.speed or 5
local S = ProjectKhruschPrinter
local p = getPlayer()
local Z = LAB.z or math.floor(p:getZ())
local x, y = p:getX(), p:getY()
-- in the middle of a corridor
local function mid(v) return math.floor(v / 64) * 64 + 7.5 end
if DX ~= 0 then y = mid(y) else x = mid(x) end
local t0, last, all, worst, held, way = getTimestampMs(), getTimestampMs(), {}, {}, 0, 0
for _, k in ipairs({ "build", "keep", "warm", "write", "open", "plan", "reach", "tick" }) do S[k] = nil end
local broken = S.broken
LAB.eachTick = function()
    local now = getTimestampMs()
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
        LAB.put(x, y, Z)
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
