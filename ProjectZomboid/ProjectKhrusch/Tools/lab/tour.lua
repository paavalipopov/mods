-- Pictures of the biggest rooms of every kind of place: g_01 and so on (sheet.py puts them on one sheet).
-- LAB.from, LAB.to: which places. LAB.each: rooms in each
LAB.safe(true)
LAB.guard = nil
LAB.hide()
getGameTime():setTimeOfDay(12)
local p = getPlayer()
p:getModData().KhruschTest = { god = true, unseen = true }
local SKIP = { hall = true, hallway = true, stairwell = true, empty = true, khruschroom = true, khruschhall = true, garbage = true, storageunit = true, electronicsstorage = false }
local places = {}
for _, st in ipairs(ProjectKhruschBox.starts) do
    if not string.find(st.name, "^Strange") and not string.find(st.name, "^Ruined") and st.name ~= "Courtyard" and st.name ~= "Roof" and st.name ~= "Run-down wing" then
        for k = 1, #st / 3 do
            if ProjectKhruschPlan.start(st[3 * k - 2], st[3 * k - 1]) then places[#places + 1] = { st.name, st[3 * k - 2], st[3 * k - 1], st[3 * k] } break end
        end
    end
end
LAB.zoom(1)
local shots = LAB.first or 0
local function rooms(x, y, z)
    local found = {}
    for a = x - 32, x + 32 do for b = y - 32, y + 32 do
        local sq = getCell():getGridSquare(a, b, z)
        local r = sq and sq:getRoom()
        if r and not SKIP[r:getName()] then
            local id = tostring(r)
            local q = found[id]
            if not q then q = { name = r:getName(), n = 0, list = {} } found[id] = q end
            q.n = q.n + 1
            if sq:isFree(false) then q.list[#q.list + 1] = { a, b } end
        end
    end end
    local all = {}
    for _, q in pairs(found) do if #q.list > 3 then all[#all + 1] = q end end
    table.sort(all, function(a, b) return a.n > b.n end)
    local out, had = {}, {}
    for _, q in ipairs(all) do
        if not had[q.name] and #out < (LAB.each or 3) then
            had[q.name] = true
            local mx, my = 0, 0
            for _, s in ipairs(q.list) do mx, my = mx + s[1], my + s[2] end
            mx, my = mx / #q.list, my / #q.list
            local best
            for _, s in ipairs(q.list) do
                local d = (s[1] - mx) ^ 2 + (s[2] - my) ^ 2
                if not best or d < best[3] then best = { s[1], s[2], d } end
            end
            out[#out + 1] = { q.name, best[1], best[2], q.n }
        end
    end
    return out
end
local visit
local function place(i)
    local s = places[i]
    if not s or i > (LAB.to or 99) then LAB.say("over: " .. shots .. " pictures, " .. #places .. " places, broken " .. ProjectKhruschPrinter.broken) return end
    ProjectKhruschPrintAround(s[2], s[3])
    LAB.go(s[2], s[3], s[4])
    LAB.after(4000, function() visit(i, rooms(s[2], s[3], s[4]), 1) end)
end
visit = function(i, list, k)
    local s, r = places[i], list[k]
    if not r then return place(i + 1) end
    LAB.go(r[2], r[3], s[4])
    LAB.after(900, function()
        LAB.lights(12)
        LAB.after(900, function()
            shots = shots + 1
            LAB.say(string.format("picture %02d: %s, %s of %d squares at %d,%d,%d", shots, s[1], r[1], r[4], r[2], r[3], s[4]))
            LAB.shot(string.format("g_%02d", shots))
            LAB.after(500, function() visit(i, list, k + 1) end)
        end)
    end)
end
place(LAB.from or 1)
