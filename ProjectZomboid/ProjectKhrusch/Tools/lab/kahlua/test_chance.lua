-- Is the chance in ProjectKhrusch_Plan.lua good enough (DECISIONS.md, 083)? Run it after ProjectKhrusch_Layout.lua and
-- ProjectKhrusch_Plan.lua with RunLua.java. It returns a short report and says "WRONG" where something is off.

local P, B, out = ProjectKhruschPlan, ProjectKhruschBox, {}
local WORLDS = 40
local function check(ok, text) out[#out + 1] = (ok and "ok     " or "WRONG  ") .. text end
local function seed(k) return k * 7331 + 17 end

-- From one place to the next, and from one purpose to another, the numbers must not differ by always the same amount
local function shifts(dx, dy, dc)
    local seen, n = {}, 0
    for i = 1, 500 do
        local x, y, c = 400 + i % 97, 300 + math.floor(i / 7) % 89, i * 31337
        local d = P.chance(x + dx, y + dy, c + dc)(100000) - P.chance(x, y, c)(100000)
        d = math.floor((d + 200000) % 100000 / 100)
        if not seen[d] then seen[d], n = true, n + 1 end
    end
    return n
end
check(shifts(1, 0, 0) > 300 and shifts(0, 1, 0) > 300 and shifts(0, 0, 2) > 300,
    string.format("different steps in 500 tries: to the east %d, to the south %d, for another purpose %d", shifts(1, 0, 0), shifts(0, 1, 0), shifts(0, 0, 2)))

-- Strange places at home: how many, and how many of them have a strange neighbour in the east
for _, it in ipairs({ { 1, 0.128 }, { 28, 0.377 }, { 60, 0.673 } }) do
    DAY = it[1]
    local strange, pairs, n = 0, 0, 0
    for k = 1, WORLDS do
        P.reset(seed(k), {})
        for mx = B.home, B.home + B.n - 2 do
            for my = B.home, B.home + B.n - 1 do
                n = n + 1
                if P.strangeness(mx, my) > 0 then
                    strange = strange + 1
                    if P.strangeness(mx + 1, my) > 0 then pairs = pairs + 1 end
                end
            end
        end
    end
    local share, next = strange / n, pairs / strange
    check(math.abs(share - it[2]) < 0.02, string.format("day %d: %.1f percent of all places are strange", DAY, 100 * share))
    check(math.abs(next - share) < 0.06, string.format("day %d: %.1f percent of their neighbours in the east", DAY, 100 * next))
end

-- On the first day every strange part must turn up now and then
DAY = 1
local steps, found = {}, { 0, 0, 0 }
for step, bricks in ipairs(B.strange) do
    for _, brick in ipairs(bricks) do steps[brick] = step end
end
for k = 1, 5 * WORLDS do
    P.reset(seed(k), {})
    for mx = B.home, B.home + B.n - 1 do
        for my = B.home, B.home + B.n - 1 do
            P.settle(mx, my)
            local bx, by = P.brick(mx, my)
            local brick = by * B.n + bx
            if steps[brick] then
                found[steps[brick]] = found[steps[brick]] + 1
                steps[brick] = nil
            end
        end
    end
end
check(found[1] == #B.strange[1] and found[2] == #B.strange[2], string.format("day 1: %d of %d parts with one strange floor and %d of %d with some turn up",
    found[1], #B.strange[1], found[2], #B.strange[2]))

-- Far out, some of the places are the strangest
DAY = 28
for _, it in ipairs({ { 50, 0.042 }, { 115, 0.12 } }) do
    local strangest, n = 0, 0
    for k = 1, WORLDS do
        P.reset(seed(k), {})
        for mx = B.names.at + it[1] - 2, B.names.at + it[1] + 2 do
            for my = B.home, B.home + B.n - 1 do
                P.settle(mx, my)
                n = n + 1
                if P.strangeness(mx, my) > 1 then strangest = strangest + 1 end
            end
        end
    end
    check(math.abs(strangest / n - it[2]) < 0.02, string.format("%d courtyards out: %.1f percent are among the strangest", it[1], 100 * strangest / n))
end
return table.concat(out, "\n")
