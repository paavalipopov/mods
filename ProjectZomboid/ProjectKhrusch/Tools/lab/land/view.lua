-- A stair hall of the endless land and its wings, after the floors above have been seen: is anything covered?
LAB.safe(true)
local say = LAB.say
getGameTime():setTimeOfDay(13)
local p = getPlayer()
local x0, y0 = math.floor(p:getX() / 64) * 64, math.floor(p:getY() / 64) * 64
if LAB.hall then x0, y0 = LAB.hall[1] * 64, LAB.hall[2] * 64 end
local Z = LAB.floor or 1
local steps, at = {}, 0
local function add(ms, f) steps[#steps + 1] = { ms, f } end
local function next_()
    at = at + 1
    if not steps[at] then say("over") return end
    local ok, e = pcall(steps[at][2])
    if not ok then say("step " .. at .. " failed: " .. tostring(e):sub(1, 300)) end
    LAB.after(steps[at][1], next_)
end
local function doors(z)
    for x = x0 - 2, x0 + 17 do for y = y0 - 2, y0 + 17 do
        local q = getCell():getGridSquare(x, y, z)
        for i = 0, q and q:getObjects():size() - 1 or -1 do
            local o = q:getObjects():get(i)
            if instanceof(o, "IsoDoor") and (x == x0 or x == x0 + 15 or y == y0 or y == y0 + 15) then
                o:setLocked(false) o:setLockedByKey(false)
                if not o:IsOpen() then o:ToggleDoor(getPlayer()) end
            end
        end
    end end
end
local around = { { -8, 7.5 }, { 23, 7.5 }, { 7.5, -8 }, { 7.5, 23 }, { 10.5, 11.5 } }
for z = Z + 1, math.min(Z + 2, 6) do
    for _, a in ipairs(around) do add(1300, function() LAB.put(x0 + a[1], y0 + a[2], z) LAB.lights(12) end) end
end
for _, a in ipairs(around) do add(1000, function() LAB.put(x0 + a[1], y0 + a[2], Z) LAB.lights(12) end) end
add(500, function() doors(Z) end)
for i, a in ipairs({ { 3.5, 7.5 }, { 10.5, 7.5 }, { 7.5, 2.5 }, { 7.5, 12.5 }, { 17.5, 7.5 }, { 7.5, 17.5 } }) do
    add(2000, function() LAB.put(x0 + a[1], y0 + a[2], Z) end)
    add(700, function() LAB.shot("view_" .. i) end)
end
add(200, function()
    local q = getCell():getGridSquare(x0 + 3, y0 + 7, Z)
    local b, c = q:getBuildingDef(), getCell():getGridSquare(x0 + 20, y0 + 7, Z):getBuildingDef()
    say("hall " .. x0 .. "," .. y0 .. ": building " .. tostring(b and b:getX()) .. "," .. tostring(b and b:getY()) .. ", the east wing's " .. tostring(c and c:getX()) .. "," .. tostring(c and c:getY()))
end)
next_()
