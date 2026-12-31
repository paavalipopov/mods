-- ProjectKhrusch: floors that are far too hot, or freezing.
--
-- Where the block gets strange, heat or cold creeps into some corridors and the flats along them (Plan.symptom). At first
-- one only sees it (server/ProjectKhrusch_Creep.lua). From the second step on the player feels it, and says so.
--
--   - Hot, 50 degrees: a heat source, as a campfire is one. It only warms the room it stands in, so it goes where he
--     goes. Clothes off, and something to drink.
--   - Cold: a heat source can't cool, and the game keeps every room at 22 degrees as long as there is power. So this
--     draws the warmth from the player himself. Naked he gets very cold within a minute or two, in ordinary clothes a
--     bit cold, and dressed for the winter he doesn't mind.

if isServer() or isClient() or not ProjectKhruschPlan then return end

local Plan = ProjectKhruschPlan
local M, HALL = 64, 15                  -- squares: a part of the block, and its stair hall

local HEAT, REACH, STEP = 60, 20, 5     -- the heat source: how hot, how far it reaches, and when it follows him
local COLDEST, CLOTHES = 20, 7          -- what draws at a naked body, and how much each step of insulation helps
local DRAW = 0.02 / 24                  -- the share of the difference that goes in a second of the game's time
local AGAIN = 300000                    -- milliseconds until he says it again

local PARTS = { "Head", "Neck", "Torso_Upper", "Torso_Lower", "Groin", "UpperArm_L", "UpperArm_R", "ForeArm_L", "ForeArm_R",
    "Hand_L", "Hand_R", "UpperLeg_L", "UpperLeg_R", "LowerLeg_L", "LowerLeg_R", "Foot_L", "Foot_R" }

local here, source, at                  -- the floor he is on, if it is one of them; the heat source and its square
local nextLook, hour, said = 0, nil, {}

-- The floor of a wing that he is on, if he isn't in a stair hall or in a courtyard
local function floorOf(p)
    local mx, my, z = math.floor(p:getX() / M), math.floor(p:getY() / M), math.floor(p:getZ())
    local x, y = p:getX() - mx * M, p:getY() - my * M
    local way = y < HALL and x >= HALL and "E" or x < HALL and y >= HALL and "S"
    if way then return mx .. "/" .. my .. "/" .. z .. way, mx, my, z, way end
end

local function airOf(mx, my, z, way)
    local what, far = Plan.symptom(mx, my, z, way)
    return (what == "hot" or what == "cold") and far >= Plan.STEP and what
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
    local kind = key and airOf(mx, my, z, way)
    if here and (not kind or here ~= key .. kind) then leave() end
    if not kind then return end
    if not here then enter(p, key .. kind, kind) end
    if kind == "cold" then chill(p) else warm(p) end
end

-- For the test window: the floor he is on gets something strange, as far as it can go, or what belongs there
function ProjectKhruschForce(what)
    local p = getSpecificPlayer(0)
    if not p then return end
    local _, mx, my, z, way = floorOf(p)
    if not way then return p:Say(getText("IGUI_KhruschTest_NoWing")) end
    local key = mx .. "/" .. my .. "/" .. z .. way
    local now = Plan.forced[key]
    Plan.forced[key] = not (now and now[1] == what) and { what, 1 } or nil
    ProjectKhruschCreepNow()
    said = {}
end

Events.OnGameStart.Add(function()
    here, source, at, nextLook, hour, said = nil, nil, nil, 0, nil, {}
    Plan.forced = {}
    if not string.find(tostring(getWorld():getMap()), "ProjectKhrusch", 1, true) then return end
    Events.OnTick.Remove(tick)
    Events.OnTick.Add(tick)
end)
