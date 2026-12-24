-- ProjectKhrusch: what people keep in the flats.
--
-- The game picks loot by a room's internal name. Vanilla's "hall" is a utility closet, full of
-- tools and scrap, and its living room has nowhere to sleep, so the flats use names of their own:
--   khruschhall   coats, shoes and small things by the door
--   khruschroom   the room where people live and sleep; also the caretaker's post
-- Containers that aren't listed here fall back on vanilla's lists for any room.
--
-- Shops, wards, classrooms and the like have vanilla's names, and with them vanilla's loot. The last
-- entries only add containers that vanilla doesn't have in such rooms.

require "Items/Distributions"
require "Items/ProceduralDistributions"

local list = ProceduralDistributions.list

list.KhruschHallCoats = {
    rolls = 4,
    items = {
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
    },
    junk = { rolls = 1, items = {} }
}

list.KhruschHallDrawer = {
    rolls = 4,
    items = {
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
    },
    junk = { rolls = 1, items = {} }
}

list.KhruschHallShoes = {
    rolls = 3,
    items = {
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
    },
    junk = { rolls = 1, items = {} }
}

-- lists("Name", chance, ...): containers that take one of these lists each
local function lists(...)
    local args, names = { ... }, {}
    for i = 1, #args, 2 do
        names[#names + 1] = { name = args[i], min = 0, max = 99, weightChance = args[i + 1] }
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
    changeroom = {          -- cloakrooms
        clothingrack = lists("KhruschHallCoats", 70, "KhruschHallShoes", 30),
    },
    greenhouse = {
        metal_shelves = lists("CrateGardening", 60, "CrateFertilizer", 30, "ToolStoreFarming", 30),
        toolcabinet = lists("ToolCabinetFarming", 100),
    },
})
