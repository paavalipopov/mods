-- ProjectKhrusch: finds the mannequins when their place loads, and lets those that are awake act.
--
-- They live on a floor here and there, and in some flats (Tools/khrusch_odd.py), and where the block gets strange they creep
-- into corridors (ProjectKhrusch_Creep.lua). What they do is in ProjectKhrusch_Mannequins.lua. Single player only so far.

if isServer() or isClient() then return end

local TILES, COUNT = "khrusch_dummies_01_", 48
local EVERY = 150                           -- milliseconds between two looks at those that are awake
local ASKED = 6                             -- how many are asked again each time whether they are

local all, awake = {}, {}                   -- mannequin -> true; mannequin -> what it is doing
local nextLook = 0
local round                                 -- those that are still to be asked in this round

local function ask(object)
    local mode = ProjectKhruschMannequins.mode(object)
    if mode == "sleep" then awake[object] = nil
    elseif awake[object] then awake[object].mode = mode
    else awake[object] = { object = object, mode = mode, nextStep = 0 } end
end

local function watch(object)
    all[object] = true
    ask(object)
end
for i = 0, COUNT - 1 do MapObjects.OnLoadWithSprite(TILES .. i, watch, 5) end
Events.OnInitGlobalModData.Add(function() all, awake, round = {}, {}, nil end)
Events.OnGameStart.Add(function()
    ProjectKhruschMannequins.watch = watch
    ProjectKhruschMannequins.all = function()           -- those that are there
        local list = {}
        for object in pairs(all) do
            if object:getSquare() and object:getObjectIndex() >= 0 and ProjectKhruschMannequins.tile(object) then list[#list + 1] = object end
        end
        return list
    end
end)

-- Is it still there? Has it stayed too long, or has it woken up or gone to sleep? A few at a time, because there can be
-- hundreds, and all at once took up to 45 ms
local function wake()
    if not round or #round == 0 then
        round = {}
        for object in pairs(all) do round[#round + 1] = object end
    end
    for _ = 1, math.min(ASKED, #round) do
        local object = round[#round]
        round[#round] = nil
        local q = object:getSquare()
        if not q or object:getObjectIndex() < 0 or not ProjectKhruschMannequins.tile(object)
                or getCell():getGridSquare(q:getX(), q:getY(), q:getZ()) ~= q then
            all[object], awake[object] = nil, nil
        elseif ProjectKhruschOverstays and not q:isCanSee(0) and ProjectKhruschOverstays(object) then
            q:RemoveTileObject(object)
            all[object], awake[object] = nil, nil
        else ask(object) end
    end
end

local function look()
    local now = getTimestampMs()
    if now < nextLook then return end
    nextLook = now + EVERY
    wake()
    local gone = {}
    for object, state in pairs(awake) do
        if not ProjectKhruschMannequins.update(state, now) then gone[#gone + 1] = object end
    end
    for _, object in ipairs(gone) do all[object], awake[object] = nil, nil end
end

Events.OnTick.Add(function()
    local ok, err = pcall(look)
    if not ok then
        print("ProjectKhrusch: mannequins stopped: " .. tostring(err))
        nextLook = math.huge
    end
end)
Events.OnWeaponSwingHitPoint.Add(function(player, weapon)
    ProjectKhruschMannequins.swing(player, weapon)
end)
