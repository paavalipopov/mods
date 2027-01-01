-- ProjectKhrusch: a small window for trying things out. Only the sandbox option TestWindow brings it.
--
-- It lists every kind of place in the block. A click goes to one of them, the next click to the next one. "Back" goes
-- to where the first jump began. There are boxes to tick, and buttons for gear, lamps, zombies, hot and cold floors, power,
-- and for what a mannequin's touch does. Left alone, the window folds up to its title.
--
-- The game has cheats of its own, but it ignores them unless it was started with -debug. So this heals the player all
-- the time, and it makes the zombies around him "useless", which is what the game calls those that do nothing at all.

if isServer() then return end

require "ISUI/ISCollapsableWindow"
require "ISUI/ISScrollingListBox"
require "ISUI/ISTickBox"
require "ISUI/ISButton"
require "ISUI/ISLayoutManager"

local TICKS = { "god", "unseen", "stairs", "doors", "yards" }
local STILL, FREE = 30, 36              -- squares: zombies closer than that stop, those farther away walk again
local AWAY, LAMPS = 40, 25              -- squares: how far the buttons for zombies and lamps reach
local EVERY = 200                       -- milliseconds
local KEY = "KhruschTest"               -- in the player's mod data: what is ticked, and where he came from
local FONT = UIFont.Small
local LINE = getTextManager():getFontHeight(FONT)
local PAD = 6

local window

local function wanted()
    local page = SandboxVars and SandboxVars.ProjectKhrusch
    return not isClient() and page ~= nil and page.TestWindow == true
end

local function data(player)
    local all = player:getModData()
    all[KEY] = all[KEY] or {}
    return all[KEY]
end

-- ---------------------------------------------------------------------------------------
-- Nothing hurts him, and zombies leave him alone
-- ---------------------------------------------------------------------------------------
local ZERO = { "ANGER", "BOREDOM", "DISCOMFORT", "FATIGUE", "FOOD_SICKNESS", "HUNGER", "INTOXICATION", "PAIN", "PANIC", "POISON",
    "SICKNESS", "STRESS", "THIRST", "UNHAPPINESS", "WETNESS", "ZOMBIE_FEVER", "ZOMBIE_INFECTION" }

local function heal(player, all)
    player:getBodyDamage():RestoreToFullHealth()
    if not all then return end
    local stats = player:getStats()
    for _, name in ipairs(ZERO) do
        if CharacterStat[name] then stats:set(CharacterStat[name], 0) end
    end
    stats:reset(CharacterStat.ENDURANCE)
end

local still = false                     -- are there any that it has stopped?
local function calm(player, on)
    if not on and not still then return end
    still = on
    local zombies, x, y = getCell():getZombieList(), player:getX(), player:getY()
    for i = 0, zombies:size() - 1 do
        local zombie = zombies:get(i)
        local far = math.max(math.abs(zombie:getX() - x), math.abs(zombie:getY() - y))
        if on and far < STILL then
            if not zombie:isUseless() then zombie:setUseless(true) end
        elseif (not on or far > FREE) and zombie:isUseless() then
            zombie:setUseless(false)
        end
    end
end

-- Is a box ticked? For the scripts that a box is about
function ProjectKhruschTicked(name)
    local player = window and getSpecificPlayer(0)
    return player ~= nil and data(player)[name] == true
end

-- ---------------------------------------------------------------------------------------
-- Doors, lamps, zombies, gear
-- ---------------------------------------------------------------------------------------
local lastSquare
local function unlock(player)                   -- the doors next to him
    local sq = player:getCurrentSquare()
    if not sq or sq == lastSquare then return end
    lastSquare = sq
    for _, to in ipairs({ { 1, 0 }, { -1, 0 }, { 0, 1 }, { 0, -1 } }) do
        local next = getCell():getGridSquare(sq:getX() + to[1], sq:getY() + to[2], sq:getZ())
        local door = next and sq:getDoorTo(next)
        if door and instanceof(door, "IsoDoor") then
            local bars = door:getModData()
            if (bars.KhruschBarNear or bars.KhruschBarFar) and ProjectKhruschBars then ProjectKhruschBars.set(door, nil, false) end
            door:setLocked(false)
            door:setLockedByKey(false)
        end
    end
end

local function lampsOn(player)
    local px, py, pz = math.floor(player:getX()), math.floor(player:getY()), math.floor(player:getZ())
    for y = py - LAMPS, py + LAMPS do
        for x = px - LAMPS, px + LAMPS do
            local sq = getCell():getGridSquare(x, y, pz)
            for i = 0, sq and sq:getObjects():size() - 1 or -1 do
                local lamp = sq:getObjects():get(i)
                if instanceof(lamp, "IsoLightSwitch") and not lamp:isActivated() then ProjectKhruschLamps.on(lamp) end
            end
        end
    end
