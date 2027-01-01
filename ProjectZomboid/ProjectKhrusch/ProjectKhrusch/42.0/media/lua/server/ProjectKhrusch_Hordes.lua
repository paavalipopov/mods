-- ProjectKhrusch: hordes that walk the block.
--
-- A horde follows a leader nobody sees: a point that goes along the corridors from crossing to
-- crossing and makes a noise only zombies hear. This script moves the leader.
--
--   - Near a player its followers are real zombies. The leader waits until about 20 of them have
--     caught up, so a small horde stays together and a big one loses its slow ones. On a new floor it
--     waits as long as others still come up or down the stairs.
--   - At a shut gate a horde that only walks takes a chance. Mostly its followers hit the gate for a few seconds, and
--     then it tries another way. With each gate that it leaves, it gets more likely to break the next one, and then it goes
--     all the way through that corridor. One that goes to a sound, or that a double leads, is less patient from the start.
--     To break a gate, the leader calls its followers from behind it; if they don't manage, it goes another way as well.
--   - When it or a follower notices a player, it goes after him, whatever is shut. When he is out of sight, it searches
--     where he was last seen or heard, and then walks on.
--   - The bigger a horde, the cleverer: it sees and hears farther, remembers a player longer, searches
--     wider, has more patience with a gate, and more often finds its way to people. Thinned out, it
--     loses all that again.
--   - Far from every player the horde is only a number. It takes along some of the zombies that wait
--     to be placed in the corridors it passes (ProjectKhrusch_IndoorZombies.lua) and leaves others
--     behind there, more as it grows: at about 30 it loses as many as it finds, and stays that big. So
--     hordes need no fixed limit, and the block never has more zombies than before.
--   - The block is far bigger than what a player ever sees of it, so hordes walk the part around him, and
--     move on with him. One that he has left far behind breaks up, and another sets out nearer.
--   - Some have a leader that everybody can see: a mannequin in somebody's clothes (ProjectKhrusch_Doubles.lua). Such a
--     horde goes to players more often. It never breaks up and is never gone: left behind, it turns up nearer to him,
--     and without followers its leader looks for new ones.

if isClient() then return end

-- Settings: the first three are sandbox options too
local HORDES = 5                    -- how many walk the block at a time
local SIZE = 30                     -- how big they get, roughly
local FIRST = 24                    -- hours into a world before the first one sets out
local AFTER = 48                    -- hours until the next one, once a horde is gone
local START_SIZE = 8                -- zombies it sets out with
local TAKEN = 0.7                   -- share of a corridor's zombies that go with it
local FOUND = 13                    -- zombies in a corridor that nobody has been to, on average
local LEFT = 3.6                    -- followers that a horde of that SIZE leaves behind in each of them;
                                    -- one twice as big leaves four times as many
local WAITS_FOR = 0.67              -- followers the leader waits for, out of any number: a share of SIZE
local TO_PLAYERS = 0.5              -- share of its walks that lead to where a player is
local LED = 0.8                     -- the same for a horde that a double leads, however big it is
local RANGE = 8                     -- how far around a player it walks otherwise, in crossings
local CLEVER = 30                   -- followers a horde needs for the senses, the memory, the patience and
                                    -- the TO_PLAYERS given here; fewer make them worse, more make them better
local DULLEST, SHARPEST = 0.4, 2    -- how much at most: with 12 followers and fewer, with 60 and more
-- Leader: squares a second, squares, seconds
local PACE, PACE_FAR = 1.2, 0.6
local GATE_FAR = 60                 -- how long a shut gate stops a horde that is only a number
local NOISE = 20                    -- how far followers hear it
local SIGHT, SIGHT_SNEAKING = 25, 9 -- how far the horde sees a player, if nothing is in the way
local HEARING = 40                  -- a sound this near makes it search the place at once
local MEMORY = 45                   -- how long it searches for a player it has lost
local SEARCH = 4                    -- how far around the place it searches
local GIVE_UP = 45                  -- how long it calls at a gate nobody works on
local AT_GATE = 300                 -- how long it stays at a gate at all
local FORCE = 1.5                   -- health a gate loses each second for every follower at it, besides what
                                    -- the game takes, about 0.7: so 10 of them need a minute and a half
                                    -- for one of our gates, not almost five
local STAIRS = 12                   -- how long it waits after the last one that came up the stairs
local LOUD = 30                     -- sounds that carry this far interest it whoever made them
local JOIN, LOSE = 6, 25            -- zombies this close follow; this far away they have lost it
local LOSE_HUNTING = 60             -- the same while they go after a player
local TURN = 8                      -- somebody who works on a door this far from him lets go of it
-- Gates that are shut
local FIRST_TRY, NEXT_TRY = 0.15, 0.2   -- the chance to break the first one it tries, and how much more with each other one
local LOUD_TRY = 0.6                -- the first chance when it goes to a sound, or when a double leads it
local TRIES = 10                    -- seconds that they hit one that they don't break
local TURNS = 15                    -- seconds until they have all turned away from it
local LEAVES = 1800                 -- seconds until it tries the same corridor again

local DATA = "ProjectKhrusch_Hordes"

local function log(text, ...)
    print("ProjectKhrusch: horde " .. string.format(text, ...))
end

local function option(name, default)
    local page = SandboxVars and SandboxVars.ProjectKhrusch
    return page and tonumber(page[name]) or default
end

local function usualSize()
    return math.max(5, option("HordeSize", SIZE) * ProjectKhruschGrowth())
end

-- Seconds of play at normal speed: they stop in a pause and run when the game does
local function clock()
    local time = getGameTime()
    return time:getWorldAgeHours() * time:getMinutesPerDay() * 60 / 24
end

