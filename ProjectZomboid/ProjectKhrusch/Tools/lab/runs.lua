-- How much does it stutter while new corridors load, and how much of that is the mod's own work? Runs of 200
-- squares, 5 squares a second, through parts of the block where nobody has been yet. For each: frames in ms, how
-- long the game took for 1,000 new squares, and the time in the mod's handlers. With COMPARE, every other run is
-- without the mod's scripts. With CLOSE, the game closes at the end; Java then writes its recording (profile.py).
-- Set LAB.corridorBaseline=true before this script for the full 33x33 test.
-- Four fresh routes followed by the same four routes with scripts enabled.
local baseline = LAB.corridorBaseline == true
LAB.corridorBaseline = nil
local COMPARE, CLOSE = not baseline, false

LAB.safe(true)
LAB.guard = not isDebugEnabled() and 6          -- removing more zombies would cost time too
if not LAB.counting then
    LAB.counting = true
    Events.LoadGridsquare.Add(function() LAB.loaded = LAB.loaded + 1 end)
end
LAB.loaded = 0

local function run(name, x, y, z, length, speed, next)
    LAB.go(x, y, z)
    LAB.after(9000, function()
        LAB.say(string.format("clock %s begins %.0f", name, getTimestampMs()))
        local t0, last, all, time, squares = getTimestampMs(), getTimestampMs(), {}, 0, 0
        local frames = {}
        LAB.loaded = 0
        LAB.resetTimes()
        LAB.eachTick = function()
            local now = getTimestampMs()
            all[#all + 1] = now - last
            if baseline then
                frames[#frames+1] = (now-last).."/"..LAB.loaded
            end
            if LAB.loaded > 0 then time, squares = time + now - last, squares + LAB.loaded end
            last, LAB.loaded = now, 0
            local way = (now - t0) / 1000 * speed
            if way < length then
                local at = (x + way) % 64                       -- round the stairwells
                LAB.put(x + way, at > 4 and at < 11 and y - 2 or y, z)
                return
            end
            LAB.eachTick = nil
            LAB.say(string.format("clock %s ends %.0f", name, now))
            table.sort(all)
            local over = { [30] = 0, [50] = 0, [100] = 0, [200] = 0 }
            for _, ms in ipairs(all) do
                for limit in pairs(over) do if ms > limit then over[limit] = over[limit] + 1 end end
            end
            LAB.say(string.format("%s: %d frames, median %d, worst %d; over 30: %d, over 50: %d, over 100: %d, over 200: %d; %d ms for 1000 squares",
                name, #all, all[math.floor(#all / 2)], all[#all], over[30], over[50], over[100], over[200],
                time / math.max(1, squares) * 1000))
            LAB.say("    " .. LAB.showTimes())
            if baseline then
                LAB.say(name.." total squares "..squares.." startX "..x.." y "..y)
                -- Flush after timing. Each pair is frame milliseconds / new squares.
                for i=1,#frames,80 do
                    local batch = {}
                    for j=i,math.min(i+79,#frames) do batch[#batch+1] = frames[j] end
                    LAB.say("frames "..name.." "..table.concat(batch, " "))
                end
            end
            next()
        end
    end)
end

-- Module (i, j) and floor; the way goes east along its corridor
local places, k = { { 2, 5, 3 }, { 2, 8, 3 }, { 22, 17, 3 }, { 22, 20, 3 }, { 2, 11, 3 }, { 2, 14, 3 }, { 22, 23, 3 },
    { 22, 26, 3 } }, 0
if baseline then
    -- The third historical route crosses the club. Use a residential row.
    places[3] = places[7]
    for i=1,4 do places[i+4] = places[i] end
end
local function nextRun()
    k = k + 1
    LAB.off = COMPARE and places[k] ~= nil and k % 2 == 0
    if places[k] then
        run("run " .. k .. (LAB.off and " without scripts" or ""), 64 + 64 * places[k][1] + 20,
            64 + 64 * places[k][2] + 7, places[k][3], 200, 5, nextRun)
        return
    end
    LAB.say("over")
    if CLOSE then LAB.after(1500, function() getCore():quitToDesktop() end) end
end
nextRun()
