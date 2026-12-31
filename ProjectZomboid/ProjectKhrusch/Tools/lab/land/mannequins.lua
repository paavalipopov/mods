-- Mannequins around the character: how many, what they do, and whether they move while nobody looks
LAB.safe(true)
LAB.guard = nil
local M = ProjectKhruschMannequins
local p = getPlayer()
local function all()
    local n, modes, places = 0, {}, {}
    local px, py, pz = math.floor(p:getX()), math.floor(p:getY()), math.floor(p:getZ())
    for x = px - 40, px + 40 do
        for y = py - 40, py + 40 do
            for z = pz, pz do
                local q = getCell():getGridSquare(x, y, z)
                local o = q and q:getObjects()
                for i = 0, o and o:size() - 1 or -1 do
                    if M.tile(o:get(i)) then
                        n = n + 1
                        local m = tostring(o:get(i):getModData().khruschMode)
                        modes[m] = (modes[m] or 0) + 1
                        if m == "follow" then places[#places + 1] = (x - px) .. "/" .. (y - py) end
                    end
                end
            end
        end
    end
    local t = {}
    for k, v in pairs(modes) do t[#t + 1] = k .. " " .. v end
    return n .. " mannequins on this floor (" .. table.concat(t, ", ") .. "); followers at " .. table.concat(places, " ")
end
local st = p:getStats()
for t = 0, 5 do LAB.after(200 + t * 6000, function()
    LAB.say("after " .. t * 6 .. " s: " .. all() .. "; panic " .. math.floor(st:get(CharacterStat.PANIC)) .. ", sick " .. math.floor(st:get(CharacterStat.FOOD_SICKNESS)) .. ", tired " .. string.format("%.2f", st:get(CharacterStat.FATIGUE)))
    if t == 5 then LAB.where() LAB.say("over") end
end) end
