-- The floor with the rats: how many sit in the rings, what they cost, whether they run when somebody comes near, and
-- how many are left afterwards. Pictures rat_a to rat_d. LAB.nth: which of these floors
LAB.safe(true)
LAB.guard = nil
LAB.hide()
local Box, Plan = ProjectKhruschBox, ProjectKhruschPlan
local p = getPlayer()
p:getModData().KhruschTest = {}
local s, seen = nil, 0
for _, st in ipairs(Box.starts) do
    if st.name == "Strange: rats" then
        for k = 1, #st / 3 do
            local x, y, z = st[3 * k - 2], st[3 * k - 1], st[3 * k]
            seen = seen + 1
            if not s and seen >= (LAB.nth or 3) and Plan.start(x, y) then s = { x, y, z } end
        end
    end
end
local mx, my, x, y, w, h = math.floor(s[1] / 64), math.floor(s[2] / 64)
for i = mx - 1, mx + 1 do for j = my - 1, my + 1 do
    local bx, by = Plan.brick(i, j)
    for _, z in ipairs(Box.zones[by * Box.n + bx] or {}) do
        if z[1] == "KhruschRats" and z[5] == s[3] and not x then
            local a, b = i * 64 + z[3] + z[6] / 2, j * 64 + z[4] + z[7] / 2
            if math.abs(a - s[1]) + math.abs(b - s[2]) < 40 then x, y, w, h = a, b, z[6], z[7] end
        end
    end
end end
LAB.say("rats at " .. x .. "," .. y .. "," .. s[3] .. " size " .. w .. "x" .. h)
ProjectKhruschPrintAround(s[1], s[2])
local vertical = h > w
local function at(d) return math.floor(x + (vertical and 0 or -d)), math.floor(y + (vertical and -d or 0)), s[3] end
LAB.zoom(1)
local function count(what)
    local all, n, room, far = getCell():getAnimals(), 0, 0, 0
    for i = 0, all:size() - 1 do
        local a = all:get(i)
        local d = math.sqrt((a:getX() - x) ^ 2 + (a:getY() - y) ^ 2)
        if d < 40 and math.floor(a:getZ()) == s[3] then n = n + 1 if d > 7 then far = far + 1 end end
    end
    local st = {}
    for key, v in pairs(ModData.getOrCreate("ProjectKhrusch_Land").rats or {}) do st[#st + 1] = v end
    LAB.say(what .. ": " .. n .. " rats, " .. far .. " outside the rings, " .. table.concat(st, ","))
end
local function frames(f, ms)
    local t0, n, worst, last = getTimestampMs(), 0, 0, getTimestampMs()
    LAB.eachTick = function()
        local now = getTimestampMs()
        n, worst, last = n + 1, math.max(worst, now - last), now
        if now - t0 < ms then return end
        LAB.eachTick = nil
        f(string.format("%.0f ms a frame, longest %d", (now - t0) / n, worst))
    end
end
LAB.go(at(20))
LAB.after(9000, function()
    count("from 20 squares")
    LAB.put(at(9)) p:faceLocationF(x, y)
    LAB.after(2500, function()
        p:faceLocationF(x, y)
        count("from 9")
        LAB.shot("rat_a")
        LAB.after(600, function()
            frames(function(t)
                LAB.say("while they sit: " .. t)
                count("9 squares away")
                LAB.put(at(6.5)) p:faceLocationF(x, y)
                LAB.after(1000, function()
                    LAB.shot("rat_b")
                    LAB.after(700, function()
                        LAB.shot("rat_c")
                        LAB.after(5000, function()
                            count("after six seconds")
                            LAB.go(s[1], s[2], s[3] == 5 and 4 or s[3] + 1)
                            LAB.after(4000, function()
                                count("after she left")
                                LAB.go(at(12))
                                LAB.after(3000, function()
                                    p:faceLocationF(x, y)
                                    LAB.after(500, function() count("back again") LAB.shot("rat_d") LAB.after(900, function() LAB.say("over") end) end)
                                end)
                            end)
                        end)
                    end)
                end)
            end, 4000)
        end)
    end)
end)
