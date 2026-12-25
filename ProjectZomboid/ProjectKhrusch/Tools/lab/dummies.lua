-- Pictures of vanilla's mannequins in everyday clothes, for cut_dummies.py: Zomboid/Screenshots/khrusch_dummies_*.png.
-- Needs dummies.txt in the mod. PLACE is a free square on the bare floor of a "one room" floor (khrusch_odd.py), with
-- room for nine of them side by side. Colours of clothes are up to chance; which figures came out well, and where they
-- stood, is a matter of looking (PICKED in cut_dummies.py).
local PLACE = { 100, 327, 1 }
local LOOKS = { "KhruschWoman1", "KhruschMan1", "KhruschWoman2", "KhruschMan2", "KhruschWoman3", "KhruschMan3",
    "KhruschWoman4", "KhruschMan4" }

local x0, y0, z, made = PLACE[1], PLACE[2], PLACE[3], {}
LAB.safe(true)
getGameTime():setTimeOfDay(13)
LAB.go(x0, y0, z)
LAB.after(4000, function()
    LAB.lights(25)
    LAB.hide()
    LAB.zoom(1)
end)
LAB.after(8000, function() LAB.shot("dummies_empty") end)
LAB.after(9500, function()
    for row = -3, 3, 3 do                       -- on the screen 192 pixels apart, and 128 from one to the next
        for k = -4, 4 do
            local sq = getCell():getGridSquare(x0 + row + k, y0 + row - k, z)
            if sq and sq:isFree(false) and not (row == 0 and k == 0) then
                local look = LOOKS[#made % #LOOKS + 1]
                local o = IsoMannequin.new(getCell(), sq,
                    getSprite("location_shop_mall_01_" .. (string.find(look, "Woman") and 65 or 68)))
                o:setMannequinScriptName(look)
                sq:AddSpecialObject(o)
                made[#made + 1] = o
                LAB.say(string.format("%s at %d, %d", look, isoToScreenX(0, sq:getX(), sq:getY(), z),
                    isoToScreenY(0, sq:getX(), sq:getY(), z)))
            end
        end
    end
end)
for k, way in ipairs({ "N", "E", "S", "W" }) do
    LAB.after(9000 + 4000 * k, function()
        for _, o in ipairs(made) do o:setDir(IsoDirections[way]) end
    end)
    LAB.after(11500 + 4000 * k, function() LAB.shot("dummies_" .. way) end)
end
LAB.after(29000, function() LAB.say("over") end)
