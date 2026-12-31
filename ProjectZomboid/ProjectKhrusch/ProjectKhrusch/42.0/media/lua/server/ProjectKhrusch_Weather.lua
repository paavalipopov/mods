-- ProjectKhrusch: constant fog in the Khrusch world, and no rain, snow or storms.
--
-- Weather isn't stored in the map: the game simulates it while you play. In the Khrusch world
-- only, this pins the fog and the cloud cover, keeps precipitation at zero and stops each weather
-- period (rain front, storm, snow) as soon as it starts. The fog in the yards has another colour, and there is more of it
-- (client/ProjectKhrusch_Yards.lua).

local FOG = 0.7        -- fog intensity: 0 clear, 1 thickest
local CLOUDS = 0.9     -- a grey sky

local fog = { FOG }     -- how thick it is now, and its colour: red, green, blue; without a colour it is the game's own
local pinned = false    -- the game keeps this when it goes on with another world

local function inKhrusch()
    local world = getWorld()
    local map = world and world:getMap()
    return map ~= nil and string.find(tostring(map), "ProjectKhrusch", 1, true) ~= nil
end

local function pin(id, value)
    if id == nil then
        return
    end
    local float = getClimateManager():getClimateFloat(id)
    float:setEnableOverride(value ~= nil)
    if value then float:setOverride(value, 1) end
end

local function paint()
    local colour = getClimateManager():getClimateColor(ClimateManager.COLOR_NEW_FOG)
    if fog[2] then
        colour:setAdminValueExterior(fog[2], fog[3], fog[4], 1)
        colour:setAdminValueInterior(fog[2], fog[3], fog[4], 1)
    end
    colour:setEnableAdmin(fog[2] ~= nil)
end

local function calm()
    local clim = getClimateManager()
    local period = clim:getWeatherPeriod()
    if period and period:isRunning() then
        clim:stopWeatherAndThunder()
    end
end

local reported = false

local function apply()
    local ours = inKhrusch()
    if not ours and not pinned then
        return
    end
    pinned = ours
    if not ours then fog = {} end
    local ok, err = pcall(function()
        pin(ClimateManager.FLOAT_FOG_INTENSITY, fog[1])
        pin(ClimateManager.FLOAT_PRECIPITATION_INTENSITY, ours and 0 or nil)
        pin(ClimateManager.FLOAT_CLOUD_INTENSITY, ours and CLOUDS or nil)
        paint()
        if ours then calm() end
    end)
    if not ok and not reported then
        reported = true
        print("ProjectKhrusch: weather failed: " .. tostring(err))
    end
end

-- Changes the fog at once
function ProjectKhruschFog(thick, red, green, blue)
    fog = { thick, red, green, blue }
    pin(ClimateManager.FLOAT_FOG_INTENSITY, thick)
    paint()
end

Events.OnGameStart.Add(function()
    fog = { FOG }
    apply()
end)
Events.EveryTenMinutes.Add(apply)
