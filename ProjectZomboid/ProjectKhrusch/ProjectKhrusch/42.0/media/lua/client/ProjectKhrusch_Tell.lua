-- ProjectKhrusch: a window with a few words, for what a player has to know before he goes on.

if isServer() then return end

-- text: a key of IG_UI.json
function ProjectKhruschTell(text)
    local w, h = 420, 130
    local window = ISModalRichText:new((getCore():getScreenWidth() - w) / 2, (getCore():getScreenHeight() - h) / 2, w, h,
        getText(text), false)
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
