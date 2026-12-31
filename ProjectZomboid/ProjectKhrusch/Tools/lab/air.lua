-- A cold floor: how fast does somebody get cold, naked, in warm clothes and in a T-shirt? And the air around
LAB.safe(false)
LAB.guard = nil
LAB.hide()
local p, Plan = getPlayer(), ProjectKhruschPlan
p:getModData().KhruschTest = { god = false, unseen = true }
local cm, stats = getClimateManager(), p:getStats()
local X, Y, Z = math.floor(p:getX() / 64) * 64 + 40, math.floor(p:getY() / 64) * 64 + 7, 3
ProjectKhruschPrintAround(X, Y)
LAB.go(X, Y, Z)
local function line(what)
    local far = getCell():getGridSquare(X + 20, Y, Z)
    local hall = getCell():getGridSquare(X - 33, Y, Z)
    local sum, body = 0, p:getBodyDamage():getThermoregulator()
    for _, n in ipairs({ "Head", "Torso_Upper", "Torso_Lower", "UpperArm_L", "ForeArm_L", "Hand_L", "UpperLeg_L", "LowerLeg_L", "Foot_L" }) do sum = sum + body:getNodeForType(BodyPartType[n]):getInsulation() end
    LAB.say(string.format("%s: insulation about %.2f, air %.1f, at the end %.1f, in the stair hall %.1f, stat %.2f, cold %s, hot %s, thirst %.2f", what, sum / 9, cm:getAirTemperatureForCharacter(p, false), far and cm:getAirTemperatureForSquare(far, nil, false) or -1,
        hall and cm:getAirTemperatureForSquare(hall, nil, false) or -1, stats:get(CharacterStat.TEMPERATURE), tostring(p:getMoodles():getMoodleLevel(MoodleType.HYPOTHERMIA)), tostring(p:getMoodles():getMoodleLevel(MoodleType.HYPERTHERMIA)), stats:get(CharacterStat.THIRST)))
end
local function every(seconds, times, what, done)
    local k = 0
    local function f() k = k + 1 line(what .. " " .. k * seconds .. " s") if k < times then LAB.after(seconds * 1000, f) else done() end end
    LAB.after(seconds * 1000, f)
end
LAB.after(8000, function()
    p:clearWornItems()
    stats:set(CharacterStat.TEMPERATURE, 37)
    line("before")
    ProjectKhruschAir("cold")
    every(10, 5, "cold, naked", function()
        for _, id in ipairs({ "Tshirt_ArmyGreen", "Trousers_CamoGreen", "Socks_Long", "Shoes_ArmyBoots", "Jacket_ArmyCamoGreen", "Gloves_LeatherGloves", "Hat_BeanieHat" }) do
            local item = p:getInventory():AddItem("Base." .. id)
            if item then p:setWornItem(item:getBodyLocation(), item) end
        end
        triggerEvent("OnClothingUpdated", p)
        stats:set(CharacterStat.TEMPERATURE, 37)
        every(10, 5, "cold, dressed", function()
            p:clearWornItems()
            for _, id in ipairs({ "Tshirt_DefaultTEXTURE", "Trousers_Denim", "Socks_Ankle", "Shoes_Black" }) do
                local item = p:getInventory():AddItem("Base." .. id)
                if item then p:setWornItem(item:getBodyLocation(), item) end
            end
            triggerEvent("OnClothingUpdated", p)
            stats:set(CharacterStat.TEMPERATURE, 37)
            every(10, 5, "cold, T-shirt", function() ProjectKhruschAir("cold") LAB.say("over") end)
        end)
    end)
end)
