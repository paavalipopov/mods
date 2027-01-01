-- ProjectKhrusch: what mannequins do. IDEAS.md has the design, TASK_MANNEQUINS.md what was tried (written by Codex).
--
-- They are tiles, four of each: looking north, east, south and west. The map supplies them, and
-- ProjectKhrusch_Dummies.lua finds them when their place loads. One rule: a mannequin only moves while its owner,
-- the nearest player on its floor, can't see it. A dark square counts as one that he can't see.
--
--   - Most sleep and never turn. Some are awake: in ordinary places those turn to the player, in strange ones they come
--     closer. Each has a number that it keeps, so the stranger a place gets, the more of the same ones wake up.
--   - In the light, a player also sees what is within three squares behind his back, so they stop at four. But when one
--     has stood there for a few seconds with nothing in between, it is beside him all at once.
--   - They don't open doors. They wait behind them, and after a while they wander about.
--   - At night twice as many are awake, and while he sleeps they come to him (ProjectKhrusch_Nights.lua).
--   - A touch is worse the stranger the place is. Tier 1: a random mix of panic, nausea, tiredness and a curse on the
--     eyes (ProjectKhrusch_Curse.lua). Tier 2: he gets sick or breaks a bone in a hand or an arm as well. Tier 3: his eyes
--     go dark for sure, and when he can see again he is somewhere else, some courtyards away. Tier 4: he dies.
--   - After that they shatter: a puff of dust, and a heap of broken plaster on the floor with their clothes in it. But
--     after tier 3 and 4 they turn into a double of him (ProjectKhrusch_Doubles.lua).
--   - Blunt weapons smash them, loudly. Blades do nothing.
--   - In the heap is a hand as well, for the rubbish room (ProjectKhrusch_Things.lua).
--   - One of them hunts whoever is out in a yard (client/ProjectKhrusch_Yards.lua): it is faster, and in the fog he only
--     sees it when it is near. That script says what its touch does.
--
-- Single player only so far.

if isServer() or isClient() then return end
local M = {}
ProjectKhruschMannequins = M

-- The share that comes closer, by how strange the place is. Every double that walks the block wakes more of them, half as
-- many again. Of the others, those below TURN do nothing else
local AWAKE = { { 1.1, 0.9 }, { 0.9, 0.5 }, { 0.5, 0.25 }, { 0.01, 0.1 } }
local MORE, MOST, TURN = 0.5, 0.9, 0.2
local NIGHT, DUSK, DAWN = 2, 22, 5      -- at night, between these hours, so many times as many are awake, and turn
local CALMS = 0.05                      -- how much calmer a place gets when somebody breaks one there. The rest is up to what
                                        -- is left of it (ProjectKhrusch_Things.lua)
local CARRIED = 2                       -- so many times as many are awake while somebody carries something like that
local prefix, COUNT = "khrusch_dummies_01_", 48
local offsets = {{1,0}, {-1,0}, {0,1}, {0,-1}}

-- How strange a place is, from 0 to 1, and a bit more in the strangest. On the map without the endless block only the floors where they live are
local function strangeness(x, y, z)
    if ProjectKhruschPlan then return ProjectKhruschPlan.strangeness(math.floor(x / 64), math.floor(y / 64)) end
    local zones = getWorld():getMetaGrid():getZonesAt(x, y, z)
    for i = 0, (zones and zones:size() or 0) - 1 do
        if zones:get(i):getName() == "KhruschDummies" then return 0.3 end
    end
    return 0
end

