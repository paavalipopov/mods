-- Where are we, and is everything there?
LAB.safe(true)
local say, grid = LAB.say, getWorld():getMetaGrid()
LAB.where()
local S = ProjectKhruschPrinter
say(S.text())
local p = getPlayer()
local X, Y, R = math.floor(p:getX()), math.floor(p:getY()), 48
local all, wrong, right, none, boxes, full, open, bare = 0, 0, 0, 0, 0, 0, 0, 0
local bad
for x = X - R, X + R do for y = Y - R, Y + R do for z = 0, 6 do
    local q = getCell():getGridSquare(x, y, z)
    if q then
        all = all + 1
        local want, id = grid:getRoomAt(x, y, z), q:getRoomIDString()
        if want and id == want:getIDString() then right = right + 1
        elseif want then wrong = wrong + 1 bad = bad or (x .. "," .. y .. "," .. z .. " " .. want:getName() .. " " .. id .. " not " .. want:getIDString())
        else none = none + 1 end
        -- In halls and wings, whatever has a floor has a room
        local u, v = x % 64, y % 64
        if not want and z < 6 and (u < 15 or v < 15) and q:getFloor() then bare = bare + 1 end
        for i = 0, q:getObjects():size() - 1 do
            local o = q:getObjects():get(i)
            for k = 0, o:getContainerCount() - 1 do
                local c = o:getContainerByIndex(k)
                boxes = boxes + 1
                if c:getItems():size() > 0 then full = full + 1 end
                if c:isExplored() then open = open + 1 end
            end
        end
    elseif z == 0 then none = none + 100000 end
end end end
say(all .. " squares: " .. right .. " with the right room, " .. wrong .. " without it" .. (bad and " (" .. bad .. ")" or "") .. ", " .. none .. " have none, " .. bare .. " of them in halls and wings; " .. boxes .. " containers, " .. full .. " with something in them, " .. open .. " explored; " .. getCell():getZombieList():size() .. " zombies; " .. math.floor(collectgarbage("count") / 1024) .. " MB")
LAB.lights(8)
LAB.after(800, function() LAB.shot("state") LAB.after(800, function() say("over") end) end)