end

local function noZombies(player)
    local zombies = getCell():getZombieList()
    for i = zombies:size() - 1, 0, -1 do
        local zombie = zombies:get(i)
        if math.max(math.abs(zombie:getX() - player:getX()), math.abs(zombie:getY() - player:getY())) < AWAY then
            zombie:removeFromWorld()
            zombie:removeFromSquare()
        end
    end
end

local WEAR = { "Tshirt_ArmyGreen", "Trousers_CamoGreen", "Socks_Long", "Shoes_ArmyBoots", "Jacket_ArmyCamoGreen", "Vest_BulletArmy",
    "Gloves_LeatherGloves", "Hat_SPHhelmet", "WristWatch_Left_DigitalBlack" }
local PACK = { "WoodAxe", 1, "Sledgehammer", 1, "Shotgun", 1, "ShotgunShellsBox", 4, "HuntingKnife", 1, "Battery", 6, "LightBulb", 4,
    "Screwdriver", 1, "Hammer", 1, "Rope", 2, "DuctTape", 1, "LighterDisposable", 1, "FirstAidKit", 1, "AlcoholBandage", 10,
    "Antibiotics", 2, "Pills", 1, "PillsBeta", 1, "SutureNeedle", 4, "Splint", 2, "Disinfectant", 1, "WaterBottle", 3,
    "CannedCornedBeef", 4, "TinOpener", 1, "BeefJerky", 4, "Chocolate", 4 }

local function gear(player)
    local mine = player:getInventory()
    for _, id in ipairs(WEAR) do
        local item = mine:AddItem("Base." .. id)
        if item then player:setWornItem(item:getBodyLocation(), item) end
    end
    local pack = mine:AddItem("Base.Bag_ALICEpack_Army")
    player:setClothingItem_Back(pack)
    for k = 1, #PACK, 2 do
        for _ = 1, PACK[k + 1] do pack:getItemContainer():AddItem("Base." .. PACK[k]) end
    end
    player:setPrimaryHandItem(mine:AddItem("Base.Crowbar"))
    player:setSecondaryHandItem(mine:AddItem("Base.HandTorch"))
    triggerEvent("OnClothingUpdated", player)
end

-- ---------------------------------------------------------------------------------------
-- The window
-- ---------------------------------------------------------------------------------------
ISKhruschTest = ISCollapsableWindow:derive("ISKhruschTest")

