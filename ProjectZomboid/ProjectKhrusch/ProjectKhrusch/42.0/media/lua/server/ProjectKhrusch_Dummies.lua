-- ProjectKhrusch: finds the mannequins when their place loads, and lets those that are awake act.
--
-- They live on a floor here and there, and in some flats (Tools/khrusch_odd.py). What they do is in
-- ProjectKhrusch_Mannequins.lua. Single player only so far.

if isServer() or isClient() then return end

local TILES, COUNT = "khrusch_dummies_01_", 48
local EVERY = 150                           -- milliseconds between two looks at them

local awake = {}                            -- mannequin -> what it is doing
local nextLook = 0

local function watch(object)
    local mode = ProjectKhruschMannequins.mode(object)
    if mode ~= "sleep" then awake[object] = { object = object, mode = mode, nextStep = 0 } end
end
for i = 0, COUNT - 1 do MapObjects.OnLoadWithSprite(TILES .. i, watch, 5) end
Events.OnGameStart.Add(function() ProjectKhruschMannequins.watch = watch end)

local function look()
    local now = getTimestampMs()
    if now < nextLook then return end
    nextLook = now + EVERY
    local gone = {}
    for object, state in pairs(awake) do
        if not ProjectKhruschMannequins.update(state, now) then gone[#gone + 1] = object end
    end
    for _, object in ipairs(gone) do awake[object] = nil end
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
