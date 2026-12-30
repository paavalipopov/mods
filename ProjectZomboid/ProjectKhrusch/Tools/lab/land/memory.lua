-- What stays in memory after Java has collected its garbage
local function mb() return math.floor(collectgarbage("count") / 1024) end
local a, t, S = mb(), getTimestampMs(), ProjectKhruschPrinter
collectgarbage("collect")
collectgarbage("collect")
LAB.say("memory " .. a .. " MB, after collecting " .. mb() .. " MB, " .. (getTimestampMs() - t) .. " ms; "
    .. (S and S.size and S.size() or ""))
LAB.say("over")
