-- Zombies on the other side of the pool: do they come round, by the steps, or do they fall in? Run pool.lua first.
LAB.safe(true)
LAB.guard = nil
LAB.hide()
local p = getPlayer()
p:getModData().KhruschTest = {}
local s
for _, st in ipairs(ProjectKhruschBox.starts) do
    if st.name == "Swimming pool" then s = { st[1], st[2], st[3] } end
end
local hx, hy = s[1] - 2, s[2] - 23
LAB.put(hx + 22, hy + 37, 1)            -- on the south side
LAB.zoom(1.5)
LAB.clear(60)
LAB.after(2500, function()
    LAB.clear(60)
    local list = {}
    for k = 0, 11 do
        local z = createZombie(hx + 16 + k, hy + 9, 1, nil, 0, IsoDirections.S)
        list[#list + 1] = z
    end
    LAB.say(#list .. " zombies in the north")
    p:faceLocationF(hx + 22, hy + 10)
    for _, z in ipairs(list) do z:setTarget(p) z:spottedNew(p, true) end
    addSound(p, math.floor(p:getX()), math.floor(p:getY()), 1, 60, 60)
    local n = 0
    local function look()
        n = n + 1
        local up, down, near, mid = 0, 0, 0, 0
        for _, z in ipairs(list) do
            local a, b, c = z:getX() - hx, z:getY() - hy, z:getZ()
            if c < 0.5 then down = down + 1 else up = up + 1 end
            if math.sqrt((z:getX() - p:getX()) ^ 2 + (z:getY() - p:getY()) ^ 2) < 3 then near = near + 1 end
        end
        LAB.say(n * 3 .. " s: on the deck " .. up .. ", in the basin " .. down .. ", beside her " .. near)
        if n == 3 then LAB.shot("p_z1") end
        if n == 7 then LAB.shot("p_z2") end
        if n % 2 == 0 then addSound(p, math.floor(p:getX()), math.floor(p:getY()), 1, 60, 60) end
        if n < 14 then LAB.after(3000, look) else LAB.clear(60) LAB.say("over") end
    end
    LAB.after(3000, look)
end)
