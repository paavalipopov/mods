-- A long walk far from home, where much is strange: slow frames, waits, sirens, yards, hot and cold floors, lamps that
-- go out. LAB.squares, LAB.speed: squares a second, LAB.east: how many courtyards east of the start it begins
LAB.safe(true)
LAB.guard = nil
local S, p, Plan = ProjectKhruschPrinter, getPlayer(), ProjectKhruschPlan
local Z, SPEED, FAR, SLOW = LAB.z or 3, LAB.speed or 4.5, LAB.squares or 3000, 250
p:getModData().KhruschTest = { god = true, unseen = true }
local mx, my = math.floor(p:getX() / 64) * 64 + (LAB.east or 60) * 64, math.floor(p:getY() / 64) * 64
local x, y = mx + 7.9, my + 30
local function beside(v) v = v % 64 return v > 3.5 and v < 11 and 2.2 or 0 end
local t00 = getTimestampMs()
ProjectKhruschPrintAround(x, y)
LAB.say("far away in " .. getTimestampMs() - t00 .. " ms")
LAB.go(math.floor(x), math.floor(y), Z)
local parts, air = { 0, 0, 0, [0] = 0 }, { hot = 0, cold = 0 }          -- parts by how strange they are (0 to 3)
LAB.after(6000, function()
    local t0, last, way, held, all, slow, mark, module, dark, wasDark = getTimestampMs(), getTimestampMs(), 0, 0, {}, 0, 500, nil, 0, false
    LAB.resetTimes()
    local lights = getCell():getLamppostPositions()
    LAB.eachTick = function()
        local now = getTimestampMs()
        local ms = now - last
        last = now
        all[#all + 1] = ms
        if ms >= SLOW then slow = slow + 1 LAB.say("slow: " .. ms .. " ms at square " .. math.floor(way)) end
        local step = math.min(ms, 200) / 1000 * SPEED
        local nx, ny = S.wall(0, x, y + step)
        if ny - y < step * 0.5 then held = held + ms end
        way = way + ny - y
        x, y = nx, ny
        pcall(function() p:setLastFallSpeed(0) end)
        LAB.put(x - 0.5 - beside(y), y - 0.5, Z)
        local m = math.floor(y / 64)
        if m ~= module then
            module = m
            local s = math.floor(Plan.strangeness(math.floor(x / 64), m) * 3 + 0.5)
            parts[s] = parts[s] + 1
            local a = Plan.air(math.floor(x / 64), m)
            if a then air[a[3]] = air[a[3]] + 1 if a[1] == Z and a[2] == "S" then LAB.say("a " .. a[3] .. " floor ahead, at square " .. math.floor(way)) end end
        end
        if #all % 20 == 0 then
            local off = false
            for i = 0, lights:size() - 1 do local l = lights:get(i) if not l:isActive() and math.abs(l:getG() - 0.019) < 0.001 then off = true break end end
            if off and not wasDark then dark = dark + 1 end
            wasDark = off
        end
        if way >= mark then
            LAB.say(string.format("%d squares, %d s, held %.0f s, %d animals, %d zombies, parts by step %d %d %d %d, hot %d, cold %d, lamps went out %d times, broken %d", way, (now - t0) / 1000, held / 1000,
                getCell():getAnimals():size(), getCell():getZombieList():size(), parts[0], parts[1], parts[2], parts[3], air.hot, air.cold, dark, S.broken))
            mark = mark + 500
        end
        if way < FAR and now - t0 < 170000 * 6 then return end
        LAB.eachTick = nil
        table.sort(all)
        LAB.say(string.format("over: %d squares in %.0f s, held %.1f s, frames: median %d, 99%% %d, longest %d ms, %d over %d ms; %s", way, (now - t0) / 1000, held / 1000,
            all[math.floor(#all / 2)], all[math.floor(#all * 0.99)], all[#all], slow, SLOW, LAB.showTimes()))
    end
end)
