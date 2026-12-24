-- How much memory does the game need as one sees more and more of the block? It may take 3072 MB. Long jumps, 8
-- seconds each; they also show whether the world survives them (see "part" in khrusch_block.py). A world that one
-- leaves for the main menu keeps some memory until the game is closed: start the game anew before this.
LAB.safe(true)
local JUMPS = 24
local function memory(what)
    collectgarbage("collect")
    local used = collectgarbage("count")
    local rooms, bare = getCell():getRoomList(), 0
    for i = 0, rooms:size() - 1 do
        if not rooms:get(i):getBuilding() then bare = bare + 1 end
    end
    LAB.say(string.format("%s: %d MB in use, %d rooms made, %d without a building, %d lamps, %d zombies", what,
        used / 1024, rooms:size(), bare, getCell():getLamppostPositions():size(), getCell():getZombieList():size()))
    return used / 1024
end
local k = 0
local function jump()
    k = k + 1
    if k > JUMPS then LAB.say("over") return end
    local i, j = 3 + (k * 7) % 28, 2 + (k * 11) % 29
    LAB.go(64 + 64 * i + 24, 64 + 64 * j + 7, 1 + k % 5)
    LAB.after(8000, function()
        if memory("jump " .. k .. " to " .. i .. "," .. j) < 2950 then jump() else LAB.say("over: memory is full") end
    end)
end
memory("before")
jump()
