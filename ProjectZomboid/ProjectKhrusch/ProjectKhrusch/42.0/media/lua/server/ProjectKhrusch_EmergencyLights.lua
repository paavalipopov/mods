-- ProjectKhrusch: dim red emergency lights in corridors and stair halls.
--
-- The lamp tiles (khrusch_fixtures_01) are plain objects: lamps on walls (0 to 3) and on steel
-- columns (4 and 5). When a square with one loads, this adds a weak red light there. The light
-- doesn't run on grid power, so it stays on after the power goes out.
--
-- With every new light the game draws the place around it again. So the lamps that load while somebody walks
-- wait for each other, and come on together.

if isClient() then return end

local R, G, B = 0.25, 0.019, 0.012   -- dim: enough to make out a corridor
local WALL_RADIUS, COLUMN_RADIUS = 5, 8     -- a factory hall has fewer lamps, farther apart
local EVERY = 400                    -- ms from one time that lamps come on to the next, at least

local waiting, due = {}, 0           -- lamps without a light, and when the next lights may come on
local failed = false

local function addLight(cell, x, y, z, radius)
    if failed or cell:getLightSourceAt(x, y, z) then
        return
    end
    -- Two ways to add the light, in case one of them isn't there in this build
    local ok, err = pcall(function()
        cell:addLamppost(x, y, z, R, G, B, radius)
    end)
    if not ok then
        ok, err = pcall(function()
            cell:addLamppost(IsoLightSource.new(x, y, z, R, G, B, radius))
        end)
    end
    if not ok then
        failed = true
        print("ProjectKhrusch: emergency light failed: " .. tostring(err))
    end
end

local function addLights()
    if #waiting == 0 or getTimestampMs() < due then
        return
    end
    local cell, lamps = getCell(), waiting
    waiting, due = {}, getTimestampMs() + EVERY
    for _, lamp in ipairs(lamps) do
        if cell:getGridSquare(lamp.x, lamp.y, lamp.z) then      -- the place may have unloaded again
            addLight(cell, lamp.x, lamp.y, lamp.z, lamp.radius)
        end
    end
end

for i = 0, 5 do
    MapObjects.OnLoadWithSprite("khrusch_fixtures_01_" .. i, function(isoObject)
        local sq = isoObject:getSquare()
        if sq then
            table.insert(waiting, { x = sq:getX(), y = sq:getY(), z = sq:getZ(),
                                    radius = i < 4 and WALL_RADIUS or COLUMN_RADIUS })
        end
    end, 5)
end
Events.OnTick.Add(addLights)
