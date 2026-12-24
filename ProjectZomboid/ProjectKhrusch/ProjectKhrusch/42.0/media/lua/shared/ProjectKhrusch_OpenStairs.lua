-- ProjectKhrusch: which staircases lead out.
--
-- The stairs of the block go in circles (client/ProjectKhrusch_Stairs.lua). But every day some staircases
-- let people down to the ground floor, and some let them out on the roof. This picks them by chance, the
-- same ones for everybody, until midnight. The boards in civil defense centers and housing offices list the
-- ones nearby. The others let somebody out now and then too: there every try has the same small chance.

local OPEN = 20                         -- percent of the staircases, each way; a sandbox option too
local LUCK = 5                          -- percent of the tries on the others; a sandbox option too
local DATA = "ProjectKhrusch_Stairs"

ProjectKhruschStairs = {}

local function option(name, default)
    local page = SandboxVars and SandboxVars.ProjectKhrusch
    return page and tonumber(page[name]) or default
end

-- Days change at midnight
local function today()
    local time = getGameTime()
    return math.floor((time:getWorldAgeHours() - time:getTimeOfDay()) / 24 + 1.5)
end

-- 0 to 99, always the same for the same numbers
local function dice(...)
    local h = 1
    for _, n in ipairs({ ... }) do
        for _ = 1, 3 do
            h = (h * h + 40503 * n + 7919) % 67108859
        end
    end
    return h % 100
end

-- Does the staircase of crossing (i, j), counted from the north-west corner, lead out today? way: "down" to
-- the ground floor or "up" to the roof. In other worlds, stairs are what they always were
function ProjectKhruschStairs.open(i, j, way)
    local data = ModData.get(DATA)
    if not data or not data.seed then
        return true
    end
    return dice(data.seed, today(), i, j, way == "down" and 1 or 2) < option("OpenStairs", OPEN)
end

-- Does a staircase that goes in circles let somebody out this time?
function ProjectKhruschStairs.luck()
    return ZombRand(100) < option("StairsLuck", LUCK)
end

local function start()
    if isClient() then
        ModData.request(DATA)
    elseif string.find(tostring(getWorld():getMap()), "ProjectKhrusch", 1, true) then
        local data = ModData.getOrCreate(DATA)
        data.seed = data.seed or ZombRand(1000000)
    end
end

if isClient() then
    Events.OnReceiveGlobalModData.Add(function(name, data)
        if name == DATA and data then
            ModData.add(DATA, data)
        end
    end)
end
if isServer() then Events.OnServerStarted.Add(start) else Events.OnGameStart.Add(start) end
