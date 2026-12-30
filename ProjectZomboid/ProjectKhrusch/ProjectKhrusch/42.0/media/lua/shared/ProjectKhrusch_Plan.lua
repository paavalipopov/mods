-- ProjectKhrusch: which part of the block stands where. The block never ends.
--
-- It is made of bricks: a stair hall, the wing to its east, the one to its south and the courtyard between them,
-- 64 x 64 squares. All have the same ways out on every side, so any brick fits next to any other.
--
--   - The map files (build_map.py) are the box they come from: ProjectKhruschBox, in a corner of the world where
--     nobody ever goes. Everybody lives far away from it.
--   - The home region is a copy of the box, so it is the same in every world and on the in-game map. Its factory
--     is in the middle.
--   - Beyond it, bricks come by chance, but like cards that are dealt: a district gets a shuffled deck with a
--     share of clinics, markets and so on, and ordinary ones fill it up. The place and a number that the world
--     gets when it begins decide which. Nothing has to be stored, and everybody gets the same.
--   - What is on the list of parts is in ProjectKhrusch_Layout.lua: big places of two by two bricks, special ones,
--     each with how many of a kind a district gets, and plain ones.
--
-- Places are counted in modules here: mx = math.floor(x / 64).

if not ProjectKhruschBox then return end        -- the map without the endless block

ProjectKhruschPlan = {}
local Plan, Box = ProjectKhruschPlan, ProjectKhruschBox
local M = 64
local floor = math.floor

Plan.seed = 1                   -- the world's number (ProjectKhrusch_Printer.lua)

function Plan.isHome(mx, my)
    local bx, by = mx - Box.home, my - Box.home
    return bx >= 0 and by >= 0 and bx < Box.n and by < Box.n
end

-- Chance that is the same every time: a function that gives whole numbers from 0 to n - 1
local PRIME = 2147483647
local function dice(a, b, c)
    local s = ((a * 7919 + b * 104729 + c * 31 + 12345) % PRIME + PRIME) % PRIME + 1
    local function throw(n)
        s = s * 16807 % PRIME
        return floor(s / PRIME * n)
    end
    for _ = 1, 4 do throw(1) end
    return throw
end

local function shuffled(list, throw)
    local out = {}
    for i = 1, #list do out[i] = list[i] end
    for i = #out, 2, -1 do
        local k = throw(i) + 1
        out[i], out[k] = out[k], out[i]
    end
    return out
end

-- How many cards of a kind a district gets, if it is `share` on average
local function some(share, throw)
    local n = floor(share)
    return n + (throw(1000) < (share - n) * 1000 and 1 or 0)
end

