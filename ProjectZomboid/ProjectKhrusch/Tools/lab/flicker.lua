-- How often do the lamps flicker by themselves in a strange part? LAB.place: which start, LAB.minutes: how long
LAB.safe(true)
LAB.guard = nil
LAB.hide()
local p = getPlayer()
p:getModData().KhruschTest = { god = true, unseen = true }
local s
for _, st in ipairs(ProjectKhruschBox.starts) do
    if st.name == (LAB.place or "Strange: street") then
        for k = 1, #st / 3 do
            if not s and ProjectKhruschPlan.start(st[3 * k - 2], st[3 * k - 1]) then s = { st[3 * k - 2], st[3 * k - 1], st[3 * k] } end
        end
    end
end
ProjectKhruschPrintAround(s[1], s[2])
LAB.go(s[1], s[2], s[3])
LAB.after(9000, function()
    LAB.say("strange here: " .. ProjectKhruschPlan.strangeness(math.floor(p:getX() / 64), math.floor(p:getY() / 64)))
    local all, t0, was, nextLook, log, lowest, since = getCell():getLamppostPositions(), getTimestampMs(), nil, 0, {}, nil, nil
    LAB.eachTick = function()
        local now = getTimestampMs()
        if now < nextLook then return end
        nextLook = now + 100
        local off = 0
        for i = 0, all:size() - 1 do
            local l = all:get(i)
            if not l:isActive() and math.abs(l:getG() - 0.019) < 0.001 then off = off + 1 end
        end
        if off > 0 then
            since, lowest = since or now, math.max(lowest or 0, off)
            was = now
        elseif since and now - was > 2500 then
            log[#log + 1] = string.format("%d s: %d out within %.1f s", (since - t0) / 1000, lowest, (was - since) / 1000)
            since, lowest = nil, nil
        end
        if now - t0 > (LAB.minutes or 4) * 60000 then
            LAB.eachTick = nil
            for _, l in ipairs(log) do LAB.say(l) end
            LAB.say("over: " .. #log .. " times")
        end
    end
end)
