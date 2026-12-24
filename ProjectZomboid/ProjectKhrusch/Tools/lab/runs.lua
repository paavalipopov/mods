-- How much does it stutter while new corridors load? Four runs of 200 squares, 5 squares a second, through parts of
-- the block where nobody has been yet. Frames in ms, and how long the game took for 1,000 new squares.
LAB.safe(true)
LAB.guard = false                       -- removing zombies would cost time too
if not LAB.counting then
    LAB.counting = true
    Events.LoadGridsquare.Add(function() LAB.loaded = LAB.loaded + 1 end)
end
LAB.loaded = 0

local function run(name, x, y, z, length, speed, next)
    LAB.go(x, y, z)
    LAB.after(9000, function()
        local t0, last, all, time, squares = getTimestampMs(), getTimestampMs(), {}, 0, 0
        LAB.loaded = 0
        LAB.eachTick = function()
            local now = getTimestampMs()
            all[#all + 1] = now - last
            if LAB.loaded > 0 then time, squares = time + now - last, squares + LAB.loaded end
            last, LAB.loaded = now, 0
            local way = (now - t0) / 1000 * speed
            if way < length then
                local at = (x + way) % 64                       -- round the stairwells
                LAB.put(x + way, at > 4 and at < 11 and y - 2 or y, z)
                return
            end
            LAB.eachTick = nil
            table.sort(all)
            local over = { [30] = 0, [50] = 0, [100] = 0 }
            for _, ms in ipairs(all) do
                for limit in pairs(over) do if ms > limit then over[limit] = over[limit] + 1 end end
            end
            LAB.say(string.format("%s: %d frames, median %d, worst %d; over 30: %d, over 50: %d, over 100: %d; %d ms for 1000 squares",
                name, #all, all[math.floor(#all / 2)], all[#all], over[30], over[50], over[100], time / math.max(1, squares) * 1000))
            next()
        end
    end)
end

local places, k = { { 2, 5 }, { 2, 11 }, { 22, 17 }, { 22, 23 } }, 0
local function nextRun()
    k = k + 1
    if not places[k] then LAB.say("over") return end
    run("run " .. k, 64 + 64 * places[k][1] + 20, 64 + 64 * places[k][2] + 7, 3, 200, 5, nextRun)
end
nextRun()
