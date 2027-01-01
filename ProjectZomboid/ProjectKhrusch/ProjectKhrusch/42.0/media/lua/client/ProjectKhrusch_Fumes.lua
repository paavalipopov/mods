-- ProjectKhrusch: the fumes of a generator that runs indoors.
--
-- The game fills the whole building with them, and for the game the endless block is one building (DECISIONS.md, 038):
-- within two minutes everybody in it would be dead. Here they fill the floor of the hall or the wing where the generator
-- runs, with the flats along it. They cost as much health as in the game, a gas mask with a filter helps, and he coughs.
-- On the roof and in a yard a generator does no harm, as ever. Single player only so far.

if isServer() or isClient() or not ProjectKhruschPlan then return end

require "TimedActions/ISActivateGenerator"

local M, HALL = 64, 15                  -- squares: a part of the block, and its stair hall
local HARM = 1                          -- health per second, as in the game
local COUGH = 7                         -- seconds
local EVERY = 500                       -- milliseconds
local BREATHS = 10                      -- how often the filter is asked each time, so that it lasts about ten minutes
local DATA = "KhruschGenerators"        -- in the world's mod data: "x/y/z" of the ones that run indoors
local floor = math.floor

local ours = false
local nextLook, nextCough, last = 0, 0, nil

local function clock()                  -- seconds of play
    local time = getGameTime()
    return time:getWorldAgeHours() * time:getMinutesPerDay() * 60 / 24
end

-- The building of a square if it is the block, and not a shed in a yard
local function blockAt(sq)
    local building = sq and sq:getBuilding()
    return building and ProjectKhruschPrinter.isBlock(building) and building or nil
end

-- The floor of a hall, of a wing or of a factory
local function floorOf(x, y, z)
    local mx, my = floor(x / M), floor(y / M)
    local u, v = x - mx * M, y - my * M
    return mx .. "/" .. my .. "/" .. z .. (u < HALL and (v < HALL and "hall" or "south") or v < HALL and "east" or "yard")
end

local function note(generator)
    local sq = generator and generator:isActivated() and generator:getSquare()
    if not sq or not blockAt(sq) then return end
    ModData.getOrCreate(DATA)[sq:getX() .. "/" .. sq:getY() .. "/" .. sq:getZ()] = true
end

local complete = ISActivateGenerator.complete
function ISActivateGenerator:complete()
    local done = complete(self)
    if ours then note(self.generator) end
    return done
end

-- Is there one on his floor that runs?
local function fumes(sq)
    local all, off, bad = ModData.getOrCreate(DATA), {}, false
    local here = blockAt(sq) and floorOf(sq:getX(), sq:getY(), sq:getZ())
    for key in pairs(all) do
        local x, y, z = key:match("^(%d+)/(%d+)/(%d+)$")
        x, y, z = tonumber(x), tonumber(y), tonumber(z)
        local there = getCell():getGridSquare(x, y, z)
        local generator = there and there:getGenerator()
        if generator and generator:isActivated() then
            bad = bad or here == floorOf(x, y, z)
        elseif there then
            off[#off + 1] = key
        end
    end
    for _, key in ipairs(off) do all[key] = nil end
    return bad
end

local function look(p, sq, dt, now)
    if not fumes(sq) then return end
    local safe = false
    for _ = 1, BREATHS do safe = p:isProtectedFromToxic(true) end       -- this uses up the filter
    if safe then return end
    p:getBodyDamage():ReduceGeneralHealth(HARM * dt)
    if now >= nextCough and ProjectKhruschCough then
        nextCough = now + COUGH * ZombRandFloat(0.7, 1.3)
        ProjectKhruschCough(p, false)
    end
end

local function tick()
    local p, ms = getSpecificPlayer(0), getTimestampMs()
    local sq = p and not p:isDead() and p:getCurrentSquare()
    if ProjectKhruschMoving or not sq then return end
    local block = blockAt(sq)
    if block and block:isToxic() then block:setToxic(false) end         -- the game notes it now and then
    if ms < nextLook then return end
    nextLook = ms + EVERY
    local now = clock()
    look(p, sq, math.max(0, math.min(5, now - (last or now))), now)
    last = now
end

Events.OnGameStart.Add(function()
    nextLook, nextCough, last = 0, 0, nil
    ours = string.find(tostring(getWorld():getMap()), "ProjectKhrusch", 1, true) ~= nil
end)
Events.OnTick.Add(function()
    if not ours then return end
    local ok, err = pcall(tick)
    if not ok then
        ours = false
        print("ProjectKhrusch: no fumes: " .. tostring(err))
    end
end)