local function players()
    local list = {}
    local online = isServer() and getOnlinePlayers()
    for i = 0, (online and online:size() or getNumActivePlayers()) - 1 do
        local p = online and online:get(i) or getSpecificPlayer(i)
        if p and not p:isDead() then
            list[#list + 1] = p
        end
    end
    return list
end

local function closestPlayer(people, x, y)
    local best, bestDistance
    for _, p in ipairs(people) do
        local d = math.sqrt((p:getX() - x) ^ 2 + (p:getY() - y) ^ 2)
        if not best or d < bestDistance then
            best, bestDistance = p, d
        end
    end
    return best, bestDistance or 9999
end

-- ---------------------------------------------------------------------------------------
-- The block: crossings every 64 squares, corridors between them, stairs in every crossing
-- ---------------------------------------------------------------------------------------
local START, MODULE, CROSS = ProjectKhruschOrigin or 64, 64, 15
local STEP = { E = { 1, 0 }, S = { 0, 1 }, W = { -1, 0 }, N = { 0, -1 } }
local GATE = { E = { 14, 7 }, S = { 7, 14 }, W = { 0, 7 }, N = { 7, 0 } }   -- a crossing's squares before them
local WAYS = { "E", "S", "W", "N", "U", "D" }                                -- U and D: the stairs
local BACK = { E = "W", W = "E", S = "N", N = "S", U = "D", D = "U" }

local block                         -- { size, floors, corridors }: crossings in a row, floors, what exists
local ENDLESS = 100000              -- crossings in a row of the block that never ends; what exists the plan says

local function corner(i)
    return START + MODULE * i
end

-- Which crossing a square belongs to, and where in its 64 x 64 squares
local function locate(x, y)
    local i, j = math.floor((x - START) / MODULE), math.floor((y - START) / MODULE)
    return i, j, x - corner(i), y - corner(j)
end

local function roomAt(x, y, z)
    local room = getWorld():getMetaGrid():getRoomAt(x, y, z)
    return room and room:getName()
end

local function readBlock()
    if ProjectKhruschBox then return { size = ENDLESS, floors = ProjectKhruschBox.floors } end
    local size, floors, corridors, count = 0, 0, {}, 0
    local started = getTimestampMs()
    while roomAt(corner(size) + 5, START + 5, 0) == "stairwell" do
        size = size + 1
    end
    while size > 1 and roomAt(START + 7, START, floors) == "stairwell" do    -- the roof has no arms
        floors = floors + 1
    end
    for z = 0, floors - 1 do
        for j = 0, size - 1 do
            for i = 0, size - 1 do
                for way, at in pairs({ E = { 40, 7 }, S = { 7, 40 } }) do
                    if roomAt(corner(i) + at[1], corner(j) + at[2], z) == "hall" then
                        corridors[i .. "/" .. j .. "/" .. z .. way] = true
                        count = count + 1
                    end
                end
            end
        end
    end
    log("map: %d x %d crossings, %d floors, %d corridors, read in %d ms", size, size, floors, count,
        getTimestampMs() - started)
    return { size = size, floors = floors, corridors = corridors }
end

-- The key of the corridor or stairs that lead this way from a crossing, the same from both ends
local function link(i, j, z, way)
    if way == "W" then return i - 1 .. "/" .. j .. "/" .. z .. "E" end
    if way == "N" then return i .. "/" .. j - 1 .. "/" .. z .. "S" end
    if way == "D" then return i .. "/" .. j .. "/" .. z - 1 .. "U" end
    return i .. "/" .. j .. "/" .. z .. way
end

local function leads(i, j, z, way)
    if way == "U" then return z + 1 < block.floors end
    if way == "D" then return z > 0 end
    if block.corridors then return block.corridors[link(i, j, z, way)] == true end
    if way == "W" then i, way = i - 1, "E" elseif way == "N" then j, way = j - 1, "S" end
    return ProjectKhruschPlan.corridor(i, j, z, way)
end

local function beyond(i, j, z, way)
    local d = STEP[way]
    if d then return i + d[1], j + d[2], z end
    return i, j, z + (way == "U" and 1 or -1)
end

local function inHall(x, y)         -- the four arms and the ring around the stairs, in local squares
    return x >= 0 and y >= 0 and x < CROSS and y < CROSS and (x >= 5 and x <= 9 or y >= 5 and y <= 9)
        and not (x >= 6 and x <= 8 and y >= 6 and y <= 8)
end

-- The squares from one place in a crossing's hall to another, around the stairs
local function acrossHall(x, y, tx, ty)
    local dist, queue, k = { [ty * CROSS + tx] = 0 }, { { tx, ty } }, 1
    while queue[k] do
        local cx, cy = queue[k][1], queue[k][2]
        k = k + 1
        for _, d in pairs(STEP) do
            local nx, ny = cx + d[1], cy + d[2]
            if inHall(nx, ny) and not dist[ny * CROSS + nx] then
                dist[ny * CROSS + nx] = dist[cy * CROSS + cx] + 1
                queue[#queue + 1] = { nx, ny }
            end
        end
    end
    local out, last = {}, nil
    while dist[y * CROSS + x] and dist[y * CROSS + x] > 0 do
        local go
        for _, way in ipairs({ last or "E", "E", "S", "W", "N" }) do      -- straight on if it can
            local d = STEP[way]
            local there = inHall(x + d[1], y + d[2]) and dist[(y + d[2]) * CROSS + x + d[1]]
            if there and there < dist[y * CROSS + x] then
                go = way
                break
            end
        end
        last = go
        x, y = x + STEP[go][1], y + STEP[go][2]
        out[#out + 1] = { x, y }
    end
    return out
end

-- The leader's way from a square to the next crossing in a direction, one square after the other
local function route(x, y, z, way)
    local i, j, lx, ly = locate(x, y)
    local list = {}
    local function add(px, py, pz)
        x, y = px, py
        list[#list + 1] = { px, py, pz }
    end
    if lx < CROSS and ly < CROSS then
        local stairs = 6 + 2 * ((way == "D" and z - 1 or z) % 2)      -- flights change sides with each floor
        local to = GATE[way] or { stairs, way == "U" and 9 or 5 }
        for _, s in ipairs(acrossHall(lx, ly, to[1], to[2])) do
            add(corner(i) + s[1], corner(j) + s[2], z)
        end
        if way == "U" or way == "D" then
            add(corner(i) + stairs, corner(j) + (way == "U" and 5 or 9), z + (way == "U" and 1 or -1))
            return list
        end
    end
    local d = STEP[way]
    repeat
        add(x + d[1], y + d[2], z)
        i, j, lx, ly = locate(x, y)
    until lx < CROSS and ly < CROSS
    return list
end

-- The nearest square to walk on: the middle of a corridor, or a crossing's hall
local function nearest(x, y, z)
    z = math.max(0, math.min(block.floors - 1, math.floor(z)))
    local best, bestDistance
    local function try(px, py)
        local d = (px - x) ^ 2 + (py - y) ^ 2
        if not best or d < bestDistance then
            best, bestDistance = { px, py, z }, d
        end
    end
    local ci, cj = locate(x, y)
    for j = math.max(0, cj), math.min(block.size - 1, cj + 1) do
        for i = math.max(0, ci), math.min(block.size - 1, ci + 1) do
            for _, g in pairs(GATE) do
                try(corner(i) + g[1], corner(j) + g[2])
            end
            for _, c in ipairs({ { 5, 5 }, { 9, 5 }, { 5, 9 }, { 9, 9 } }) do
                try(corner(i) + c[1], corner(j) + c[2])
            end
        end
    end
    local function along(i, j, way)
        if leads(i, j, z, way) then
            local ax, ay = corner(i), corner(j)
            if way == "E" then
                try(math.max(ax + CROSS, math.min(ax + MODULE - 1, x)), ay + 7)
            else
                try(ax + 7, math.max(ay + CROSS, math.min(ay + MODULE - 1, y)))
            end
        end
    end
    along(ci, cj, "E") along(ci, cj + 1, "E") along(ci, cj, "S") along(ci + 1, cj, "S")
    return best or { corner(0) + 5, corner(0) + 5, z }
end

-- The gates of the corridor that leads this way from a crossing: how many of the two are shut, as far as a horde can know.
-- It sees those that are loaded, and it remembers which ones hordes have broken
local function isShut(data, x, y, z, west)
    if data.gates[x .. "/" .. y .. "/" .. z .. (west and "W" or "N")] then return 0 end
    local cell = getCell()
    local sq, other = cell:getGridSquare(x, y, z), cell:getGridSquare(west and x - 1 or x, west and y or y - 1, z)
    if not sq or not other then return 1 end
    local door = sq:getDoorTo(other)
    return door and not door:IsOpen() and 1 or 0
end
local function shutGates(data, i, j, z, way)
    if way == "W" then i = i - 1 elseif way == "N" then j = j - 1 end
    local x, y = corner(i), corner(j)
    if way == "E" or way == "W" then
        return isShut(data, x + CROSS, y + 7, z, true) + isShut(data, x + MODULE, y + 7, z, true)
    end
    return isShut(data, x + 7, y + CROSS, z, false) + isShut(data, x + 7, y + MODULE, z, false)
end

-- Which way to go from a crossing to get to the goal. A corridor with a shut gate counts as two. It looks towards the goal
-- first and takes what it finds, so it is quick and mostly right. shut: links to leave out; last: the way it came
local LOOKS = 400                   -- crossings it looks at before it gives up
local function wayTo(data, i, j, z, goal, shut, last)
    local size, back = block.size, last and BACK[last]
    local function id(a, b, c) return (c * size + b) * size + a end
    local function far(a, b, c) return 2 * (math.abs(a - goal.i) + math.abs(b - goal.j) + math.abs(c - goal.z)) end
    -- What waits, by how long the whole way is at least: { crossing, how far it is until there, the way it begins with }
    local waits, low, seen, turn = {}, far(i, j, z), {}, ZombRand(#WAYS)
    waits[low] = { { i, j, z, 0 } }
    local high = low
    for _ = 1, LOOKS do
        while low <= high and not (waits[low] and waits[low][1]) do low = low + 1 end
        if low > high then return end
        local at = table.remove(waits[low])
        local a, b, c, done, first = at[1], at[2], at[3], at[4], at[5]
        if a == goal.i and b == goal.j and c == goal.z then return first end
        if not seen[id(a, b, c)] then
            seen[id(a, b, c)] = true
            for k = 1, #WAYS do
                local way = WAYS[(k + turn) % #WAYS + 1]
                if leads(a, b, c, way) and not shut[link(a, b, c, way)] then
                    local na, nb, nc = beyond(a, b, c, way)
                    if not seen[id(na, nb, nc)] then
                        local cost = done + (STEP[way] and shutGates(data, a, b, c, way) > 0 and 2 or 1)
                        if not first and way == back then cost = cost + 2 end
                        local f = cost + far(na, nb, nc)
                        waits[f] = waits[f] or {}
                        table.insert(waits[f], { na, nb, nc, cost, first or way })
                        low, high = math.min(low, f), math.max(high, f)
                    end
                end
            end
        end
    end
end

-- ---------------------------------------------------------------------------------------
-- A horde. What is saved: where its leader is (x, y, z), which way it walks, its followers that are
-- only a number (n), its goal, how many gates it has left alone since it broke one (tries), and if it is breaking its way
-- through a corridor (force). The rest is in `now`, kept only while the game runs.
-- ---------------------------------------------------------------------------------------
local state = {}                    -- horde -> { path, member, hunt, shut = corridors it leaves alone, ... }

local function runtime(h)
    state[h] = state[h] or { member = {}, order = {}, shut = {}, seen = {}, count = 0, budget = 0 }
    return state[h]
end

-- How clever a horde is: 1 with CLEVER followers. Memory and patience go with this
local function wits(h)
    local r = runtime(h)
    return math.max(DULLEST, math.min(SHARPEST, ((r.near and r.count or 0) + h.n) / CLEVER))
end

-- The same, half as strong: for its senses, and for how often it finds its way to people
local function keen(h)
    return (1 + wits(h)) / 2
end

-- Any crossing around this player, on any floor. At the edge of the block as many as in the middle
local function crossingAround(p)
    local i, j = locate(p:getX(), p:getY())
    local function any(k)
        local first = math.max(0, math.min(block.size - 1 - 2 * RANGE, k - RANGE))
        return ZombRand(first, math.min(block.size, first + 2 * RANGE + 1))
    end
    return any(i), any(j), ZombRand(block.floors)
end

local function newGoal(h, people)
    local last, p = block.size - 1, closestPlayer(people, h.x, h.y)
    if ZombRandFloat(0, 1) < (h.leader and LED or TO_PLAYERS * keen(h)) then
        local i, j = locate(p:getX(), p:getY())
        h.goal = { i = i + ZombRand(-1, 3), j = j + ZombRand(-1, 3), z = math.floor(p:getZ()) + ZombRand(-1, 2) }
    else
        h.goal = {}
        h.goal.i, h.goal.j, h.goal.z = crossingAround(p)
    end
    h.goal.i = math.max(0, math.min(last, h.goal.i))
    h.goal.j = math.max(0, math.min(last, h.goal.j))
    h.goal.z = math.max(0, math.min(block.floors - 1, h.goal.z))
end

-- Go on towards the goal. In a crossing it chooses the way; in a corridor it keeps to it
local function choose(h, now, people, data)
    local r = runtime(h)
    local i, j, lx, ly = locate(h.x, h.y)
    if lx < CROSS and ly < CROSS then
        h.force = nil
        for key, till in pairs(r.shut) do
            if now > till then r.shut[key] = nil end
        end
        local goal = h.goal
        if not goal or goal.i == i and goal.j == j and goal.z == h.z then
            if goal and goal.x and r.near then                  -- it heard something near this crossing
                r.hunt = { x = goal.x, y = goal.y, z = goal.level, seen = now }
                h.goal = nil
                return
            end
            newGoal(h, people)
        end
        local way = wayTo(data, i, j, h.z, h.goal, r.shut, h.way)
        if not way then                                         -- it is there already, or can't get there
            h.goal, r.shut = nil, {}
            r.restTill = now + ZombRand(10, 40)
            return
        end
        h.way = way
    elseif not STEP[h.way] or (h.way == "E" or h.way == "W") ~= (ly < CROSS) then
        h.way = ly < CROSS and (ZombRand(2) == 0 and "E" or "W") or (ZombRand(2) == 0 and "S" or "N")
    end
    r.path, r.k = route(h.x, h.y, h.z, h.way), 1
end

local function moveTo(h, s)
    h.x, h.y, h.z = s[1], s[2], s[3]
end

-- After a hunt or a trial: the leader goes back to the corridors
local function settle(h, x, y, z)
    local r = runtime(h)
    moveTo(h, nearest(x, y, z))
    h.goal, h.way, h.force, r.path, r.bar = nil, nil, nil, nil, nil
end

-- A shut gate is in its way: does it break it, or try another one?
local function breaks(h)
    if h.force then return true end                     -- it has broken into this corridor already
    local first = (h.leader or h.goal and h.goal.x) and LOUD_TRY or FIRST_TRY
    local yes = ZombRandFloat(0, 1) < first + NEXT_TRY * (h.tries or 0)
    h.tries, h.force = yes and 0 or (h.tries or 0) + 1, yes or nil
    return yes
end

-- It leaves the gate that it stands at, and the corridor there, alone for a while
local function leave(h, now)
    local r = runtime(h)
    local i, j, lx, ly = locate(h.x, h.y)
    if lx < CROSS and ly < CROSS then
        r.shut[link(i, j, h.z, h.way)] = now + LEAVES
        r.path = nil
    else                                                -- at the far end of a corridor: back to where it came from
        r.shut[link(i, j, h.z, ly < CROSS and "E" or "S")] = now + LEAVES
        h.way = BACK[h.way]
        r.path, r.k = route(h.x, h.y, h.z, h.way), 1
    end
    h.force = nil
end

-- ---------------------------------------------------------------------------------------
-- Far from every player
-- ---------------------------------------------------------------------------------------
-- The gate between two squares of the way, by the square it stands on and its side; nil if none
local function gateBetween(a, b)
    if a[3] ~= b[3] then return nil end
    local west = a[2] == b[2]
    local x, y = math.max(a[1], b[1]), math.max(a[2], b[2])
    local _, _, lx, ly = locate(x, y)
    local l = west and lx or ly
    if l == 0 or l == CROSS then
        return { x = x, y = y, z = a[3], west = west }, x .. "/" .. y .. "/" .. a[3] .. (west and "W" or "N")
    end
end

-- In the corridor or hall it is in: takes along a share of the zombies that wait to be placed there,
-- up to a limit, and leaves the followers behind that lose it
local function trade(h, share, limit)
    local room = getWorld():getMetaGrid():getRoomAt(h.x, h.y, h.z)
    if not room and not ProjectKhruschBox then return end
    local lost = math.min(h.n, math.floor(LEFT * (h.n / usualSize()) ^ 2 + ZombRandFloat(0, 1)))
    if not room then        -- in the block that never ends the game only knows the rooms near a player
        local zc = SandboxVars and SandboxVars.ZombieConfig
        local found = FOUND * (zc and tonumber(zc.PopulationMultiplier) or 1) * ProjectKhruschGrowth() * share
            * ZombRandFloat(0.2, 1.8)
        h.n = h.n + math.min(limit, math.floor(found)) - lost
        return
    end
    h.n = h.n + ProjectKhruschTrade(room, share, limit, lost) - lost
end

local function walkFar(h, dt, now, people, data)
    local r = runtime(h)
    r.budget = math.min(r.budget + dt * PACE_FAR, 400)
    while r.budget >= 1 do
        if r.restTill and now < r.restTill then
            r.budget = 0
            return
        end
        r.restTill = nil
        local s = r.path and r.path[r.k]
        if not s then
            choose(h, now, people, data)
            if not r.path or not r.path[r.k] then
                r.budget = r.budget - 1
            end
        else
            local gate, key = gateBetween({ h.x, h.y, h.z }, s)
            local shut = gate and not data.gates[key]
            if shut and not breaks(h) then
                leave(h, now)
                r.budget = r.budget - TRIES * PACE_FAR
            else
                if shut then                                    -- it stays broken
                    data.gates[key] = true
                    data.broken[#data.broken + 1] = gate
                    r.budget = r.budget - GATE_FAR * PACE_FAR
                end
                moveTo(h, s)
                r.k, r.budget = r.k + 1, r.budget - 1
                if gate or s[3] ~= r.floor then
                    r.floor = s[3]
                    trade(h, TAKEN, 999)
                end
            end
        end
    end
end

-- Gates that a horde broke while nobody was near: once they load, they are gone
local function breakGates(data)
    for k = #data.broken, 1, -1 do
        local g = data.broken[k]
        local sq = getCell():getGridSquare(g.x, g.y, g.z)
        local other = getCell():getGridSquare(g.west and g.x - 1 or g.x, g.west and g.y or g.y - 1, g.z)
        if sq and other then
            local door = sq:getDoorTo(other)
            if door and not door:IsOpen() then
                door:destroy()
            end
            table.remove(data.broken, k)
        end
    end
end

-- ---------------------------------------------------------------------------------------
-- Near a player
-- ---------------------------------------------------------------------------------------
local mine = false                  -- true while this script makes a noise

local function noise(x, y, z, radius, source)
    mine = true
    addSound(source, math.floor(x), math.floor(y), math.floor(z), radius, radius)
    mine = false
end

local function loadedAround(x, y, d)
    local cell = getCell()
    return cell:getGridSquare(x - d, y - d, 0) and cell:getGridSquare(x + d, y - d, 0)
        and cell:getGridSquare(x - d, y + d, 0) and cell:getGridSquare(x + d, y + d, 0) and true or false
end

local function followsAnother(o, r)
    for _, other in pairs(state) do
        if other ~= r and other.member[o] then return true end
    end
    return false
end

-- Finds the followers around a point: who is still there, who joins, how many are close and on its floor
local function gather(r, x, y, z, lose)
    local list, member = getCell():getZombieList(), {}
    local count, close, working, target = 0, 0, 0, nil
    for k = 0, list:size() - 1 do
        local o = list:get(k)
        local dz = math.abs(o:getZ() - z)
        if dz < 2.6 then
            local d = math.sqrt((o:getX() - x - 0.5) ^ 2 + (o:getY() - y - 0.5) ^ 2)
            if d < lose and not o:isDead()
                    and (r.member[o] or d < JOIN and dz < 0.6 and not followsAnother(o, r)) then
                member[o] = r.member[o] or 0
                count = count + 1
                if d < 9 and dz < 0.6 then close = close + 1 end
                if o:getThumpTarget() then working = working + 1 end
                local t = o:getTarget()
                if t and instanceof(t, "IsoPlayer") and not t:isDead() and o:isTargetVisible() then target = t end
            end
        end
    end
    r.member, r.count = member, count
    return count, close, working, target
end

-- Sends the followers that have nothing better to do to a point
local function call(r, now, x, y, z, spread, every)
    for o, last in pairs(r.member) do
        if now - last > every and not o:getTarget() and not o:getThumpTarget() then
            r.member[o] = now
            o:pathToLocationF(x + 0.5 + ZombRandFloat(-spread, spread), y + 0.5 + ZombRandFloat(-spread, spread), z)
        end
    end
end

-- What shuts the way between two squares: a door, true for anything else, nil if it is open
local function barrier(a, b)
    if a[3] ~= b[3] then return nil end
    local from, to = getCell():getGridSquare(a[1], a[2], a[3]), getCell():getGridSquare(b[1], b[2], b[3])
    if not from or not to then return nil end
    local door = from:getDoorTo(to)
    if door then
        return not door:IsOpen() and door or nil
    end
    return from:isBlockedTo(to) or nil
end

-- Does the horde see this player? The follower closest to him looks, farther than zombies do
local function sees(h, r, p)
    local x, y, z = p:getX(), p:getY(), p:getZ()
    local eye, distance = nil, (p:isSneaking() and SIGHT_SNEAKING or SIGHT) * keen(h)
    for o in pairs(r.member) do
        local d = math.sqrt((o:getX() - x) ^ 2 + (o:getY() - y) ^ 2)
        if d < distance and math.abs(o:getZ() - z) < 1 then
            eye, distance = o, d
        end
    end
    if not eye or p:isInvisible() then return false end
    local line = LosUtil.lineClear(getCell(), math.floor(eye:getX()), math.floor(eye:getY()), math.floor(eye:getZ()),
        math.floor(x), math.floor(y), math.floor(z), false)
    return tostring(line) ~= "Blocked"
end

-- Turns followers that are only a number into zombies, a few at a time and out of sight, in the hall or the corridor where
-- the leader is: beyond a shut gate they couldn't follow it
local function place(h, r, people)
    local i, j, lx, ly = locate(h.x, h.y)
    local across = ly < CROSS and 1 or 0
    for _ = 1, math.min(h.n, 4) do
        local a, b = ZombRand(-8, 9), ZombRand(-1, 2)
        local x, y = h.x + (across == 1 and a or b), h.y + (across == 1 and b or a)
        local sq = getCell():getGridSquare(x, y, h.z)
        local room = sq and sq:getRoom()
        local name = room and room:getRoomDef():getName()
        local _, distance = closestPlayer(people, x, y)
        local pi, pj, px, py = locate(x, y)
        local beside = pi == i and pj == j and (px < CROSS) == (lx < CROSS) and (py < CROSS) == (ly < CROSS)
        if beside and (name == "hall" or name == "stairwell") and sq:isFree(false) and distance > 20 then
            local made = ProjectKhruschZombie(x, y, h.z)
            if made then r.member[made] = 0 end
            h.n = h.n - 1
        end
    end
end

-- The player goes away: followers become a number again. Not on a server, where players' games
-- move the zombies
local function pack(h, r, people)
    if isServer() then return end
    for o in pairs(r.member) do
        local _, distance = closestPlayer(people, o:getX(), o:getY())
        if distance > 25 and not o:isDead() and not o:getTarget() then
            o:removeFromWorld()
            o:removeFromSquare()
            h.n = h.n + 1
        end
    end
    r.member, r.count = {}, 0
end

-- Those who still work on a door far from a place let go of it, or without one all of them
local function letGo(r, x, y)
    for o in pairs(r.member) do
        if o:getThumpTarget() and (not x or (o:getX() - x) ^ 2 + (o:getY() - y) ^ 2 > TURN ^ 2) then
            o:setThumpTarget(nil)
        end
    end
end

-- At a shut gate: calls from the other side while somebody works on it
local function atBarrier(h, r, now, bar, working, people)
    local s = r.path[r.k]
    local dx, dy = s[1] - h.x, s[2] - h.y
    local b = r.bar
    if not b then
        b = { since = now, work = now, breaks = breaks(h) }
        r.bar = b
        log("%s a gate at %d, %d, %d with %d", b.breaks and "breaks" or "tries", h.x, h.y, h.z, r.count)
    end
    if not b.breaks then
        b.till = b.till or working > 0 and now + TRIES or nil
    elseif r.beat and bar ~= true then
        local pushing = 0
        for o in pairs(r.member) do
            if o:getThumpTarget() == bar then pushing = pushing + 1 end
        end
        if pushing > 0 then                         -- the last blow is the game's, with its noise
            bar:setHealth(math.max(1, bar:getHealth() - math.ceil(FORCE * pushing)))
        end
    end
    local health = bar ~= true and bar:getHealth() or 0
    if working > 0 or health ~= b.health then
        b.work, b.health = now, health
    end
    if r.beat then
        noise(s[1] + dx, s[2] + dy, h.z, NOISE, closestPlayer(people, h.x, h.y))
    end
    call(r, now, s[1] + dx, s[2] + dy, h.z, 0.4, 6)
    if b.breaks and (now - b.work > GIVE_UP * keen(h) or now - b.since > AT_GATE * wits(h))
            or not b.breaks and now > (b.till or b.since + 2 * TRIES) then
        log("%s the gate at %d, %d, %d", b.breaks and "gives up on" or "leaves", h.x, h.y, h.z)
        if b.breaks then h.goal = nil end
        r.bar, r.turns = nil, now + TURNS
        leave(h, now)
    end
end

local function walkNear(h, r, now, dt, people, data)
    local count, close, working, target = gather(r, h.x, h.y, h.z, LOSE)
    if h.n > 0 then place(h, r, people) end
    for _, p in ipairs(people) do
        if p == target or sees(h, r, p) then
            log("of %d notices a player at %d, %d, %d", count + h.n, p:getX(), p:getY(), p:getZ())
            r.hunt = { x = math.floor(p:getX()), y = math.floor(p:getY()), z = math.floor(p:getZ()), seen = now }
            return
        end
    end
    if r.restTill and now < r.restTill then return end
    r.restTill = nil
    if not r.path or not r.path[r.k] then
        choose(h, now, people, data)
        if not r.path or not r.path[r.k] then return end
    end
    local s = r.path[r.k]
    local bar = barrier({ h.x, h.y, h.z }, s)
    if bar and count + h.n > 0 then
        atBarrier(h, r, now, bar, working, people)
        return
    end
    if r.bar then
        log("is through the gate at %d, %d, %d after %d s", h.x, h.y, h.z, now - r.bar.since)
        local _, key = gateBetween({ h.x, h.y, h.z }, s)
        if key then data.gates[key] = true end
        r.bar = nil
    end
    if r.turns then                                 -- or they would hit the gate that it has left until it breaks
        letGo(r)
        if now > r.turns then r.turns = nil end
    end
    -- On when enough of them are close, or when the others don't come
    r.last = r.last or now
    local pace = count < 5 and PACE * 0.6 or PACE
    local enough = math.min(0.7 * count, WAITS_FOR * usualSize())
    local waits = 4
    if r.landing then
        if close > r.landing.close then r.landing = { close = close, at = now } end
        waits = r.landing.at + STAIRS - r.last
    end
    if now - r.last >= 1 / pace and (close >= enough or now - r.last > waits) then
        r.landing = s[3] ~= h.z and { close = 0, at = now } or nil
        moveTo(h, s)
        r.k, r.last = r.k + 1, now
    end
    if r.beat then noise(h.x, h.y, h.z, NOISE) end
    local ahead = r.path[r.k + 2]
    if not ahead or ahead[3] ~= h.z or barrier({ h.x, h.y, h.z }, r.path[r.k]) then
        ahead = r.path[r.k] or { h.x, h.y, h.z }
    end
    call(r, now, ahead[1], ahead[2], ahead[3], 1, 2)
end

local function hunt(h, r, now, people)
    local t = r.hunt
    local count, _, _, target = gather(r, t.x, t.y, t.z, LOSE_HUNTING)
    if h.n > 0 then place(h, r, people) end
    for _, p in ipairs(people) do                   -- they can't follow him when the stairs take him far away
        if (p == target or sees(h, r, p)) and math.abs(p:getZ() - t.z) < 2 then
            t.x, t.y, t.z, t.seen = math.floor(p:getX()), math.floor(p:getY()), math.floor(p:getZ()), now
        end
    end
    if not t.turned or t.seen > t.turned + 10 then
        t.turned = now
        letGo(r, t.x, t.y)
    end
    if now - t.seen > MEMORY * wits(h) then
        log("has lost the player after %d s; %d walk on", now - t.seen, count)
        r.hunt = nil
        settle(h, t.x, t.y, t.z)
        return
    end
    if r.beat then noise(t.x, t.y, t.z, NOISE + 10, closestPlayer(people, t.x, t.y)) end
    call(r, now, t.x, t.y, t.z, now - t.seen > 10 and SEARCH * wits(h) or 0, 4)
end

-- Is it worth a look? What people do is, and whatever is loud. Not a door that breaks, a zombie that
-- thumps, or a television left on
local function interesting(radius, source)
    if source and (instanceof(source, "IsoPlayer") or instanceof(source, "BaseVehicle")) then return true end
    return radius >= LOUD and not (source and instanceof(source, "IsoZombie"))
end

-- Sounds the leader hears: it goes to them
local function heard(x, y, z, radius, _, source)
    if mine or not block or not interesting(radius, source) then return end
    for h, r in pairs(state) do
        local fx, fy = h.x, h.y
        if r.hunt then fx, fy = r.hunt.x, r.hunt.y end
        local d = math.sqrt((x - fx) ^ 2 + (y - fy) ^ 2) + 8 * math.abs(z - h.z)
        if d <= radius * keen(h) then
            r.sound = { x = x, y = y, z = z, distance = d }
        end
    end
end

local function listen(h, r, now)
    local s = r.sound
    r.sound = nil
    if not s then return end
    for k = #r.seen, 1, -1 do                       -- places it has just searched
        local old = r.seen[k]
        if now > old.till then
            table.remove(r.seen, k)
        elseif not r.hunt and (old.x - s.x) ^ 2 + (old.y - s.y) ^ 2 < 144 then
            return
        end
    end
    if r.hunt then
        r.hunt.x, r.hunt.y, r.hunt.z, r.hunt.seen = s.x, s.y, s.z, now
    elseif r.near and s.distance < HEARING * wits(h) then
        log("hears something at %d, %d, %d", s.x, s.y, s.z)
        r.hunt = { x = s.x, y = s.y, z = s.z, seen = now }
        r.seen[#r.seen + 1] = { x = s.x, y = s.y, till = now + 600 }
    elseif not (h.goal and h.goal.x) then
        local n = nearest(s.x, s.y, s.z)
        local i, j, lx, ly = locate(n[1], n[2])
        if lx > 39 then i = i + 1 elseif ly > 39 then j = j + 1 end
        h.goal = { i = math.min(i, block.size - 1), j = math.min(j, block.size - 1), z = n[3],
            x = s.x, y = s.y, level = s.z }
        r.seen[#r.seen + 1] = { x = s.x, y = s.y, till = now + 600 }
        log("hears something far away, at %d, %d, %d", s.x, s.y, s.z)
    end
end

-- ---------------------------------------------------------------------------------------
-- All hordes
-- ---------------------------------------------------------------------------------------
local function saved()
    local data = ModData.getOrCreate(DATA)
    data.list = data.list or {}
    data.gates = data.gates or {}               -- gates that hordes have broken
    data.broken = data.broken or {}             -- those still to break in the world
    return data
end

local function describe(h)
    local r, now = runtime(h), clock()
    return string.format("at %d, %d, %d: %d zombies and %d not placed, %s, way %s, step %d of %d, rests %d s, stands for %d s, left %d gates",
        h.x, h.y, h.z, r.count, h.n, r.hunt and "hunting" or r.bar and "at a gate" or r.near and "near" or "far", tostring(h.way),
        r.k or 0, r.path and #r.path or 0, math.max(0, (r.restTill or 0) - now), r.last and now - r.last or 0, h.tries or 0)
end

-- A crossing away from players, but in their part of the block
local function awayFrom(people)
    local best, distance
    local p = people[ZombRand(#people) + 1]
    for _ = 1, 20 do
        local i, j, z = crossingAround(p)
        local x, y = corner(i) + 5, corner(j) + 5
        local _, d = closestPlayer(people, x, y)
        if not best or d > distance then
            best, distance = { x, y, z }, d
        end
        if d > 250 then break end
    end
    return best
end

-- A new horde, with zombies that haven't been placed yet
local function setOut(data, people)
    local place = awayFrom(people)
    local h = { x = place[1], y = place[2], z = place[3], n = 0 }
    for _, at in ipairs({ { 0, 0 }, { 15, 2 }, { 2, 15 }, { -49, 2 }, { 2, -49 } }) do
        h.x, h.y = place[1] + at[1], place[2] + at[2]
        trade(h, 1, math.min(START_SIZE, usualSize()) - h.n)
    end
    h.x, h.y = place[1], place[2]
    data.list[#data.list + 1] = h
    log("of %d sets out %s", h.n, describe(h))
end

-- A horde that is far from everybody: its zombies stay in the corridor or hall where it is
local function breakUp(h)
    local room = getWorld():getMetaGrid():getRoomAt(h.x, h.y, h.z)
    if room then ProjectKhruschTrade(room, 0, 0, h.n) end
    log("of %d is too far from everybody and breaks up", h.n)
    h.left = true
end

local function update(h, now, dt, people, data)
    local r = runtime(h)
    local _, distance = closestPlayer(people, h.x, h.y)
    if not r.near and distance > 3 * RANGE * MODULE then    -- at the edge its goals can be 2 * RANGE away
        if not h.leader then
            breakUp(h)
            return
        end
        moveTo(h, awayFrom(people))
        h.goal, h.way, r.path = nil, nil, nil
        log("with a leader turns up %s", describe(h))
    end
    if r.near and not r.hunt and not loadedAround(h.x, h.y, 10) then
        pack(h, r, people)
        r.near, r.path, r.bar = false, nil, nil
        log("is far away again, %d go on", h.n)
    elseif not r.near and loadedAround(h.x, h.y, 16) then
        r.near, r.path, r.alone = true, nil, nil
        log("comes near, %d", h.n)
    end
    if h.leader and ProjectKhruschDoubles then
        ProjectKhruschDoubles.led(h.leader, h, r.near == true, r.hunt ~= nil, r.member, (r.near and r.count or 0) + h.n)
    end
    listen(h, r, now)
    if not r.near then
        walkFar(h, dt, now, people, data)
        return
    end
    r.beat = not r.beatAt or now >= r.beatAt
    if r.beat then r.beatAt = now + 1 end
    if r.hunt then
        hunt(h, r, now, people)
    else
        walkNear(h, r, now, dt, people, data)
    end
    -- Killed or scattered
    r.most = math.max(r.most or 0, r.count + h.n)
    if r.count + h.n > 0 or r.most < 5 or h.leader then
        r.alone = nil
    else
        r.alone = r.alone or now
        if now - r.alone > 30 then
            log("is gone")
            h.gone = true
        end
    end
end

local lastRun, lastClock = 0, nil

local function run()
    local ms = getTimestampMs()
    if ms - lastRun < 500 then return end
    lastRun = ms
    if not block then
        block = readBlock()
    end
    if block.size < 2 or block.floors < 1 then return end
    local data, people = saved(), players()
    if #people == 0 then return end
    local now = clock()
    local dt = math.max(0, math.min(600, now - (lastClock or now)))
    lastClock = now
    local hours = getGameTime():getWorldAgeHours()
    data.next = data.next or hours + option("HordeStart", FIRST)
    if #data.list < option("Hordes", HORDES) and hours >= data.next then
        setOut(data, people)
        data.next = hours + 1
    end
    for k = #data.list, 1, -1 do
        local h = data.list[k]
        update(h, now, dt, people, data)
        if h.gone or h.left then
            table.remove(data.list, k)
            state[h] = nil
            data.next = h.gone and hours + AFTER or math.min(data.next, hours + 1)
        end
    end
end

local function tick()
    local ok, err = pcall(run)
    if not ok then
        Events.OnTick.Remove(tick)
        print("ProjectKhrusch: hordes stopped: " .. tostring(err))
    end
end

local function start()
    if string.find(tostring(getWorld():getMap()), "ProjectKhrusch", 1, true) then
        Events.OnTick.Remove(tick)
        Events.OnTick.Add(tick)
    end
end

Events.OnWorldSound.Add(heard)
Events.EveryOneMinute.Add(function()
    if block and block.size > 1 then
        local ok, err = pcall(breakGates, saved())
        if not ok then print("ProjectKhrusch: breaking gates failed: " .. tostring(err)) end
    end
end)
if isServer() then Events.OnServerStarted.Add(start) else Events.OnGameStart.Add(start) end

-- ---------------------------------------------------------------------------------------
-- Leaders that everybody can see (ProjectKhrusch_Doubles.lua)
-- ---------------------------------------------------------------------------------------
ProjectKhruschHordes = {}

-- The nearest horde that has no leader and that nobody is near to, as its place on the list
local function leaderless(x, y)
    local best, nearest
    for k, h in ipairs(saved().list) do
        local d = x and (h.x - x) ^ 2 + (h.y - y) ^ 2 or 0
        if not h.leader and not runtime(h).near and (not best or d < nearest) then best, nearest = k, d end
    end
    return best
end

function ProjectKhruschHordes.waits() return leaderless() ~= nil end

-- Number id leads one from now on: the one that it has, the nearest one without a leader, or a new one. It goes to a
-- square first, if there is one. prey: a player that it goes after at once
function ProjectKhruschHordes.lead(id, x, y, z, prey)
    block = block or readBlock()
    local list, h = saved().list, nil
    for _, other in ipairs(list) do if other.leader == id then h = other end end
    if not h then
        local k = leaderless(x, y)
        h = k and list[k] or { x = x or 0, y = y or 0, z = z or 0, n = 0 }
        if not k then list[#list + 1] = h end
        h.leader = id
    end
    if x then
        local r = runtime(h)
        r.member, r.count, r.hunt, r.near, r.restTill = {}, 0, nil, nil, nil
        settle(h, x, y, z)
        if h.n < START_SIZE then trade(h, 1, START_SIZE - h.n) end
        if prey then
            h.n = math.max(h.n, START_SIZE)
            r.hunt = { x = math.floor(prey:getX()), y = math.floor(prey:getY()), z = math.floor(prey:getZ()), seen = clock() }
            h.goal = {}
            h.goal.i, h.goal.j = locate(prey:getX(), prey:getY())
            h.goal.z = math.max(0, math.min(block.floors - 1, r.hunt.z))
        end
    end
    log("%d has a leader, %s", id, describe(h))
end

-- Something loud that goes on and on, such as a power plant (ProjectKhrusch_Power.lua): hordes this close go there, if they
-- don't have something better to do
function ProjectKhruschHordes.hear(x, y, z, radius) heard(x, y, z, radius) end

-- It has none any more
function ProjectKhruschHordes.dismiss(id)
    for _, h in ipairs(saved().list) do if h.leader == id then h.leader = nil end end
end

-- To try it: brings the first horde to the corridor nearest to a square, with at least so many
-- followers, or sends one out there. Without a square it only says where the hordes are
function ProjectKhruschHorde(x, y, z, size)
    block = block or readBlock()
    local data = saved()
    if x then
        local h = data.list[1]
        if not h then
            h = { x = x, y = y, z = z, n = 0 }
            data.list[1] = h
        end
        local r = runtime(h)
        r.member, r.count, r.hunt, r.near, r.alone, r.restTill, r.most = {}, 0, nil, nil, nil, nil, nil
        settle(h, x, y, z or 0)
        h.n = math.max(h.n, size or 15)
    end
    for _, h in ipairs(data.list) do
        log("%s", describe(h))
    end
    return #data.list
end
