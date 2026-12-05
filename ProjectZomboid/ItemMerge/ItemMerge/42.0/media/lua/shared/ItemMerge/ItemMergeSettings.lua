-- World settings from the Item Merge sandbox page; each defaults to on.
require "ItemMerge/ItemMergeData"

function ItemMerge.isOn(option)
    local settings = SandboxVars and SandboxVars.ItemMerge
    return settings == nil or settings[option] ~= false
end
