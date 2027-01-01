-- ProjectKhrusch: what is in the flats, and in the stores of civil defense.
--
-- The game picks loot by a room's internal name. Vanilla's "hall" is a utility closet, full of
-- tools and scrap, and its living room has nowhere to sleep, so the flats use names of their own:
--   khruschhall   coats, shoes and small things by the door
--   khruschroom   the room where people live and sleep, with the kitchen; also the caretaker's post
-- Containers that aren't listed here fall back on vanilla's lists for any room.
--
-- Better flats have a khruschsalon, a khruschbedroom and a khruschstudy, and the stores of civil defense
-- and of the survivors on one floor or another have names of their own too. Shops, wards, classrooms and the
-- like have vanilla's names, and with them vanilla's loot. The last entries only add containers that vanilla
-- doesn't have in such rooms.

require "Items/Distributions"
require "Items/ProceduralDistributions"
require "Items/WorldFiller"

-- A list of our own: how often the game draws from it, and { item, chance in percent, ... }
local function goods(name, rolls, items)
    ProceduralDistributions.list[name] = { rolls = rolls, items = items, junk = { rolls = 1, items = {} } }
end

goods("KhruschHallCoats", 4, {
    "JacketLong_Random", 10,
    "Shoes_Random", 8,
    "Shoes_Slippers", 8,
    "Jacket_PaddedDOWN", 6,
    "Hat_WoolyHat", 6,
    "Hat_WinterHat", 6,
    "ClosedUmbrellaBlack", 6,
    "Scarf_White", 5,
    "Jacket_Shellsuit_Blue", 4,
    "Trousers_Shellsuit_Blue", 4,
    "Jacket_WhiteTINT", 4,
    "Jacket_Black", 4,
    "Gloves_LeatherGloves", 4,
    "Shoes_Wellies", 4,
    "Broom", 4,
    "Hat_Beret", 3,
    "Scarf_StripeBlueWhite", 3,
    "Gloves_WhiteTINT", 3,
    "Handbag", 3,
    "Briefcase", 3,
    "Suitcase", 2,
    "Bag_Satchel", 2,
    "Jacket_Leather", 2,
    "Bag_NormalHikingBag", 1,
})

goods("KhruschHallDrawer", 4, {
    "GenericMail", 8,
    "Newspaper", 8,
    "Matches", 8,
    "Tissue", 8,
    "KeyRing", 6,
    "Phonebook", 6,
    "Candle", 5,
    "Key1", 4,
    "Battery", 4,
    "CigarettePack", 4,
    "Notepad", 4,
    "Pencil", 4,
    "Pen", 4,
    "Postcard", 4,
    "HandTorch", 3,
    "Photo", 3,
    "Thread", 3,
    "Gloves_LeatherGloves", 3,
    "Hat_WoolyHat", 3,
    "LighterDisposable", 2,
    "Needle", 2,
    "Twine", 2,
    "Scissors", 2,
    "CarKey", 1,
})

goods("KhruschHallShoes", 3, {
    "Shoes_Random", 10,
    "Shoes_Slippers", 10,
    "Newspaper", 8,
    "Shoes_Black", 6,
    "Shoes_Brown", 6,
    "Shoes_TrainerTINT", 4,
    "Shoes_Wellies", 4,
    "ClosedUmbrellaBlack", 4,
    "Shoes_WorkBoots", 3,
    "Shoes_BlackBoots", 3,
    "Shoes_Sandals", 3,
})

goods("KhruschChildLocker", 2, {
    "Hat_WoolyHat", 10,
    "Shoes_Random", 8,
    "Gloves_WhiteTINT", 8,
    "Scarf_StripeBlueWhite", 6,
    "ToyBear", 6,
    "ToyCar", 6,
    "Doll", 5,
    "Bricktoys", 5,
    "Crayons", 6,
    "SheetPaper2", 6,
    "Tissue", 5,
    "ChildsPictureBook", 4,
    "Apple", 3,
    "Yoyo", 2,
})

