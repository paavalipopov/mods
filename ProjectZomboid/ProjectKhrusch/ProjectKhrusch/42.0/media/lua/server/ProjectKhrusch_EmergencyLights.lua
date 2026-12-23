-- ProjectKhrusch: dim red emergency lights in corridors and stair halls.
--
-- The lamp tiles (khrusch_fixtures_01) are plain objects: lamps on walls (0 to 3) and on steel
-- columns (4 and 5). When a square with one loads, this adds a weak red light there. The light
-- doesn't run on grid power, so it stays on after the power goes out.

if isClient() then return end

local R, G, B = 0.2, 0.015, 0.01     -- barely visible: enough to make out a corridor
local RADIUS = 4
local failed = false

local function addLight(isoObject)
    local sq = isoObject:getSquare()
    if not sq or failed then
        return
    end
    local x, y, z = sq:getX(), sq:getY(), sq:getZ()
    local cell = getCell()
    if cell:getLightSourceAt(x, y, z) then
        return
    end
    -- Two ways to add the light, in case one of them isn't there in this build
    local ok, err = pcall(function()
        cell:addLamppost(x, y, z, R, G, B, RADIUS)
    end)
    if not ok then
        ok, err = pcall(function()
            cell:addLamppost(IsoLightSource.new(x, y, z, R, G, B, RADIUS))
        end)
    end
    if not ok then
        failed = true
        print("ProjectKhrusch: emergency light failed: " .. tostring(err))
    end
end

for i = 0, 5 do
    MapObjects.OnLoadWithSprite("khrusch_fixtures_01_" .. i, addLight, 5)
end
