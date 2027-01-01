-- ProjectKhrusch: the control board of a power plant, where one gives stair halls power.
--
-- On top it says how the pump, the boilers, the turbine and the relay are. Below, every lamp is a stair hall around the plant,
-- with its letters on the left and its number above, and the lines between them are the wings. A click switches a hall on or
-- off, with the wings that go east and south from it. What works and what doesn't is up to server/ProjectKhrusch_Power.lua.
--
-- Where the block gets strange, lamps light up now and then though nobody has switched them on.

if isServer() or isClient() or not ProjectKhruschPlan then return end

require "ISUI/ISCollapsableWindow"

local Plan = ProjectKhruschPlan
local floor, max = math.floor, math.max

local FONT = UIFont.Small
local LINE = getTextManager():getFontHeight(FONT)
local PAD = 10
local CELL = max(26, LINE + 8)          -- pixels from one lamp to the next
local AWAY = 3                          -- squares: farther from the board than that, and it closes
local LAMP, GLOW = getTexture("media/ui/khrusch_lamp.png"), getTexture("media/ui/khrusch_glow.png")
local PANEL, EDGE, INK = { 0.50, 0.57, 0.49 }, { 0.29, 0.34, 0.29 }, { 0.07, 0.09, 0.07 }
local DARK, GREEN, RED, AMBER = { 0.17, 0.19, 0.17 }, { 0.38, 1, 0.45 }, { 0.95, 0.2, 0.15 }, { 1, 0.72, 0.28 }
local STRANGE, SPELL = 0.3, 700         -- how strange a hall has to be; milliseconds that its lamp stays as it is

local function rgb(c) return c[1], c[2], c[3] end
local function words(name, ...) return getText("IGUI_KhruschBoard_" .. name, ...) end

ISKhruschBoard = ISCollapsableWindow:derive("ISKhruschBoard")

local window

function ISKhruschBoard:lamp(x, y, size, colour, glows)
    if glows then self:drawTextureScaled(GLOW, x - size, y - size, 2 * size, 2 * size, 0.55, colour[1], colour[2], colour[3]) end
    self:drawTextureScaled(LAMP, x - size / 2, y - size / 2, size, size, 1, colour[1], colour[2], colour[3])
end

-- pump, boilers, turbine, relay -> its name, how it is, and the colour of its lamp
function ISKhruschBoard:states()
    local Power, it = ProjectKhruschPower, self.plant
    local turns = Power.turns(it)
    return {
        { words("Pump"), words(it.belt and "Runs" or "Torn"), it.belt and GREEN or RED },
        { words("Boilers"), words("Fuel", words(it.lit and "Burn" or "Out"), ProjectKhruschTime(Power.lasts(it))), it.lit and GREEN or DARK },
        { words("Turbine"), words(not it.coupling and "Broken" or turns and "Turns" or "Stands"), not it.coupling and RED or turns and GREEN or DARK },
        { words("Relay"), words(it.relay and "Works" or "Burnt"), it.relay and GREEN or RED },
    }
end

function ISKhruschBoard:prerender()
    ISCollapsableWindow.prerender(self)
    local player = self.player
    if player:isDead() or math.abs(player:getX() - self.x0) > AWAY or math.abs(player:getY() - self.y0) > AWAY
            or math.abs(player:getZ() - self.z0) > 0.5 then
        self:close()
        return
    end
    if self.isCollapsed then return end
    local y = self:titleBarHeight()
    self:drawRect(1, y, self.width - 2, self.height - y - 1, 1, rgb(PANEL))
    self:drawRectBorder(4, y + 3, self.width - 8, self.height - y - 7, 1, rgb(EDGE))
    self:drawRectBorder(5, y + 4, self.width - 10, self.height - y - 9, 1, rgb(EDGE))
end

-- The hall under the mouse, as a column and a row
function ISKhruschBoard:under(x, y)
    local i, j = floor((x - self.left) / CELL), floor((y - self.top) / CELL)
    if i >= 0 and j >= 0 and i < self.size and j < self.size then return i, j end
end

-- Halls of the plant itself have power whenever it runs
function ISKhruschBoard:isOwn(i, j)
    local a = ProjectKhruschPower.REACH
    return i >= a and i <= a + 1 and j >= a and j <= a + 1
end

-- Does a lamp light up by itself just now?
local function flickers(strange, mx, my)
    if strange < STRANGE then return false end
    local spell = floor(getTimestampMs() / SPELL)
    return Plan.chance(mx, my, spell % 100000)(1000) < 45 * strange
end

