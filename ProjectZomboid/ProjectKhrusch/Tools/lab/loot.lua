-- What do the containers around the character hold, and what do they cost? Each kind of container in each kind of
-- room is filled again and again: how many there are, milliseconds, items and weight for one, and what is in there
-- most often. It leaves other loot behind, so use a world for tests.
local RADIUS, FILLS = 45, 48

LAB.safe(true)
LAB.off = true                          -- without the mod's handler for keys, which would cost time too
local p, groups, order = getPlayer(), {}, {}
local px, py = math.floor(p:getX()), math.floor(p:getY())
for z = 0, 5 do
    for y = py - RADIUS, py + RADIUS do
        for x = px - RADIUS, px + RADIUS do
            local sq = getCell():getGridSquare(x, y, z)
            for i = 0, sq and sq:getObjects():size() - 1 or -1 do
                local o = sq:getObjects():get(i)
                for c = 0, o:getContainerCount() - 1 do
                    local container = o:getContainerByIndex(c)
                    local name = (sq:getRoom() and sq:getRoom():getName() or "-") .. " " .. container:getType()
                    if not groups[name] then
                        groups[name] = { name = name, count = 0 }
                        order[#order + 1] = groups[name]
                    end
                    local g = groups[name]
                    g.count = g.count + 1
                    if #g < 12 then g[#g + 1] = container end
                end
            end
        end
    end
end
table.sort(order, function(a, b) return a.count > b.count end)

local function fill(g)
    local items, weight, ms, kinds, best = 0, 0, 0, {}, {}
    for n = 1, FILLS do
        local container = g[(n - 1) % #g + 1]
        container:removeAllItems()
        -- Some lists may be used only once in a room
        local room = container:getSourceGrid() and container:getSourceGrid():getRoom()
        if room then room:getRoomDef():getProceduralSpawnedContainer():clear() end
        local before = getTimestampMs()
        ItemPicker.fillContainer(container, p)
        ms = ms + getTimestampMs() - before
        weight = weight + container:getContentsWeight()
        local list = container:getItems()
        items = items + list:size()
        for i = 0, list:size() - 1 do
            local kind = list:get(i):getType()
            kinds[kind] = (kinds[kind] or 0) + 1
        end
    end
    for kind, n in pairs(kinds) do best[#best + 1] = { kind .. " " .. n, n } end
    table.sort(best, function(a, b) return a[2] > b[2] end)
    local names = {}
    for i = 1, math.min(6, #best) do names[i] = best[i][1] end
    return ms / FILLS, items / FILLS, weight / FILLS, table.concat(names, ", ")
end

local count, time = 0, 0
for _, g in ipairs(order) do
    if g.count >= 3 then
        local ms, items, weight, best = fill(g)
        count, time = count + g.count, time + ms * g.count
        LAB.say(string.format("%4d %-28s %5.2f ms, %4.1f items, weight %4.1f: %s", g.count, g.name, ms, items,
            weight, best))
    end
end
LAB.off = false
LAB.say(string.format("over: %d containers, %.2f ms each", count, time / count))
