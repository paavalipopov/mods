-- Everybody around dies. Does every key that somebody had open the door that its label names? And does the key to a
-- locked corridor open the gates at both ends, from both sides, while nothing opens without it? Run it in a prison to
-- try the key to its cells.
LAB.safe(true)
LAB.guard = false
local p = getPlayer()
local px, py = math.floor(p:getX()), math.floor(p:getY())
local rows = luautils.split(getText("MapLabel_KhruschRows"), " ")
local columns = luautils.split(getText("MapLabel_KhruschColumns"), " ")
local floors = getText("MapLabel_KhruschFloors")

local function index(list, word)
    for i, w in ipairs(list) do if w == word then return i - 1 end end
end

-- "Key 05Б, ХРУЧ-379" or "Gate key Б, ХРУЧ-379" -> the squares that its door may stand on
local function where(label)
    local flat, floor, name = string.match(label, "^Key (%d%d)(.), (.+)$")
    if not flat then floor, name = string.match(label, "^Gate key (.), (.+)$") end
    if not floor then return end
    local letters, number = string.match(name, "^(.-)%-(%d+)$")
    local r, c, z = index(rows, letters), index(columns, number), nil
    for i = 1, 6 do if string.sub(floors, i, i) == floor then z = i - 1 end end
    local east = r % 2 == 0
    local x, y = 64 + 64 * math.floor(c / 2), 64 + 64 * math.floor(r / 2)
    local along, till, across = 15, 64, 7
    if flat then
        flat = tonumber(flat)
        along = 15 + 7 * math.floor((flat - 1) / 2)
        till, across = along + 6, flat % 2 == 1 and 6 or 9
    end
    if east then return x + along, y + across, x + till, y + across, z end
    return x + across, y + along, x + across, y + till, z
end

local function doors(x1, y1, x2, y2, z, fits)
    local found, loaded = {}, false
    for y = y1, y2 do
        for x = x1, x2 do
            local sq = getCell():getGridSquare(x, y, z)
            loaded = loaded or sq ~= nil
            for i = 0, sq and sq:getObjects():size() - 1 or -1 do
                local d = sq:getObjects():get(i)
                if instanceof(d, "IsoDoor") and d:isLockedByKey() and fits(d) then found[#found + 1] = d end
            end
        end
    end
    return found, loaded
end

LAB.say(LAB.killAll() .. " killed")
LAB.after(5000, function()
    local keys, fit, far, gate, cell = 0, 0, 0, nil, nil
    for z = 0, 6 do for y = py - 78, py + 78 do for x = px - 78, px + 78 do
        local sq = getCell():getGridSquare(x, y, z)
        local bodies = sq and sq:getDeadBodys()
        for b = 0, bodies and bodies:size() - 1 or -1 do
            local list = bodies:get(b):getContainer():getAllTypeRecurse("Key1")
            for k = 0, list:size() - 1 do
                local key = list:get(k)
                local label, id = key:getName(), key:getKeyId()
                local x1, y1, x2, y2, floor = where(label)
                keys = keys + 1
                if string.find(label, "^Cell key") then
                    cell = { label = label, id = id, x = x, y = y, z = z }
                elseif not x1 then
                    LAB.say("a strange label: " .. label)
                else
                    local found, loaded = doors(x1, y1, x2, y2, floor, function(d) return d:getKeyId() == id end)
                    if #found > 0 then fit = fit + 1 elseif not loaded then far = far + 1
                    else LAB.say("no door for " .. label) end
                    if #found == 2 then gate = { label = label, id = id, doors = found } end
                end
            end
        end
    end end end
    LAB.say(keys .. " keys: " .. fit .. " fit, " .. far .. " to places too far away to try")
    for _, d in ipairs(gate and gate.doors or {}) do
        for _, sq in ipairs({ d:getSquare(), d:getOppositeSquare() }) do
            LAB.say(gate.label .. ": " .. LAB.try(d, sq:getX(), sq:getY(), sq:getZ(), gate.id))
        end
    end
    if cell then
        local found = doors(cell.x - 40, cell.y - 40, cell.x + 40, cell.y + 40, cell.z, function(d)
            return string.find(tostring(d:getSprite():getName()), "location_community_police_01_[45]$")
        end)
        for i = 1, math.min(3, #found) do
            local sq = found[i]:getSquare()
            LAB.say(cell.label .. ": " .. LAB.try(found[i], sq:getX(), sq:getY(), sq:getZ(), cell.id))
        end
    end
    LAB.say("over")
end)
