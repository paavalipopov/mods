-- A walk with a line for every frame that takes long, and what the mod did in it. LAB.squares, LAB.speed, LAB.slow
LAB.safe(true)
LAB.guard = nil
local S, p = ProjectKhruschPrinter, getPlayer()
local Z, SPEED, FAR, SLOW = LAB.z or 3, LAB.speed or 4, LAB.squares or 1000, LAB.slow or 150
getPlayer():getModData().KhruschTest = { god = true, unseen = true }
local mx, my = math.floor(p:getX() / 64) * 64, math.floor(p:getY() / 64) * 64
local x, y = mx + 7.9, my + 30
local function beside(v) v = v % 64 return v > 3.5 and v < 11 and 2.2 or 0 end
ProjectKhruschPrintAround(x, y)
LAB.go(math.floor(x), math.floor(y), Z)
local KINDS = { "build", "keep", "warm", "write", "open", "plan", "reach", "tick" }
local function read()
    local out = {}
    for _, k in ipairs(KINDS) do out[k] = S[k] and S[k].ms or 0 end
    return out
end
LAB.after(5000, function()
    local t0, last, way, held, all, before = getTimestampMs(), getTimestampMs(), 0, 0, {}, read()
    LAB.resetTimes()
    local slow = 0
    LAB.eachTick = function()
        local now = getTimestampMs()
        local ms = now - last
        last = now
        all[#all + 1] = ms
        local after = read()
        if ms >= SLOW then
            slow = slow + 1
            local parts = {}
            for _, k in ipairs(KINDS) do
                local d = after[k] - before[k]
                if d >= 5 then parts[#parts + 1] = k .. " " .. math.floor(d) end
            end
            LAB.say(string.format("slow: %d ms at square %d, ours: %s", ms, way, table.concat(parts, ", ")))
        end
        before = after
        local step = math.min(ms, 200) / 1000 * SPEED
        local nx, ny = S.wall(0, x, y + step)
        if ny - y < step * 0.5 then held = held + ms end
        way = way + ny - y
        x, y = nx, ny
        pcall(function() p:setLastFallSpeed(0) end)
        LAB.put(x - 0.5 - beside(y), y - 0.5, Z)
        if way < FAR and now - t0 < 170000 * 4 then return end
        LAB.eachTick = nil
        table.sort(all)
        LAB.say(string.format("over: %d squares in %.0f s, held %.1f s, frames: median %d, 99%% %d, longest %d ms, %d over %d ms; %s", way, (now - t0) / 1000, held / 1000,
            all[math.floor(#all / 2)], all[math.floor(#all * 0.99)], all[#all], slow, SLOW, LAB.showTimes()))
    end
end)
