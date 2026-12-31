-- A double and its horde (DECISIONS.md, 059 and 060): it comes along a corridor while the player looks the other way, stops
-- four squares behind him, and touches him three seconds later. Says once a second where it is, and takes three
-- pictures. LAB.tier = 3 or 4 begins with the touch of a mannequin instead: he loses his backpack, or everything.
local p, say = getPlayer(), LAB.say
LAB.safe(LAB.tier ~= 4)
LAB.guard = 3                                           -- zombies that come this close go
p:setInvisible(false) p:setGhostMode(false)
local mine = p:getInventory()
for _, id in ipairs({ "Trousers_CamoGreen", "Shoes_ArmyBoots", "Jacket_ArmyCamoGreen", "Hat_Army", "Gloves_LeatherGloves" }) do
    local item = mine:AddItem("Base." .. id)
    p:setWornItem(item:getBodyLocation(), item)
end
local pack = mine:AddItem("Base.Bag_ALICEpack_Army")
p:setClothingItem_Back(pack)
pack:getItemContainer():AddItem("Base.WoodAxe"):setCondition(3)
triggerEvent("OnClothingUpdated", p)
local mx, my = math.floor(p:getX() / 64), math.floor(p:getY() / 64)
LAB.put(mx * 64 + 22, my * 64 + 7, math.floor(p:getZ()))
LAB.after(5000, function()
    LAB.zoom(1)
    LAB.lights(30)
    if LAB.tier then ProjectKhruschMannequins.touch(p, LAB.tier) else ProjectKhruschDoubles.summon(p) end
    p:faceLocationF(p:getX() - 5, p:getY())
    local n, cursed = 0, nil
    local function look()
        n = n + 1
        local curse = p:getModData().KhruschCurse
        say(string.format("%d: he is at %d, %d%s; %s", n, p:getX(), p:getY(), p:isDead() and ", dead" or curse and ", cursed" or "",
            ProjectKhruschDoubles.text()))
        if n == 5 then LAB.shot("double_1") end
        if (curse or p:isDead()) and not cursed then cursed = n LAB.shot("double_2") end
        if n < 45 and (not cursed or n < cursed + 5) then LAB.after(1000, look) return end
        LAB.shot("double_3")
        LAB.after(1500, function() say("over") end)
    end
    LAB.after(1000, look)
end)
