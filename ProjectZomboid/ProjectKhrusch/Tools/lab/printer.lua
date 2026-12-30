-- The printer (decision 035), as a test for a map built with "build_map.py --courts 7": writes 210 pieces of the block into
-- the save at cell (100, 110), with rooms and headers, and goes there. Says how long it took and whether all squares
-- have the right room. Each further run takes a place six cells to the south.
LAB.safe(true)
local say, grid = LAB.say, getWorld():getMetaGrid()
local ms, floor = getTimestampMs, math.floor
local DX, DY = 256 * 100, 256 * (LAB.k or 110)
LAB.k = (LAB.k or 110) + 6
-- the rooms first
local all, src = grid:getBuildings(), {}
for i = 0, all:size() - 1 do
    local b = all:get(i)
    if b:getX() >= 128 and b:getX() < 384 and b:getY() >= 128 and b:getY() < 384 then src[#src + 1] = b end
end
local t, n = ms(), 0
for cx = 100, 102 do for cy = DY / 256, DY / 256 + 2 do grid:getCellOrCreate(cx - grid:getMinX(), cy - grid:getMinY()) end end
local kept = {}
for cx = 0, 2 do for cy = 0, 2 do
    kept[#kept + 1] = { cx, cy, grid:getCellData(cx, cy) }
    grid:setCellData(cx, cy, IsoMetaCell.new(cx, cy))
end end
BuildingRoomsEditor.Reset()
local ed = BuildingRoomsEditor.getInstance()
ed:init(DX + 200, DY + 200)
for _, b in ipairs(src) do
    local d = BuildingDef.new()
    for i = 0, b:getRooms():size() - 1 do
        local r = b:getRooms():get(i)
        local c = RoomDef.new(-1, r:getName())
        c:copyFrom(r)
        c:offset(DX, DY)
        c:setBuilding(d)
        c:CalculateBounds()
        d:getRooms():add(c)
        n = n + 1
    end
    d:CalculateBounds(ArrayList.new())
    ed:copyExistingBuilding(d):setEdited(true)
end
ed:applyChanges(true)
BuildingRoomsEditor.Reset()
for i = 0, all:size() - 1 do
    local d = all:get(i)
    if d:isUserDefined() then
        d:setUserDefined(false)
        d:setAllExplored(true)
        for j = 0, d:getRooms():size() - 1 do d:getRooms():get(j):setExplored(true) end
    end
end
local H = IsoLot.InfoHeaders
local header = H:get("1_1.lotheader")
say("header of 1_1: " .. tostring(header) .. ", " .. H:size() .. " headers")
for cx = 100, 102 do for cy = DY / 256, DY / 256 + 2 do H:put(cx .. "_" .. cy .. ".lotheader", header) end end
say(#src .. " buildings, " .. n .. " rooms in " .. (ms() - t) .. " ms")
-- then the pieces, one per frame. The cells of the box stay off the list
local todo, sum, worst, count = {}, { 0, 0, 0, 0, 0, 0 }, 0, 0
for sx = 18, 32 do for sy = 18, 31 do todo[#todo + 1] = { sx, sy } end end
local old
local function print1(sx, sy)
    local tx, ty = DX / 8 + sx, DY / 8 + sy
    local t = { ms() }
    local c = IsoChunk.new(getCell())
    c:assignLoadID()
    c:setMinMaxLevel(0, 7)
    c:LoadChunk(sx, sy, nil)
    t[2] = ms()
    local q = c:getGridSquare(0, 0, 0)
    q:getModData().khrNew = true
    c:Save(false)
    t[3] = ms()
    local bb = IsoChunk.SafeRead(sx, sy, nil)
    t[4] = ms()
    local d = IsoChunk.new(getCell())
    d:assignLoadID()
    d:LoadFromBuffer(tx, ty, bb)
    t[5] = ms()
    IsoChunk.SafeWrite(tx, ty, bb)
    t[6] = ms()
    if old then IsoChunk.SafeRead(old[1], old[2], nil) end
    t[7] = ms()
    if count % 30 == 0 then old = { sx, sy } end
    for i = 1, 6 do sum[i] = sum[i] + t[i + 1] - t[i] end
    worst, count = math.max(worst, t[6] - t[1]), count + 1
end
local failed
LAB.eachTick = function()
    local p = table.remove(todo)
    if p then
        local ok, e = pcall(print1, p[1], p[2])
        if not ok and not failed then failed = true say("piece " .. p[1] .. "," .. p[2] .. ": " .. tostring(e):sub(1, 400)) end
        return
    end
    LAB.eachTick = nil
    for _, c in ipairs(kept) do grid:setCellData(c[1], c[2], c[3]) end
    say(string.format("%d pieces: read %.1f, save %.1f, read back %.1f, load at the new place %.1f, write %.1f, read an old file %.1f ms each, worst %d; there: %s", count, sum[1] / count, sum[2] / count, sum[3] / count, sum[4] / count, sum[5] / count, sum[6] / count, worst,
        tostring(IsoChunk.FileExists(DX / 8 + 25, DY / 8 + 24))))
    LAB.go(DX + 200, DY + 199, 3)
    LAB.after(8000, function()
        LAB.where()
        local sq0 = getCell():getGridSquare(DX + 200, DY + 192, 0)
        say("mark: " .. tostring(sq0 and sq0:getModData().khrNew) .. ", new chunk: " .. tostring(sq0 and sq0:getChunk():isNewChunk()))
        say(LAB.lights(10) .. " switches turned on")
        local rooms, boxes, empty, unexplored, squares, nor = {}, 0, 0, 0, 0, 0
        for x = 160, 240 do for y = 160, 240 do for z = 0, 6 do
            local q = getCell():getGridSquare(DX + x, DY + y, z)
            if q then
                squares = squares + 1
                local want = grid:getRoomAt(DX + x, DY + y, z)
                if want and (not q:getRoom() or q:getRoom():getName() ~= want:getName()) then nor = nor + 1 end
                for i = 0, q:getObjects():size() - 1 do
                    local o = q:getObjects():get(i)
                    for k = 1, o:getContainerCount() do
                        local c = o:getContainerByIndex(k - 1)
                        boxes = boxes + 1
                        if c:getItems():size() == 0 then empty = empty + 1 end
                        if not c:isExplored() then unexplored = unexplored + 1 end
                    end
                end
            end
        end end end
        say(squares .. " squares, " .. nor .. " with a wrong or no room; " .. boxes .. " containers, " .. empty .. " empty, " .. unexplored .. " not explored; zombies " .. getCell():getZombieList():size())
        LAB.shot("k4")
        LAB.after(1500, function() say("over") end)
    end)
end
