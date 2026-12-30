-- Single-player tile behaviour. The map supplies all bodies.
if isServer() or isClient() then return end
local M = {}
KhruschMannequins = M

local prefix = "khrusch_dummies_01_"
local offsets = {{1,0}, {-1,0}, {0,1}, {0,-1}}

local function strangeness(x, y, z)
    local zones = getWorld():getMetaGrid():getZonesAt(x, y, z)
    for i = 0, zones:size() - 1 do
        if zones:get(i):getName() == "KhruschDummies" then return 1 end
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

function M.mode(object)
    local data = object:getModData()
    if not data.khruschMode then
        local q = object:getSquare()
        local strange = strangeness(q:getX(), q:getY(), q:getZ()) > 0
        data.khruschMode = "sleep"
        if ZombRand(strange and 10 or 40) == 0 then
            data.khruschMode = strange and "follow" or "turn"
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

local function shatter(object, p, loud)
    local q = object:getSquare()
    local bag = instanceItem("Base.Bag_ClothSatchel_Cotton")
    bag:setName("Shattered mannequin")
    local outfit = outfits[1 + math.floor(M.tile(object) / 4)]
    for _, id in ipairs(outfit) do bag:getInventory():AddItem("Base." .. id) end
    q:RemoveTileObject(object)
    q:AddWorldInventoryItem(bag, 0.5, 0.5, 0)
    if loud then
        p:playSound("BreakGlassItem")
        addSound(p, q:getX(), q:getY(), q:getZ(), 30, 30)
    end
end

local function touch(object, p)
    local stats = p:getStats()
    local mix = 1 + ZombRand(7)
    local function raise(stat, amount, limit)
        stats:set(stat, math.min(limit, stats:get(stat) + amount))
    end
    if mix % 2 == 1 then raise(CharacterStat.PANIC, 35, 100) end
    if mix % 4 >= 2 then raise(CharacterStat.FOOD_SICKNESS, 20, 100) end
    if mix >= 4 then raise(CharacterStat.FATIGUE, 0.2, 1) end
    shatter(object, p, false)
end

function M.update(state, now)
    local o = state.object
    local q = o:getSquare()
    if not q or o:getObjectIndex() < 0 or not M.tile(o) then return false end
    local p, distance = owner(q)
    if not p or distance > 16*16 then return false end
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
