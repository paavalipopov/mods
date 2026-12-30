-- Discover existing tiles near local players, including after a chunk reload.
if isServer() or isClient() then return end

local awake = {}
local nextLook, nextSearch = 0, 0

local function search(player)
    local px, py, z = math.floor(player:getX()), math.floor(player:getY()), math.floor(player:getZ())
    local cell, m = getCell(), KhruschMannequins
    for x = px-14, px+14 do
        for y = py-14, py+14 do
            local q = cell:getGridSquare(x, y, z)
            if q then
                local objects = q:getObjects()
                for i = 0, objects:size()-1 do
                    local o = objects:get(i)
                    if not awake[o] and m.tile(o) then
                        local mode = m.mode(o)
                        if mode ~= "sleep" then
                            awake[o] = {object=o, mode=mode, nextStep=0}
                        end
                    end
                end
            end
        end
    end
end

local function look()
    local now = getTimestampMs()
    if now < nextLook then return end
    nextLook = now + 150
    if now >= nextSearch then
        nextSearch = now + 3000
        for n = 0, getNumActivePlayers()-1 do
            local p = getSpecificPlayer(n)
            if p and not p:isDead() then search(p) end
        end
    end
    for o, state in pairs(awake) do
        if not KhruschMannequins.update(state, now) then awake[o] = nil end
    end
end

Events.OnTick.Add(look)
Events.OnWeaponSwingHitPoint.Add(function(player, weapon)
    KhruschMannequins.swing(player, weapon)
end)
