-- ProjectKhrusch: the yards are deadly. The fog in them is like no other.
--
--   - It burns. Every few seconds it gets to one part of the body. Bare skin burns there, and a burn gets worse each time.
--     Clothes keep it off, and wear down a little.
--   - It makes him ill, unless he wears a gas mask with a filter. First he coughs, and zombies hear that. He sees less and
--     less. Then he gets sick, he catches something that stays for a day or two, and in the end it kills him. What he has
--     breathed in goes away slowly when he is inside again.
--   - It takes him somewhere else. Whoever comes out of the middle of a yard can find himself back in it. Close to the walls
--     that doesn't happen, so they are the way through. Each time it gets less likely.
--   - A mannequin hunts him. It comes whenever he doesn't see it, and in the fog he sees only what is near. Its touch breaks
--     a bone and leaves him in the middle. The stranger the place, the faster it is. One can hear it whisper.
--
-- The air is clean on farms, on the roof, and where a factory, a power plant or the like takes the place of a yard. The
-- sandbox option DeadlyYards turns all this off. Single player only so far.

if isServer() or isClient() or not ProjectKhruschPlan then return end

local Plan, Box = ProjectKhruschPlan, ProjectKhruschBox
local M, HALL = 64, 15                  -- squares: a part of the block, and its stair hall
local floor, min, max = math.floor, math.min, math.max

-- Seconds are seconds of play at normal speed
local SKIN = 3                          -- seconds until it gets to the next part of the body
local BURN, WORSE, WORST = 10, 8, 60    -- how bad a new burn is, how much worse it gets each time, and at most. That is how
                                        -- many hours it needs under a bandage. Without one it costs health all the time
local WASH = 30                         -- one that is as bad as this needs washing
local WEAR, KEEP = 8, 0.4               -- once in so many times clothes wear down by one, but not below that share
local BREATH, REST = 1.4, 0.3           -- how much he breathes in per second, of 100, and how much goes away inside
local COUGH, EYES, SICK, FEVER, HURT = 8, 14, 25, 45, 70        -- from how much on he has what
local HARM = 0.7                        -- health per second that it costs in the end
local EDGE, DEEP = 6, 9                 -- squares from the nearest wall: it takes him where he comes out of the middle,
                                        -- after he has been that deep in it
local BACK = { 0.75, 0.5, 0.3, 0.15 }   -- how likely that is the first time, the second time...
local MIDDLE, AWAY = 14, 12             -- where it takes him: so far from the walls, and so far from where he was
local SHUTS, OPENS = 350, 1100          -- milliseconds: the fog closes in, and opens again
local COMES, NEXT = 12, 35              -- seconds until something hunts him, and until the next one does
local FROM, TO = 13, 22                 -- squares: how far from him it begins
local PACE, FASTER = 400, 130           -- milliseconds for a square, and how much less in the strangest places. He walks a
                                        -- square in 500
local LURK = 1200                       -- milliseconds that it stands behind him before it touches him
local SIGHT = 7                         -- squares that he can see in the fog
local LEFT = 20                         -- seconds inside after which it all begins from the start
local EVERY = 250                       -- milliseconds
local BREATHS = 5                       -- how often the filter is asked each time, so that it lasts about ten minutes
local AGAIN = 240                       -- seconds until he says something again

local FOG, CLEAR, HIGH = { 1, 0.62, 0.64, 0.45 }, { 0.35, 0.9, 0.9, 0.95 }, { 0.7, 0.9, 0.9, 0.95 }     -- how thick, and its colour
local KEY = "KhruschBreath"             -- in the player's mod data
-- Not the neck: a burn there costs ten times as much health as one on an arm, and he would be dead in half a minute
local PARTS = { "Head", "Torso_Upper", "Torso_Lower", "Groin", "UpperArm_L", "UpperArm_R", "ForeArm_L", "ForeArm_R", "Hand_L",
    "Hand_R", "UpperLeg_L", "UpperLeg_R", "LowerLeg_L", "LowerLeg_R", "Foot_L", "Foot_R" }
local BONES = { "Hand_L", "Hand_R", "ForeArm_L", "ForeArm_R", "UpperArm_L", "UpperArm_R", "LowerLeg_L", "LowerLeg_R",
    "Foot_L", "Foot_R" }

