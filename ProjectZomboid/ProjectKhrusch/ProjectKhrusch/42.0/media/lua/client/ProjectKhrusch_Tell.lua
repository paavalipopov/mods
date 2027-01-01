-- ProjectKhrusch: a window with a few words, for what a player has to know before he goes on.

if isServer() then return end

require "ISUI/ISModalRichText"

-- text: a key of IG_UI.json
function ProjectKhruschTell(text)
    local w, h = 420, 130
    local window = ISModalRichText:new((getCore():getScreenWidth() - w) / 2, (getCore():getScreenHeight() - h) / 2, w, h,
        getText(text), false)
    window:initialise()
    window:addToUIManager()
end

-- A paper that somebody has left: a title, what is printed on it, and what somebody wrote on it in pencil. All keys too
function ProjectKhruschPaper(player, title, text, pencil)
    local w, h, n = 420, 200, player:getPlayerNum()
    local words = " <CENTRE> <SIZE:large> " .. getText(title) .. " <LINE> <LINE> <SIZE:medium> " .. getText(text) ..
        " <LINE> <LINE> <RGB:0.6,0.8,0.6> " .. getText(pencil)
    local window = ISModalRichText:new(getPlayerScreenLeft(n) + (getPlayerScreenWidth(n) - w) / 2,
        getPlayerScreenTop(n) + (getPlayerScreenHeight(n) - h) / 2, w, h, words, false, nil, nil, n)
    window:initialise()
    window:addToUIManager()
end

-- Most of the mod works for a single player only. In multiplayer, people walk through the map files themselves
-- (ProjectKhrusch_Plan.lua), and the block ends there
Events.OnGameStart.Add(function()
    if isClient() and ProjectKhruschBox and string.find(tostring(getWorld():getMap()), "ProjectKhrusch", 1, true) then
        ProjectKhruschTell("IGUI_KhruschAlone")
    end
end)