function M.tile(object)
    local sprite = object:getSprite()
    local name = sprite and sprite:getName()
    if name and string.sub(name, 1, #prefix) == prefix then
        local tile = tonumber(string.sub(name, #prefix + 1))
        if tile and tile >= 0 and tile < COUNT then return tile end
    end
end

-- A new one, like those on the map. hunter: one that hunts in a yard
function M.new(x, y, z, hunter)
    local q = getCell():getGridSquare(x, y, z)
    local object = IsoObject.new(getCell(), q, prefix .. ZombRand(COUNT))
    if hunter then object:getModData().khruschHunter = true end
    q:AddTileObject(object)
    M.watch(object)
    return object
end

-- "sleep", "turn" or "follow"
function M.mode(object)
    local data, q = object:getModData(), object:getSquare()
    if data.khruschHunter then return "follow" end
    if data.khruschStill and ProjectKhruschPlan then             -- it came to his bed (ProjectKhrusch_Nights.lua)
        if ProjectKhruschPlan.hours() < data.khruschStill then return "sleep" end
        data.khruschStill = nil
    end
    data.khruschOwn = data.khruschOwn or ZombRandFloat(0, 1)
    local strange, share = strangeness(q:getX(), q:getY(), q:getZ()), 0
    for i = #AWAKE, 1, -1 do
        if strange >= AWAKE[i][1] then share = AWAKE[i][2] end
    end
    local doubles = ProjectKhruschDoubles and ProjectKhruschDoubles.leading() or 0
    if ProjectKhruschThings and ProjectKhruschThings.carried() then share = share * CARRIED end
    local hour = getGameTime():getTimeOfDay()
    local night = (hour >= DUSK or hour < DAWN) and NIGHT or 1
    if data.khruschOwn < math.min(MOST, share * night * (1 + MORE * doubles)) then return "follow" end
    return data.khruschOwn < TURN * night and "turn" or "sleep"
end

local function delta(q, player)
    local dx = player:getX() - q:getX() - 0.5
    local dy = player:getY() - q:getY() - 0.5
    return dx*dx + dy*dy, dx, dy
end

-- Does he see a square? sight: in the fog, no farther than that
local function visible(q, p, sight)
    return q:isCanSee(p:getPlayerNum()) and (not sight or delta(q, p) < sight * sight)
end

function M.owner(q)
    local best, distance
    for n = 0, getNumActivePlayers() - 1 do
        local p = getSpecificPlayer(n)
        if p and not p:isDead() and math.floor(p:getZ()) == q:getZ() then
            local d = delta(q, p)
            if not distance or d < distance then best, distance = p, d end
        end
    end
    return best, distance
end

local owner = M.owner

-- Is there nothing between two squares next to each other? A shut door counts, and so does a window
local function clear(q, target)
    if not target or q:getZ() ~= target:getZ() then return false end
    if q == target then return true end
    if q:getX() ~= target:getX() and q:getY() ~= target:getY() then
        local cell = getCell()
        local a = cell:getGridSquare(q:getX(), target:getY(), q:getZ())
        local b = cell:getGridSquare(target:getX(), q:getY(), q:getZ())
        return clear(q, a) and clear(a, target) and clear(q, b) and clear(b, target)
    end
    local door = q:getDoorTo(target)
    return (not door or door:IsOpen()) and not q:isWindowTo(target) and not q:isBlockedTo(target)
end

M.clear = clear

local function vacant(q)
    if not q:hasFloor() or q:HasStairs() or q:isSolidTrans() or not q:isFree(false)
        or q:getMovingObjects():size() > 0 then return false end
    -- isFree can be true on a mannequin tile.
    local objects = q:getObjects()
    for i = 0, objects:size() - 1 do
        if M.tile(objects:get(i)) or instanceof(objects:get(i), "IsoMannequin") then return false end
    end
    return true
end
M.vacant = vacant

function M.move(object, to)
    object:getSquare():RemoveTileObject(object)
    object:setSquare(to)
    to:AddTileObject(object)
end

-- One square closer to the player, if he can't see that one either. Returns where it stands then
function M.step(state, q, p, now)
    local best, score
    local wandering = now < (state.wanderUntil or 0)
    local distance = delta(q, p)
    for _, offset in ipairs(offsets) do
        local t = getCell():getGridSquare(q:getX()+offset[1], q:getY()+offset[2], q:getZ())
        if t and clear(q, t) and not visible(t, p, state.sight) and vacant(t) then
            local d = delta(t, p)
            if wandering then d = ZombRand(1000) end
            if (wandering or d < distance) and (not score or d < score) then
                best, score = t, d
            end
        end
    end
    if best then
        state.wait = nil
        M.move(state.object, best)
        return best
    end
    state.wait = state.wait or now
    if now - state.wait >= 5000 then
        state.wanderUntil, state.wait = now + 4500, nil
    end
    return q
end

-- A free square beside him, the closest one to another square
local function beside(p, from)
    local q, best, nearest = p:getSquare(), nil, nil
    for _, offset in ipairs(offsets) do
        local t = getCell():getGridSquare(q:getX() + offset[1], q:getY() + offset[2], q:getZ())
        if t and clear(q, t) and vacant(t) then
            local d = from:DistToProper(t)
            if not nearest or d < nearest then best, nearest = t, d end
        end
    end
    return best
end

-- Is there no wall, door or window on the straight way to a square?
local function straight(q, to)
    local x, y, dx, dy = q:getX(), q:getY(), to:getX() - q:getX(), to:getY() - q:getY()
    local steps = math.max(math.abs(dx), math.abs(dy))
    for k = 1, steps do
        local t = getCell():getGridSquare(math.floor(x + dx * k / steps + 0.5), math.floor(y + dy * k / steps + 0.5), q:getZ())
        if not t or not clear(q, t) then return false end
        q = t
    end
    return true
end

-- Does it touch him now? distance: squared
local TOUCH, LUNGE, LURK = 1.15, 4.7, 2500      -- squares, squares, milliseconds
function M.reaches(state, q, p, distance, now)
    if ProjectKhruschTicked and ProjectKhruschTicked("unseen") then return false end
    if distance <= TOUCH * TOUCH and clear(q, p:getSquare()) then return true end
    local n = p:getPlayerNum()
    if distance > LUNGE * LUNGE or visible(q, p, state.sight) or not q:isCouldSee(n) then
        state.lurks = nil
        return false
    end
    state.lurks = state.lurks or now
    if now - state.lurks < (state.lurk or LURK) then return false end
    state.lurks = nil
    local to = straight(q, p:getSquare()) and beside(p, q)
    if not to then return false end
    M.move(state.object, to)
    return true
end

-- Match the twelve rows in Tools/pictures/dummies.png. Colours vary.
local robe = {"LongCoat_Bathrobe"}
local outfits = {
    robe,
    {"Jumper_RoundNeck", "Skirt_Normal"},
    {"Shirt_FormalWhite_ShortSleeve", "Trousers"},
    {"LongCoat_Bathrobe", "Hat_ShowerCap"},
    {"Shirt_FormalWhite_ShortSleeve", "Skirt_Normal"},
    {"Dress_Knees"},
    {"Shirt_FormalWhite", "Skirt_Normal"},
    robe,
    {"Shirt_FormalWhite_ShortSleeve", "Tie_Full", "Trousers_Suit"},
    {"Suit_Jacket", "Tie_Full", "Trousers_Suit"},
    {"Vest_DefaultTEXTURE_TINT", "Trousers"},
    robe,
}

-- Tiles of Tools/tile_chalk.py: three heaps, and the frames of the puff
local plaster, heaps, firstPuff, frames, eachFrame = "khrusch_chalk_01_", 3, 8, 7, 80     -- milliseconds a frame
local puffs = {}                -- { square, object, when it began, its frame }

local function showPuffs()
    local now = getTimestampMs()
    for i = #puffs, 1, -1 do
        local it = puffs[i]
        local frame = math.floor((now - it[3]) / eachFrame)
        if frame >= frames then
            it[1]:RemoveTileObject(it[2])
            table.remove(puffs, i)
        elseif frame ~= it[4] then
            it[4] = frame
            it[2]:setSprite(getSprite(plaster .. (firstPuff + frame)))
        end
    end
    if #puffs == 0 then Events.OnTick.Remove(showPuffs) end
end

-- If the game was closed in the middle of it
local lost = {}
for k = 0, frames - 1 do lost[#lost + 1] = plaster .. (firstPuff + k) end
MapObjects.OnLoadWithSprite(lost, function(object) object:getSquare():RemoveTileObject(object) end, 5)

function M.puff(q)
    local puff = IsoObject.new(getCell(), q, plaster .. firstPuff)
    q:AddTileObject(puff)
    if #puffs == 0 then Events.OnTick.Add(showPuffs) end
    puffs[#puffs + 1] = { q, puff, getTimestampMs(), 0 }
end

-- What is left of one. fill: puts things into the heap
function M.crumble(q, p, loud, fill)
    local heap = IsoObject.new(getCell(), q, plaster .. ZombRand(heaps))
    heap:createContainersFromSpriteProperties()
    q:AddTileObject(heap)
    local inside = heap:getContainer()
    if inside then
        fill(inside)
        inside:setExplored(true)
    end
    M.puff(q)
    q:playSound("BreakFurnitureCeramic")
    if loud then addSound(p, q:getX(), q:getY(), q:getZ(), 30, 30) end
end

local function shatter(object, p, loud)
    local q, outfit = object:getSquare(), outfits[1 + math.floor(M.tile(object) / 4)]
    q:RemoveTileObject(object)
    M.crumble(q, p, loud, function(inside)
        for _, id in ipairs(outfit) do inside:AddItem("Base." .. id) end
        if ProjectKhruschThings then ProjectKhruschThings.mark(inside:AddItem("ProjectKhrusch.PlasterHand"), q:getX(), q:getY()) end
    end)
end

local tiers = { 0.5, 0.9, 1.1 }         -- how strange a place is where the second, the third and the fourth begin
local bones = { "Hand_L", "Hand_R", "ForeArm_L", "ForeArm_R", "UpperArm_L", "UpperArm_R" }

-- One of these bones breaks, or one in a hand or an arm
function M.breakBone(p, list)
    list = list or bones
    local part = p:getBodyDamage():getBodyPart(BodyPartType[list[ZombRand(#list) + 1]])
    part:setFractureTime(math.max(part:getFractureTime(), 20 + ZombRand(20)))
    p:playerVoiceSound("PainFromFallHigh")
end

local near, far = 4, 9                  -- how many courtyards away he wakes up

local function takeAway(p)
    local printer = ProjectKhruschPrinter
    if not printer or not printer.prepare then return end
    local dx, dy = near + ZombRand(far - near + 1), ZombRand(2 * far + 1) - far
    if ZombRand(2) == 0 then dx = -dx end
    if ZombRand(2) == 0 then dx, dy = dy, dx end
    -- The west arm of a stair hall: there is one on every floor, and nothing stands there
    local x, y = (math.floor(p:getX() / 64) + dx) * 64 + 2.5, (math.floor(p:getY() / 64) + dy) * 64 + 7.5
    printer.prepare(x, y, function()
        if p:isDead() then return end
        ISTimedActionQueue.clear(p)
        p:teleportTo(x, y, 1 + ZombRand(5))
    end)
end

function M.punish(p, tier)
    local stats = p:getStats()
    local mix = 1 + ZombRand(15)
    local function raise(stat, amount, limit)
        stats:set(stat, math.min(limit, stats:get(stat) + amount))
    end
    if mix % 2 == 1 then raise(CharacterStat.PANIC, 35, 100) end
    if mix % 4 >= 2 then raise(CharacterStat.FOOD_SICKNESS, 20, 100) end
    if mix % 8 >= 4 then raise(CharacterStat.FATIGUE, 0.2, 1) end
    if (mix >= 8 or tier >= 3) and ProjectKhruschCurse then ProjectKhruschCurse(p) end
    if tier >= 2 then
        if ZombRand(2) == 0 then
            raise(CharacterStat.FOOD_SICKNESS, 40, 100)
        else M.breakBone(p) end
    end
    if tier == 3 then takeAway(p) end
end

local function canKill()
    local page = SandboxVars and SandboxVars.ProjectKhrusch
    return not page or page.MannequinsKill ~= false
end

-- What a touch does. object: the mannequin that it is from, or nil for the test window
function M.touch(p, tier, object)
    if tier == 4 and not canKill() then tier = 3 end
    local double = tier >= 3 and ProjectKhruschDoubles
        and ProjectKhruschDoubles.make(p, object and object:getSquare() or beside(p, p:getSquare()) or p:getSquare(), tier == 4, object)
    M.punish(p, tier)
    if object and not double then shatter(object, p, false) end
end

-- One of them touches him. How bad that is depends on the place
function M.strike(object, p)
    local q, tier = object:getSquare(), 1
    local strange = strangeness(q:getX(), q:getY(), q:getZ())
    for i = 1, #tiers do if strange >= tiers[i] then tier = i + 1 end end
    M.touch(p, tier, object)
end

-- It turns to him
function M.face(object, p)
    local _, dx, dy = delta(object:getSquare(), p)
    local direction = dy > 0 and 2 or 0
    if math.abs(dx) > math.abs(dy) then direction = dx > 0 and 1 or 3 end
    local tile = M.tile(object)
    if tile % 4 ~= direction then object:setSprite(getSprite(prefix .. (tile - tile % 4 + direction))) end
end

-- Lets one of them act. Returns false when it isn't there any more
function M.update(state, now)
    local o = state.object
    local q = o:getSquare()
    if not q or o:getObjectIndex() < 0 or not M.tile(o) then return false end
    local p, distance = owner(q)
    local hunt = o == ProjectKhruschHunter and ProjectKhruschHunt or nil        -- { pace, sight, lurk, touch, step }
    local far = hunt and 40 or 16
    if not p or distance > far * far or p:isAsleep() and not hunt then return true end       -- (ProjectKhrusch_Nights.lua)
    state.sight, state.lurk = hunt and hunt.sight, hunt and hunt.lurk
    local follow = state.mode == "follow"
    if follow and M.reaches(state, q, p, distance, now) then
        (hunt and hunt.touch or M.strike)(o, p)
        return false
    end
    if visible(q, p, state.sight) then return true end
    if follow and now >= state.nextStep then
        state.nextStep = now + (hunt and hunt.pace or 1000)
        local from = q
        q = M.step(state, q, p, now)
        if hunt and q ~= from then hunt.step(q, p) end
    end
    M.face(o, p)
    return true
end

-- Somebody hits out: the nearest one in front of him breaks
function M.swing(p, weapon)
    if not p or not weapon then return end
    local item = weapon:getScriptItem()
    if not item or not (item:containsWeaponCategory(WeaponCategory.BLUNT)
        or item:containsWeaponCategory(WeaponCategory.SMALL_BLUNT)) then return end

    local facing, origin = p:getForwardDirection(), p:getSquare()
    local range = weapon:getMaxRange() + 0.35
    local best, nearest
    for x = origin:getX()-1, origin:getX()+1 do
        for y = origin:getY()-1, origin:getY()+1 do
            local q = getCell():getGridSquare(x, y, origin:getZ())
            if clear(origin, q) then
                local d, dx, dy = delta(q, p)
                local ahead = -dx*facing:getX() - dy*facing:getY()
                if d <= range*range and ahead >= 0.75*math.sqrt(d) and (not nearest or d < nearest) then
                    local objects = q:getObjects()
                    for i = 0, objects:size()-1 do
                        local o = objects:get(i)
                        if M.tile(o) or instanceof(o, "IsoMannequin") and o:getModData().khruschDouble then
                            best, nearest = o, d
                        end
                    end
                end
            end
        end
    end
    if not best then return end
    if M.tile(best) then
        shatter(best, p, true)
        if ProjectKhruschPlan then ProjectKhruschPlan.soothe(math.floor(p:getX() / 64), math.floor(p:getY() / 64), CALMS) end
    else ProjectKhruschDoubles.strike(best, p) end
end