function ISKhruschBoard:render()
    ISCollapsableWindow.render(self)
    if self.isCollapsed then return end
    local Power, it = ProjectKhruschPower, self.plant
    local y = self:titleBarHeight() + PAD
    for _, state in ipairs(self:states()) do
        self:lamp(PAD + LINE / 2 + 2, y + LINE / 2, LINE, state[3], state[3] ~= DARK)
        self:drawText(state[1], PAD + LINE + 10, y, INK[1], INK[2], INK[3], 1, FONT)
        self:drawText(state[2], PAD + LINE + 10 + self.named, y, INK[1], INK[2], INK[3], 1, FONT)
        y = y + LINE + 5
    end
    -- What the halls are called, as on their walls
    for k = 0, self.size - 1 do
        self:drawTextCentre(self.numbers[k], self.left + (k + 0.5) * CELL, self.top - LINE - 2, INK[1], INK[2], INK[3], 1, FONT)
        self:drawTextRight(self.letters[k], self.left - 6, self.top + (k + 0.5) * CELL - LINE / 2, INK[1], INK[2], INK[3], 1, FONT)
    end
    local works, turns, size = Power.works(it), Power.turns(it), 14
    local hi, hj = self:under(self:getMouseX(), self:getMouseY())
    for pass = 1, 2 do                                          -- the lines first
        for j = 0, self.size - 1 do
            for i = 0, self.size - 1 do
                local mx, my = self.mx + i, self.my + j
                local own = self:isOwn(i, j)
                local on = own and turns or not own and works and it.on[mx .. "/" .. my] ~= nil
                local x, yy = self.left + (i + 0.5) * CELL, self.top + (j + 0.5) * CELL
                if pass == 1 then
                    local c, w = on and GREEN or EDGE, on and 3 or 2
                    if i < self.size - 1 then self:drawRect(x, yy - 1, CELL, w, 1, c[1], c[2], c[3]) end
                    if j < self.size - 1 then self:drawRect(x - 1, yy, w, CELL, 1, c[1], c[2], c[3]) end
                elseif on then
                    self:lamp(x, yy, size, GREEN, true)
                elseif flickers(self.strange[j * self.size + i], mx, my) then
                    self:lamp(x, yy, size, AMBER, true)
                else
                    self:lamp(x, yy, size, DARK, false)
                end
                if pass == 2 and i == hi and j == hj then
                    self:drawRectBorder(x - CELL / 2 + 2, yy - CELL / 2 + 2, CELL - 4, CELL - 4, 1, INK[1], INK[2], INK[3])
                end
            end
        end
    end
    local a = ProjectKhruschPower.REACH
    self:drawTextCentre(getText("MapLabel_Khrusch_plant"), self.left + (a + 1) * CELL, self.top + (a + 1) * CELL - LINE / 2, INK[1], INK[2], INK[3], 1, FONT)
    -- At the bottom: what the mouse is on, and how many halls there can be
    local text = words("Halls", Power.count(it), Power.MOST)
    self:drawTextRight(text, self.width - PAD - 2, self.height - PAD - LINE, INK[1], INK[2], INK[3], 1, FONT)
    if hi then
        local mx, my = self.mx + hi, self.my + hj
        local has = Power.has(mx, my)
        self:drawText(words(has and "On" or "Off", self.letters[hj] .. " " .. self.numbers[hi]), PAD + 2, self.height - PAD - LINE,
            INK[1], INK[2], INK[3], 1, FONT)
    end
end

function ISKhruschBoard:onMouseDown(x, y)
    local i, j = self:under(x, y)
    if self.isCollapsed or not i then return ISCollapsableWindow.onMouseDown(self, x, y) end
    if not self:isOwn(i, j) then
        local done = ProjectKhruschPower.switch(self.key, self.mx + i, self.my + j)
        self.player:playSound(done and "LightSwitch" or "LightbulbBurnedOut")
    end
    return true
end

function ISKhruschBoard:close()
    self:setVisible(false)
    self:removeFromUIManager()
    if window == self then window = nil end
end

function ISKhruschBoard.open(player, key)
    if window then window:close() end
    local Power = ProjectKhruschPower
    local ox, oy = Power.numbers(key)
    local size = 2 * Power.REACH + 2
    local letters, numbers, strange, widest = {}, {}, {}, 0
    for k = 0, size - 1 do
        letters[k] = ProjectKhruschHall(ox, oy - Power.REACH + k)
        local _, number = ProjectKhruschHall(ox - Power.REACH + k, oy)
        numbers[k] = number
        widest = max(widest, getTextManager():MeasureStringX(FONT, letters[k]))
        for i = 0, size - 1 do strange[k * size + i] = Plan.strangeness(ox - Power.REACH + i, oy - Power.REACH + k) end
    end
    local left = PAD + widest + 8
    local w = left + size * CELL + PAD
    local board = ISKhruschBoard:new(0, 0, w, 100)
    board.player, board.key, board.plant = player, key, Power.get(key)
    board.x0, board.y0, board.z0 = player:getX(), player:getY(), player:getZ()
    board.mx, board.my, board.size = ox - Power.REACH, oy - Power.REACH, size
    board.letters, board.numbers, board.strange, board.left = letters, numbers, strange, left
    board.named = 0
    for _, name in ipairs({ "Pump", "Boilers", "Turbine", "Relay" }) do
        board.named = max(board.named, getTextManager():MeasureStringX(FONT, words(name)) + 16)
    end
    board.top = board:titleBarHeight() + PAD + 4 * (LINE + 5) + LINE + 10
    local h = board.top + size * CELL + LINE + 2 * PAD
    board:setHeight(h)
    board:setX(floor((getCore():getScreenWidth() - w) / 2))
    board:setY(max(0, floor((getCore():getScreenHeight() - h) / 2)))
    board:initialise()
    board:addToUIManager()
    board:setTitle(words("Title"))
    board:setResizable(false)
    board.pin = true
    window = board
end