goods("KhruschSchoolDesk", 2, {
    "SheetPaper2", 25,
    "Pencil", 20,
    "Notebook", 20,
    "Book_SchoolTextbook", 20,
    "BluePen", 15,
    "Eraser", 15,
    "DoodleKids", 12,
    "PencilCase", 10,
    "Note", 10,
    "Crayons", 8,
    "Apple", 5,
    "Scissors", 4,
    "Glue", 4,
    "Lunchbag", 4,
    "ComicBook_Retail", 4,
    "Chocolate", 3,
    "ToyCar", 3,
    "Yoyo", 3,
    "Cube", 2,
    "Dice", 2,
    "CardDeck", 2,
    "MarkerBlack", 2,
    "Harmonica", 0.5,
})

-- ---------------------------------------------------------------------------------------
-- Civil defense
-- ---------------------------------------------------------------------------------------
goods("KhruschGasMasks", 4, {
    "Hat_GasMask", 12,
    "GasmaskFilter", 20,
    "GasmaskFilter", 10,
    "Bag_Satchel_Military", 5,
    "Hat_NBCmask", 2,
})

goods("KhruschGasMaskDesk", 3, {
    "IndexCard", 20,
    "Clipboard", 15,
    "Pencil", 15,
    "Pen", 10,
    "Notepad", 10,
    "GasmaskFilter", 6,
    "Hat_GasMask", 3,
    "KeyRing", 3,
    "HandTorch", 3,
})

goods("KhruschProtectiveClothing", 4, {
    "Shoes_Wellies", 15,
    "PonchoGreenDOWN", 10,
    "PonchoYellowDOWN", 10,
    "Boilersuit_Yellow", 8,
    "Gloves_Dish", 8,
    "Hat_BuildersRespirator", 5,
    "GasmaskFilter", 5,
    "Hat_GasMask", 4,
    "HazmatSuit", 2,
})

goods("KhruschFilters", 4, {
    "GasmaskFilter", 20,
    "RespiratorFilters", 20,
    "Charcoal", 10,
    "DuctTape", 5,
    "Hat_BuildersRespirator", 4,
    "RubberHose", 4,
})

goods("KhruschShelter", 4, {
    "Candle", 15,
    "ToiletPaper", 15,
    "Matches", 10,
    "Soap2", 10,
    "Battery", 8,
    "WaterRationCan", 8,
    "HandTorch", 6,
    "SleepingBag_Cheap_Green_Packed", 4,
    "CardDeck", 4,
    "Lantern_Hurricane", 2,
    "FirstAidKit", 2,
    "WaterPurificationTablets", 2,
    "WaterRationCan_Box", 1,
})

goods("KhruschRations", 4, {        -- the state reserve: stewed beef, condensed milk, buckwheat, rusks
    "CannedCornedBeef", 20,
    "CannedMilk", 12,
    "CannedSardines", 10,
    "CannedPeas", 8,
    "Crackers", 8,
    "Rice", 8,
    "OatsRaw", 8,
    "Sugar", 6,
    "Salt", 6,
    "WaterRationCan", 6,
    "TinOpener_Old", 4,
    "CannedCornedBeef_Box", 1,
    "CannedMilk_Box", 1,
})

goods("KhruschRescue", 4, {
    "Rope", 12,
    "Shovel", 8,
    "Shovel2", 8,
    "HandTorch", 8,
    "Hat_HardHat", 8,
    "Gloves_LeatherGloves", 8,
    "Extinguisher", 8,
    "Crowbar", 5,
    "Battery", 5,
    "Bullhorn", 3,
    "PickAxe", 2,
    "FirstAidKit", 2,
    "Axe", 2,
    "Sledgehammer", 0.3,
})

goods("KhruschWorkClothes", 4, {     -- what somebody at the power plant keeps in his locker
    "Hat_HardHat", 12,
    "Boilersuit", 10,
    "Shoes_WorkBoots", 8,
    "Gloves_LeatherGloves", 8,
    "Hat_DustMask", 8,
    "Dungarees", 6,
    "Soap2", 6,
    "BathTowel", 6,
    "CigarettePack", 5,
    "Matches", 5,
    "Lunchbag", 5,
    "Newspaper", 5,
    "Hat_EarMuff_Protectors", 5,
    "Glasses_SafetyGoggles", 5,
    "HandTorch", 4,
    "Battery", 3,
    "Wrench", 3,
    "KeyRing", 3,
    "WeldingMask", 2,
    "Hat_BuildersRespirator", 1,
})

