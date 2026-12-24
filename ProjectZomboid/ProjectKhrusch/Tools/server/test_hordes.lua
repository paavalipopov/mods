-- Server test: lets the hordes walk the block for some hours in a few seconds, far from a player who isn't
-- there. Start the server with TEST_LUA=test_hordes.lua and look for "KHRUSCHSRV" in its log.
local HOURS, STEP = 6, 0.5              -- of play at normal speed; seconds a step
local PLAYER = { x = 602.5, y = 583.5, z = 2 }

-- The script starts its own OnTick handler once the server is up: catch it
local tick
local real = Events.OnTick
Events.OnTick = { Add = function(f) tick = f end, Remove = function() end }

Events.OnServerStarted.Add(function()
    Events.OnTick = real
    if not tick then
        print("KHRUSCHSRV: the hordes didn't start")
        return
    end
    -- A clock that runs fast, and somebody for the hordes to stay away from
    local stamp, online, time = getTimestampMs, getOnlinePlayers, getGameTime
    local ms, hours = stamp(), 100
    local me = { getX = function() return PLAYER.x end, getY = function() return PLAYER.y end,
        getZ = function() return PLAYER.z end, isDead = function() return false end }
    local clock = { getWorldAgeHours = function() return hours end, getMinutesPerDay = function() return 60 end }
    getTimestampMs = function() return ms end
    getOnlinePlayers = function() return { size = function() return 1 end, get = function() return me end } end
    getGameTime = function() return clock end
    local started, worst, slow = stamp(), 0, 0
    for k = 1, HOURS * 3600 / STEP do
        ms, hours = ms + STEP * 1000, hours + STEP * 24 / 3600
        local before = stamp()
        tick()
        local took = stamp() - before
        worst = math.max(worst, took)
        slow = slow + (took > 4 and 1 or 0)
        if took > 15 then print("KHRUSCHSRV: step " .. k .. " took " .. took .. " ms") end
    end
    getTimestampMs, getOnlinePlayers, getGameTime = stamp, online, time
    print(string.format("KHRUSCHSRV: %d hours of hordes took %d ms; the slowest step %d ms, %d over 4 ms",
        HOURS, stamp() - started, worst, slow))
    ProjectKhruschHorde()
end)
