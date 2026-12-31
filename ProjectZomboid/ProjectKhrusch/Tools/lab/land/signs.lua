-- Which signs of the names' sheets are around, and how many blank ones are left
local p, seen, blank, n = getPlayer(), {}, 0, 0
local X, Y = math.floor(p:getX()), math.floor(p:getY())
for x = X - 40, X + 40 do for y = Y - 40, Y + 40 do for z = 0, 6 do
    local q = getCell():getGridSquare(x, y, z)
    for i = 0, (q and q:getObjects():size() or 0) - 1 do
        local a = q:getObjects():get(i):getAttachedAnimSprite()
        for k = 0, (a and a:size() or 0) - 1 do
            local s = a:get(k):getParentSprite()
            local name = s and s:getName() or ""
            local t = tonumber(string.match(name, "^khrusch_names_06_(%d+)$"))
            if t then
                n = n + 1
                local sign = math.floor(t / 2)
                if sign < 108 and sign % 27 == 26 or sign >= 108 and sign < 141 and (sign - 108) % 11 == 10 then blank = blank + 1 end
            end
        end
    end
end end end
LAB.say(n .. " tiles of big names, " .. blank .. " still blank")
LAB.say("over")