-- ---------------------------------------------------------------------------------------
-- Survivors who made a home of a whole floor. They didn't last, and most of it is used up
-- ---------------------------------------------------------------------------------------
goods("KhruschCampFood", 3, {
    "TinCanEmpty", 40,
    "TinCanEmpty", 20,
    "CannedCornedBeef", 5,
    "CannedSardines", 5,
    "CannedPeas", 4,
    "CannedMilk", 4,
    "Rice", 3,
    "OatsRaw", 3,
    "Salt", 3,
    "WaterRationCan", 3,
    "TinOpener_Old", 3,
    "Candle", 3,
    "Matches", 3,
})

goods("KhruschCampMedical", 3, {
    "BandageDirty", 20,
    "Bandage", 10,
    "RippedSheets", 10,
    "Pills", 5,
    "AlcoholWipes", 4,
    "Disinfectant", 3,
    "SutureNeedle", 3,
    "Tweezers", 3,
    "Antibiotics", 2,
    "FirstAidKit", 1,
})

goods("KhruschCampWatch", 3, {
    "HandTorch", 8,
    "Battery", 8,
    "CigarettePack", 6,
    "CardDeck", 5,
    "MetalBar", 5,
    "LeadPipe", 5,
    "BaseballBat_Nails", 3,
    "Crowbar", 3,
    "HuntingKnife", 3,
    "HandAxe", 2,
    "Bullhorn", 1,
    "Molotov", 1,
    "Axe", 0.5,
})

-- The food plant. It is the best place for food, but not a shop: about one thing in each container
goods("KhruschFlour", 2, {
    "Flour2", 16,
    "EmptySandbag", 12,
    "Sugar", 8,
    "Salt", 6,
    "BakingTray", 6,
    "Yeast", 5,
    "Apron_White", 4,
    "Rice", 3,
    "OatsRaw", 3,
    "Macaroni", 3,
    "Twine", 3,
})

goods("KhruschMeatFridge", 2, {
    "PorkChop", 14,
    "MincedMeat", 14,
    "Steak", 9,
    "Lard", 7,
    "Chicken", 6,
    "MuttonChop", 5,
})

-- The upper part of the same fridges. Vanilla would put ice cream there
goods("KhruschMeatFreezer", 1, {
    "MincedMeat", 9,
    "PorkChop", 9,
    "Steak", 5,
    "Chicken", 5,
    "MuttonChop", 4,
})

goods("KhruschMeatTable", 2, {
    "DishCloth", 10,
    "Apron_White", 8,
    "KnifeFillet", 6,
    "KitchenKnife", 6,
    "WoodenMallet", 5,
    "Whetstone", 5,
    "Gloves_Surgical", 5,
    "MeatCleaver", 3,
    "LargeKnife", 3,
})

goods("KhruschSausageFridge", 2, {
    "Sausage", 15,
    "Baloney", 13,
    "Salami", 12,
    "Ham", 8,
    "Bacon", 6,
})

goods("KhruschDairyTable", 2, {
    "Milk", 10,
    "Cheese", 9,
    "DishCloth", 8,
    "Butter", 7,
    "EmptyJar", 7,
    "Yoghurt", 6,
    "JarLid", 5,
    "Apron_White", 4,
    "Hat_SurgicalCap", 4,
})

goods("KhruschMilkCrate", 3, {
    "MilkBottle", 30,
    "Milk", 10,
    "Butter", 6,
})

goods("KhruschEggs", 3, {
    "Egg", 25,
    "Egg", 25,
    "EggCarton", 20,
    "TurkeyEgg", 5,
})

goods("KhruschWaterStore", 3, {
    "Bleach", 10,
    "WaterPurificationTablets", 8,
    "BucketEmpty", 8,
    "MetalPipe", 7,
    "Shoes_Wellies", 6,
    "PipeWrench", 5,
    "RubberHose", 5,
    "Boilersuit", 5,
    "Hat_BuildersRespirator", 4,
    "RespiratorFilters", 4,
    "Mop", 4,
    "Rope", 3,
    "Funnel", 3,
    "Plunger", 3,
})