function ISKhruschTest:row(y, names)            -- buttons beside each other
    local w = (self.width - (#names + 1) * PAD) / #names
    for k, name in ipairs(names) do
        local button = ISButton:new(PAD + (k - 1) * (w + PAD), y, w, LINE + 6, getText("IGUI_KhruschTest_" .. name), self, self["on" .. name])
        button:initialise()
        self:addChild(button)
        self[name] = button
    end
    return y + LINE + 6 + PAD
end

function ISKhruschTest:createChildren()
    ISCollapsableWindow.createChildren(self)
    self.closeButton:setVisible(false)
    local y = self:titleBarHeight() + PAD
    self.ticks = ISTickBox:new(PAD, y, self.width - 2 * PAD, LINE, "", self, self.onTick)
    self.ticks:initialise()
    for _, name in ipairs(TICKS) do self.ticks:addOption(getText("IGUI_KhruschTest_" .. name)) end
    self:addChild(self.ticks)
    y = self:row(y + self.ticks:getHeight() + PAD, { "Back", "Gear" })
    y = self:row(y, { "Lamps", "Zombies" })
    y = self:row(y, { "Flicker", "Outage" })
    y = self:row(y, { "Cold", "Hot", "Plaster" })
    y = self:row(y, { "Figures", "Marks", "Night" })
    y = self:row(y, { "Later", "Calmer", "Stranger" })
    y = self:row(y, { "Plant", "Blackout" })
    self.about = y
    y = y + LINE + PAD
    y = self:row(y, { "Curse1", "Curse2", "Curse3", "Curse4" })
    y = self:row(y, { "Double" })
    self.list = ISScrollingListBox:new(PAD, y, self.width - 2 * PAD, self.height - y - PAD - self:resizeWidgetHeight())
    self.list:initialise()
    self.list:instantiate()
    self.list:setFont(FONT, 3)
    self.list:setAnchorBottom(true)
    self.list:setAnchorRight(true)
    self.list.drawBorder = true
    self.list.selected = 0
    self.list:setOnMouseDownFunction(self, self.onPlace)
    self:addChild(self.list)
    for _, start in ipairs(ProjectKhruschBox and ProjectKhruschBox.starts or {}) do
        self.list:addItem(string.format("%s (%d)", start.name, #start / 3), { start = start, at = 0 })
    end
    if ProjectKhruschPlan then self.list:addItem(getText("IGUI_KhruschTest_Strangest"), { find = ProjectKhruschPlan.strangest }) end
end

-- It never closes, it only folds up. The game doesn't draw a text that would stick out, so the title needs some room
function ISKhruschTest:close() end
function ISKhruschTest:setMaxDrawHeight(height) ISCollapsableWindow.setMaxDrawHeight(self, height + 4) end

function ISKhruschTest:onTick(k, on)
    data(getSpecificPlayer(0))[TICKS[k]] = on
    lastSquare = nil
end

-- The next one of its kind. A strange place only stands at home if nobody has been near before it was asked for
function ISKhruschTest:onPlace(it)
    if self.goal then return end
    if it.find then
        local x, y = it.find()
        if x then self:go(x, y, 1 + ZombRand(5)) end
        return
    end
    local start = it.start
    local many = #start / 3
    for _ = 1, many do
        it.at = it.at % many + 1
        local x, y = start[3 * it.at - 2], start[3 * it.at - 1]
        if not ProjectKhruschPlan or ProjectKhruschPlan.start(x, y) then break end
    end
    self.list.items[self.list.selected].text = string.format("%s, %d of %d", start.name, it.at, many)
    self:go(start[3 * it.at - 2], start[3 * it.at - 1], start[3 * it.at])
end

function ISKhruschTest:onBack()
    local from = data(getSpecificPlayer(0)).from
    if from and not self.goal then self:go(from[1], from[2], from[3], true) end
end

function ISKhruschTest:onGear() gear(getSpecificPlayer(0)) end
function ISKhruschTest:onLamps() lampsOn(getSpecificPlayer(0)) end
function ISKhruschTest:onZombies() noZombies(getSpecificPlayer(0)) end
function ISKhruschTest:onFlicker() ProjectKhruschFlicker(false) end
function ISKhruschTest:onOutage() ProjectKhruschFlicker(true) end
-- Something strange on this floor, and how strange this part of the block is
local CREEP = { Cold = "cold", Hot = "hot", Plaster = "plaster", Figures = "figures", Marks = "marks" }
for button, what in pairs(CREEP) do
    ISKhruschTest["on" .. button] = function() ProjectKhruschForce(what) end
end
local function here()
    local player = getSpecificPlayer(0)
    return math.floor(player:getX() / 64), math.floor(player:getY() / 64)
end
local function turn(how)
    if not ProjectKhruschPlan then return end
    how()
    ProjectKhruschCreepNow()
end
function ISKhruschTest:onLater() turn(function() ProjectKhruschPlan.later(240) end) end
function ISKhruschTest:onCalmer() turn(function() local mx, my = here() ProjectKhruschPlan.live(mx, my, 0.5) end) end
function ISKhruschTest:onStranger() turn(function() ProjectKhruschPlan.stir(here()) end) end
-- Mannequins come as if he slept here
function ISKhruschTest:onNight() if ProjectKhruschNight then ProjectKhruschNight(getSpecificPlayer(0)) end end
-- The nearest power plant runs, and this stair hall has power. And the power of the grid goes for good, or comes back
function ISKhruschTest:onPlant() if ProjectKhruschPower then ProjectKhruschPower.ready(here()) end end
function ISKhruschTest:onBlackout()
    local option = getSandboxOptions():getOptionByName("ElecShutModifier")
    local mine = data(getSpecificPlayer(0))
    if mine.grid then
        option:setValue(mine.grid)
        mine.grid = nil
    else
        mine.grid = option:getValue()
        option:setValue(-1)
    end
    SandboxVars.ElecShutModifier = option:getValue()
    getSandboxOptions():toLua()
end
function ISKhruschTest:onCurse1() ProjectKhruschMannequins.touch(getSpecificPlayer(0), 1) end
function ISKhruschTest:onCurse2() ProjectKhruschMannequins.touch(getSpecificPlayer(0), 2) end
function ISKhruschTest:onCurse3() ProjectKhruschMannequins.touch(getSpecificPlayer(0), 3) end
function ISKhruschTest:onCurse4()                       -- he dies
    data(getSpecificPlayer(0)).god = false
    ProjectKhruschMannequins.touch(getSpecificPlayer(0), 4)
end
function ISKhruschTest:onDouble() ProjectKhruschDoubles.summon(getSpecificPlayer(0)) end

-- The building there has to be made first, and the game stands still meanwhile. So it says so, and goes a moment later
function ISKhruschTest:go(x, y, z, home)
    local player = getSpecificPlayer(0)
    if not player or player:isDead() then return end
    local mine = data(player)
    if home then
        mine.from = nil
    elseif not mine.from then
        mine.from = { math.floor(player:getX()), math.floor(player:getY()), math.floor(player:getZ()) }
    end
    self.goal, self.wait = { x, y, z }, 3
end

function ISKhruschTest:prerender()
    ISCollapsableWindow.prerender(self)
    local player = getSpecificPlayer(0)
    if not player then return end               -- a new character is being made
    local mine = data(player)
    for k, name in ipairs(TICKS) do self.ticks:setSelected(k, mine[name] == true) end
    self.Back:setEnable(mine.from ~= nil and not self.goal)
    local can = ProjectKhruschCanForce ~= nil and ProjectKhruschCanForce()
    if can == self.can then return end
    self.can = can
    for button in pairs(CREEP) do
        self[button]:setEnable(can)
        self[button]:setTooltip(not can and getText("IGUI_KhruschTest_NoWing") or nil)
    end
end

function ISKhruschTest:render()
    ISCollapsableWindow.render(self)
    if ProjectKhruschPlan and not self.isCollapsed and not getSpecificPlayer(0):isDead() then
        local mx, my = here()
        self:drawText(getText("IGUI_KhruschTest_About", 1 + math.floor(ProjectKhruschPlan.hours() / 24),
            math.floor(100 * ProjectKhruschPlan.strangeness(mx, my)), math.floor(100 * ProjectKhruschPlan.calm(mx, my))),
            PAD, self.about, 1, 1, 1, 1, FONT)
    end
    if self.goal then
        local core, text = getCore(), getText("IGUI_KhruschTest_Wait")
        self:drawTextCentre(text, core:getScreenWidth() / 2 - self:getAbsoluteX(), core:getScreenHeight() / 3 - self:getAbsoluteY(),
            1, 1, 1, 1, UIFont.Large)
    end
end

function ISKhruschTest:RestoreLayout(_, layout) ISLayoutManager.DefaultRestoreWindow(self, layout) end
function ISKhruschTest:SaveLayout(_, layout) ISLayoutManager.DefaultSaveWindow(self, layout) end

local function travel()
    window.wait = window.wait - 1
    if window.wait > 0 then return end
    local player, goal = getSpecificPlayer(0), window.goal
    window.goal = nil
    if player:isDead() then return end
    ISTimedActionQueue.clear(player)
    if ProjectKhruschPrintAround then ProjectKhruschPrintAround(goal[1], goal[2]) end
    player:teleportTo(goal[1] + 0.5, goal[2] + 0.5, goal[3])
end

-- ---------------------------------------------------------------------------------------
local nextTime, slow = 0, 0
local function onTick()
    local player = getSpecificPlayer(0)
    if not player or player:isDead() then return end
    if window and window.goal then travel() end
    local mine = data(player)
    if mine.god and player:getBodyDamage():getOverallBodyHealth() < 100 then heal(player) end
    if mine.doors then unlock(player) end
    local now = getTimestampMs()
    if now < nextTime then return end
    nextTime = now + EVERY
    slow = (slow + 1) % 5
    if mine.god and slow == 0 then heal(player, true) end
    calm(player, mine.unseen == true)
end

local function open()
    if window then window:removeFromUIManager() window = nil end
    if not wanted() or not string.find(tostring(getWorld():getMap()), "ProjectKhrusch", 1, true) then return end
    local w = 40
    for _, start in ipairs(ProjectKhruschBox and ProjectKhruschBox.starts or {}) do
        w = math.max(w, getTextManager():MeasureStringX(FONT, start.name .. ", 88 of 88") + 48)
    end
    window = ISKhruschTest:new(90, 12, w, math.min(740, getCore():getScreenHeight() - 24))
    window:initialise()
    window:addToUIManager()
    window:setTitle(getText("IGUI_KhruschTest_Title"))
    window.pin, window.isCollapsed = false, true
    window.collapseButton:setVisible(false)
    window.pinButton:setVisible(true)
    window:setMaxDrawHeight(window:titleBarHeight())
    ISLayoutManager.RegisterWindow("khruschtest", ISKhruschTest, window)
end

local added = false
Events.OnGameStart.Add(function()
    still, lastSquare = false, nil
    open()
    if added or not window then return end
    added = true
    Events.OnTick.Add(function()
        local ok, err = pcall(onTick)
        if not ok then print("ProjectKhrusch: the test window failed: " .. tostring(err)) end
    end)
end)