local clean = {}                        -- bricks with clean air
for _, big in ipairs(Box.big) do
    for _, brick in ipairs(big.bricks) do clean[brick] = true end
end
for _, sort in ipairs(Box.special) do
    for _, brick in ipairs(sort.kind == "farm" and sort.bricks or {}) do clean[brick] = true end
end
local function isClean(mx, my)
    local bx, by = Plan.brick(mx, my)
    return clean[by * Box.n + bx] == true
end

local since, left                       -- when he came into the fog, and when he left it; nil when it is long ago
local armed, times                      -- was he deep in the yard? how often did he come out of the middle?
local carried                           -- { when the fog closed in, where it takes him, is he there }
local nextSkin, nextCough, nextHunt, nextPsst = 0, 0, 0, 0
local nextLook, last, said = 0, nil, {}
local shown = { HIGH[1], HIGH[2], HIGH[3], HIGH[4] }

local function clock()
    local time = getGameTime()
    return time:getWorldAgeHours() * time:getMinutesPerDay() * 60 / 24
end

local function wanted()
    local page = SandboxVars and SandboxVars.ProjectKhrusch
    return (not page or page.DeadlyYards ~= false) and not (ProjectKhruschTicked and ProjectKhruschTicked("yards"))
end

local function say(p, what, now)
    if now < (said[what] or 0) then return end
    said[what] = now + AGAIN
    p:Say(getText("IGUI_KhruschYard_" .. what))
end

-- How far he is from the nearest wall of a yard with fog, and which one it is; nil anywhere else
local function depth(p)
    local sq = p:getCurrentSquare()
    if not sq or sq:getZ() > 0 or not sq:isOutside() then return end
    local mx, my = floor(sq:getX() / M), floor(sq:getY() / M)
    local u, v = sq:getX() - mx * M, sq:getY() - my * M
    if u < HALL or v < HALL or isClean(mx, my) then return end
    return min(u - HALL, M - 1 - u, v - HALL, M - 1 - v), mx, my
end

-- ---------------------------------------------------------------------------------------
-- Skin, lungs and eyes
-- ---------------------------------------------------------------------------------------
-- What he wears over a part of the body, the outermost first
local function over(p, name)
    local worn = p:getWornItems()
    for i = worn:size() - 1, 0, -1 do
        local item = worn:get(i):getItem()
        local parts = instanceof(item, "Clothing") and item:getCoveredParts()
        for k = 0, parts and parts:size() - 1 or -1 do
            local visual = item:getVisual()
            if tostring(parts:get(k)) == name and not (visual and visual:getHole(parts:get(k)) > 0) then return item end
        end
    end
end

