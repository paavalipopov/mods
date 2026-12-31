-- ProjectKhrusch: what mannequins do. IDEAS.md has the design, TASK_MANNEQUINS.md what was tried (written by Codex).
--
-- They are tiles, four of each: looking north, east, south and west. The map supplies them, and
-- ProjectKhrusch_Dummies.lua finds them when their place loads. One rule: a mannequin only moves while its owner,
-- the nearest player on its floor, can't see it. A dark square counts as one that he can't see.
--
--   - Most sleep and never turn. Some are awake: in ordinary places those turn to the player, on strange floors they
--     come closer. Which ones is decided once and kept with the mannequin.
--   - They don't open doors. They wait behind them, and after a while they wander about.
--   - A touch is worse the stranger the place is. Tier 1: a random mix of panic, nausea, tiredness and a curse on the
--     eyes (ProjectKhrusch_Curse.lua). Tier 2: he gets sick or breaks a bone in a hand or an arm as well. Tier 3: his eyes
--     go dark for sure, and when he can see again he is somewhere else, some courtyards away.
--   - After that they shatter: a puff of dust, and a heap of broken plaster on the floor with their clothes in it.
--   - Blunt weapons smash them, loudly. Blades do nothing.
--
-- Single player only so far.

if isServer() or isClient() then return end
local M = {}
ProjectKhruschMannequins = M

-- The share that is awake, by how strange the place is: in ordinary places they only turn
local AWAKE = { { 0.9, 0.5 }, { 0.5, 0.25 }, { 0.01, 0.1 }, { 0, 0.2 } }
local prefix = "khrusch_dummies_01_"
local offsets = {{1,0}, {-1,0}, {0,1}, {0,-1}}

-- How strange a place is, from 0 to 1. On the map without the endless block only the floors where they live are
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
        if tile and tile >= 0 and tile < 48 then return tile end
    end
end

-- "sleep", "turn" or "follow"
function M.mode(object)
    local data = object:getModData()
    if not data.khruschMode then
        local q = object:getSquare()
        local strange, share = strangeness(q:getX(), q:getY(), q:getZ()), 0
        for i = #AWAKE, 1, -1 do
            if strange >= AWAKE[i][1] then share = AWAKE[i][2] end
        end
        data.khruschMode = "sleep"
        if ZombRandFloat(0, 1) < share then
            data.khruschMode = strange > 0 and "follow" or "turn"
        end
    end
    return data.khruschMode
end

local function delta(q, player)
    local dx = player:getX() - q:getX() - 0.5
    local dy = player:getY() - q:getY() - 0.5
    return dx*dx + dy*dy, dx, dy
end

local function owner(q)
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

local function vacant(q)
    if not q:hasFloor() or q:HasStairs() or q:isSolidTrans() or not q:isFree(false)
        or q:getMovingObjects():size() > 0 then return false end
    -- isFree can be true on a mannequin tile.
    local objects = q:getObjects()
    for i = 0, objects:size() - 1 do
        if M.tile(objects:get(i)) then return false end
    end
    return true
end

-- One square closer to the player, if he can't see that one either. Returns where it stands then
local function step(state, q, p, now)
    local best, score
    local wandering = now < (state.wanderUntil or 0)
    local distance = delta(q, p)
    for _, offset in ipairs(offsets) do
        local t = getCell():getGridSquare(q:getX()+offset[1], q:getY()+offset[2], q:getZ())
        if t and clear(q, t) and not t:isCanSee(p:getPlayerNum()) and vacant(t) then
            local d = delta(t, p)
            if wandering then d = ZombRand(1000) end
            if (wandering or d < distance) and (not score or d < score) then
                best, score = t, d
            end
        end
    end
    if best then
        state.wait = nil
        q:RemoveTileObject(state.object)
        state.object:setSquare(best)
        best:AddTileObject(state.object)
        return best
    end
    state.wait = state.wait or now
    if now - state.wait >= 5000 then
        state.wanderUntil, state.wait = now + 4500, nil
    end
    return q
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

local function shatter(object, p, loud)
    local q = object:getSquare()
    local outfit = outfits[1 + math.floor(M.tile(object) / 4)]
    q:RemoveTileObject(object)
    local heap = IsoObject.new(getCell(), q, plaster .. ZombRand(heaps))
    heap:createContainersFromSpriteProperties()
    q:AddTileObject(heap)
    local inside = heap:getContainer()
    if inside then
        for _, id in ipairs(outfit) do inside:AddItem("Base." .. id) end
        inside:setExplored(true)
    end
    local puff = IsoObject.new(getCell(), q, plaster .. firstPuff)
    q:AddTileObject(puff)
    if #puffs == 0 then Events.OnTick.Add(showPuffs) end
    puffs[#puffs + 1] = { q, puff, getTimestampMs(), 0 }
    q:playSound("BreakFurnitureCeramic")
    if loud then addSound(p, q:getX(), q:getY(), q:getZ(), 30, 30) end
end

local tiers = { 0.5, 0.9 }              -- how strange a place is where the second and the third begin
local bones = { "Hand_L", "Hand_R", "ForeArm_L", "ForeArm_R", "UpperArm_L", "UpperArm_R" }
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
        else
            local bone = bones[ZombRand(#bones) + 1]
            local part = p:getBodyDamage():getBodyPart(BodyPartType[bone])
            part:setFractureTime(math.max(part:getFractureTime(), 20 + ZombRand(20)))
            p:playerVoiceSound("PainFromFallHigh")
        end
    end
    if tier >= 3 then takeAway(p) end
end

local function touch(object, p)
    local q, tier = object:getSquare(), 1
    local strange = strangeness(q:getX(), q:getY(), q:getZ())
    for i = 1, #tiers do if strange >= tiers[i] then tier = i + 1 end end
    M.punish(p, tier)
    shatter(object, p, false)
end

-- Lets one of them act. Returns false when it isn't there any more
function M.update(state, now)
    local o = state.object
    local q = o:getSquare()
    if not q or o:getObjectIndex() < 0 or not M.tile(o) then return false end
    local p, distance = owner(q)
    if not p or distance > 16*16 then return true end
    local follow = state.mode == "follow"
    if follow and distance <= 1.15*1.15 and clear(q, p:getSquare()) then
        touch(o, p)
        return false
    end
    if q:isCanSee(p:getPlayerNum()) then return true end
    if follow and now >= state.nextStep then
        state.nextStep = now + 1000
        q = step(state, q, p, now)
    end
    local _, dx, dy = delta(q, p)
    local direction = dy > 0 and 2 or 0
    if math.abs(dx) > math.abs(dy) then direction = dx > 0 and 1 or 3 end
    local tile = M.tile(o)
    if tile % 4 ~= direction then o:setSprite(getSprite(prefix .. (tile - tile % 4 + direction))) end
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
                        if M.tile(o) then best, nearest = o, d end
                    end
                end
            end
        end
    end
    if best then shatter(best, p, true) end
end
