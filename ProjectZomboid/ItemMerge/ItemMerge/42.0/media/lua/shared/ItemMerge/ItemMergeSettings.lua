-- World settings from the Item Merge sandbox page; each defaults to on.
require "ItemMerge/ItemMergeData"

function ItemMerge.isOn(option)
    local settings = SandboxVars and SandboxVars.ItemMerge
    return settings == nil or settings[option] ~= false
end

-- The mod ships patched copies of some of the game's script files. Copies from another game
-- build would undo that build's changes to those files, so say so in console.txt.
local function checkBuild()
    local game = getCore():getVersion() or ""
    if game:sub(1, #ItemMerge.BuiltFor) ~= ItemMerge.BuiltFor then
        print("Item Merge and Hide: patched script files are from game " .. ItemMerge.BuiltFor
            .. " but this is " .. game .. "; rebuild them with ProjectZomboid/ItemMerge/Tools before playing.")
    end
end

Events.OnGameBoot.Add(checkBuild)
