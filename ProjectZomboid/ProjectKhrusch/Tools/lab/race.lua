-- Do the printer and the game ever read a piece of the world at the same time (DECISIONS.md, 058)? Somebody steps over the
-- line between two pieces and back again, forty times, and then moves about at random where four pieces meet, for two
-- minutes. Afterwards console.txt must not say "SANITY CHECK FAIL", and "clashes" in the last line must be 0.
-- Start it in a new world, while the printer still has work to do around the player.
local p, say = getPlayer(), LAB.say
LAB.safe(true)
local z = math.floor(p:getZ())
local x0, y0 = math.floor(p:getX() / 64) * 64, math.floor(p:getY() / 64) * 64
local FRAMES, PAUSE, ROUNDS, RANDOM = LAB.frames or 1, 700, 40, 120000

local function put(x, y)
    p:setX(x) p:setY(y) p:setLastX(x) p:setLastY(y)
end

local function atRandom()
    local x, y, till, n, moves, t0 = x0 + 8.4, y0 + 8.4, 0, 0, 0, getTimestampMs()
    LAB.put(math.floor(x), math.floor(y), z)
    LAB.eachTick = function()
        local now = getTimestampMs()
        if n <= 0 and now >= till then
            x, y = x0 + 8 + (ZombRand(2) == 0 and 0.4 or -0.4), y0 + 8 + (ZombRand(2) == 0 and 0.4 or -0.4)
            n, moves = 1 + ZombRand(5), moves + 1
            if ZombRand(4) == 0 then till = now + ZombRand(900) end
        end
        n = n - 1
        put(x, y)
        if now - t0 < RANDOM then return end
        LAB.eachTick = nil
        say("over: " .. moves .. " moves; " .. ProjectKhruschPrinter.text())
    end
end

local line, y = x0 + 24, y0 + 7.5                       -- in the corridor to the east
LAB.put(line - 1, y0 + 7, z)
local round, k, wait = 0, 0, getTimestampMs() + 3000
LAB.eachTick = function()
    local now = getTimestampMs()
    if now < wait then put(line - 0.4, y) return end
    k = k + 1
    put(k <= FRAMES and line + 0.4 or line - 0.4, y)
    if k <= FRAMES + 1 then return end
    k, round, wait = 0, round + 1, now + PAUSE
    if round < ROUNDS then return end
    LAB.eachTick = nil
    say(round .. " times over the line and back; " .. ProjectKhruschPrinter.text())
    atRandom()
end
