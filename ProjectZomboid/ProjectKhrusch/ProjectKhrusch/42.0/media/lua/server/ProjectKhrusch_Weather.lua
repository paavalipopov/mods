-- ProjectKhrusch: constant fog in the Khrusch world, and no rain, snow or storms.
--
-- Weather isn't stored in the map: the game simulates it while you play. In the Khrusch world
-- only, this pins the fog and the cloud cover, keeps precipitation at zero and stops each weather
-- period (rain front, storm, snow) as soon as it starts.

local FOG = 0.7        -- fog intensity: 0 clear, 1 thickest
local CLOUDS = 0.9     -- a grey sky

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
    float:setEnableOverride(true)
    float:setOverride(value, 1)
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
    if not inKhrusch() then
        return
    end
    local ok, err = pcall(function()
        pin(ClimateManager.FLOAT_FOG_INTENSITY, FOG)
        pin(ClimateManager.FLOAT_PRECIPITATION_INTENSITY, 0)
        pin(ClimateManager.FLOAT_CLOUD_INTENSITY, CLOUDS)
        calm()
    end)
    if not ok and not reported then
        reported = true
        print("ProjectKhrusch: weather failed: " .. tostring(err))
    end
end

Events.OnGameStart.Add(apply)
Events.EveryTenMinutes.Add(apply)
