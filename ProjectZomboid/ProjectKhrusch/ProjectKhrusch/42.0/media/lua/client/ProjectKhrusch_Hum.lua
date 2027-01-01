-- ProjectKhrusch: a power plant that runs (server/ProjectKhrusch_Power.lua): the fire in its boilers lights the hall in front
-- of them, and one hears it, and the turbine.

if isServer() or isClient() or not ProjectKhruschPlan then return end

-- Squares of the plant, as Tools/khrusch_power.py counts them: column, row, floor
local DOORS = { { 6, 12, 0 }, { 17, 12, 0 }, { 28, 12, 0 } }
local GLOW, SHINES = { 0.60, 0.25, 0.07 }, 8
local SOUNDS = {
    { name = "FireplaceRunning", at = DOORS[2], when = function(it) return it.lit end },
    { name = "FactoryMachineAmbiance", at = { 17, 32, 1 }, when = function(it) return ProjectKhruschPower.turns(it) end },
}
local HEARD = 70                        -- squares: farther away it is quiet
local EVERY = 500                       -- milliseconds

local lights = {}                       -- "x/y/z" -> the light that is there
local playing = {}                      -- plant and sound -> { emitter, its number }
local nextLook = 0

local function shine(key, it)
    local cell = getCell()
    for _, at in ipairs(DOORS) do
        local x, y = ProjectKhruschPower.square(key, at[1], at[2])
        local id, there = x .. "/" .. y, cell:getGridSquare(x, y, at[3]) ~= nil
        if it.lit and there and not cell:getLightSourceAt(x, y, at[3]) then
            lights[id] = IsoLightSource.new(x, y, at[3], GLOW[1], GLOW[2], GLOW[3], SHINES)
            cell:addLamppost(lights[id])
        elseif lights[id] and not (it.lit and there) then
            cell:removeLamppost(lights[id])
            lights[id] = nil
        end
    end
end

local function hum(key, it, p)
    for k, sound in ipairs(SOUNDS) do
        local id, x, y = key .. "/" .. k, ProjectKhruschPower.square(key, sound.at[1], sound.at[2])
        local wanted = it ~= nil and sound.when(it) and math.max(math.abs(p:getX() - x), math.abs(p:getY() - y)) < HEARD
        local now = playing[id]
        if now and (not wanted or not now[1]:isPlaying(now[2])) then
            if not wanted then now[1]:stopSound(now[2]) end
            playing[id], now = nil, nil
        end
        if wanted and not now then
            local emitter = getWorld():getFreeEmitter(x + 0.5, y + 0.5, sound.at[3])
            playing[id] = { emitter, emitter:playSound(sound.name) }
        end
    end
end

local function tick()
    local now, p = getTimestampMs(), getSpecificPlayer(0)
    if now < nextLook or not p or ProjectKhruschMoving then return end
    nextLook = now + EVERY
    local mx, my, near = math.floor(p:getX() / 64), math.floor(p:getY() / 64), {}
    for dx = -1, 1 do
        for dy = -1, 1 do
            local ox, oy = ProjectKhruschPower.plantOf(mx + dx, my + dy)
            if ox then near[ox .. "/" .. oy] = true end
        end
    end
    for key in pairs(near) do
        local it = ProjectKhruschPower.peek(key)
        if it then
            shine(key, it)
            hum(key, it, p)
        end
    end
    for id, it in pairs(playing) do                             -- he has left
        if not near[string.match(id, "^(.+)/%d+$")] then
            it[1]:stopSound(it[2])
            playing[id] = nil
        end
    end
end

Events.OnGameStart.Add(function()
    lights, playing, nextLook = {}, {}, 0
    Events.OnTick.Remove(tick)
    if string.find(tostring(getWorld():getMap()), "ProjectKhrusch", 1, true) then Events.OnTick.Add(tick) end
end)
