-- Opposite stair halls share a threshold. Leave roofs and exterior doors usable.
local active, previous = false, {}

local function destination(x, y, z)
    local b, low = ProjectKhruschBounds, ProjectKhruschOrigin
    if not b or not low or z < 0 or z >= b.floors then return end
    local high = b.last
    if x < low or x > high or y < low or y > high then return end
    local middle = math.floor(b.width / 2)
    if (x == low or x == high) and math.abs((y-low) % b.step - middle) <= 1 then
        if x == low then return high-1, y, 1, 0 end
        return low+1, y, -1, 0
    end
    if (y == low or y == high) and math.abs((x-low) % b.step - middle) <= 1 then
        if y == low then return x, high-1, 0, 1 end
        return x, low+1, 0, -1
    end
end

local function move(player, tx, ty, z)
    local dest = getCell():getGridSquare(tx, ty, z)
    if dest and (not dest:getFloor() or not dest:isFree(false)) then return end
    ISTimedActionQueue.clear(player)
    player:teleportTo(tx + 0.5, ty + 0.5, z)
end

local function update(n, player)
    local sq = player and player:getCurrentSquare()
    if not sq or player:isDead() or player:getVehicle() then previous[n] = nil return end
    local x,y,z = sq:getX(), sq:getY(), sq:getZ()
    local last = previous[n]
    if not last then previous[n] = {x=x,y=y,z=z} return end
    if x == last.x and y == last.y and z == last.z then return end
    if z > 0 and last.z == z then
        local tx,ty,dx,dy = destination(x,y,z)
        if tx and (last.x-x)*dx + (last.y-y)*dy == 1
                and math.abs(last.x-x) <= 1 and math.abs(last.y-y) <= 1 then
            previous[n] = nil
            move(player,tx,ty,z)
            return
        end
    end
    last.x,last.y,last.z = x,y,z
end

local function tick()
    for n=0,getNumActivePlayers()-1 do update(n,getSpecificPlayer(n)) end
end

Events.OnGameStart.Add(function()
    previous = {}
    active = not isClient() and not isServer() and ProjectKhruschBounds
        and string.find(tostring(getWorld():getMap()), "ProjectKhrusch", 1, true)
    Events.OnTick.Remove(tick)
    if active then Events.OnTick.Add(tick) end
end)

local function cross(player, x, y)
    local sq = player:getCurrentSquare()
    if not active or not sq or player:isDead() or player:getVehicle() or sq:getZ() ~= 0
            or sq:getX() ~= x or sq:getY() ~= y then return end
    local tx,ty = destination(x,y,0)
    if tx then move(player,tx,ty,0) end
end

Events.OnFillWorldObjectContextMenu.Add(function(n, context, objects, test)
    if not active then return end
    local player = getSpecificPlayer(n)
    local sq = player and player:getCurrentSquare()
    if not sq or sq:getZ() ~= 0 or player:getVehicle() then return end
    local x,y = sq:getX(),sq:getY()
    if not destination(x,y,0) then return end
    if test then return ISWorldObjectContextMenu.setTest() end
    context:addOption(getText("ContextMenu_KhruschContinue"), player, cross, x, y)
end)
