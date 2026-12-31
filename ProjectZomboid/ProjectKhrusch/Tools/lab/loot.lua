-- Goes to every kind of place, fills all containers within 45 squares on all floors, and says which kinds stay empty.
-- LAB.only: a list of names, or nil for all
local say = LAB.say
LAB.safe(true)
local p = getPlayer()
p:getModData().KhruschTest = { god = true, unseen = true }
local places, stat, seen = {}, {}, {}
for _, st in ipairs(ProjectKhruschBox.starts) do
    local want = not LAB.only
    for _, n in ipairs(LAB.only or {}) do want = want or n == st.name end
    for k = 1, want and #st / 3 or 0 do
        local x, y, z = st[3 * k - 2], st[3 * k - 1], st[3 * k]
        if ProjectKhruschPlan.start(x, y) then places[#places + 1] = { st.name, x, y, z } break end
    end
end
say(#places .. " places")
local function scan()
    local px, py = math.floor(p:getX()), math.floor(p:getY())
    for z = 0, 5 do for x = px - 45, px + 45 do for y = py - 45, py + 45 do
        local key = x .. "," .. y .. "," .. z
        local sq = not seen[key] and getCell():getGridSquare(x, y, z)
        if sq then
            seen[key] = true
            for i = 0, sq:getObjects():size() - 1 do
                local o = sq:getObjects():get(i)
                for c = 0, o:getContainerCount() - 1 do
                    local box = o:getContainerByIndex(c)
                    if not box:isExplored() then
                        ItemPicker.fillContainer(box, p)
                        box:setExplored(true)
                    end
                    local name = (sq:getRoom() and sq:getRoom():getName() or "-") .. " / " .. box:getType()
                    local s = stat[name]
                    if not s then s = { 0, 0, 0 } stat[name] = s end
                    s[1], s[2], s[3] = s[1] + 1, s[2] + (box:getItems():isEmpty() and 1 or 0), s[3] + box:getItems():size()
                end
            end
        end
    end end end
end
local function finish()
    local keys = {}
    for k in pairs(stat) do keys[#keys + 1] = k end
    table.sort(keys)
    for _, k in ipairs(keys) do
        local s = stat[k]
        say(string.format("LOOT %s: %d, empty %d, things %.2f", k, s[1], s[2], s[3] / s[1]))
    end
    say("over: " .. #keys .. " kinds")
end
local function stop(i)
    local s = places[i]
    if not s then finish() return end
    local t0 = getTimestampMs()
    ProjectKhruschPrintAround(s[2], s[3])
    LAB.go(s[2], s[3], s[4])
    LAB.after(5000, function()
        local ok, e = pcall(scan)
        say(i .. " " .. s[1] .. " " .. (ok and "done" or tostring(e)) .. " in " .. math.floor((getTimestampMs() - t0) / 1000) .. " s")
        LAB.after(300, function() stop(i + 1) end)
    end)
end
stop(1)