goods("KhruschFreight", 2, {
    "EmptySandbag", 12,
    "Garbagebag", 8,
    "Twine", 7,
    "Broom", 6,
    "Bucket", 5,
    "Rope", 5,
    "Clipboard", 5,
    "Gloves_LeatherGloves", 5,
    "SheetPaper2", 5,
    "EmptyJar", 5,
    "DuctTape", 3,
    "Tarp", 3,
    "Salt", 3,
    "CannedMilk", 3,
    "CannedCornedBeef", 3,
    "Macaroni", 3,
})

-- lists("Name", chance, ...): containers that take one of these lists each
local function choice(name, chance)
    return { name = name, min = 0, max = 99, weightChance = chance }
end

local function lists(...)
    local args, names = { ... }, {}
    for i = 1, #args, 2 do
        names[#names + 1] = choice(args[i], args[i + 1])
    end
    return { procedural = true, procList = names }
end

table.insert(Distributions, {
    khruschhall = {
        wardrobe = lists("KhruschHallCoats", 100),
        dresser = lists("KhruschHallDrawer", 100),
        shelves = lists("KhruschHallShoes", 60, "KhruschHallDrawer", 40),
        cardboardbox = lists("CrateEmptyMixed", 60, "CrateNewspapers", 50, "CrateFootwearRandom", 40,
            "CrateRandomJunk", 30, "CrateClothesRandom", 30),
    },
    khruschroom = {
        wardrobe = lists("WardrobeGeneric", 100),
        dresser = lists("BedroomDresser", 100),
        sidetable = lists("BedroomSidetable", 60, "LivingRoomSideTable", 40),
        shelves = lists("LivingRoomShelf", 60, "ShelfGeneric", 40),
        dishescabinet = lists("DishCabinetGeneric", 100, "DishCabinetLiquor", 35),
        metal_shelves = lists("JanitorMisc", 60, "WardrobeGeneric", 40),
        cardboardbox = lists("CrateClothesRandom", 50, "CrateNewspapers", 50, "CrateLinens", 40,
            "CrateBooks", 30, "CrateMagazines", 30, "CrateRandomJunk", 30, "CrateToys", 20,
            "CratePhotos", 10, "CrateVHSTapes", 10),
    },
    -- Better flats
    khruschsalon = {
        dishescabinet = lists("DishCabinetLiquor", 60, "DishCabinetGeneric", 40),
        shelves = lists("LivingRoomShelfClassy", 100),
        sidetable = lists("LivingRoomSideTableClassy", 100),
    },
    khruschbedroom = {
        wardrobe = lists("WardrobeClassy", 100),
        dresser = lists("BedroomDresserClassy", 100),
        sidetable = lists("BedroomSidetableClassy", 100),
        clothingrack = lists("WardrobeClassy", 100),
        shelves = lists("KhruschHallShoes", 100),
    },
    khruschstudy = {
        shelves = lists("LivingRoomShelfClassy", 60, "LibraryBooks", 40),
        desk = lists("OfficeDeskHomeClassy", 100),
    },
    -- Civil defense
    khruschgasmasks = {
        militarylocker = lists("KhruschGasMasks", 100),
        militarycrate = lists("KhruschGasMasks", 60, "KhruschFilters", 40),
        counter = lists("KhruschGasMaskDesk", 100),
    },
    khruschsuits = {
        militarylocker = lists("KhruschProtectiveClothing", 70, "KhruschGasMasks", 30),
        militarycrate = lists("KhruschProtectiveClothing", 100),
        locker = lists("KhruschProtectiveClothing", 100),
        clothingrack = lists("KhruschProtectiveClothing", 100),
    },
    khruschradio = {
        desk = lists("ControlRoomCounter", 100),
        metal_shelves = lists("ControlRoomCounter", 60, "RadioFactoryComponents", 40),
    },
    khruschshelter = {
        militarylocker = lists("KhruschShelter", 100),
        militarycrate = lists("KhruschShelter", 100),
    },
    khruschrations = {
        metal_shelves = lists("KhruschRations", 60, "CrateCannedFood", 40),
        militarycrate = lists("KhruschRations", 60, "CrateCannedFood", 40),
    },
    khruschfilters = {
        militarycrate = lists("KhruschFilters", 100),
    },
    khruschrescue = {
        metal_shelves = lists("KhruschRescue", 100),
        militarycrate = lists("KhruschRescue", 100),
    },
    khruschriotgear = {
        locker = lists("PrisonRiotStorage", 60, "PoliceStorageArmor", 40),
        militarylocker = lists("PoliceStorageArmor", 100),
    },
    -- The power plant
    khruschworkclothes = {
        locker = lists("KhruschWorkClothes", 100),
    },
    -- The food plant
    khruschfreight = {
        metal_shelves = lists("KhruschFreight", 100),
        counter = lists("KhruschFreight", 60, "KhruschMeatTable", 40),
        crate = lists("KhruschFreight", 70, "CrateEmptyMixed", 30),
    },
    khruschbread = {
        metal_shelves = lists("KhruschFlour", 100),
        crate = lists("KhruschFlour", 100),
        counter = lists("BakeryKitchenTrays", 60, "BakeryKitchenCutlery", 40),
    },
    khruschmeat = {
        fridge = lists("KhruschMeatFridge", 100),
        freezer = lists("KhruschMeatFreezer", 100),
        counter = lists("KhruschMeatTable", 100),
        crate = lists("KhruschFreight", 100),
    },
    khruschsausage = {
        fridge = lists("KhruschSausageFridge", 100),
        freezer = lists("KhruschMeatFreezer", 100),
        counter = lists("KhruschMeatTable", 100),
        crate = lists("KhruschFreight", 100),
    },
    khruschdairy = {
        counter = lists("KhruschDairyTable", 100),
        crate = lists("KhruschMilkCrate", 100),
    },
    khruscheggs = {         -- on a poultry farm
        fridge = lists("KhruschEggs", 100),
        freezer = lists("KhruschMeatFreezer", 100),
        metal_shelves = lists("KhruschFreight", 60, "CrateAnimalFeed", 40),
    },
    -- The water station
    khruschwater = {
        crate = lists("KhruschWaterStore", 75, "KhruschFreight", 25),
        metal_shelves = lists("KhruschWaterStore", 100),
    },
    khruschchlorine = {
        militarylocker = lists("KhruschGasMasks", 50, "KhruschFilters", 50),
    },
    -- Survivors
    khruschcampfood = {
        crate = lists("KhruschCampFood", 100),
        cardboardbox = lists("KhruschCampFood", 60, "CrateEmptyTinCans", 40),
    },
    khruschcampmedical = {
        cardboardbox = lists("KhruschCampMedical", 100),
    },
    khruschcampwork = {
        crate = lists("CrateToolsOld", 40, "CrateLumber", 40, "CrateRandomJunk", 20),
        cardboardbox = lists("CrateRandomJunk", 100),
    },
    khruschcampwatch = {
        locker = lists("KhruschCampWatch", 60, "KhruschHallCoats", 40),
        crate = lists("KhruschCampWatch", 100),
    },
    khruschcampgarden = {
        crate = lists("CrateGardening", 70, "CrateFertilizer", 30),
    },
    -- Containers that vanilla's rooms lack
    changeroom = {          -- cloakrooms
        clothingrack = lists("KhruschHallCoats", 70, "KhruschHallShoes", 30),
    },
    greenhouse = {
        metal_shelves = lists("CrateGardening", 60, "CrateFertilizer", 30, "ToolStoreFarming", 30),
        toolcabinet = lists("ToolCabinetFarming", 100),
    },
})

-- ---------------------------------------------------------------------------------------
-- Shorter lists
-- ---------------------------------------------------------------------------------------
-- To fill a container, the game goes through its whole list a few times over and rolls for every item in it.
-- For one of vanilla's wardrobes that is 877 rolls, for a rubbish bin 1,270, and here every few steps load
-- hundreds of containers. So the long lists are cut into parts, once all mods have added what they add. A
-- container draws from one part, and goes through it once; the chances are as much higher. What people find
-- stays the same on average.
local COMMON = { "khruschroom", "khruschhall", "kitchen", "bathroom", "garbage", "storageunit", "janitor",
    "laundry", "post", "all" }  -- rooms with nearly all of the block's containers. "all" is for what they lack
local PART = 60                 -- items in a part, about
local HIGHEST = 50              -- percent: a higher chance becomes several smaller ones

-- { item, chance in one go, is it junk }, for all that a list holds
local function contents(list)
    local all = {}
    for _, from in ipairs({ list, list.junk or {} }) do
        local rolls, items = tonumber(from.rolls) or 0, from.items or {}
        for i = 1, #items - 1, 2 do
            local chance = rolls * (tonumber(items[i + 1]) or 0)
            if chance > 0 then all[#all + 1] = { items[i], chance, from ~= list } end
        end
    end
    return all
end

local function add(items, item, chance)
    local times = math.ceil(chance / HIGHEST)
    for _ = 1, times do
        items[#items + 1] = item
        items[#items + 1] = chance / times
    end
end

-- Cuts a list into parts, or only rewrites it for one go. Returns the names of the new lists
local cuts = {}
local function cut(name, list, whole)
    local key = name .. (whole and "_whole" or "")
    if not cuts[key] then
        local all, parts, names = contents(list), {}, {}
        for i = 1, whole and 1 or math.max(1, math.ceil(#all / PART)) do
            local part = {}
            for k, v in pairs(list) do part[k] = v end          -- isTrash, ignoreZombieDensity and the like
            part.rolls, part.items, part.junk = 1, {}, { rolls = 1, items = {} }
            parts[i], names[i] = part, "Khrusch_" .. key .. "_" .. i
            ProceduralDistributions.list[names[i]] = part
        end
        for i, one in ipairs(all) do
            local part = parts[(i - 1) % #parts + 1]
            add(one[3] and part.junk.items or part.items, one[1], one[2] * #parts)
        end
        cuts[key] = names
    end
    return cuts[key]
end

-- The lists that containers of one kind choose from, with their parts in place of the long ones. A list that
-- such a room must have, or that goes with one kind of furniture, stays in one piece
local function shorter(from)
    local new = {}
    for _, old in ipairs(from.procList) do
        local list = ProceduralDistributions.list[old.name]
        local whole = (old.min or 0) > 0 or not old.weightChance or old.forceForTiles or old.forceForRooms
            or old.forceForZones or old.forceForItems
        local names = list and not list.onlyOne and cut(old.name, list, whole) or { old.name }
        for _, name in ipairs(names) do
            local one = {}
            for k, v in pairs(old) do one[k] = v end
            one.name = name
            one.weightChance = old.weightChance and old.weightChance * 20 / #names      -- the game cuts off fractions
            new[#new + 1] = one
        end
    end
    return { procedural = true, procList = new }
end

-- Bags have no lists to choose from. A rubbish bag goes through 1,126 things three times over, for one that is
-- in there on average. Here it gets a sample of them, another one each time the game starts
local function sample(list)
    local all, total, items = contents(list), 0, {}
    for _, one in ipairs(all) do total = total + one[2] end
    local sum, next = 0, ZombRandFloat(0, 1)
    for _, one in ipairs(all) do
        sum = sum + one[2] / total * PART
        while next < sum do
            add(items, one[1], total / PART)
            next = next + 1
        end
    end
    return { rolls = 1, items = items, junk = { rolls = 1, items = {} },
        ignoreZombieDensity = list.ignoreZombieDensity }
end

-- Containers that vanilla has an empty list for in such a room, or one that doesn't exist. Vanilla's rooms are merged
-- after ours and would win, so these are put in when all is merged
local INSTEAD = {
    secondaryclassroom = { desk = lists("KhruschSchoolDesk", 100) },
    elementaryclassroom = { desk = lists("KhruschSchoolDesk", 100) },
    classroom = { desk = lists("KhruschSchoolDesk", 100) },
    daycare = { locker = lists("KhruschChildLocker", 100), freezer = lists("FreezerIceCream", 100) },
    breakroom = { freezer = lists("FreezerGeneric", 60, "FreezerIceCream", 40) },
    bar = { freezer = lists("FreezerIceCream", 60, "FreezerFrozenFood", 40) },
    conveniencestore = { freezer = lists("FreezerIceCream", 60, "FreezerFrozenFood", 40) },
    grocery = { freezer = lists("FreezerFrozenFood", 70, "FreezerIceCream", 30) },
    cafeteriakitchen = { stove = lists("StoveGeneric", 100) },
    laboratory = { freezer = lists("FridgeMedical", 100) },
    medicalstorage = { freezer = lists("FridgeMedical", 100) },
    office = {
        freezer = lists("FreezerIceCream", 100),
        dishescabinet = lists("DishCabinetLiquor", 70, "DishCabinetGeneric", 30),       -- the director's
    },
    photoroom = { counter = lists("CameraStoreShelves", 60, "CratePhotos", 40) },
    pawnshop = { cardboardbox = lists("CrateRandomJunk", 60, "CrateBooks", 40) },
}

local function fillGaps()
    local rooms = SuburbsDistributions
    for room, kinds in pairs(INSTEAD) do
        rooms[room] = rooms[room] or {}
        for kind, from in pairs(kinds) do rooms[room][kind] = from end
    end
end

-- For the game the kitchen of a flat is part of its room (Tools/kit.py, flat_rooms). And there are floors of
-- kitchens that only lead into kitchens, whose name tells ProjectKhrusch_IndoorZombies.lua to be sparing
local function addKitchens()
    local rooms = SuburbsDistributions
    for _, kind in ipairs({ "counter", "stove", "freezer" }) do rooms.khruschroom[kind] = rooms.kitchen[kind] end
    rooms.khruschkitchens = rooms.kitchen
end

local function shorten()
    local rooms = SuburbsDistributions
    for _, name in ipairs(COMMON) do
        local room, new = rooms[name] or {}, {}
        for kind, from in pairs(room) do
            if type(from) == "table" and from.procedural and from.procList then new[kind] = shorter(from) end
        end
        for kind, from in pairs(new) do room[kind] = from end
        rooms[name] = room
    end
    for _, kind in ipairs({ "bin", "dumpster" }) do     -- the game has one long list for all of them, not a choice
        local parts = {}
        for i, name in ipairs(cut(kind, rooms.all[kind])) do parts[i] = choice(name, 1) end
        rooms.garbage[kind] = { procedural = true, procList = parts }
    end
    rooms.Bag_TrashBag = sample(rooms.Bag_TrashBag)
end

-- What hangs on a clothes rail that isn't empty: the picture for a full one and for one with little on it. Vanilla has
-- dresses for a party everywhere. Here they are only in shops. In a store of protective suits it is those, and
-- everywhere else dresses and jackets in the colours of coats
local function hangClothes()
    local rails = { VERSION = 1 }
    local function pair(tileset, many, few) return { tileset .. many, tileset .. few } end
    for k, rail in ipairs({ 50, 51, 48, 49 }) do            -- as in Tools/tile_props.py, HANGERS
        local i, dress = k - 1, ({ 26, 27, 24, 25 })[k]
        local suit = k > 2 and i + 2 or i
        rails["location_shop_generic_01_" .. rail] = {
            { name = "khruschsuits", tiles = pair("khrusch_clothes_01_", suit, suit + 2) },
            { name = "clothingstore", tiles = pair("clothing_01_", dress, dress + 4) },
            { name = "clothingstore", tiles = pair("clothing_02_", dress, dress + 4) },
            { name = "other", tiles = pair("khrusch_clothes_02_", i, i + 4) },
            { name = "other", tiles = pair("khrusch_clothes_02_", i + 8, i + 12) },
        }
    end
    getContainerOverlays():addOverlays(rails)
end

Events.OnPostDistributionMerge.Add(function()
    addKitchens()
    if not string.find(tostring(getWorld():getMap()), "ProjectKhrusch", 1, true) then return end
    local started = getTimestampMs()
    hangClothes()
    fillGaps()
    local ok, err = pcall(shorten)
    print("ProjectKhrusch: " .. (ok and "made lists of loot shorter in " .. getTimestampMs() - started .. " ms"
        or "making lists of loot shorter failed: " .. tostring(err)))
end)
