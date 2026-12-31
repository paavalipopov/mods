-- ProjectKhrusch: steel bars on the doors between corridors and stair halls.
--
-- A bar lies across a door on one of its sides. From there one lifts it by hand. From the other side the door stays
-- shut, and one has to find another way or break it. Whoever has shut such a door behind him can bar it.
--
--   - The game has doors that open from one side only just for houses: from inside, a locked one opens without a key.
--     In the block everybody is inside. So a barred door gets its lock from here, when somebody comes up to it: locked
--     for him on one side, not on the other (come). The key and the click that open doors work as anywhere else, and
--     once the door is open, the bar is off.
--   - Zombies don't care about locks, they break every shut door. A bar makes it hold longer.
--   - We only see the side of a door that faces south or east. With a bar on it, the door has another picture. A bar
--     on the side that turns away from us is a thing of its own on the square behind. The game draws a door nearly
--     transparent for somebody behind it, so there one sees it.
--
-- ProjectKhrusch_Locks.lua says which doors have a bar across when the world begins. Not tried in multiplayer.

require "TimedActions/ISBaseTimedAction"
require "TimedActions/WalkToTimedAction"

local SHEET = "khrusch_doors_01_"               -- Tools/tile_props.py
local PLAIN, BARRED, BEHIND = 16, 32, 36        -- its tiles: the door, the same with a bar across, and a bar on the
                                                -- square behind; one for doors in west walls, one for north walls
local HOLDS = 1000                              -- how much more a door takes with a bar, half as much again
local NOISE = 6                                 -- squares: how far one hears it
local SEEN = 4                                  -- squares: from here on somebody behind a door may see its bar

