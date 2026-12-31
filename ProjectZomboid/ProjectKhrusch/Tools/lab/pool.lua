-- Goes to a swimming pool and takes a picture on each of its floors: p_deck, p_edge...
LAB.safe(true)
LAB.guard = nil
LAB.hide()
getGameTime():setTimeOfDay(12)
local p = getPlayer()
p:getModData().KhruschTest = { god = true, unseen = true }
local s
for _, st in ipairs(ProjectKhruschBox.starts) do
    if st.name == "Swimming pool" then
        for k = 1, #st / 3 do
            LAB.say("pool at " .. st[3 * k - 2] .. "," .. st[3 * k - 1])
            if not s and ProjectKhruschPlan.start(st[3 * k - 2], st[3 * k - 1]) then s = { st[3 * k - 2], st[3 * k - 1], st[3 * k] } end
        end
    end
end
if not s then LAB.say("failed: no pool") return end
local hx, hy = s[1] - 2, s[2] - 23          -- the north-west corner of the hall
ProjectKhruschPrintAround(s[1], s[2])
local shots = {
    { "p_deck", 4, 24, 1, 1.5, 30, 23 }, { "p_edge", 22, 10, 1, 1.5, 22, 24 }, { "p_bottom", 20, 24, 0, 1.5, 40, 24 },
    { "p_under", 26, 9, 0, 1, 26, 20 }, { "p_tower", 38, 22, 4, 1.5, 20, 24 }, { "p_stands", 24, -2, 2, 1.5, 24, 24 },
    { "p_paddling", 12, 38, 1, 1, 12, 44 }, { "p_catwalk", 20, 22, 5, 1.5, 40, 22 },
}
LAB.go(s[1], s[2], s[3])
local function stop(i)
    local q = shots[i]
    if not q then LAB.say("over: broken " .. ProjectKhruschPrinter.broken) return end
    LAB.zoom(q[5])
    LAB.put(hx + q[2], hy + q[3], q[4])
    LAB.after(2200, function()
        p:faceLocationF(hx + q[6], hy + q[7])
        LAB.after(700, function()
            local sq = p:getCurrentSquare()
            LAB.say(q[1] .. " at " .. math.floor(p:getX()) .. "," .. math.floor(p:getY()) .. "," .. string.format("%.2f", p:getZ()) .. " in " .. tostring(sq and sq:getRoom() and sq:getRoom():getName()))
            LAB.shot(q[1])
            LAB.after(900, function() stop(i + 1) end)
        end)
    end)
end
LAB.after(9000, function() stop(1) end)