-- One district: position -> brick, both as y * size + x
local function deal(dx, dy)
    local throw, D, out = dice(dx, dy, Plan.seed), Box.district, {}
    -- Places as big as two by two bricks come first. They stay inside the district
    for _, big in ipairs(Box.big) do
        if some(big.share, throw) > 0 then
            for _ = 1, 20 do
                local x, y = throw(D - 1), throw(D - 1)
                if not (out[y * D + x] or out[y * D + x + 1] or out[y * D + D + x] or out[y * D + D + x + 1]) then
                    local from = big.bricks[throw(#big.bricks) + 1]
                    for _, o in ipairs({ 0, 1, Box.n, Box.n + 1 }) do
                        out[(y + (o >= Box.n and 1 or 0)) * D + x + o % Box.n] = from + o
                    end
                    break
                end
            end
        end
    end
    -- Then bricks with a wing that is a clinic, a school..., not at the rim, so that two of a kind never touch
    for _, sort in ipairs(Box.special) do
        local cards, mine = shuffled(sort.bricks, throw), {}
        for k = 1, math.min(some(sort.share, throw), #cards) do
            local best, far
            for _ = 1, 8 do
                local x, y = 1 + throw(D - 2), 1 + throw(D - 2)
                if not out[y * D + x] then
                    local d = D
                    for _, at in ipairs(mine) do d = math.min(d, math.max(math.abs(at[1] - x), math.abs(at[2] - y))) end
                    if not best or d > far then best, far = { x, y }, d end
                end
            end
            if best then
                out[best[2] * D + best[1]] = cards[k]
                mine[#mine + 1] = best
            end
        end
    end
    local cards, next = shuffled(Box.plain, throw), 0
    for at = 0, D * D - 1 do
        if not out[at] then
            next = next + 1
            out[at] = cards[(next - 1) % #cards + 1]
        end
    end
    return out
end

local districts = {}
function Plan.reset(seed)
    Plan.seed, districts = seed, {}
end

-- Which brick of the box stands at a place: its column and row
function Plan.brick(mx, my)
    local bx, by = mx - Box.home, my - Box.home
    if bx >= 0 and by >= 0 and bx < Box.n and by < Box.n then return bx, by end
    local D = Box.district
    local dx, dy = floor(bx / D), floor(by / D)
    local key = dx * 10000 + dy
    districts[key] = districts[key] or deal(dx, dy)
    local brick = districts[key][(by - dy * D) * D + bx - dx * D]
    return brick % Box.n, floor(brick / Box.n)
end

-- From a square of the box, as the start screen and the map files have it, to the same one in the home region
function Plan.homeOf(x, y)
    return x - Box.x + Box.home * M, y - Box.y + Box.home * M
end

-- From any square of the world to the one in the box that it is a copy of
function Plan.boxOf(x, y)
    local mx, my = floor(x / M), floor(y / M)
    local bx, by = Plan.brick(mx, my)
    return x - (mx - bx) * M + Box.x, y - (my - by) * M + Box.y
end

-- Is there a corridor on this floor of the wing that leads east ("E") or south ("S") from the stair hall of a
-- module? Most floors have one; a street or a kitchen floor doesn't. The printer notes them (unpack)
Plan.corridors = {}
function Plan.corridor(mx, my, z, way)
    local bx, by = Plan.brick(mx, my)
    return Plan.corridors[(by * Box.n + bx) * 16 + z * 2 + (way == "S" and 1 or 0)] == true
end

-- ---------------------------------------------------------------------------------------
-- Names. Only stair halls have one: four letters that count from north to south and a number from west to east, one
-- step per courtyard. The one north-west of the factory at home is the middle, the same as ever: ХРУШ 374
-- ---------------------------------------------------------------------------------------
-- -> the letters and the digits, each counted from 0 on (Tools/tile_signs.py has them in this order)
function Plan.nameOf(mx, my)
    local N = Box.names
    local row, column = (N.row + my - N.at) % N.letters ^ 4, (N.column + mx - N.at) % 1000
    local letters = {}
    for k = 4, 1, -1 do
        letters[k] = row % N.letters
        row = floor(row / N.letters)
    end
    return letters, { floor(column / 100), floor(column / 10) % 10, column % 10 }
end

-- The places nearest to a module, for the signs in corridors: { kind, mx, my, floor or -1 }
local kinds                     -- brick -> { kind, floor }
local LOOK, CHOICE = 5, 4       -- how many modules away, and how many of the nearest it takes one from
function Plan.placeNear(mx, my, salt)
    if not kinds then
        kinds = {}
        for _, list in ipairs({ Box.big, Box.special }) do
            for _, sort in ipairs(list) do
                for k, brick in ipairs(sort.bricks) do kinds[brick] = { sort.kind, sort.floors[k] } end
            end
        end
    end
    local found = {}
    for y = my - LOOK, my + LOOK do
        for x = mx - LOOK, mx + LOOK do
            local bx, by = Plan.brick(x, y)
            local there = kinds[by * Box.n + bx]
            local far = math.abs(x - mx) + math.abs(y - my)
            if there and far > 0 then found[#found + 1] = { there[1], x, y, there[2], far * 100 + #found } end
        end
    end
    table.sort(found, function(a, b) return a[5] < b[5] end)
    return found[dice(mx, my, Plan.seed + salt)(math.min(CHOICE, #found)) + 1]
end
