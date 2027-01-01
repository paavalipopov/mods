-- ProjectKhrusch: who the zombies of a hospital, a school or a market were.
--
-- The map's objects.lua lays a zone over most floors that aren't flats, with one of these names. The game
-- dresses a zombie there from the list: each outfit has a chance in percent, sometimes only in some rooms.
-- The rest wear everyday clothes.

require "NPCs/ZombiesZoneDefinition"

-- Outfits that vanilla has only for men or only for women. A zombie of the other sex would get any outfit
-- at all, down to costumes
local ONLY = { OfficeWorker = "male", InmateKhaki = "male", Inmate = "male", PrisonGuard = "male",
    Security = "male", MetalWorker = "male", Mechanic = "male", ConstructionWorker = "male", Foreman = "male",
    OfficeWorkerSkirt = "female", DressNormal = "female" }

-- crowd("Name", outfit, chance, rooms or nil, ...)
local function crowd(name, ...)
    local args, list = { ... }, {}
    for i = 1, #args, 3 do
        list["Outfit" .. (i + 2) / 3] = { name = args[i], chance = args[i + 1], room = args[i + 2] or nil,
            gender = ONLY[args[i]] }
    end
    ZombiesZoneDefinition["Khrusch" .. name] = list
end

local COOKS = "cafeteriakitchen;kitchen"

crowd("Hospital",
    "HospitalPatient", 30, "hospitalroom;hall;bathroom;cafeteria;waitingroom",
    "HospitalPatientBathrobe", 15, "hospitalroom;hall;bathroom;cafeteria",
    "Nurse", 18, false,
    "Doctor", 10, false,
    "Pharmacist", 40, "pharmacy",
    "Cook_Generic", 50, COOKS)
crowd("School",
    "Student", 30, false,
    "Young", 12, false,
    "Teacher", 12, false,
    "HonorStudent", 8, false,
    "ShellSuit_Blue", 15, "gym;schoolgymstorage",
    "Cook_Generic", 50, COOKS)
crowd("Defense",
    "HazardSuit", 25, "khruschgasmasks;khruschsuits;bathroom;laboratory;khruschfilters",
    "HazardSuit", 5, "hall",
    "Fireman", 50, "khruschrescue",
    "Doctor", 25, "medical;laboratory",
    "Nurse", 35, "medical",
    "Police", 25, "policestorage;hall;lobby",
    "OfficeWorker", 25, "office;officestorage;khruschsirens;khruschradio;classroom;breakroom",
    "OfficeWorkerSkirt", 25, "office;officestorage;khruschsirens;khruschradio;classroom;breakroom",
    "Bedroom", 20, "khruschshelter")
crowd("Police",
    "Police", 40, false,
    "Detective", 12, false,
    "OfficeWorker", 8, false,
    "InmateKhaki", 15, "interrogationroom;hall")
crowd("Prison",
    "InmateKhaki", 45, "prisoncells;hall;hallway;bathroom",
    "Inmate", 30, "prisoncells;hall;hallway;bathroom",
    "PrisonGuard", 20, "hall;hallway;storage")
crowd("Market",
    "Waiter_Market", 20, false,
    "Pharmacist", 40, "pharmacy",
    "Security", 4, "hall;hallway")
crowd("Kindergarten",
    "Teacher", 35, "daycare;hall",
    "Nurse", 50, "medicaloffice",
    "Cook_Generic", 50, COOKS)
crowd("Canteen",
    "Cook_Generic", 60, COOKS,
    "Waiter_Diner", 15, "cafeteria;hall")
crowd("Library",
    "Student", 20, false,
    "Teacher", 15, false,
    "Retiree", 20, false)
crowd("Baths",
    "Bathrobe", 30, "bathroom;changeroom;hall",
    "Naked", 35, "bathroom;changeroom",
    "Swimmer", 8, "bathroom;changeroom")
crowd("Pool",
    "Swimmer", 40, "khruschpool;bathroom;changeroom",
    "Bathrobe", 12, "bathroom;changeroom;khruschpool",
    "ShellSuit_Blue", 30, "gym;recreation;schoolgymstorage",
    "ShellSuit_Blue", 12, false,
    "Doctor", 25, "medical;medicaloffice",
    "Cook_Generic", 50, COOKS,
    "Bedroom", 30, "bedroom")
crowd("Housing",
    "OfficeWorker", 25, "office;officestorage;hall",
    "OfficeWorkerSkirt", 25, "office;officestorage;hall",
    "MetalWorker", 40, "toolstorestorage;electronicsstorage;carpentryworkshop",
    "Mechanic", 20, "toolstorestorage;electronicsstorage",
    "Sanitation", 5, false)
crowd("Club",
    "Classy", 12, false,
    "DressNormal", 10, false,
    "Retiree", 20, "recreation",
    "Waiter_Classy", 40, "bar")
crowd("Services",
    "OfficeWorkerSkirt", 10, false)
crowd("Post",
    "Postal", 45, "post;poststorage",
    "OfficeWorkerSkirt", 35, "office",
    "OfficeWorker", 15, "office;officestorage")
crowd("Dormitory",
    "Student", 20, false,
    "Young", 15, false,
    "ShellSuit_Blue", 8, false,
    "Bedroom", 25, "bedroom")
crowd("Rich",
    "Classy", 25, false,
    "OfficeWorker", 15, false,
    "Retiree", 12, false,
    "DressNormal", 12, false,
    "Bathrobe", 40, "khruschbedroom;bathroom")

crowd("Offices",
    "OfficeWorker", 40, false,
    "OfficeWorkerSkirt", 45, false,
    "Classy", 8, false,
    "Security", 5, "hall")
