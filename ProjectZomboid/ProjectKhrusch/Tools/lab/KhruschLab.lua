-- A bench for tests in the running game, for a test copy of the mod only: it goes into the copy's
-- 42.0/media/lua/client. Once a second it reads Zomboid/Lua/khrusch_lab.txt, in the main menu too. When the
-- first line of that file, the name of a test, has changed, it runs the Lua code below it. What a test has to
-- say is in console.txt, on lines with KHRUSCHLAB; run.sh sends a test and shows them.

local FILE = "khrusch_lab.txt"
local last, nextPoll = nil, 0
LAB = {}
function LAB.say(s) print("KHRUSCHLAB: " .. tostring(s)) end
local say = LAB.say

local function read()
    local r = getFileReader(FILE, false)
    if not r then return end
    local id, lines = r:readLine(), {}
    if id and id ~= last then
        local line = r:readLine()
        while line do
            lines[#lines + 1] = line
            line = r:readLine()
        end
    end
    r:close()
    if id and id ~= last then
        last = id
        return id, table.concat(lines, "\n")
    end
end

local function poll()
    local now = getTimestampMs()
    if now < nextPoll then return end
    nextPoll = now + 1000
    local id, code = read()
    if not id then return end
    say(id .. " begins")
    local f, err = loadstring(code, "lab" .. id)
    if not f then say(id .. " does not compile: " .. tostring(err)) return end
    local ok, e = pcall(f)
    say(id .. (ok and " done" or " failed: " .. tostring(e)))
end

if isDebugEnabled() then UIManager.setShowLuaDebuggerOnError(false) end      -- or an error stops the game
-- What is in the file from an earlier game doesn't run
pcall(function()
    local r = getFileReader(FILE, false)
    if r then last = r:readLine() r:close() end
end)
for _, name in ipairs({ "OnTick", "OnFETick", "OnPreUIDraw" }) do
    pcall(function() Events[name].Add(poll) end)
end
say("ready")

-- ---------------------------------------------------------------------------------------
-- A stopwatch on the mod's own handlers: this file is read before those that add them
-- ---------------------------------------------------------------------------------------
LAB.times = {}                  -- { name, calls, ms, worst }; clocks go by milliseconds, but the sums are right
for name, event in pairs(Events) do
    local add, remove, wrapped = event.Add, event.Remove, {}
    event.Add = function(f)
        local file = string.match(tostring(getFilenameOfClosure(f)), "ProjectKhrusch_(%a+)%.lua$")
        if not file then return add(f) end
        local t = { name = file .. " " .. name, calls = 0, ms = 0, worst = 0 }
        LAB.times[#LAB.times + 1] = t
        wrapped[f] = function(...)
            if LAB.off then return end          -- the game without the mod's scripts, to compare
            local t0 = getTimestampMs()
            local result = f(...)
            local ms = getTimestampMs() - t0
            t.calls, t.ms, t.worst = t.calls + 1, t.ms + ms, math.max(t.worst, ms)
            return result
        end
        return add(wrapped[f])
    end
    event.Remove = function(f) return remove(wrapped[f] or f) end
end

function LAB.resetTimes()
    for _, t in ipairs(LAB.times) do t.calls, t.ms, t.worst = 0, 0, 0 end
end

-- "Hordes OnTick 120 ms in 800 calls, worst 9; ...", what took most first
function LAB.showTimes()
    local list, out = {}, {}
    for _, t in ipairs(LAB.times) do if t.ms > 0 then list[#list + 1] = t end end
    table.sort(list, function(a, b) return a.ms > b.ms end)
    for _, t in ipairs(list) do
        out[#out + 1] = string.format("%s %d ms in %d calls, worst %d", t.name, t.ms, t.calls, t.worst)
    end
    return table.concat(out, "; ")
end

-- ---------------------------------------------------------------------------------------
-- Tools for the tests
-- ---------------------------------------------------------------------------------------
local todo = {}
function LAB.after(ms, f) todo[#todo + 1] = { at = getTimestampMs() + ms, f = f } end

function LAB.go(x, y, z)
    local p = getPlayer()
    ISTimedActionQueue.clear(p)
    p:teleportTo(x + 0.5, y + 0.5, z)
end

-- Without a jump: for a few squares, or when it has to be this frame
function LAB.put(x, y, z)
    local p = getPlayer()
    p:setX(x + 0.5) p:setY(y + 0.5) p:setZ(z)
    p:setLastX(x + 0.5) p:setLastY(y + 0.5) p:setLastZ(z)
    p:setCurrentSquareFromPosition()
end

-- Nothing but the world on the screen
function LAB.hide()
    for _, get in ipairs({ function() return UIManager.getDebugConsole() end, function() return UIManager.getSpeedControls() end,
            function() return getPlayerInventory(0) end, function() return getPlayerLoot(0) end,
            function() return ISEquippedItem.instance end, function() return getPlayerHotbar(0) end }) do
        pcall(function() get():setVisible(false) end)
    end
end

-- 1 is the tiles' own size; bigger numbers show more of the world. The game glides from step to step, so this
-- takes a second or two
function LAB.zoom(to, last)
    local now = getCore():getZoom(0)
    local way = now < to and 1 or -1
    if math.abs(now - to) < 0.05 or way == -(last or way) then return end
    getCore():doZoomScroll(0, way)
    LAB.after(300, function() LAB.zoom(to, way) end)
end

-- Zomboid/Screenshots/khrusch_<name>.png
function LAB.shot(name) getCore():TakeFullScreenshot("khrusch_" .. name .. ".png") end

function LAB.where()
    local p = getPlayer()
    say(string.format("at %.1f %.1f %.1f, health %.0f%s", p:getX(), p:getY(), p:getZ(),
        p:getBodyDamage():getOverallBodyHealth(), p:isDead() and ", DEAD" or ""))
end

-- Nobody harms the test character. The game's own cheats only work in a game started with -debug; otherwise he
-- heals all the time, and zombies within 25 squares vanish, on every floor
function LAB.safe(on)
    local p = getPlayer()
    LAB.healing, LAB.guard = on, on and not isDebugEnabled() and 25
    p:setGodMod(on) p:setInvisible(on) p:setGhostMode(on)
end

function LAB.clear(r)
    local p, list, n = getPlayer(), getCell():getZombieList(), 0
    for i = list:size() - 1, 0, -1 do
        local z = list:get(i)
        if math.abs(z:getX() - p:getX()) < r and math.abs(z:getY() - p:getY()) < r then
            z:removeFromWorld() z:removeFromSquare()
            n = n + 1
        end
    end
    return n
end

function LAB.killAll()
    local all, list = {}, getCell():getZombieList()
    for i = 0, list:size() - 1 do all[#all + 1] = list:get(i) end
    for _, z in ipairs(all) do
        if not z:isDead() then z:Kill(getPlayer()) end
    end
    return #all
end

-- Switches the lamps on around the character
function LAB.lights(r)
    local p, n = getPlayer(), 0
    local px, py, pz = math.floor(p:getX()), math.floor(p:getY()), math.floor(p:getZ())
    for y = py - r, py + r do
        for x = px - r, px + r do
            local sq = getCell():getGridSquare(x, y, pz)
            for i = 0, sq and sq:getObjects():size() - 1 or -1 do
                local o = sq:getObjects():get(i)
                if instanceof(o, "IsoLightSwitch") and not o:isActivated() then
                    o:setActive(true)
                    n = n + 1
                end
            end
        end
    end
    return n
end

-- Tries a door from a square, without a key and with this one
function LAB.try(door, x, y, z, keyId)
    local p, out = getPlayer(), {}
    LAB.put(x, y, z)
    for _, id in ipairs({ false, keyId }) do
        local key = id and p:getInventory():AddItem("Base.Key1")
        if key then key:setKeyId(id) end
        door:ToggleDoor(p)
        out[#out + 1] = (id and "with the key " or "without a key ") .. (door:IsOpen() and "open" or "shut")
        if door:IsOpen() then door:ToggleDoor(p) end
        door:setLockedByKey(true)
        if key then p:getInventory():Remove(key) end
    end
    return x .. "," .. y .. "," .. z .. " " .. table.concat(out, ", ")
end

local nextGuard = 0
Events.OnTick.Add(function()
    local now = getTimestampMs()
    for i = #todo, 1, -1 do
        if now >= todo[i].at then
            local f = todo[i].f
            table.remove(todo, i)
            local ok, e = pcall(f)
            if not ok then say("later failed: " .. tostring(e)) end
        end
    end
    if LAB.eachTick then LAB.eachTick() end
    if now > nextGuard then
        nextGuard = now + 500
        if LAB.guard then LAB.clear(LAB.guard) end
        if LAB.healing then getPlayer():getBodyDamage():RestoreToFullHealth() end
    end
end)
