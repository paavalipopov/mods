-- ProjectKhrusch: finds the mannequins when their place loads, and lets those that are awake act.
--
-- They live on a floor here and there, and in some flats (Tools/khrusch_odd.py), and where the block gets strange they creep
-- into corridors (ProjectKhrusch_Creep.lua). What they do is in ProjectKhrusch_Mannequins.lua. Single player only so far.

if isServer() or isClient() then return end

local TILES, COUNT = "khrusch_dummies_01_", 48
local EVERY = 150                           -- milliseconds between two looks at those that are awake
local WAKE = 5000                           -- and until all of them are asked again whether they are

local all, awake = {}, {}                   -- mannequin -> true; mannequin -> what it is doing
local nextLook, nextWake = 0, 0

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
Events.OnInitGlobalModData.Add(function() all, awake = {}, {} end)
Events.OnGameStart.Add(function() ProjectKhruschMannequins.watch = watch end)

local function wake()
    local tile, gone = ProjectKhruschMannequins.tile, {}
    for object in pairs(all) do
        local q = object:getSquare()
        if not q or object:getObjectIndex() < 0 or not tile(object) or getCell():getGridSquare(q:getX(), q:getY(), q:getZ()) ~= q then
            gone[#gone + 1] = object
        elseif ProjectKhruschOverstays and not q:isCanSee(0) and ProjectKhruschOverstays(object) then
            q:RemoveTileObject(object)
            gone[#gone + 1] = object
        else ask(object) end
    end
    for _, object in ipairs(gone) do all[object], awake[object] = nil, nil end
end

local function look()
    local now = getTimestampMs()
    if now < nextLook then return end
    nextLook = now + EVERY
    if now >= nextWake then
        nextWake = now + WAKE
        wake()
    end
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