local function skin(p, now)
    local name = PARTS[ZombRand(#PARTS) + 1]
    local item = over(p, name)
    if item then
        if ZombRand(WEAR) == 0 and item:getCondition() > KEEP * item:getConditionMax() then
            item:setCondition(item:getCondition() - 1)
        end
        return
    end
    local part = p:getBodyDamage():getBodyPart(BodyPartType[name])
    part:setBurnTime(min(WORST, max(BURN, part:getBurnTime() + WORSE)))
    if part:getBurnTime() >= WASH then part:setNeedBurnWash(true) end
    p:playerVoiceSound("PainFromScratch")
    say(p, "burns", now)
end

local function lungs(p, dt, now, inFog)
    local data = p:getModData()
    local breath = data[KEY] or 0
    if not inFog and breath == 0 then return 0 end
    local safe = not inFog
    for _ = 1, inFog and BREATHS or 0 do safe = p:isProtectedFromToxic(true) end        -- this uses up the filter
    breath = safe and max(0, breath - REST * dt) or min(100, breath + BREATH * dt)
    data[KEY] = breath > 0 and breath or nil
    if breath < COUGH then return breath end
    local body, stats = p:getBodyDamage(), p:getStats()
    if now >= nextCough then
        nextCough = now + (13 - 8 * breath / 100) * ZombRandFloat(0.7, 1.3)
        body:TriggerSneezeCough()                       -- the game makes the noise for zombies as well
        if inFog then say(p, "breath", now) end
    end
    if safe then return breath end
    if breath >= SICK then
        stats:set(CharacterStat.FOOD_SICKNESS, max(stats:get(CharacterStat.FOOD_SICKNESS), min(80, breath)))
    end
    if breath >= FEVER then
        body:setHasACold(true)
        body:setColdStrength(max(body:getColdStrength(), breath))
    end
    if breath >= HURT then body:ReduceGeneralHealth(HARM * dt) end
    return breath
end

-- ---------------------------------------------------------------------------------------
-- Somewhere else in the same yard
-- ---------------------------------------------------------------------------------------
local function carry(p, mx, my)
    if carried then return end
    local x, y = mx * M + HALL + MIDDLE, my * M + HALL + MIDDLE
    local wide = M - HALL - 2 * MIDDLE
    for tries = 1, 60 do
        local sq = getCell():getGridSquare(x + ZombRand(wide), y + ZombRand(wide), 0)
        if sq and sq:isFree(false) and not sq:isSolidTrans() and sq:isOutside()
                and (tries > 40 or IsoUtils.DistanceTo(sq:getX(), sq:getY(), p:getX(), p:getY()) >= AWAY) then
            carried = { getTimestampMs(), sq, false }
            return
        end
    end
end

local function put(p, sq)
    ISTimedActionQueue.clear(p)
    local x, y = sq:getX() + 0.5, sq:getY() + 0.5
    p:setX(x) p:setY(y) p:setZ(0)
    p:setLastX(x) p:setLastY(y) p:setLastZ(0)
    p:setCurrentSquareFromPosition()
end

-- What he sees: a circle that gets smaller with what he has breathed in, and shuts for a moment when the fog takes him
local function eyes(p, breath)
    local n, shut = p:getPlayerNum(), 0
    if carried then
        local gone = getTimestampMs() - carried[1]
        if gone >= SHUTS and not carried[3] then
            carried[3] = true
            put(p, carried[2])
        end
        shut = gone < SHUTS and gone / SHUTS or 1 - (gone - SHUTS) / OPENS
        if shut <= 0 then carried, shut = nil, 0 end
    end
    local bad = max(0, min(1, (breath - EYES) / (90 - EYES)))
    if bad == 0 and shut == 0 then
        ProjectKhruschDim[n] = nil
        return
    end
    local radius = (10 - 7 * bad) * (1 - shut) + shut
    ProjectKhruschDim[n] = { radius, max(1, radius * 0.7), max(0.12 + 0.4 * bad, 0.6 * shut), 0.3 + 0.4 * bad,
        max(0.25 + 0.45 * bad, 0.9 * shut) }
end

-- ---------------------------------------------------------------------------------------
-- What hunts him
-- ---------------------------------------------------------------------------------------
ProjectKhruschHunter = nil              -- the mannequin, for server/ProjectKhrusch_Mannequins.lua, and how it does it
ProjectKhruschHunt = { pace = PACE, sight = SIGHT, lurk = LURK }

function ProjectKhruschHunt.step(q, p)
    local now = getTimestampMs()
    if now < nextPsst or q:DistToProper(p) > 15 then return end
    nextPsst = now + 4000 + ZombRand(5000)
    q:playSound(ZombRand(2) == 0 and "VoiceFemaleWhisperPsst" or "VoiceFemaleWhisperHey")
end

function ProjectKhruschHunt.touch(object, p)
    ProjectKhruschHunter = nil
    object:getSquare():RemoveTileObject(object)
    nextHunt = clock() + NEXT
    ProjectKhruschMannequins.breakBone(p, BONES)
    local _, mx, my = depth(p)
    if mx then carry(p, mx, my) end
end

local function hunt(p, mx, my, now)
    local hunter = ProjectKhruschHunter
    local q = hunter and hunter:getSquare()
    if q and hunter:getObjectIndex() >= 0 then
        local far = q:DistToProper(p)
        if far > 45 then ProjectKhruschHunter = nil return end          -- in another yard. It goes when nobody sees it
        if far < 15 then                                                -- and panic makes the view narrower
            local stats = p:getStats()
            stats:set(CharacterStat.PANIC, max(stats:get(CharacterStat.PANIC), 85))
            say(p, "hunter", now)
        end
        return
    elseif hunter then                                                  -- somebody has broken it
        ProjectKhruschHunter, nextHunt = nil, now + NEXT
    end
    if now < nextHunt or ProjectKhruschTicked and ProjectKhruschTicked("unseen") then return end
    for _ = 1, 40 do
        local x, y = mx * M + HALL + 1 + ZombRand(M - HALL - 2), my * M + HALL + 1 + ZombRand(M - HALL - 2)
        local sq, far = getCell():getGridSquare(x, y, 0), IsoUtils.DistanceTo(x, y, p:getX(), p:getY())
        if sq and far >= FROM and far <= TO and sq:isOutside() and ProjectKhruschMannequins.vacant(sq) then
            ProjectKhruschHunt.pace = PACE - FASTER * min(1, Plan.strangeness(mx, my))
            local object = ProjectKhruschMannequins.new(x, y, 0, true)
            ProjectKhruschHunter = object
            return
        end
    end
end

-- ---------------------------------------------------------------------------------------
-- All of it
-- ---------------------------------------------------------------------------------------
-- The fog itself. On the ground floor one sees the yard from inside as well
local function weather(p, deadly, ms)
    local aim = HIGH
    if p:getZ() < 1 then
        aim = deadly and not isClean(floor(p:getX() / M), floor(p:getY() / M)) and FOG or CLEAR
    end
    local far = 0
    for i = 1, 4 do far = max(far, math.abs(aim[i] - shown[i])) end
    if far == 0 then return end
    for i = 1, 4 do
        shown[i] = far < 0.01 and aim[i] or shown[i] + (aim[i] - shown[i]) * min(1, ms / 700)
    end
    ProjectKhruschFog(shown[1], shown[2], shown[3], shown[4])
end

local function look(p, dt, now, deadly)
    local d, mx, my = nil, nil, nil
    if deadly then d, mx, my = depth(p) end
    local breath = lungs(p, dt, now, d ~= nil)
    if not d then
        left = left or now
        if since and now - left > LEFT then since, armed, times, ProjectKhruschHunter = nil, false, 0, nil end
        return breath
    end
    left = nil
    if not since then
        since, armed, times = now, false, 0
        nextSkin, nextHunt = now + SKIN, now + COMES
    end
    if now >= nextSkin then
        nextSkin = now + SKIN
        skin(p, now)
    end
    if d >= DEEP then armed = true
    elseif armed and d < EDGE and not carried then
        armed, times = false, times + 1
        if ZombRandFloat(0, 1) < (BACK[times] or 0) then
            carry(p, mx, my)
            say(p, times == 1 and "where" or "walls", now)
        end
    end
    hunt(p, mx, my, now)
    return breath
end

local breathed, lastTick = 0, 0
local function tick()
    local p, ms = getSpecificPlayer(0), getTimestampMs()
    if ProjectKhruschMoving or not p then return end
    if p:isDead() then
        ProjectKhruschDim[p:getPlayerNum()] = nil
        return
    end
    local deadly = wanted()
    weather(p, deadly, ms - lastTick)
    lastTick = ms
    if ms >= nextLook then
        nextLook = ms + EVERY
        local now = clock()
        breathed = look(p, max(0, min(5, now - (last or now))), now, deadly)
        last = now
    end
    eyes(p, breathed)
end

local ours = false
Events.OnGameStart.Add(function()
    since, left, armed, times, carried, last, said = nil, nil, false, 0, nil, nil, {}
    nextSkin, nextCough, nextHunt, nextPsst, nextLook, breathed, lastTick = 0, 0, 0, 0, 0, 0, getTimestampMs()
    shown, ProjectKhruschHunter = { HIGH[1], HIGH[2], HIGH[3], HIGH[4] }, nil
    ours = string.find(tostring(getWorld():getMap()), "ProjectKhrusch", 1, true) ~= nil
end)
Events.OnTick.Add(function()
    if not ours then return end
    local ok, err = pcall(tick)
    if not ok then
        ours = false
        print("ProjectKhrusch: the yards are harmless now: " .. tostring(err))
    end
end)
