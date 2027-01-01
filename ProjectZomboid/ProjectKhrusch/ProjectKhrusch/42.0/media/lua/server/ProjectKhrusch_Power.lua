-- ProjectKhrusch: the power plants (Tools/khrusch_power.py) can run again, and give power to parts of the block.
--
-- Three things are broken in each, and each brings it one step further:
--   - The belt of the feed pump. With a new one there is water in the boilers, and one can light them.
--   - The coupling of the turbine. With a new one it turns, and the plant itself has power.
--   - The relay of the control board. With a new one, the board switches power on for stair halls around the plant, each
--     with its two wings and its yard (client/ProjectKhrusch_Board.lua).
-- What somebody does there with his hands is in client/ProjectKhrusch_Plant.lua.
--
-- What it does:
--   - Lights, fridges, stoves and televisions work. The game notes in every piece of 8 x 8 squares which generators reach
--     it. So this notes places in the middle of the pieces that have power, and needs no generators there.
--   - Corridors light up once when they get power, and so do the halls of the plant.
--   - Rooms are warm in the winter (client/ProjectKhrusch_Air.lua).
--   - It gets calm there, as where people live.
--   - The turbine is loud. Zombies in the plant come to it, and hordes for some courtyards around.
-- The boilers burn more with every stair hall. What is in them is counted in hours for one.
--
-- Single player only, like the endless block.

if isServer() or isClient() or not ProjectKhruschPlan then return end

local Plan, Box = ProjectKhruschPlan, ProjectKhruschBox
local M, C, PIECES, HALL = 64, 8, 8, 15 -- squares of a part of the block and of a piece, pieces of a part, its stair hall
local floor, max, min = math.floor, math.max, math.min

ProjectKhruschPower = {}
local Power = ProjectKhruschPower
Power.MOST = 6                          -- stair halls that one plant has enough for
Power.REACH = 6                         -- and how far away they can be, in courtyards
Power.FULL = 240                        -- what the boilers hold
Power.SHOVEL = 10                       -- what one goes in with a shovel, all in hours for one stair hall
local COAL = 1500                       -- what lies about in a plant at first
local IDLE = 0.5                        -- what it burns with nothing switched on
local CALMS = 48                        -- hours with power until a place is as calm as can be
local HEARD, HOURLY = 400, 0.1          -- squares: how far away hordes hear the turbine, and the chance that they do, by the hour
local NEAR, LOUD = 45, 10               -- squares: zombies this close come to it; minutes from one time to the next
local DATA = "ProjectKhrusch_Plants"
local LIT = "KhruschLamps"              -- on the first square of a piece: since when it has had power, once its lamps are on
local AROUND = 13                       -- pieces around a player that can be loaded
local TOP = 9                           -- levels

local all = {}                          -- plant -> what it is like, in the world's mod data
local supplied = {}                     -- part of the block with power -> since when
local nextLook = 0                      -- when to go over those that are loaded again
local ours = false

local function hours() return getGameTime():getWorldAgeHours() end

-- ---------------------------------------------------------------------------------------
-- Where
-- ---------------------------------------------------------------------------------------
-- A plant is as big as two by two parts of the block, and always the same way round
local corner = {}                       -- brick -> how many parts it is from the north-west one of its plant
for _, sort in ipairs(Box.big) do
    for _, from in ipairs(sort.kind == "plant" and sort.bricks or {}) do
        for dy = 0, 1 do
            for dx = 0, 1 do corner[from + dy * Box.n + dx] = { dx, dy } end
        end
    end
end

-- The plant that a part of the block belongs to, by its north-west part
function Power.plantOf(mx, my)
    local bx, by = Plan.brick(mx, my)
    local at = corner[by * Box.n + bx]
    if at then return mx - at[1], my - at[2] end
end

function Power.isOurs() return ours end         -- is this our map?

-- The same for a square: the name of the plant, and the square as Tools/khrusch_power.py counts them; or nil
function Power.at(x, y)
    local mx, my = Power.plantOf(floor(x / M), floor(y / M))
    if mx then return mx .. "/" .. my, x - mx * M - HALL, y - my * M - HALL end