crowd("Bureau",
    "Pharmacist", 70, "controlroom",            -- white coats, as people wore them beside a computer
    "OfficeWorker", 30, false,
    "OfficeWorkerSkirt", 25, false,
    "Teacher", 12, false)
crowd("Plant",
    "MetalWorker", 30, "metalfabrication;factorystorage;electronicsstorage;khruschworkclothes;hall;hallway;cafeteria",
    "Mechanic", 20, "metalfabrication;factorystorage;electronicsstorage;khruschworkclothes;hall;hallway;cafeteria",
    "Foreman", 6, "metalfabrication;hall;hallway",
    "OfficeWorker", 35, "office;officestorage;controlroom;classroom;secondaryclassroom;hall",
    "OfficeWorkerSkirt", 30, "office;officestorage;controlroom;classroom;secondaryclassroom;hall;laboratory",
    "Security", 60, "policeoffice",
    "Doctor", 25, "medical;medicaloffice;laboratory",
    "Cook_Generic", 50, COOKS)
crowd("Sewing",
    "DressNormal", 40, false,
    "Bathrobe", 20, "tailoringworkshop;tailoringstore;clothingstore;changeroom",        -- passes for a work coat
    "Retiree", 10, "tailoringworkshop;hall;cafeteria",
    "Mechanic", 8, "tailoringworkshop;hall",
    "Foreman", 6, "tailoringworkshop;hall",
    "OfficeWorker", 25, "office;officestorage",
    "OfficeWorkerSkirt", 40, "office;officestorage",
    "Doctor", 40, "medical",
    "Cook_Generic", 50, COOKS)
crowd("Food",
    "Cook_Generic", 35, "khruschbread;khruschmeat;khruschsausage;khruschdairy;bakery;bakerykitchen;cafeteriakitchen",
    "Sanitation", 12, "khruschfreight;khruschmeat;laundry;janitor",
    "MetalWorker", 12, "khruschfreight;carpentryworkshop;toolstore",
    "Foreman", 4, "khruschfreight;khruschbread;hall",
    "OfficeWorker", 25, "office;officestorage",
    "OfficeWorkerSkirt", 40, "office;officestorage",
    "Doctor", 40, "medical;laboratory",
    "DressNormal", 8, false)
crowd("Water",
    "MetalWorker", 25, "metalfabrication;factorystorage;electronicsstorage;khruschworkclothes;khruschwater;khruschchlorine;hall;cafeteria",
    "Mechanic", 20, "metalfabrication;factorystorage;electronicsstorage;khruschworkclothes;khruschwater;khruschchlorine;hall;cafeteria",
    "Sanitation", 15, "metalfabrication;factorystorage;khruschwater;khruschchlorine;hall",
    "Foreman", 5, "metalfabrication;khruschwater;hall",
    "Pharmacist", 30, "laboratory;khruschwater",
    "OfficeWorker", 30, "office;officestorage;controlroom;secondaryclassroom;hall",
    "OfficeWorkerSkirt", 35, "office;officestorage;controlroom;secondaryclassroom;hall;laboratory",
    "Doctor", 25, "medical;laboratory",
    "Cook_Generic", 50, COOKS,
    "DressNormal", 6, false)
crowd("Radio",
    "DressNormal", 30, "factorystorage;electronicsstorage;metalfabrication;laboratory;hall;cafeteria;changeroom;khruschworkclothes",
    "Pharmacist", 30, "factorystorage;electronicsstorage;metalfabrication;laboratory;hall;cafeteria",        -- white coats
    "Mechanic", 12, "factorystorage;metalfabrication;storage;hall;cafeteria;khruschworkclothes",
    "MetalWorker", 8, "factorystorage;metalfabrication;storage;hall",
    "Foreman", 4, "factorystorage;hall",
    "OfficeWorker", 30, "office;officestorage;khruschradio;electronicstore;hall",
    "OfficeWorkerSkirt", 40, "office;officestorage;khruschradio;electronicstore;hall",
    "Cook_Generic", 50, COOKS,
    "DressNormal", 6, false)
crowd("Printing",
    "MetalWorker", 20, "factorystorage;metalfabrication;storage;carpentryworkshop;hall;cafeteria;khruschworkclothes",
    "Mechanic", 20, "factorystorage;metalfabrication;storage;carpentryworkshop;hall;cafeteria;khruschworkclothes",
    "DressNormal", 30, "toystore;bookstore;tailoringworkshop;furniturestore;hall;cafeteria;changeroom",
    "Retiree", 10, "toystore;bookstore;tailoringworkshop;furniturestore;carpentryworkshop;hall",
    "Foreman", 5, "factorystorage;carpentryworkshop;furniturestore;hall",
    "OfficeWorker", 30, "office;officestorage;bookstore;hall",
    "OfficeWorkerSkirt", 40, "office;officestorage;bookstore;hall",
    "Cook_Generic", 50, COOKS,
    "DressNormal", 6, false)
crowd("Builders",
    "ConstructionWorker", 70, false,
    "Foreman", 8, false)
crowd("Dummies",                               -- the same clothes as the dummies among them
    "Bathrobe", 25, false,
    "OfficeWorker", 25, false,
    "OfficeWorkerSkirt", 20, false,
    "DressNormal", 20, false,
    "Retiree", 15, false)
crowd("Camp",
    "Evacuee", 15, false,
    "Hobbo", 12, false,
    "Survivalist", 8, false,
    "Survivalist02", 8, false,
    "Survivalist03", 8, false,
    "Bedroom", 10, "khruschroom;khruschhall")

-- Vanilla has bathrobes in bathrooms. In a flat that is the hall, which the bathroom is part of (kit.py,
-- flat_rooms)
table.insert(ZombiesZoneDefinition.Default, { name = "Bathrobe", chance = 4, room = "khruschhall" })