local function tileOf(object)
    local name = object:getSprite() and object:getSprite():getName() or ""
    return string.sub(name, 1, #SHEET) == SHEET and tonumber(string.sub(name, #SHEET + 1)) or nil
end

local function isGate(object)
    local tile = instanceof(object, "IsoDoor") and tileOf(object)
    return tile and (tile >= PLAIN and tile < PLAIN + 4 or tile >= BARRED and tile < BARRED + 4) or false
end

-- The two sides of a door are "Near", the square it belongs to, south or east of it, and "Far", the one behind it
local function squareOn(door, side)
    local sq, north = door:getSquare(), door:getNorth()
    if side == "Near" then return sq end
    return getCell():getGridSquare(sq:getX() - (north and 0 or 1), sq:getY() - (north and 1 or 0), sq:getZ())
end

local function hasBar(door, side) return door:getModData()["KhruschBar" .. side] == true end
local function other(side) return side == "Near" and "Far" or "Near" end

local function lyingOn(sq)
    for i = sq:getObjects():size() - 1, 0, -1 do
        local tile = tileOf(sq:getObjects():get(i))
        if tile == BEHIND or tile == BEHIND + 1 then return sq:getObjects():get(i) end
    end
end

-- Makes a door look as it is
local function show(door)
    local k = door:getNorth() and 1 or 0
    if not door:IsOpen() then
        local tile = (hasBar(door, "Near") and BARRED or PLAIN) + k
        if tileOf(door) ~= tile then door:setSpriteFromName(SHEET .. tile) end
    end
    local sq = squareOn(door, "Far")
    local there = sq and lyingOn(sq)
    if sq and hasBar(door, "Far") and not there then
        sq:AddTileObject(IsoObject.new(getCell(), sq, SHEET .. BEHIND + k))
    elseif there and not hasBar(door, "Far") then
        sq:transmitRemoveItemFromSquare(there)
    end
end

-- Lays the bar across on one side of a door, or takes it away. Without a side: on both
local function set(door, side, across)
    if not side then
        set(door, "Near", across)
        set(door, "Far", across)
        return
    end
    if hasBar(door, side) ~= across then
        door:getModData()["KhruschBar" .. side] = across or nil
        door:setHealth(math.max(1, door:getHealth() + (across and HOLDS or -HOLDS)))
    end
    show(door)
end

ProjectKhruschBars = { set = set }

-- ---------------------------------------------------------------------------------------
-- Somebody at a door
-- ---------------------------------------------------------------------------------------
local last, at = {}, {}         -- player number -> the square he was on, and the barred doors next to it: { door, side }

-- The gates around a square, and which of their sides it is on
local AROUND = { { 0, -1, "Near" }, { -1, 0, "Near" }, { 0, 1, "Far" }, { 1, 0, "Far" } }
local function gatesAt(sq)
    local found = {}
    for _, to in ipairs(AROUND) do
        local next = getCell():getGridSquare(sq:getX() + to[1], sq:getY() + to[2], sq:getZ())
        local door = next and sq:getDoorTo(next)
        if door and isGate(door) then found[#found + 1] = { door, to[3] } end
    end
    return found
end

local function clang(door, sound)
    local sq = door:getSquare()
    sq:playSound(sound)
    addSound(nil, sq:getX(), sq:getY(), sq:getZ(), NOISE, NOISE)
end

local function come(player, n, sq)
    last[n], at[n] = sq, {}
    for _, to in ipairs(AROUND) do              -- those a few steps away only have to look right
        for far = 2, SEEN do
            local next = getCell():getGridSquare(sq:getX() + to[1] * far, sq:getY() + to[2] * far, sq:getZ())
            for _, it in ipairs(next and gatesAt(next) or {}) do
                if hasBar(it[1], "Near") or hasBar(it[1], "Far") then show(it[1]) end
            end
        end
    end
    for _, it in ipairs(gatesAt(sq)) do
        local door, side = it[1], it[2]
        if hasBar(door, side) or hasBar(door, other(side)) then
            show(door)
            door:setLocked(hasBar(door, other(side)))
            door:setLockedByKey(hasBar(door, other(side)))
            at[n][#at[n] + 1] = it
        end
    end
end

local function onTick()
    for n = 0, getNumActivePlayers() - 1 do
        local player = getSpecificPlayer(n)
        local sq = player and not player:isDead() and player:getCurrentSquare()
        if sq then
            if sq ~= last[n] then come(player, n, sq) end
            for i = #at[n], 1, -1 do
                local door = at[n][i][1]
                if door:IsOpen() then
                    set(door, nil, false)
                    clang(door, "PrisonMetalDoorUnlock")
                    table.remove(at[n], i)
                end
            end
        end
    end
end

-- He tries a door that has its bar on the other side: the game only rattles it
local told = {}
local function tell(player, door)
    local n = player:getPlayerNum()
    for _, it in ipairs(at[n] or {}) do
        local shut = it[1]
        if hasBar(shut, other(it[2])) and (door == shut or not door and player:isFacingObject(shut, 0.6))
                and getTimestampMs() > (told[n] or 0) + 2500 then
            told[n] = getTimestampMs()
            player:setHaloNote(getText("IGUI_KhruschBarred"))
        end
    end
end

local function onKey(key)
    local player = getSpecificPlayer(0)
    if player and not player:isDead() and getCore():isKey("Interact", key) then tell(player) end
end

-- ---------------------------------------------------------------------------------------
-- By hand
-- ---------------------------------------------------------------------------------------
ISKhruschBar = ISBaseTimedAction:derive("ISKhruschBar")

function ISKhruschBar:isValid()
    return self.door:getObjectIndex() ~= -1 and not self.door:IsOpen() and hasBar(self.door, self.side) ~= self.across
end

function ISKhruschBar:waitToStart()
    self.character:faceThisObject(self.door)
    return self.character:shouldBeTurning()
end

function ISKhruschBar:update() self.character:faceThisObject(self.door) end

function ISKhruschBar:start()
    self:setActionAnim("Loot")
    self.character:SetVariable("LootPosition", "Mid")
end

function ISKhruschBar:complete()
    set(self.door, self.side, self.across)
    clang(self.door, self.across and "PrisonMetalDoorLock" or "PrisonMetalDoorUnlock")
    last[self.character:getPlayerNum()] = nil           -- what the lock is for him has changed
    return true
end

function ISKhruschBar:getDuration() return self.character:isTimedActionInstant() and 1 or 45 end

function ISKhruschBar:new(character, door, side, across)
    local o = ISBaseTimedAction.new(self, character)
    o.door, o.side, o.across = door, side, across
    o.maxTime = o:getDuration()
    return o
end

local function go(player, door, side, across)
    local sq = squareOn(door, side)
    ISTimedActionQueue.clear(player)
    if player:getCurrentSquare() ~= sq then ISTimedActionQueue.add(ISWalkToTimedAction:new(player, sq)) end
    ISTimedActionQueue.add(ISKhruschBar:new(player, door, side, across))
end

local function sideOf(door, player)
    local sq = door:getSquare()
    local before = door:getNorth() and player:getY() >= sq:getY() or not door:getNorth() and player:getX() >= sq:getX()
    return before and "Near" or "Far"
end

local function onMenu(n, context, objects, test)
    local player = getSpecificPlayer(n)
    if not player or player:getVehicle() then return end
    for _, door in ipairs(objects) do
        if isGate(door) and not door:IsOpen() then
            local side = sideOf(door, player)
            local mine, theirs = hasBar(door, side), hasBar(door, other(side))
            if player:DistToSquared(door:getX() + 0.5, door:getY() + 0.5) > 64 or not squareOn(door, side)
                    or not mine and not theirs and door:isLockedByKey() then return end
            if test then return ISWorldObjectContextMenu.setTest() end
            if mine then
                context:addOption(getText("ContextMenu_KhruschUnbar"), player, go, door, side, false)
            else
                context:addOption(getText("ContextMenu_KhruschBar"), player, go, door, side, true)
            end
            if theirs then
                context:addOption(getText("ContextMenu_KhruschBarred"), nil, nil).notAvailable = true
            end
            return
        end
    end
end

-- A door is gone: so is the bar behind it
local function onRemoved(object)
    if not isGate(object) then return end
    local sq = squareOn(object, "Far")
    local bar = sq and lyingOn(sq)
    if bar then sq:transmitRemoveItemFromSquare(bar) end
end

local function guarded(what, f)
    return function(...)
        local ok, err = pcall(f, ...)
        if not ok then print("ProjectKhrusch: " .. what .. " failed: " .. tostring(err)) end
    end
end

local added = false
Events.OnGameStart.Add(function()
    last, at, told = {}, {}, {}
    if added or not string.find(tostring(getWorld():getMap()), "ProjectKhrusch", 1, true) then return end
    added = true
    Events.OnTick.Add(guarded("the bar on a door", onTick))
    Events.OnKeyStartPressed.Add(guarded("a barred door", onKey))
    Events.OnFillWorldObjectContextMenu.Add(guarded("the menu of a door", onMenu))
    Events.OnObjectAboutToBeRemoved.Add(guarded("a door that is gone", onRemoved))
    local complete = ISOpenCloseDoor.complete
    function ISOpenCloseDoor:complete()
        if self.item and not self.item:IsOpen() then pcall(tell, self.character, self.item) end
        return complete(self)
    end
end)
