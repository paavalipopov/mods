-- What does the first animal of a kind cost in a new game, and the second? (Herds.lua makes one of each kind of ours
-- behind the loading screen, so only the others are slow. Decision 055)
LAB.safe(true)
LAB.guard = nil
LAB.hide()
local p = getPlayer()
p:getModData().KhruschTest = { god = true, unseen = true }
local kinds = { { "pig", "sow" }, { "sheep", "ewe" }, { "cow", "cow" }, { "chicken", "hen" }, { "rat", "rat" }, { "mouse", "mouse" }, { "rabbit", "doe" } }
local list = {}
for name, def in pairs(AnimalDefinitions.animals or {}) do list[#list + 1] = name end
LAB.say("types: " .. table.concat(list, " "))
local function free()
    local x, y, z = math.floor(p:getX()), math.floor(p:getY()), math.floor(p:getZ())
    for r = 1, 6 do for a = -r, r do for b = -r, r do
        local sq = getCell():getGridSquare(x + a, y + b, z)
        if sq and sq:isFree(false) and (a ~= 0 or b ~= 0) then return sq end
    end end end
end
local function make(kind, done)
    local sq = free()
    local t0 = getTimestampMs()
    local def = AnimalDefinitions.getDef(kind)
    if not def then LAB.say(kind .. ": no such type") return done() end
    local breed = def:getBreeds():get(0)
    local a = addAnimal(getCell(), sq:getX(), sq:getY(), sq:getZ(), kind, breed)
    a:addToWorld()
    local made = getTimestampMs() - t0
    local last, worst, n, sum = getTimestampMs(), 0, 0, 0
    local t1 = last
    LAB.eachTick = function()
        local now = getTimestampMs()
        worst, last, n = math.max(worst, now - last), now, n + 1
        if now - t1 < 2500 then return end
        LAB.eachTick = nil
        LAB.say(string.format("%s: made in %d ms, longest frame after that %d ms, average %.0f", kind, made, worst, (now - t1) / n))
        pcall(function() a:remove() end) pcall(function() a:removeFromWorld() a:removeFromSquare() end)
        LAB.after(700, done)
    end
end
local function go(i)
    local k = kinds[i]
    if not k then LAB.say("over") return end
    make(k[2], function() make(k[2], function() go(i + 1) end) end)
end
go(1)
