-- ProjectKhrusch: the red lamps give strange places away.
--
-- In a part of the block with strange floors, the red lamps around the player flicker now and then, and beside such a
-- part half as often. In the stranger ones they also go out, one after the other from the far end towards him, and stay
-- out for a while. The more strange floors, the more often and the longer. In the dark he can't see the mannequins,
-- and what he can't see may move.
--
-- A lamp changes at most twice a second, for people who can't bear flashes. The sandbox option LampsFlicker turns it off.

if isServer() or isClient() then return end

local Plan = ProjectKhruschPlan

local GREEN = 0.019                     -- by this we know our red lamps (ProjectKhrusch_EmergencyLights.lua)
local NEAR, FAR = 12, 26                -- squares: which lamps flicker, and which go out
local MEAN = 90                         -- seconds from one time to the next in the strangest places, on average
local OUTAGE = 0.6                      -- how strange a place is where they go out
local OUT = { 4, 20 }                   -- seconds that they stay out, in the strangest places
local WAVE = 350                        -- milliseconds from one lamp to the next

local due = {}                          -- { when, light, on or off }, what is still to happen
local nextLook = 0

local function wanted()
    local page = SandboxVars and SandboxVars.ProjectKhrusch
    return not page or page.LampsFlicker ~= false
end

-- Our lamps on his floor, the nearest first
local function lamps(p, reach)
    local all, found, z = getCell():getLamppostPositions(), {}, math.floor(p:getZ())
    for i = 0, all:size() - 1 do
        local light = all:get(i)
        if light:getZ() == z and math.abs(light:getG() - GREEN) < 0.001 then
            local d = math.max(math.abs(light:getX() + 0.5 - p:getX()), math.abs(light:getY() + 0.5 - p:getY()))
            if d < reach then found[#found + 1] = { light, d } end
        end
    end
    table.sort(found, function(a, b) return a[2] < b[2] end)
    return found
end

local function sound(light)
    local sq = getCell():getGridSquare(light:getX(), light:getY(), light:getZ())
    if sq then sq:playSound("LightFlicker") end
end

local function plan(at, light, on) due[#due + 1] = { at, light, on } end

local function flicker(p)
    local near, now = lamps(p, NEAR), getTimestampMs()
    for k = 1, math.min(#near, 1 + ZombRand(3)) do
        local at = now + ZombRand(600)
        sound(near[k][1])
        for _ = 1, 2 + ZombRand(3) do
            plan(at, near[k][1], false)
            at = at + 250 + ZombRand(150)
            plan(at, near[k][1], true)
            at = at + 750 + ZombRand(700)
        end
    end
end

local function goOut(p, strange)
    local all, now = lamps(p, FAR), getTimestampMs()
    local back = now + #all * WAVE + math.floor(1000 * (OUT[1] + (OUT[2] - OUT[1]) * strange * ZombRandFloat(0.5, 1)))
    for k = #all, 1, -1 do
        plan(now + (#all - k) * WAVE, all[k][1], false)
        plan(back, all[k][1], true)
    end
    if all[1] then sound(all[1][1]) end
end

-- For other scripts as well
function ProjectKhruschFlicker(out)
    local p = getSpecificPlayer(0)
    if #due > 0 or not p or not wanted() then return end
    if out then goOut(p, 1) else flicker(p) end
end

-- How strange it is here. What is next door counts for half
local function strangeness(p)
    local mx, my = math.floor(p:getX() / 64), math.floor(p:getY() / 64)
    local beside = math.max(Plan.strangeness(mx - 1, my), Plan.strangeness(mx + 1, my), Plan.strangeness(mx, my - 1),
        Plan.strangeness(mx, my + 1))
    return math.max(Plan.strangeness(mx, my), beside / 2)
end

local function tick()
    local now = getTimestampMs()
    if #due > 0 then
        local rest = {}                 -- in this order, or a lamp could stay out after a long frame
        for _, it in ipairs(due) do
            if now >= it[1] then it[2]:setActive(it[3]) else rest[#rest + 1] = it end
        end
        due = rest
    end
    if now < nextLook then return end
    nextLook = now + 1000
    local p = getSpecificPlayer(0)
    if #due > 0 or ProjectKhruschMoving or not p or p:isDead() or not wanted() then return end
    local strange = strangeness(p)
    if ZombRandFloat(0, 1) * MEAN >= strange then return end
    if strange >= OUTAGE and ZombRand(2) == 0 then goOut(p, strange) else flicker(p) end
end

Events.OnGameStart.Add(function()
    due, nextLook = {}, 0
    if not Plan or not string.find(tostring(getWorld():getMap()), "ProjectKhrusch", 1, true) then return end
    Events.OnTick.Remove(tick)
    Events.OnTick.Add(tick)
end)