end

local function numbers(key)
    local mx, my = string.match(key, "^(%-?%d+)/(%-?%d+)$")
    return tonumber(mx), tonumber(my)
end
Power.numbers = numbers

-- And the other way round
function Power.square(key, x, y)
    local mx, my = numbers(key)
    return mx * M + HALL + x, my * M + HALL + y
end

-- ---------------------------------------------------------------------------------------
-- What a plant is like: { belt, coupling, relay = fitted, fuel, coal, lit, on = { part -> since when }, at = last look }
-- ---------------------------------------------------------------------------------------
function Power.get(key)
    all[key] = all[key] or { fuel = 0, coal = COAL, on = {}, at = hours(), left = {} }
    return all[key]
end

function Power.peek(key) return all[key] end      -- or nil, if nobody has done anything there

function Power.turns(it) return it.belt and it.coupling and it.lit and it.fuel > 0 or false end
function Power.works(it) return it.relay and Power.turns(it) or false end

function Power.count(it)
    local n = 0
    for _ in pairs(it.on) do n = n + 1 end
    return n
end

-- What it burns in an hour, and how long that goes on
local function burns(it) return Power.works(it) and max(IDLE, Power.count(it)) or IDLE end
function Power.lasts(it) return it.fuel / burns(it) end

-- ---------------------------------------------------------------------------------------
-- Power
-- ---------------------------------------------------------------------------------------
-- Places in a piece from where a generator would reach all of it. How far one reaches is a sandbox setting. It reaches its
-- own floor and some below, but none above
local spots
local function places()
    local vars = SandboxVars or {}
    local reach, down = tonumber(vars.GeneratorTileRange) or 20, tonumber(vars.GeneratorVerticalPowerRange) or 3
    local step = max(2, min(C, floor(reach * 1.4)))
    spots = {}
    for z = down, TOP + down, down + 1 do
        for u = floor(step / 2), C - 1 + floor(step / 2), step do
            for v = floor(step / 2), C - 1 + floor(step / 2), step do
                spots[#spots + 1] = { min(C - 1, u), min(C - 1, v), z }
            end
        end
    end
end

local LIGHTS = { hall = true, hallway = true, stairwell = true, metalfabrication = true, controlroom = true,
    electronicsstorage = true }

-- Switches the lamps of corridors, stair halls and the plant on in a piece. Returns true if they all are on already. All
-- switches of a room go together. So when the next piece with a bit of it is loaded, they are off again, and it takes
-- another time
local dark = {}                         -- pieces where that is still to be done
local function lightUp(px, py)
    local done = true
    for z = 0, Box.floors - 1 do
        for k = 0, C * C - 1 do
            local sq = getCell():getGridSquare(px * C + k % C, py * C + floor(k / C), z)
            local room = sq and sq:getRoom()
            for i = 0, room and LIGHTS[room:getRoomDef():getName()] and sq:getObjects():size() - 1 or -1 do
                local o = sq:getObjects():get(i)
                if instanceof(o, "IsoLightSwitch") and not o:isActivated() and o:canSwitchLight() then
                    ProjectKhruschLamps.on(o)
                    done = false
                end
            end
        end
    end
    return done
end

-- Power for a piece that is loaded, or none. Returns its first square
local function wire(px, py)
    local first = getCell():getGridSquare(px * C, py * C, 0)
    local chunk = first and first:getChunk()
    if not chunk then return nil end
    local since = supplied[floor(px / PIECES) .. "/" .. floor(py / PIECES)]
    for _, at in ipairs(spots) do
        local x, y, z = px * C + at[1], py * C + at[2], at[3]
        if since then
            chunk:addGeneratorPos(x, y, z)
        else
            local sq = getCell():getGridSquare(x, y, z)
            if not (sq and sq:getGenerator()) then chunk:removeGeneratorPos(x, y, z) end
        end
    end
    return first
end

local function players(f)
    for n = 0, getNumActivePlayers() - 1 do
        local p = getSpecificPlayer(n)
        if p then f(floor(p:getX()), floor(p:getY())) end
    end
end

local function wireAll()
    players(function(x, y)
        for px = floor(x / C) - AROUND, floor(x / C) + AROUND do
            for py = floor(y / C) - AROUND, floor(y / C) + AROUND do wire(px, py) end
        end
    end)
end

-- Only the parts that have power. When the game loads a piece, it goes through the ones beside it as well, and drops places
-- without a generator on their square. So this has to be done again and again
local function wireAgain()
    dark = {}
    players(function(x, y)
        for mx = floor(x / M) - 2, floor(x / M) + 2 do
            for my = floor(y / M) - 2, floor(y / M) + 2 do
                local since = supplied[mx .. "/" .. my]
                for k = 0, since and PIECES * PIECES - 1 or -1 do
                    local px, py = mx * PIECES + k % PIECES, my * PIECES + floor(k / PIECES)
                    local first = wire(px, py)
                    if first and first:getModData()[LIT] ~= since then dark[#dark + 1] = { px, py } end
                end
            end
        end
    end)
end

-- Which parts have power. Call this after every change
function Power.refresh()
    supplied = {}
    for key, it in pairs(all) do
        if Power.turns(it) then
            local mx, my = numbers(key)
            for dx = 0, 1 do
                for dy = 0, 1 do supplied[mx + dx .. "/" .. my + dy] = it.since or 0 end
            end
            for hall, since in pairs(it.relay and it.on or {}) do supplied[hall] = supplied[hall] or since end
        end
    end
    wireAll()
    nextLook = 0
end

-- Does a part of the block have power from a plant?
function Power.has(mx, my) return supplied[mx .. "/" .. my] ~= nil end

-- ---------------------------------------------------------------------------------------
-- What people do
-- ---------------------------------------------------------------------------------------
-- part: "belt", "coupling" or "relay"
function Power.fit(key, part)
    Power.get(key)[part] = true
    Power.refresh()
end

function Power.feed(key, amount)
    local it = Power.get(key)
    it.fuel = min(Power.FULL, it.fuel + amount)
end

-- Is there room for a shovelful, and coal?
function Power.canShovel(it) return it.coal > 0 and it.fuel <= Power.FULL - Power.SHOVEL / 2 end
function Power.shovel(key)
    local it = Power.get(key)
    local amount = min(it.coal, Power.SHOVEL)
    it.coal = it.coal - amount
    Power.feed(key, amount)
end

function Power.light(key, yes)
    local it = Power.get(key)
    it.lit, it.at = yes, hours()
    if yes then it.since = hours() end
    Power.refresh()
end

-- Switches a stair hall on or off. Returns false if it can't
function Power.switch(key, mx, my)
    local it, hall = Power.get(key), mx .. "/" .. my
    if not Power.works(it) then return false end
    if it.on[hall] then
        it.on[hall] = nil
    elseif Power.count(it) < Power.MOST then
        it.on[hall] = hours()
    else
        return false
    end
    Power.refresh()
    return true
end

-- ---------------------------------------------------------------------------------------
-- As time goes by
-- ---------------------------------------------------------------------------------------
-- What the last shift left where they tried to repair it: a shovel in the coal, a wrench beside the turbine, and a
-- screwdriver on the desk beside the relays
local LEFT = { { "Base.Shovel", 12, 15, 0 }, { "Base.Wrench", 17, 30, 1 }, { "Base.Screwdriver", 30, 24, 1 } }
local function leaveTools(key, it)
    it.left = it.left or {}
    for k, tool in ipairs(LEFT) do
        if not it.left[k] then
            local x, y = Power.square(key, tool[2], tool[3])
            local sq = getCell():getGridSquare(x, y, tool[4])
            if sq then
                sq:AddWorldInventoryItem(tool[1], 0.4, 0.5, 0)
                it.left[k] = true
            end
        end
    end
end

local nextNoise = 0
local function noise(key, gone)
    local x, y = Power.square(key, 17, 30)
    if getCell():getGridSquare(x, y, 1) and hours() >= nextNoise then
        nextNoise = hours() + LOUD / 60
        addSound(nil, x, y, 1, NEAR, NEAR)
    end
    if ZombRandFloat(0, 1) < HOURLY * gone and ProjectKhruschHordes and ProjectKhruschHordes.hear then
        ProjectKhruschHordes.hear(x, y, 1, ZombRand(NEAR, HEARD))
    end
end

local function everyMinute()
    local now, out = hours(), false
    for key, it in pairs(all) do
        local gone = max(0, now - it.at)
        it.at = now
        if it.lit then
            local turns = Power.turns(it)
            it.fuel = max(0, it.fuel - gone * burns(it))
            if turns then
                noise(key, gone)
                for hall in pairs(it.relay and it.on or {}) do
                    local mx, my = numbers(hall)
                    Plan.soothe(mx, my, gone / CALMS, 1)
                end
            end
            if it.fuel <= 0 then it.lit, out = false, true end
        end
    end
    if out then Power.refresh() end
    players(function(x, y)
        local key = Power.at(x, y)
        if key then leaveTools(key, Power.get(key)) end
    end)
end

-- For the test window: the plant nearest to a part of the block runs, and that part has power if it is in reach
function Power.ready(mx, my)
    for far = 0, 40 do
        for x = mx - far, mx + far do
            for y = my - far, my + far do
                if max(math.abs(x - mx), math.abs(y - my)) == far then
                    local ox, oy = Power.plantOf(x, y)
                    if ox then
                        local key = ox .. "/" .. oy
                        local it = Power.get(key)
                        it.belt, it.coupling, it.relay, it.lit, it.fuel = true, true, true, true, Power.FULL
                        it.since, it.at = it.since or hours(), hours()
                        if Power.inReach(key, mx, my) and not Power.plantOf(mx, my) then it.on[mx .. "/" .. my] = hours() end
                        Power.refresh()
                        return ox, oy
                    end
                end
            end
        end
    end
end

-- Can a plant switch this part on?
function Power.inReach(key, mx, my)
    local ox, oy = numbers(key)
    return mx >= ox - Power.REACH and mx <= ox + 1 + Power.REACH and my >= oy - Power.REACH and my <= oy + 1 + Power.REACH
end

-- ---------------------------------------------------------------------------------------
local function guarded(f)
    return function(...)
        if not ours then return end
        local ok, err = pcall(f, ...)
        if not ok then
            ours = false
            print("ProjectKhrusch: no power plants: " .. tostring(err))
        end
    end
end

local fresh = {}                        -- pieces that have just been loaded
local SOON, LATER = 300, 3000           -- milliseconds until it goes over those with power: after that, and otherwise
local AT_ONCE = 3                       -- pieces that light up in a frame
Events.OnInitGlobalModData.Add(function()
    all, supplied, fresh, dark, ours = ModData.getOrCreate(DATA), {}, {}, {}, false
    nextNoise, nextLook = 0, 0
    places()
end)
Events.OnLoadedMapZones.Add(function() ours = string.find(tostring(getWorld():getMap()), "ProjectKhrusch", 1, true) ~= nil end)
Events.OnGameStart.Add(guarded(Power.refresh))
Events.EveryOneMinute.Add(guarded(everyMinute))
Events.LoadChunk.Add(guarded(function(chunk)
    local sq = chunk:getGridSquare(0, 0, 0)
    if sq then fresh[#fresh + 1] = { floor(sq:getX() / C), floor(sq:getY() / C) } end
end))
Events.OnTick.Add(guarded(function()
    local now = getTimestampMs()
    if #fresh > 0 then
        local list = fresh
        fresh, nextLook = {}, min(nextLook, now + SOON)
        for _, at in ipairs(list) do wire(at[1], at[2]) end
    elseif now >= nextLook then
        nextLook = now + LATER
        wireAgain()
    else
        for _ = 1, min(AT_ONCE, #dark) do
            local at = table.remove(dark)
            local first, since = getCell():getGridSquare(at[1] * C, at[2] * C, 0), supplied[floor(at[1] / PIECES) .. "/" .. floor(at[2] / PIECES)]
            if first and since and lightUp(at[1], at[2]) then first:getModData()[LIT] = since end
        end
    end
end))
