-- ProjectKhrusch: what a mannequin's touch does to the eyes.
--
-- Everything goes very dim but for a small circle around the player's feet, however many lamps are on. The circle
-- stays that small for a while, and then it opens again slowly.
--
-- It is the circle of the game's search mode, with other numbers. So nobody can search for things while it lasts. The
-- end of the curse is kept with the player, in hours of the world: it goes on after loading, and faster in his sleep.
--
-- ProjectKhruschDim is for other scripts that make the eyes worse: player number -> { radius, how soft its edge is, how
-- dark, how grey and how blurred it is outside }. The curse goes before that.

if isServer() then return end

local WHOLE, SMALL = 0.8, 0.25          -- hours of the game's clock: all of it, and how long the circle stays small.
                                        -- An hour takes almost four minutes, with the usual day of an hour and a half
local FROM, TO = 1.5, 14                -- squares: the circle's radius, at first and when it has opened
local SOFT = 2                          -- squares: how wide its edge is, at first
local DARK, GREY, BLUR = 0.86, 0.5, 0.15
local KEY = "KhruschCurse"

local running = {}                      -- player number -> true while his circle is there
ProjectKhruschDim = {}

local function circle(n, radius, soft, dark, grey, blur)
    local mode = getSearchMode()
    local mine = mode:getSearchModeForPlayer(n)
    mode:setOverrideSearchManager(n, true)
    mode:setOverride(n, true)
    mode:setEnabled(n, true)
    mine:getRadius():setAll(radius)
    mine:getGradientWidth():setAll(soft)
    mine:getDarkness():setAll(dark)
    mine:getDesat():setAll(grey)
    mine:getBlur():setAll(blur)
end

local function over(n)
    local mode = getSearchMode()
    mode:setEnabled(n, false)
    mode:setOverride(n, false)
    mode:setOverrideSearchManager(n, false)
    mode:getSearchModeForPlayer(n):getDarkness():setAll(0)
    running[n] = nil
end

local function onTick()
    for n = 0, getNumActivePlayers() - 1 do
        local player = getSpecificPlayer(n)
        local till = player and not player:isDead() and player:getModData()[KEY]
        local left = till and till - getGameTime():getWorldAgeHours() or 0
        if left > 0 then
            running[n] = true
            -- 0 while the circle is small, then up to 1
            local open = math.max(0, math.min(1, (WHOLE - left - SMALL) / (WHOLE - SMALL)))
            local shut = 1 - open * open
            circle(n, FROM + (TO - FROM) * open ^ 1.6, SOFT + 6 * open, DARK * shut, GREY * shut, BLUR * shut)
        elseif ProjectKhruschDim[n] and player and not player:isDead() then
            running[n] = true
            local d = ProjectKhruschDim[n]
            circle(n, d[1], d[2], d[3], d[4], d[5])
        elseif running[n] then
            if player then player:getModData()[KEY] = nil end
            over(n)
        end
    end
end

-- Begins with it. For somebody who is cursed already it begins again
function ProjectKhruschCurse(player)
    player:getModData()[KEY] = getGameTime():getWorldAgeHours() + WHOLE
end

local added = false
Events.OnGameStart.Add(function()
    running, ProjectKhruschDim = {}, {}
    if added then return end
    added = true
    Events.OnTick.Add(function()
        local ok, err = pcall(onTick)
        if not ok then print("ProjectKhrusch: the curse failed: " .. tostring(err)) end
    end)
end)
