-- ProjectKhrusch: paints the names of stair halls on the walls of the block that never ends.
--
-- The map files have blank signs where names belong (Tools/tile_signs.py, halls and small_halls). When a piece of the
-- world loads for the first time, the printer calls this for its squares, and the right letters and digits take
-- their places. They are pictures on the wall like all signs, so the game keeps them.
--
--   - In a stair hall, and on the booth above it: its own name, letters over the number.
--   - Beside the gates of a stair hall: what is behind them on this floor, if it isn't flats.
--   - At both ends of a corridor: the stair hall there, but only the part that changes along it, with an arrow. From
--     west to east that is the number, from north to south the letters.
--   - Here and there in a corridor: a place nearby, the stair hall that its wing begins at, and the floor.

if isClient() or isServer() or not ProjectKhruschBox then return end

local Plan, Box = ProjectKhruschPlan, ProjectKhruschBox
local M, HALL, MIDDLE = 64, 15, 39              -- squares: a module, a stair hall, the middle of a wing
local BIG, SMALL, TITLES = "khrusch_names_06_", "khrusch_names_07_", "khrusch_signs_02_"
local LETTERS, DIGITS = Box.names.letters + 1, 11       -- the last one of each is the blank
local GATES = "khrusch_signs_05_"               -- its first four tiles are the blank sign
local FLOORS = 9
local floor = math.floor

-- The stair hall that a sign on this square is about
local function hallAt(x, y)
    local mx, my, u, v = floor(x / M), floor(y / M), x % M, y % M
    if u >= HALL and u > MIDDLE then mx = mx + 1 end
    if v >= HALL and v > MIDDLE then my = my + 1 end
    return mx, my
end

local function numberIn(name, sheet)
    return string.sub(name, 1, #sheet) == sheet and tonumber(string.sub(name, #sheet + 1)) or nil
end

-- What belongs in place of a blank tile, or nil. Tiles come in pairs, for west and north walls: for each of the four
-- places of a letter all letters, then for each place of a digit all digits. places: which digit stands at each. A big
-- name is in the middle of two squares, so half of its second digit is on either
local PLACES_BIG, PLACES_SMALL = { 1, 2, 2, 3 }, { 1, 2, 3 }
local function filled(n, letters, digits, places, on)
    local wall, sign = n % 2, floor(n / 2)
    if sign < 4 * LETTERS then
        local slot = floor(sign / LETTERS)
        return sign % LETTERS == LETTERS - 1 and (slot * LETTERS + letters[slot + 1]) * 2 + wall or nil
    end
    sign = sign - 4 * LETTERS
    if sign < #places * DIGITS then
        local slot = floor(sign / DIGITS)
        return sign % DIGITS == DIGITS - 1 and (4 * LETTERS + slot * DIGITS + digits[places[slot + 1]]) * 2 + wall or nil
    end
    sign = sign - #places * DIGITS
    if on and sign == FLOORS - 1 then return (4 * LETTERS + #places * DIGITS + on) * 2 + wall end
end

local pointers = {}                             -- corridor -> what its sign says
local function pointerAt(x, y, z)
    local mx, my = floor(x / M), floor(y / M)
    local way = x % M < HALL and 1 or 0
    local key = mx .. "/" .. my .. "/" .. z * 2 + way
    pointers[key] = pointers[key] or Plan.placeNear(mx, my, z * 2 + way) or false
    return pointers[key]
end

-- What is behind the gate that a sign is beside: the first tile of its sign, or nil. Every wing belongs to the stair hall
-- in its west or north
local function behindGate(x, y, z)
    local mx, my, u, v, south = floor(x / M), floor(y / M), x % M, y % M, 0
    if u < 5 then mx = mx - 1
    elseif v < 5 then my, south = my - 1, 1
    elseif u < 10 then south = 1 end
    local bx, by = Plan.brick(mx, my)
    local floors = Box.gates[(by * Box.n + bx) * 2 + south]
    local tile = floors and floors[z + 1] or 0
    return tile > 0 and tile or nil
end

local function newName(name, x, y, z)
    local n = numberIn(name, BIG)
    if n then
        local letters, digits = Plan.nameOf(hallAt(x, y))
        local tile = filled(n, letters, digits, PLACES_BIG)
        return tile and BIG .. tile
    end
    n = numberIn(name, SMALL)
    if n then
        local to = pointerAt(x, y, z)
        if not to then return nil end
        local letters, digits = Plan.nameOf(to[2], to[3])
        local tile = filled(n, letters, digits, PLACES_SMALL, to[4] >= 0 and to[4] or FLOORS - 1)
        return tile and SMALL .. tile
    end
    n = numberIn(name, GATES)
    if n and n < 4 then
        local first = behindGate(x, y, z)
        return first and GATES .. first + n
    end
    n = numberIn(name, TITLES)
    if n and n >= Box.titles.hospital and n < Box.titles.hospital + 4 then      -- what every such sign says at first
        local to = pointerAt(x, y, z)
        return to and Box.titles[to[1]] and TITLES .. Box.titles[to[1]] + n - Box.titles.hospital or nil
    end
end

-- Paints the names on one square. Returns whether there are any
function ProjectKhruschPaint(sq)
    local any = false
    for side = 1, 2 do
        local wall = sq:getWall(side == 1)                      -- what is on a wall is part of it
        local signs = wall and wall:getAttachedAnimSprite()
        for k = 0, (signs and signs:size() or 0) - 1 do
            local sprite = signs:get(k):getParentSprite()
            local new = sprite and sprite:getName() and newName(sprite:getName(), sq:getX(), sq:getY(), sq:getZ())
            if new then
                signs:set(k, getSprite(new):newInstance())
                any = true
            end
        end
    end
    return any
end

-- The names in words, for labels on keys
local alphabet
function ProjectKhruschHall(mx, my)
    alphabet = alphabet or getText("MapLabel_KhruschAlphabet")
    local letters, digits = Plan.nameOf(mx, my)
    local word = ""
    for _, k in ipairs(letters) do word = word .. string.sub(alphabet, k + 1, k + 1) end
    return word, table.concat(digits)
end
