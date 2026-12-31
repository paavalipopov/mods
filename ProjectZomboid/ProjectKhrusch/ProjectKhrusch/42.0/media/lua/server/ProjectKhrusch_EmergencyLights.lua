-- ProjectKhrusch: dim red emergency lights in corridors and stair halls.
--
-- The lamp tiles (khrusch_fixtures_01) are plain objects: lamps on walls (0 to 3) and on steel
-- columns (4 and 5). When a square with one loads, this adds a weak red light there. The light
-- doesn't run on grid power, so it stays on after the power goes out. On a few floors there is a floor
-- lamp (6) that nobody has ever switched off either, and on one a table with candles.
--
-- With every new light the game draws the place around it again. So the lamps that load while somebody walks
-- wait for each other, and come on together.

if isClient() then return end

local RED = { 0.25, 0.019, 0.012 }   -- dim: enough to make out a corridor
local WARM = { 0.55, 0.40, 0.20 }
-- Of each tile, from 0 on: the colour, and how far it shines. A factory hall has fewer lamps, farther apart
local LAMPS = { { RED, 5 }, { RED, 5 }, { RED, 5 }, { RED, 5 }, { RED, 8 }, { RED, 8 }, { WARM, 9 } }
local CANDLE, FIRST_CANDLE = { { 0.42, 0.27, 0.11 }, 4 }, 76    -- four tiles of khrusch_models_01 from there on
local EVERY = 400                    -- ms from one time that lamps come on to the next, at least

local waiting, due = {}, 0           -- lamps without a light, and when the next lights may come on
local failed = false

local function addLight(cell, x, y, z, colour, radius)
    if failed or cell:getLightSourceAt(x, y, z) then
        return
    end
    -- Two ways to add the light, in case one of them isn't there in this build
    local ok, err = pcall(function()
        cell:addLamppost(x, y, z, colour[1], colour[2], colour[3], radius)
    end)
    if not ok then
        ok, err = pcall(function()
            cell:addLamppost(IsoLightSource.new(x, y, z, colour[1], colour[2], colour[3], radius))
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
            addLight(cell, lamp.x, lamp.y, lamp.z, lamp.kind[1], lamp.kind[2])
        end
    end
end

local function lamp(sprite, kind)
    MapObjects.OnLoadWithSprite(sprite, function(isoObject)
        local sq = isoObject:getSquare()
        if sq then
            table.insert(waiting, { x = sq:getX(), y = sq:getY(), z = sq:getZ(), kind = kind })
        end
    end, 5)
end
for i, kind in ipairs(LAMPS) do lamp("khrusch_fixtures_01_" .. (i - 1), kind) end
for i = FIRST_CANDLE, FIRST_CANDLE + 3 do lamp("khrusch_models_01_" .. i, CANDLE) end
-- Third-floor boiler junction and stair landing. Each anchor and its light
-- share a chunk, so the existing load queue also handles revisits.
local landing = {{0.58, 0.38, 0.19}, 5}
local function deckAnchor(sprite, dx, dy, lightY)
    local sites = {}
    for _, origin in ipairs(ProjectKhruschPlants or {}) do
        sites[origin[1] + dx] = sites[origin[1] + dx] or {}
        sites[origin[1] + dx][origin[2] + dy] = origin[2] + lightY
    end
    if not ProjectKhruschPlants or #ProjectKhruschPlants == 0 then return end
    MapObjects.OnLoadWithSprite(sprite, function(obj)
        local sq = obj:getSquare()
        if not sq or sq:getZ() ~= 3 then return end
        local x, y = sq:getX(), sq:getY()
        if ProjectKhruschPlan then x, y = ProjectKhruschPlan.boxOf(x, y) end
        local light = sites[x] and sites[x][y]
        if light then
            waiting[#waiting + 1] = {x = sq:getX(), y = sq:getY() + light - y, z = 3, kind = landing}
        end
    end, 5)
end
deckAnchor("fixtures_railings_01_36", 37, 29, 28)
deckAnchor("khrusch_stairs_01_8", 27, 23, 20)
Events.OnTick.Add(addLights)
