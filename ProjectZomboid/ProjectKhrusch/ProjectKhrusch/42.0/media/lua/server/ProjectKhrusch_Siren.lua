-- ProjectKhrusch: the block's alarm is an air-raid siren.
--
-- The game's own alarms ring in a building when somebody breaks in. In the block those are off
-- (ProjectKhrusch_IndoorZombies.lua). Instead it is divided into sections: a courtyard with the wings
-- north and west of it. Some sections have an alarm. The first time somebody walks into one of those,
-- a siren howls on the roof and draws zombies for as long as it sounds.

local SOUND = "KhruschSiren"
local ROOF = 6                              -- the level the siren stands on

local function howl(x, y)
    getWorld():getFreeEmitter(x + 0.5, y + 0.5, ROOF):playSound(SOUND)
end

if isClient() then
    Events.OnServerCommand.Add(function(module, command, args)
        if module == "ProjectKhrusch" and command == "Siren" then
            howl(args.x, args.y)
        end
    end)
    return
end

local START, SECTION = ProjectKhruschOrigin or 64, 64               -- squares: where the block begins, a section's length
-- One section in this many has an alarm, by the sandbox setting for house alarms (Never first)
local ODDS = { false, 40, 20, 10, 6, 3 }
local FRESH = 0.1                           -- hours: a new character doesn't start with an alarm
local LASTS = 45                            -- seconds of howling
local RADIUS = 100                          -- squares from which zombies come
local ROOMS = { khruschhall = true, khruschroom = true, kitchen = true, stairwell = true,
    hall = true, hallway = true, lobby = true, metalfabrication = true }
local DATA = "ProjectKhrusch_Siren"

local ringing                               -- { x, y, z, ends } while a siren sounds

local function players()
    local list = {}
    if isServer() then
        local online = getOnlinePlayers()
        for i = 0, online:size() - 1 do
            list[#list + 1] = online:get(i)
        end
    else
        for i = 0, getNumActivePlayers() - 1 do
            list[#list + 1] = getSpecificPlayer(i)
        end
    end
    return list
end

-- Sounds the siren on the roof above a square
local function sound(x, y, z)
    print("ProjectKhrusch: the siren sounds at " .. x .. ", " .. y)
    ringing = { x = x, y = y, z = z, ends = getTimestampMs() + LASTS * 1000 }
    if isServer() then
        sendServerCommand("ProjectKhrusch", "Siren", { x = x, y = y })
    else
        howl(x, y)
    end
end

-- Has this player just walked into a section with an alarm?
local function check(player)
    local sq = player:getCurrentSquare()
    local room = sq and sq:getRoom()
    if not room or not ROOMS[room:getRoomDef():getName()] then
        return
    end
    local x, y = sq:getX(), sq:getY()
    local key = math.floor((x - START) / SECTION) .. "/" .. math.floor((y - START) / SECTION)
    local data = ModData.getOrCreate(DATA)
    data.seen = data.seen or {}
    if data.seen[key] then
        return
    end
    data.seen[key] = true
    local odds = ODDS[SandboxVars.Alarm or 4]
    if odds and player:getHoursSurvived() > FRESH and ZombRand(odds) == 0 then
        sound(x, y, sq:getZ())
    end
end

local function everyMinute()
    if ringing then
        if getTimestampMs() < ringing.ends then
            addSound(nil, ringing.x, ringing.y, ringing.z, RADIUS, RADIUS)
        else
            ringing = nil
        end
        return
    end
    if not string.find(tostring(getWorld():getMap()), "ProjectKhrusch", 1, true) then
        return
    end
    for _, player in ipairs(players()) do
        if not ringing and not player:isDead() then
            check(player)
        end
    end
end

Events.EveryOneMinute.Add(everyMinute)

ProjectKhruschSiren = sound                 -- to try it: ProjectKhruschSiren(x, y, z)
