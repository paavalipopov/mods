-- ProjectKhrusch: floors that are far too hot, or freezing.
--
-- In parts of the block with strange floors, the air on one floor of a wing can be like nowhere else. Which one is
-- settled by chance that is the same every time. The player says so and feels it, and he sees ice or steam
-- (server/ProjectKhrusch_Frost.lua).
--
--   - Hot, 50 degrees: a heat source, as a campfire is one. It only warms the room it stands in, so it goes where he
--     goes. Clothes off, and something to drink.
--   - Cold: a heat source can't cool, and the game keeps every room at 22 degrees as long as there is power. So this
--     draws the warmth from the player himself. Naked he gets very cold within a minute or two, in ordinary clothes a
--     bit cold, and dressed for the winter he doesn't mind.

if isServer() or isClient() or not ProjectKhruschPlan then return end

local Plan = ProjectKhruschPlan
local M, HALL = 64, 15                  -- squares: a part of the block, and its stair hall

local CHANCE = { 15, 30, 50 }           -- percent of the parts with one strange floor, with some, with nothing else
local HEAT, REACH, STEP = 60, 20, 5     -- the heat source: how hot, how far it reaches, and when it follows him
local COLDEST, CLOTHES = 20, 7          -- what draws at a naked body, and how much each step of insulation helps
local DRAW = 0.02 / 24                  -- the share of the difference that goes in a second of the game's time
local AGAIN = 300000                    -- milliseconds until he says it again

local PARTS = { "Head", "Neck", "Torso_Upper", "Torso_Lower", "Groin", "UpperArm_L", "UpperArm_R", "ForeArm_L", "ForeArm_R",
    "Hand_L", "Hand_R", "UpperLeg_L", "UpperLeg_R", "LowerLeg_L", "LowerLeg_R", "Foot_L", "Foot_R" }

local here, source, at                  -- the floor he is on, if it is one of them; the heat source and its square
local forced                            -- by the test window
local nextLook, hour, said = 0, nil, {}

-- Which floor of a part it is, if any: { z, "E" or "S", "hot" or "cold" }
function Plan.air(mx, my)
    local step = math.min(#CHANCE, math.floor(Plan.strangeness(mx, my) * #CHANCE + 0.5))
    if step == 0 then return end
    local throw = Plan.dice(mx, my, Plan.seed + 11)
    if throw(100) >= CHANCE[step] then return end
    return { 1 + throw(5), throw(2) == 0 and "E" or "S", throw(2) == 0 and "hot" or "cold" }
end

-- The floor of a wing that he is on, if he isn't in a stair hall or in a courtyard
local function floorOf(p)
    local mx, my, z = math.floor(p:getX() / M), math.floor(p:getY() / M), math.floor(p:getZ())
    local x, y = p:getX() - mx * M, p:getY() - my * M
    local way = y < HALL and x >= HALL and "E" or x < HALL and y >= HALL and "S"
    if way then return mx .. "/" .. my .. "/" .. z .. way, mx, my, z, way end
end

local function airOf(key, mx, my, z, way)
    if forced and forced[1] == key then return forced[2] end
    local air = Plan.air(mx, my)
    return air and air[1] == z and air[2] == way and air[3]
end

local function leave()
    if source then getCell():removeHeatSource(source) end
    here, source, at, hour = nil, nil, nil, nil
end

local function enter(p, name, kind)
    here = name
    local now = getTimestampMs()
    if now >= (said[here] or 0) then p:Say(getText("IGUI_KhruschAir_" .. kind)) end
    said[here] = now + AGAIN
end

local function warm(p)
    local sq = p:getCurrentSquare()
    if not sq or source and at:getRoom() == sq:getRoom() and at:DistToProper(sq) < STEP then return end
    if source then getCell():removeHeatSource(source) end
    source, at = IsoHeatSource.new(sq:getX(), sq:getY(), sq:getZ(), REACH, HEAT), sq
    getCell():addHeatSource(source)
end

local function insulation(body)
    local sum = 0
    for _, part in ipairs(PARTS) do sum = sum + body:getNodeForType(BodyPartType[part]):getInsulation() end
    return sum / #PARTS
end

local function chill(p)
    local now, was = getGameTime():getWorldAgeHours(), hour
    hour = now
    if not was then return end
    local stats, aim = p:getStats(), COLDEST + CLOTHES * insulation(p:getBodyDamage():getThermoregulator())
    local t = stats:get(CharacterStat.TEMPERATURE)
    if t > aim then stats:set(CharacterStat.TEMPERATURE, t - (t - aim) * math.min(0.2, DRAW * (now - was) * 3600)) end
end

local function tick()
    local now = getTimestampMs()
    if now < nextLook then return end
    nextLook = now + 1000
    local p = getSpecificPlayer(0)
    if ProjectKhruschMoving or not p or p:isDead() then return end
    local key, mx, my, z, way = floorOf(p)
    local kind = key and airOf(key, mx, my, z, way)
    if here and (not kind or here ~= key .. kind) then leave() end
    if not kind then return end
    if not here then enter(p, key .. kind, kind) end
    if kind == "cold" then chill(p) else warm(p) end
end

-- For the test window: the floor he is on becomes hot or cold, or as it was
function ProjectKhruschAir(kind)
    local p = getSpecificPlayer(0)
    if not p then return end
    local key, mx, my, z, way = floorOf(p)
    if not key then return p:Say(getText("IGUI_KhruschTest_NoWing")) end
    forced = not (forced and forced[1] == key and forced[2] == kind) and { key, kind } or nil
    ProjectKhruschFrostFloor(mx, my, z, way, airOf(key, mx, my, z, way))
    said = {}
end

Events.OnGameStart.Add(function()
    here, source, at, forced, nextLook, hour, said = nil, nil, nil, nil, 0, nil, {}
    if not string.find(tostring(getWorld():getMap()), "ProjectKhrusch", 1, true) then return end
    Events.OnTick.Remove(tick)
    Events.OnTick.Add(tick)
end)
