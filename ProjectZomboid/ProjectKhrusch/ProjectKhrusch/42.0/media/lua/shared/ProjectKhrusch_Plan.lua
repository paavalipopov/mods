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
--     each with how many of a kind a district gets, plain ones, and strange ones.
--   - The block gets stranger with time, and the farther one goes from the factory at home. How strange a place is goes
--     by a curve, like the number of zombies (strangeness). Where somebody comes for the first time, a brick with strange
--     floors can take the place of a plain one (settle), and that is kept, one number for each module that somebody has
--     seen. Everywhere else, and there as well, things creep in and go away again (symptom, ProjectKhrusch_Creep.lua).
--   - Where people live it stays calm (calm).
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
Plan.dice = dice

-- What dice gives for one place and for the next always differs by the same amount, and so does what it gives for two
-- purposes. Where that would show, in rows of places or in the same few parts again and again, this stirs the numbers
-- first. What places already have must go on with dice, or worlds that go on would change: the order of the cards (deal),
-- and what creeps into which corridor (symptom, ProjectKhrusch_Creep.lua)
local STIR = 67108859                   -- a prime. Its square is as big as Lua's numbers can be without rounding
function Plan.chance(a, b, c)
    local h = ((a * 7919 + c) % STIR + STIR) % STIR
    for _, n in ipairs({ b * 104729, c, a * 31 + b }) do h = ((h * h + n) % STIR + STIR) % STIR end
    return dice(h, 0, 0)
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
    -- Then bricks with a wing that is a clinic, a school... Two of a kind never touch, not even in two districts: half
    -- of the kinds never stand in the last row and column, the others never in the first
    for i, sort in ipairs(Box.special) do
        local cards, mine, low = shuffled(sort.bricks, throw), {}, i % 2
        for k = 1, math.min(some(sort.share, throw), #cards) do
            local best, far
            for _ = 1, 8 do
                local x, y = low + throw(D - 1), low + throw(D - 1)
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

-- ---------------------------------------------------------------------------------------
-- What stands where
-- ---------------------------------------------------------------------------------------
-- Strange bricks come in three steps: with one strange floor, with some, and with nothing else
local steps, isPlain = {}, {}                           -- brick -> its step; bricks that a strange one can replace
for step, bricks in ipairs(Box.strange) do
    for _, brick in ipairs(bricks) do steps[brick] = step end
end
for _, brick in ipairs(Box.plain) do isPlain[brick] = true end
local PLAIN = 1                                         -- the share of plain ones among all cards
for _, big in ipairs(Box.big) do PLAIN = PLAIN - 4 * big.share / Box.district ^ 2 end
for _, sort in ipairs(Box.special) do PLAIN = PLAIN - sort.share / Box.district ^ 2 end

local districts, taken = {}, {}         -- taken: module -> the brick that stands there for good
local kept, lists                       -- the world's own table, and what creeps in where (symptom)
local function key(mx, my) return mx * 100000 + my end

-- from: the table in the world's mod data that remembers what can't be worked out
function Plan.reset(seed, from)
    kept = from or {}
    kept.taken, kept.calm, kept.quiet, kept.things = kept.taken or {}, kept.calm or {}, kept.quiet or {}, kept.things or {}
    Plan.seed, districts, taken, lists = seed, {}, kept.taken, {}
end

-- What the cards say. At home everything stands as in the box, but for the strange bricks
local function dealt(mx, my)
    local bx, by = mx - Box.home, my - Box.home
    if bx >= 0 and by >= 0 and bx < Box.n and by < Box.n then
        local brick = by * Box.n + bx
        return steps[brick] and Box.plain[dice(mx, my, Plan.seed + 7)(#Box.plain) + 1] or brick
    end
    local D = Box.district
    local dx, dy = floor(bx / D), floor(by / D)
    local k = key(dx, dy)
    districts[k] = districts[k] or deal(dx, dy)
    return districts[k][(by - dy * D) * D + bx - dx * D]
end

-- Which brick of the box stands at a place: its column and row
function Plan.brick(mx, my)
    local brick = taken[key(mx, my)] or dealt(mx, my)
    return brick % Box.n, floor(brick / Box.n)
end

-- Somebody starts in the home region, in a brick that he has chosen: it stands there, strange or not. Returns false if
-- another one stands there already
function Plan.start(x, y)
    local mx, my = floor(x / M), floor(y / M)
    if not Plan.isHome(mx, my) then return false end
    local k, brick = key(mx, my), (my - Box.home) * Box.n + mx - Box.home
    taken[k] = taken[k] or brick
    return taken[k] == brick
end

-- ---------------------------------------------------------------------------------------
-- How strange a place is
-- ---------------------------------------------------------------------------------------
-- The share of strange places goes up like the number of zombies in the sandbox: from the first day to the peak in a
-- straight line. This is what it is at home on average. Near the factory in the middle it is a bit less, and farther out more
local START, PEAK, DAYS = 12, 67, 60    -- percent, percent, day (sandbox options)
local FARTHER, MOST = 0.005, 0.85       -- how much more for every courtyard from the middle, and never more than this
local FIRST, STAY = 2.2, 0.15           -- plain places turn strange so much sooner than clinics and the like, but some
                                        -- never do
local SPAN = 0.6                        -- how much higher the share is when a place is as strange as can be than when it
                                        -- was turning strange
local FADE = 14 * 24                    -- hours until a calm place is what it was, when nobody is there any more

local function option(name, default)
    local page = SandboxVars and SandboxVars.ProjectKhrusch
    return page and tonumber(page[name]) or default
end

-- How old the world is, in hours. The test window can add some
function Plan.hours() return getGameTime():getWorldAgeHours() + (kept.ahead or 0) end
function Plan.later(hours) kept.ahead = (kept.ahead or 0) + hours end

local function shareOf(mx, my)
    local start, peak = option("StrangeStart", START) / 100, option("StrangePeak", PEAK) / 100
    local days = Plan.hours() / 24 / math.max(1, option("StrangePeakDay", DAYS))
    local far = math.max(math.abs(mx - Box.names.at), math.abs(my - Box.names.at)) - Box.n / 3
    local more = far * FARTHER * math.min(1, 100 * math.max(start, peak) / PEAK)       -- nothing, if nobody wants any
    return math.max(0, math.min(MOST, start + (peak - start) * math.min(1, days) + more))
end

-- From 0 to 1, if nobody does anything about it. Every place has a number of its own, and it turns strange when the share
-- gets beyond that
local function level(mx, my)
    local own, limit = Plan.chance(mx, my, Plan.seed + 3)(10000) / 10000, shareOf(mx, my)
    if isPlain[dealt(mx, my)] then
        if own >= 1 - STAY then return 0 end
        limit = limit * FIRST
    else
        limit = (limit - PLAIN * math.min(1 - STAY, limit * FIRST)) / (1 - PLAIN)
    end
    return math.max(0, math.min(1, (limit - own) / SPAN))
end

-- How calm people have made a place, from 0 to 1, by living there. It fades. Below 0 somebody has stirred it up
function Plan.calm(mx, my)
    local it = kept.calm[key(mx, my)]
    if not it then return 0 end
    local gone = (Plan.hours() - it[2]) / FADE
    return it[1] > 0 and math.max(0, it[1] - gone) or math.min(0, it[1] + gone)
end

-- Makes a place calmer, but not more than most
function Plan.soothe(mx, my, amount, most)
    local now = Plan.calm(mx, my)
    kept.calm[key(mx, my)] = { math.max(now, math.min(most or 1, now + amount)), Plan.hours() }
end
function Plan.stir(mx, my) kept.calm[key(mx, my)] = { -1, Plan.hours() } end

-- Somebody lives here. What is around him gets calmer as well, but only half as calm
function Plan.live(mx, my, amount)
    for dx = -1, 1 do
        for dy = -1, 1 do
            local share = dx == 0 and dy == 0 and 1 or 0.5
            Plan.soothe(mx + dx, my + dy, amount * share, share)
        end
    end
end

-- How strange a place is now, from 0 to 1. Of those with nothing but strange floors, some that are far from home are
-- stranger still: there is no zombie in them, and nearly all mannequins are awake
local FARTHEST, CERTAIN = 15, 100       -- courtyards from the middle: from here on there are some, and half of them this
                                        -- much farther
local function isStrangest(mx, my)
    local far = math.max(math.abs(mx - Box.names.at), math.abs(my - Box.names.at)) - FARTHEST
    return Plan.chance(mx, my, Plan.seed + 13)(2 * CERTAIN) < math.min(far, CERTAIN)
end
function Plan.strangeness(mx, my)
    local step = steps[taken[key(mx, my)] or -1] or 0
    local strange = math.min(1, math.max(step / #Box.strange, level(mx, my)) - Plan.calm(mx, my))
    if strange <= 0 then return 0 end
    return strange + (step == #Box.strange and isStrangest(mx, my) and 1 / #Box.strange or 0)
end

-- Decides what stands at a place, once: when somebody comes near for the first time
function Plan.settle(mx, my)
    local k = key(mx, my)
    if taken[k] then return end
    local brick = dealt(mx, my)
    local strange = isPlain[brick] and level(mx, my) - Plan.calm(mx, my) or 0
    if strange > 0 then
        local all = Box.strange[math.min(#Box.strange, math.ceil(strange * #Box.strange))]
        brick = all[Plan.chance(mx, my, Plan.seed + 5)(#all) + 1]
    end
    taken[k] = brick
end

-- What creeps into the corridors above the ground floor, on one after the other, the stranger the place is. Which ones, and
-- what, follows from the place: cold, heat, plaster that grows, mannequins, and marks on the floor
local CREEPS = { "cold", "cold", "hot", "hot", "plaster", "plaster", "plaster", "figures", "figures", "marks" }
local EACH = 0.125                      -- how much stranger from one corridor to the next
Plan.STEP = 0.2                         -- and from one step to the next in the same corridor
Plan.forced = {}                        -- for the test window: "mx/my/3E" -> { what, how far }

-- Somebody has taken out what didn't belong there (ProjectKhrusch_Things.lua), so nothing creeps in for a month
local MONTH = 30 * 24
function Plan.hush(mx, my, z, way)
    local id = mx .. "/" .. my .. "/" .. z .. way
    kept.quiet[id], Plan.forced[id] = Plan.hours() + MONTH, nil
end
function Plan.things() return kept.things end           -- corridor -> since when something lies there, for that script

-- -> what is in a corridor and the flats along it, and how far it has come, over 0; or nil. way: "E" or "S"
function Plan.symptom(mx, my, z, way)
    local id = mx .. "/" .. my .. "/" .. z .. way
    local forced, quiet = Plan.forced[id], kept.quiet[id]
    if forced then return forced[1], forced[2] end
    if quiet and Plan.hours() < quiet then return nil end
    local k = key(mx, my)
    if not lists[k] then
        local throw, floors = dice(mx, my, Plan.seed + 11), {}
        for z = 1, Box.floors - 1 do
            floors[#floors + 1] = z .. "E"
            floors[#floors + 1] = z .. "S"
        end
        lists[k], floors = {}, shuffled(floors, throw)
        for i, what in ipairs(shuffled(CREEPS, throw)) do lists[k][floors[i]] = { what, EACH * (i - 0.5) } end
    end
    local it = lists[k][z .. way]
    local far = it and Plan.corridor(mx, my, z, way) and Plan.strangeness(mx, my) - it[2] or 0
    if far > 0 then return it[1], far end
end

-- For the test window: a square in the next one of these, east of home. It becomes one now, so nobody was there before
function Plan.strangest()
    for mx = Box.names.at + 2 * FARTHEST, Box.names.at + 2 * FARTHEST + 1000 do
        local my = Box.names.at
        if not taken[key(mx, my)] and isPlain[dealt(mx, my)] and isStrangest(mx, my) then
            local all = Box.strange[#Box.strange]
            taken[key(mx, my)] = all[Plan.chance(mx, my, Plan.seed + 17)(#all) + 1]
            return mx * M + 2, my * M + 7
        end
    end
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
