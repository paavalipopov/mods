-- Goes to some farms of the home region and counts the animals there
LAB.safe(true)
local function count()
    local kinds, n = {}, 0
    local l = getCell():getObjectListForLua()
    for i = 0, l:size() - 1 do
        local o = l:get(i)
        if instanceof(o, "IsoAnimal") then
            local k = tostring(o:getAnimalType())
            kinds[k] = (kinds[k] or 0) + 1
            n = n + 1
        end
    end
    local t = {}
    for k, v in pairs(kinds) do t[#t + 1] = k .. " " .. v end
    return n .. " animals: " .. table.concat(t, ", ")
end
local list = { { "176 cow", 0, 8 }, { "22 sheep", 0, 1 }, { "109 pig", 21, 4 }, { "204 cow", 6, 9 }, { "212 pig", 14, 9 } }
local function stop(i)
    local s = list[i]
    if not s then LAB.say("over") return end
    local x, y = (482 + s[2]) * 64 + 40, (482 + s[3]) * 64 + 40
    ProjectKhruschPrintAround(x, y)
    LAB.go(x, y, 0)
    LAB.after(6000, function()
        LAB.say(s[1] .. " -> " .. count())
        stop(i + 1)
    end)
end
stop(1)
