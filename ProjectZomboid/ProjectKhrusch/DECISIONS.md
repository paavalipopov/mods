# ProjectKhrusch decisions

Why things are the way they are: what was decided, what it was chosen over, and what was measured.

- Add an entry when a decision is made, and when a test rules something out.
- Numbers never change, because other files refer to them.
- When a decision is replaced, keep its entry and name the new one.
- Wishes go into `IDEAS.md`, checks for the game into `TESTING.md`.

Times come from the test laptop, pc-brick, unless an entry says otherwise. Its speed varies a lot, so only numbers from the same test compare.

| | Decision | Status |
|---|---|---|
| **Map and generator** | | |
| 010 | We write the map files ourselves | in use |
| 011 | A grid of 64 squares | in use |
| 012 | The same rules always give the same map | in use |
| 013 | Big places take whole wings | in use |
| 043 | Several kinds of factory | in use |
| 071 | Six kinds of farm | in use |
| 072 | A water station with real water | in use |
| 073 | A radio plant around a tower, and a printing house | in use |
| 001 | Where the mod's files go | in use |
| 034 | Generated files stay out of Git | in use |
| 005 | At most two render workers | in use |
| **Size and speed** | | |
| 014 | One building per crossing | in use without 035 |
| 002 | Two rooms per flat | in use |
| 015 | 33 × 33 courtyards | replaced by 041 |
| 041 | 22 × 22 parts for the endless block | in use |
| 017 | Loot lists cut into parts | in use |
| 053 | No container is empty by mistake | in use |
| 054 | How much memory the block takes | in use |
| 055 | One animal of each kind behind the loading screen | in use |
| 036 | The game keeps saving its list of rooms | in use, replaces 008 |
| 038 | One building for the endless block | in use in 035 |
| 080 | Both rooms of the block are near the player | in use in 035 |
| 008 | Saves and the regular pause | replaced by 036 |
| **Edges** | | |
| 035 | The building never ends | in use |
| 042 | The block gets stranger by chance, once for each place | in use, with the chances of 063 |
| 063 | Strangeness grows like the number of zombies | in use |
| 064 | Strange things creep in where somebody has been | in use |
| 065 | Where people live, it stays calm | in use |
| 079 | Strange things go out with the rubbish | in use |
| 058 | The printer and the game never read at the same time | in use in 035 |
| 074 | A world can go on after the game was closed or has crashed | in use in 035 |
| 009 | Opposite stair halls are connected | in use without 035 |
| 006 | What happens at the edges | replaced by 035 |
| 024 | The ground floor and the roof stay | in use |
| **Zombies** | | |
| 016 | Our script places all zombies | in use |
| 026 | A horde's leader is a point | in use |
| 027 | Hordes limit their own size | in use |
| 059 | A mannequin in your clothes leads a horde | in use |
| 061 | The strangest places have mannequins instead of zombies | in use |
| 066 | Hordes try several gates before they break one | in use |
| 077 | Zombies and hordes grow in number with the sandbox | in use |
| **Stairs, doors, light, weather** | | |
| 022 | Stairs that go in circles | in use |
| 023 | Falls that go in circles | in use |
| 025 | Locks, and keys on zombies | in use |
| 044 | Bars that open from one side | in use |
| 018 | A script lights the red lamps | in use |
| 007 | Two warm lamps on the boiler deck | in use |
| 056 | Red lamps give strange places away | in use |
| 057 | Hot and cold floors | in use, where 064 puts them |
| 019 | A script holds the fog | in use |
| 067 | The yards are deadly | in use |
| 069 | The fumes of a generator fill one floor, not the block | in use |
| 078 | Power plants can run again | in use |
| 075 | Light switches beside the door | in use |
| 081 | Lamps stay as somebody left them | in use in 035 |
| 083 | Chance without a pattern | in use in 035 |
| 070 | No trodden path along the walls | tried and dropped |
| **Look and words** | | |
| 020 | Our own tiles | in use |
| 021 | Dummies are flat pictures | in use |
| 040 | Mannequins that move are still tiles | in use |
| 047 | Mannequins shatter into plaster, and can darken one's sight | in use |
| 060 | Mannequins stand beside you all at once | in use |
| 082 | Mannequins come while you sleep | in use |
| 062 | Ice and steam show what a floor is like | in use, where 064 puts them |
| 003 | The layout of the power plant | in use |
| 031 | How the plant's machines are drawn | in use |
| 037 | Steel, concrete and less dirt | in use |
| 028 | Names belong to the wings | in use without 035 |
| 039 | Names belong to the stair halls | in use in 035 |
| 045 | Places have their names outside, by the gates | in use in 035 |
| 046 | Windows that are only painted | in use |
| 084 | Flats that show who lived there | in use |
| 029 | Official texts know nothing of strange floors | in use |
| 030 | No more systems than needed | in use, but for the yards (067) |
| 068 | The player doesn't comment on what happens | in use |
| 048 | Two strange floors in place of the one with all the doors | in use |
| 050 | A floor full of rats | in use |
| 051 | Plaster that grows | in use |
| 052 | Marks on the floor | in use |
| **Tests** | | |
| 004 | Tests run in a folder of their own | in use |
| 032 | The game isn't decompiled | in use |
| 033 | The test laptop keeps Windows | in use |
| 049 | A test window with cheats of its own | in use, off by default since 076 |
| 076 | What friends get | in use |

## Map and generator

### 010 We write the map files ourselves (Dec 20)

- **Decided:** `lotfile.py` and `lotgen.py` write the game's map files directly.
- **Why:** there were no editor tools for Build 42. Those for Build 41 only know cells of 300 × 300, the game has 256 × 256.
- **Instead of:** drawing buildings in BuildingEd and exporting them with WorldEd. The BuildingEd templates are only for looking at.
- **Checked:** vanilla cells come out byte for byte the same after reading and writing them.

### 011 A grid of 64 squares (Dec 15 to 23)

- **Decided:** flats are 7 × 6, corridors 3 wide, wings 49 × 15, crossings 15 × 15, courtyards 49 × 49.
- **Why:** 64 divides the 256 of a cell. The block starts at (64, 64), so no wing or crossing lies across a cell border, and each cell can be written on its own.
- **Instead of:** flats of 10 × 10, which felt too big.
- **Look again when:** anything should cross a cell border. A building may do that, but it made loading slow (see 014).

### 012 The same rules always give the same map (Dec 19)

- **Decided:** everything random is seeded with its own name, such as the wing, floor and flat.
- **Why:** a rebuild must not change a world that somebody plays in, and in multiplayer everybody needs the same map.
- **Costs:** when the rules change, worlds made before don't fit any more.

### 013 Big places take whole wings (Dec 16 to 25)

- **Decided:** a hospital, a school or the police take a whole wing over all floors. A factory or a power plant takes a courtyard and its four wings. Everything else takes single floors.
- **Why:** Pavel wanted factory wings to be nothing but factory.
- **Rule:** the corridor stays in line with the crossings, so players and hordes can pass on every floor. Corridors that don't lead straight through are called `hallway`, and hordes leave them out.

### 043 Several kinds of factory (Dec 30)

- **Wanted** (Pavel, Dec 30): the same factory in several places is part of the spookiness, but there should be other kinds later.
- **Decided:** every kind has the same outline, a courtyard with its four wings, and its own function. `WORKS` in `khrusch_block.py` lists them, `SHARES` in `build_map.py` says how often each comes in a district: 0.75 for each kind.
- **The sewing factory** (Codex) has six closed halls instead of one that is open to the roof, so each floor can have doors to the stair halls.
- **The swimming pool** (Dec 31) has the same outline too, so it is in `WORKS` although nothing is made there. Its basin is as deep as a floor: the bottom is on А, the deck on Б, and the platforms of its tower are on В, Г and Д. The edge of the basin has no railing, and stairs in this game only climb north or west, so there are steps at its north edge alone. Zombies fall in, and so does whoever doesn't look.
- **The food plant** (Dec 31, Codex) began as a bakery with five floors of bread. Pavel wanted a whole food plant, so that every floor has a trade of its own. Its rooms have names of their own, because vanilla's shops and kitchens would fill the 1,000 containers with hundreds of kilos of food: a container holds about one thing, which makes some 110 pieces of meat and 50 of sausage in a plant.
- **At home** (`BIG`): three of each kind, on a loose grid around the factory in the middle, but not where a wing would lie across a cell border.

### 071 Six kinds of farm (Dec 31)

- **Wanted** (Pavel, Dec 30): more farms. `INDUSTRIAL_COURTYARDS.md` asks for farms that differ.
- **Decided:** a farm is still four plots of 20 × 20 squares around the crossing of the paths. Its kind says which plots: mixed as before, or milk, poultry, vegetables, meat, or given up. At home there are 26 farms, and the mixed ones are the most frequent.
- **Why plots:** every plot can stand in every corner, so a few more of them make many farms that differ, and the ways in and out always stay free.
- **Given up because of the fog:** these have no animals, and the fog of the yards is there. So a yard can hold something worth the risk, here tools, without another system.
- **Which yards are clean** now stands in `ProjectKhrusch_Layout.lua`. Before, a farm with a canteen in one of its wings counted as a canteen, and its animals stood in the fog: seven of 26.
- **Tiles of our own** (`tile_farm.py`): a grain bin, milk cans, a stall for milking, trays of eggs, tables with seedlings, a feed hopper and a hay rack.

### 001 Where the mod's files go (Dec 20 to 23)

- **Decided:** the map, depth maps and `tileGeometry.txt` go into `common/media`, tiles and Lua into `42.0/media`.
- **Why:** with the map only in `42.0`, the game skipped the choice of worlds. It ignored depth maps there, so things were drawn in the wrong order.
- **Look again when:** a new game version finds maps differently.

### 034 Generated files stay out of Git (Dec 20)

- **Decided:** the map, the texture pack and the `.tiles` file are built, not committed.
- **Why:** the full map is about 350 MB and takes 10 to 14 minutes to build. The rules that make it are in Git.
- **Watch out:** a small test build also rewrites `MapLabel.json`. Build the full map before committing that file.

### 005 At most two render workers (Dec 29)

- **Decided:** `tile_power.py` draws with two processes at most.
- **Why:** with one per processor, drawing the plant's machines ran out of memory on Windows.
- **Costs:** time on bigger computers.
- **Also:** read the sprite index before starting the workers of a map check, because they can't start workers of their own.

### 072 A water station with real water (Dec 31)

- **Wanted** (Pavel, Dec 30 and 31): more kinds of whole-block buildings, and floors with other plans. `INDUSTRIAL_COURTYARDS.md` suggests two parallel halls for a water station.
- **Decided:** the way of the water leads down through the building, and every floor is another step: settling tanks, filters, pumps, reservoir. The halls over the tanks are three floors high. Bridges cross them at another place on each floor.
- **Real water:** a floor tile with the properties of vanilla's water is water for the game, on every floor and indoors: 10,000 units, and nobody can walk on it. So the basins need no script. All of it must be boiled: even a tile without the property `taintedWater` fills a bottle with tainted water, only the menu doesn't say so. The game offers fishing there as well.
- **Nobody gets in, so nobody has to get out:** somebody who fell from a bridge could turn in his square of water, but not leave it. Pavel wanted no script for that. So the railings of the bridges have a wire mesh and can't be climbed (`khrusch_railings_02`).
- **Chlorine stores** hold gas masks and filters, which help in the yards (067). So there is a reason to come.
- **Cheap:** nine or ten zombies on the footways of a floor, no light or sound of its own.
- **At home** there are two, not three: they are big, and ordinary parts get rare.

### 073 A radio plant around a tower, and a printing house (Dec 31)

- **Wanted:** halls with other floor plans (`INDUSTRIAL_COURTYARDS.md`). Codex built both from `TASK_RADIO_PLANT.md` and `TASK_PRINTING_HOUSE.md`.
- **The radio plant** has a tower of 17 × 17 squares in an open hall. On each floor two bridges lead to it, always from other sides.
- **The printing house** isn't symmetric: a press hall open to the roof on one side, workshops on top of each other on the other, and a furnished flat with two walls among the shelves.
- **Mannequins:** nine in the toy workshop, where they were made. They are like those in ordinary flats, so one in five is awake.
- **Very big rooms** have fewer zombies for their size. A room of more than 1,000 squares counts as a factory hall, or there would be 50 on each floor of the workshops.
- **At home** there are 21 whole-block buildings of eight kinds now: three each of the older ones, two each of the new ones. They take 84 of 484 parts.

## Size and speed

### 014 One building per crossing (Dec 24)

- **Decided:** each crossing is one building for the game, with the wings to its west and north, about 700 rooms.
- **Why:** the game makes all rooms of a building at once when its first square loads.

| Buildings | What happened |
|---|---|
| the whole block as one | a new area took 11 s to load, worst frame 2 s |
| one per cell | 63 to 73 frames over 50 ms in 200 squares |
| one per wing | 26 to 42 such frames, but the game crashed once in about 40 long jumps |
| one per crossing | about as fast, and no such crash since |

- **Rule:** two buildings may only meet inside a piece of 8 × 8 squares. Otherwise two of the game's threads can trip over each other. `Block.parting` checks it.

### 002 Two rooms per flat (Dec 24)

- **Decided:** for the game, the kitchen is part of the living room and the bathroom part of the hall.
- **Why:** the game writes a list of all rooms every 8 squares. This cut it from 757,799 rooms to 417,475.
- **Costs:** the two share one light switch.
- **Instead of:** one room per flat. It looks right too, but then the hall's cupboards couldn't have loot of their own.

### 015 33 × 33 courtyards (Dec 24)

- **Decided:** 33 × 33 courtyards on 9 × 9 cells, about 153,000 flats.
- **Why:** Pavel wanted two or three times the 17 × 17 of the day before. At the start the game used 2.1 of its 3 GB with the first version, so there isn't room for much more.
- **Costs:** about 350 MB, 45 to 110 s until a world is loaded, and the list of rooms (036).
- **Replaced:** with 035 the map can be smaller (041).

### 041 22 × 22 parts for the endless block (Dec 30)

- **Decided:** `build_map.py --courts 23 --endless` makes the parts: 22 × 22 of them, with one factory, one power plant and up to 24 of each other place. The home region is a copy of all of them.
- **Why:** the map only has to hold enough different parts now. This is less than half of 33 × 33, so it takes 170 MB instead of 350 and 8 minutes to build instead of 14.
- **Of the 484 parts,** 95 are strange (042). Special places come 1.5 to 6 times in a district of 11 × 11.
- **Rule:** the number of courtyards must be odd, and half of it (rounded down) must not leave 2 when divided by 4. Otherwise the factory's wings lie across a cell border, and the build stops. 21 fails, 19, 23 and 27 work.
- **The rooms have to stay the same** while somebody plays in a world: they are made anew from the map files each time it loads. `build_map.py` writes a number for them into `ProjectKhrusch_Layout.lua`. A world with another number shows a message, and nothing is printed in it.
- **Looked at again** (Dec 31): could it be smaller? Pavel decided to keep it at 22 × 22, and the home region as well.

| Parts | First one seen again, on random walks beyond home | Seen again among 120 |
|---|---|---|
| 22 × 22 | after about 28 | 16 to 20 |
| 18 × 18 | about 24 | 22 to 27 |
| 14 × 14 | about 20 | 32 to 37 |
| 10 × 10 | about 13 | 50 to 55 |

- **What a smaller one would save** is little: the first start takes about 100 s on the laptop, and 12 of them go into the rooms of the parts (`BuildingRoomsEditor.load`), so 14 × 14 would save about 7.
- **The home region** could be smaller without fewer parts, for example 7 × 7. Every world would be different sooner, but the in-game map can only show the home region.
- **How random it is:** the parts are fixed, their order isn't. On 66 × 66 places beyond home, two worlds had the same part at 0.2 percent of them, and no pattern came back after 11 or 22 parts.

### 017 Loot lists cut into parts (Dec 24)

- **Decided:** `ProjectKhrusch_Loot.lua` cuts long loot lists into parts, and each container rolls for one part.
- **Why:** the game rolls for every item of a list, 877 times for a wardrobe and 3,378 times for a rubbish bag.
- **Found:** a container took 0.73 ms before and takes 0.22 now, with the same loot on average.

### 053 No container is empty by mistake (Dec 31)

- **Found** with a test that opens every kind of container in every kind of place (`Tools/lab/loot.lua`): 342 kinds, of which nine were always empty. Some have an empty list in vanilla or none for that room, and the desk of a classroom points to a list that doesn't exist.
- **Decided:** `ProjectKhrusch_Loot.lua` fills those gaps after vanilla has put all lists together (`OnPostDistributionMerge`). Before that, vanilla's own lists win.
- **Empty on purpose:** furniture that is for sale, composters, and what the strange floor with the moved furniture has in its corridor.

### 054 How much memory the block takes (Dec 31)

- **Measured** on a walk of 4,000 squares: 1,624 MB at the start, 1,774 after 1,000 squares, 1,928 after 2,000, then no more (1,948 and 1,926). So nothing piles up.
- **But** the game may only use 3,072 MB by default. The rest fills up with what is thrown away again, 81 to 91 % while one walks, and Java cleans up all the time: 2 seconds for a small round, 10 for a big one. The game goes on meanwhile, but if the memory runs out before a round is done, everything stops. That didn't happen on any walk. On the laptop, though, frames of 0.25 to 0.5 s come in a row when a big round begins. The longest pauses had another cause (055).
- **For players** with 16 GB or more: in `ProjectZomboid64.json`, beside the game's exe, change `-Xmx3072m` to `-Xmx6144m`.

### 055 One animal of each kind behind the loading screen (Dec 31)

- **Problem** (Pavel, Dec 30): the game stood still once for a second or a second and a half.
- **Found** with a walk that writes down every frame over 160 ms (`Tools/lab/stalls.lua`): the longest, 548 ms, was the one in which a farmyard got its first two cows.
- **Why:** the game reads the skeleton and the movements of an animal when the first one of its kind is made. That takes 0.3 to 0.7 s each on the laptop, the next one of that kind 1 to 5 ms. A ewe, a ram and a lamb in one yard come to a second and a half.
- **Decided:** `ProjectKhrusch_Herds.lua` makes one of each of our 14 kinds behind the loading screen and takes it away again.
- **Costs:** loading takes 9 s longer on the laptop the first time after Windows has started, and 1 s after that.
- **Found later** (Jan 1): zombies that broke a door froze the game for even longer (080).
- **The same with zombies that crawl:** when the first one moves, the game reads some 125 small files, for up to a second. So one of them moves behind the loading screen too (0.15 s on the laptop).

### 036 The game keeps saving its list of rooms (Dec 30)

- **Decided:** leave it alone. This replaces 008.
- **Measured**, walking through known corridors on the full map with 404,579 rooms:
  - The list costs one slow frame every 8 squares, about 45 ms.
  - The game also loads 13 new pieces of the map then, one per frame. Each frame takes about 30 ms longer than usual, because a piece has 448 squares: six floors and the roof. So the list is only about a ninth of the pause.
  - It follows that another floor would cost more than another hundred courtyards. That is a conclusion, not measured.
- **What would work:** `getCore():setNoSave(true)` between `OnRenderTick` and the next `OnTickEvenPaused`. The list isn't written then, but pieces of the map still are.
- **Why not:** on one walk it saved a quarter of the frames over 40 ms, on two others nothing that could be told from chance. A game that ends while the switch is on saves nothing at all.
- **What doesn't work:** `IsoMetaCell:removeRooms`. It leaves the list as it is.
- **Look again when:** the map gets many more rooms.

### 038 One building for the endless block (Dec 30)

- **Problem** (Pavel, Dec 30): from a corridor on the top floor, the roof covers the stair hall at its end. On lower floors the hall is black, also through an open door, and a zombie in it doesn't show although the game counts it as visible.
- **Why:** the game hides what is above you only for the building you are in. With one building per crossing (014) that fails at the doors to its east and south wings, on every floor.
- **Decided:** in 035 all halls and wings belong to one building.
- **How:** the script makes the rooms anyway. It makes one small building with two rooms in a cell where nobody goes, one on the ground floor and one on the roof, and calls `room:setBuilding(block)` for the rooms of all halls and wings before their squares load.
- **The trick:** the game hides floors only in pieces that the building reaches, and that goes by the size of the rooms on its own list (`overlapsChunk`). So the lower one of the two gets a new rectangle around the player every 96 squares: `room:getRects():add(RoomDef.RoomRect.new(x, y, w, h))`, then `CalculateBounds` for the room and the building. It takes about 7 µs per piece of 8 × 8 squares. One as big as the world freezes the game.
- **Why not all rooms on its list:** the game makes them all at once (014).
- **Tried before:** a hall that counts as part of two buildings. A square has the building of its room and an associated one, that of the lowest room over it, noted when the square loads (`grid:getAssociatedBuildingAt(x, y)`). With another one there, the hall looks right from the wing, but goes black in some of its own corners.
- **Costs:** the wings across a courtyard are cut off at your own floor when you look out of a window. The map without 035 keeps the problem.
- **Since 080** the upper one goes along with the player as well.

### 080 Both rooms of the block are near the player (Jan 1)

- **Problem:** the game stood still for 6 to 10 seconds, again and again, as soon as some hordes were near. On a faster computer that is one or two seconds. It is most likely the lag that Pavel had on December 30, which 055 put down to the first animals.
- **Found** in a test of some days at home near a running power plant, with Java's profiler: whenever a zombie breaks a door, the game goes through every square between the ends of the building to wake people up (`IsoDoor.destroy`, `IsoBuilding.forceAwake`). One of the two rooms of the block (038), the one on the roof, was still in its far cell. So for the game the building was 16,000 squares long and as wide: 7,127 ms.
- **Decided:** both rooms go along with the player. Now the building is 384 squares long: 12 ms.
- **Checked:** six places, in halls, corridors, a yard and on the roof, look the same with the room here and there. In two and a half days with up to 221 zombies no frame took a second. Before, eight did within two minutes.
- **To keep in mind:** whatever belongs to the block must not be far away, because other parts of the game may go over a building in the same way.

### 008 Saves and the regular pause (Dec 29, replaced by 036)

- **Decided:** keep normal saves and two rooms per flat.
- **Found:** `ChunkSaveWorker` writes all rooms on the main thread each time a row of pieces unloads, every 7.4 to 8.3 squares.

## Edges

### 035 The building never ends (Dec 30)

- **Decided** (Pavel, Dec 30): the block goes on without an end. It is made of bricks: a courtyard with its stair hall, the wing to the east and the one to the south, 64 × 64 squares. All bricks have the same connections, so any of them fits next to any other.
- **Home and box:** the map that `build_map.py` makes is a box of bricks in a corner of the world where nobody ever goes. Everybody lives far away from it, in cells around (120, 120). There, the home region is a copy of the box, brick by brick, so it is the same in every game and on the in-game map. Beyond it, bricks come in random order.
- **The order:** by chance, but like dealing cards. Every district of some courtyards gets a shuffled deck with a fixed share of clinics, police stations, markets and so on, and ordinary bricks fill the rest. Position and a number of the world decide, so nothing has to be stored.
- **Names** aren't in the map files. A script paints them when somebody comes to a stair hall for the first time (039), so they can go on counting.
- **Where it is:** `shared/ProjectKhrusch_Plan.lua` says which part stands where, `ProjectKhrusch_Printer.lua` puts it there, `ProjectKhrusch_Names.lua` paints the names.

| Instead of | Why not |
|---|---|
| a jump to the opposite edge | nothing to see for 0.2 to 0.4 s, and 1 to 2 s until all in sight is back; zombies have to be moved by a script |
| paths for zombies across the edge | they only find ways over loaded squares, and the other side is 2,100 squares away |
| the same bricks in the same order | boring after a while |
| shuffling floors too | each piece would have to be read from several places, at 4 ms each or more |
| infinite floors | possible while somebody is on the stairs, but the floor he left would be gone; six new floors are one corridor away anyway |
| new names for map files at run time | works, but only in debug mode (`MapFiles.infoFileNames` through `getClassFieldVal`) |
| moving squares from a loose chunk into the game's (`Tools/lab/endless.lua`, the first try) | 13 ms a piece, and room numbers get rounded from cell y = 32 on |

- **How it works: a printer.** The script writes pieces of 8 × 8 squares into the save, a few rows before the game wants them. The game's own loader then reads them like any place that somebody has been to.
  1. Read the brick's piece from our map files: `c = IsoChunk.new(getCell())`, `c:assignLoadID()`, `c:setMinMaxLevel(0, 7)`, `c:LoadChunk(sx, sy, nil)`, 13 ms. `c:Save(false)` keeps it in the save at its place in the box, 2.5 ms. That is needed once per piece and world.
  2. Copy it: `bb = IsoChunk.SafeRead(sx, sy, nil)` (0.7 ms, but 12 for a file that was written a moment ago), `d:LoadFromBuffer(tx, ty, bb)` on another loose chunk (1.8 ms, afterwards `bb` stands at its end), `IsoChunk.SafeWrite(tx, ty, bb)` (1.4 ms). To change something, change `d` and call `d:Save(false)` instead.
  3. Before the piece loads, its rooms must be on the game's list, and its cell needs a header: `IsoLot.InfoHeaders:put("120_121.lotheader", header)` with any of ours. Then the loader gives every square its room, with the right number, anywhere in the world.
- **Rooms:** `BuildingRoomsEditor`, one building at a time, in 8 ms. It takes about 0.01 ms for every room on the list, so all other cells leave the list meanwhile: `grid:setCellData(cx, cy, IsoMetaCell.new(cx, cy))`, and back. That also keeps the list short that the game writes every 8 squares, and the memory small.
- **Traps:**
  - `LoadChunk` reads the save where there is one. So nobody may ever visit the box.
  - A cell with a header where a piece isn't printed: the loader looks for a map file, finds none, and the world ends.
  - The cell must exist before rooms are made in it: `grid:getCellOrCreate(cx - grid:getMinX(), cy - grid:getMinY())`.
  - Rooms don't work at negative coordinates.
  - Make rooms with `copyExistingBuilding(def):setEdited(true)` and `applyChanges(true)`, then `setUserDefined(false)` on the new buildings. Otherwise the game ends in `WorldRegionToMetaGrid`. Call `BuildingRoomsEditor.Reset()` before and after.
  - The game forgets these rooms when a world is loaded again. They have to be made anew before its first pieces load.
  - Without rooms, roofs and upper floors cover the player.
  - Rooms that are added to a cell give all others in it new numbers, and loaded squares keep the old ones. So all rooms of a cell must be there before its first square loads.
  - While rooms are made, all other cells must be off the list. Otherwise rooms at the rim of the loaded area get lost, and the game ends a few seconds later ("roomLight.room.def" is null). New buildings aren't always at the end of the list: look for `isUserDefined()`.
  - The game loads pieces in a thread of its own. If a script reads one with `LoadChunk` or `LoadFromBuffer` at the same time, one of the two fails ("SANITY CHECK FAIL"). The loader is at rest when `getCell():getChunkMap(n):getChunk(i, j)` is there for the whole window, but see 058. `SafeWrite` works at any time, and a buffer can be written again and again once `LoadFromBuffer` has moved it to its end.
  - When the first piece of a cell loads, the game lays paths for deer and rabbits through the cell and looks at its map files. There are none, and the world ends. `animals_path_config = {}` in a Lua file that comes after vanilla's `AnimalsPathConfig.lua` prevents that. The game reads this table before it knows which map a saved world has, so the file asks the save (`getSaveInfo`). Until version 0.7 it asked `getMap()`, and worlds ended that somebody went on with after starting the game anew (074).
  - While a new character is being made, the loader already works. He starts in the wilderness, his place is printed at `OnGameTimeLoaded`, and he is moved at `OnGameStart`.
  - Lua rounds room numbers from cell y = 32 on, so `isSpawnedRoom` and the like can't tell some rooms apart.
  - Containers in a printed piece are empty and not explored as long as the rooms of the box are off the list. The game fills them when somebody opens them.
  - For the game a printed piece is one that somebody has been to. So nothing happens there that happens on new squares only: crops don't grow, doors get no locks, outdoor zombies don't come. The script marks the first square of each piece and calls `MapObjects.newGridSquare` for all its squares once it loads, 3 to 7 ms a piece, the nearest first.
  - Zones for clothes (`registerZone`) have to be there before the first piece of a brick loads.
  - The game fills a zone for animals ("Ranch") when its first piece loads, on the squares that are there by then. So about every second yard stayed empty, and some got a second herd later. Now the printer leaves these zones out, and `ProjectKhrusch_Herds.lua` brings the animals.
  - Cells that nobody is near are forgotten, all but their files in the save, and made again in a fixed order when somebody comes back, so that rooms get the same numbers. Keeping the cells aside and putting them back didn't work: squares had no room afterwards.
  - `getCell():getRoomList()` keeps every room that ever had a square loaded: 12,327 after 2,400 squares, 11,412 of them empty. The script takes the empty ones off.
- **Tested** in 42.23 without debug mode, on the laptop:
  - 1,000 squares at 3.5 squares a second, a run: never held. At 5.5, 330 squares were held for 11 s in all, at places seen for the first time in the world. The second time there is no wait.
  - All squares had the right room, also after saving and loading, and for a new character after death.
  - Hordes, locks and the home key, clothes, crops, animals, mannequins and the in-game map work there.
- **Memory:** no leak, but it isn't flat from the start either. In a walk of 6 × 1,000 squares at 5 squares a second it was 1,784 MB at first, then 1,868, 1,930, 1,978, 2,052, 2,092 and 2,062. So it grows by some 300 MB over the first 5,000 squares and then stops. Most of it is filled caches of the game. (`jdk.ObjectCount` and `jdk.OldObjectSample` need `-XX:+UseG1GC`. With the game's usual collector they stay empty.) The save grows by about 80 MB for every 1,000 squares.
- **The corner of the world:** some 27,000 squares north or west of home the block ends, eight cells before the box. One cell closer isn't enough: in a cell near the box, the game looks for the box's trees, finds no map file, and the world ends (`ZoneGenerator.PlaceLot`).
- **Quiet log:** the game writes "ItemPickInfo -> cannot get ID for room" for every container in a room whose name it doesn't know from the map files. A walk made 28,413 such lines, up to 1,354 in a second, and single frames of 0.2 to 0.4 s, eight of them in a row. The names are on the game's list if one room of each kind is there while a world loads, so the printer puts one of each into cell 62, 62 for that moment (`callRooms`). Now there is no such line.
- **Costs:** the block has no outside any more, and whoever walks on never comes back to his own flat from the other side. It rests on inner functions of the game, which an update may change.

### 058 The printer and the game never read at the same time (Dec 31)

- **Problem** (from Pavel's log, version 0.3): "SANITY CHECK FAIL! ... trying to load while already loading", three times in 70 minutes.
- **Why:** the printer asked whether the loaded area had moved only when it had something to do. Whoever steps over the line between two pieces and back again within a frame or two leaves the area as it was, but the game reads two rows for it. The printer saw nothing missing and read a piece as well.
- **What it broke:** the game only writes the error to its log, and the script goes on.
  - When the printer lost, it kept an empty copy in memory and wrote an empty file for every place with that piece. An empty file is a hole of 8 × 8 squares through all floors.
  - When the game lost, that piece was missing until somebody came back.
- **Decided:**
  1. The printer looks in every frame whether the area has moved.
  2. It looks whether a piece has any squares before it uses it.
  3. It checks every file from an earlier session before the game gets to it (0.7 ms), and makes empty ones again. So worlds of version 0.5 heal by themselves.
  4. A piece that the game hasn't read after a while is written again, for the next visit.
- **Tested** (`Tools/lab/race.lua`): 40 steps over the line made 11 errors and 11 empty files before. Now 120 steps and 670 random ones over a corner of four pieces made none, and the printer still got its work done.
- **For other scripts** that read pieces: `ProjectKhruschPrinter.atRest(f)` calls f when nothing is loading.

### 042 The block gets stranger by chance, once for each place (Dec 30)

- **Wanted** (Pavel, Dec 30): few strange places at first, more with time and with the distance from the factory.
- **Decided:** which part stands at a place is settled when somebody comes near for the first time. From then on it is kept, one number for each place in the world's mod data. So a place never changes once it has been seen, and whoever stays at home for months and then sets out finds a stranger block.
- **The chance** that an ordinary part gives way to a strange one: 1 in 40 near the factory at the start, 5 percentage points more for every month and for every 10 courtyards of distance, at most half of all parts. Clinics, markets and the like never give way, and a fifth of the ordinary parts always stays.
- **Three steps:** parts with one strange floor in one wing, with some, and with nothing else. The higher the chance, the more of the later steps.
- **At home** strange parts of the box show an ordinary stand-in, unless a new character starts in one of them.
- **Instead of:** changing floors that somebody has seen (006), or lists that are worked out again each time, which would change places when the chance does.

### 063 Strangeness grows like the number of zombies (Dec 31)

- **Wanted** (Pavel, Dec 31): it grew too slowly. It should follow a curve like the one for zombies in the sandbox: 40 to 60 strange places at home on the first day, clearly more by day 28, and two thirds of all after two months.
- **Decided:** the share of strange places goes up in a straight line, from 12 percent on the first day to 67 percent on day 60. All three numbers are sandbox options. Every place has a number of its own. It turns strange when the share gets past that number, and it gets stranger the farther the share goes on.
- **Farther out** there are more, half a percentage point for every courtyard from the factory, at most 85 percent.
- **Clinics, shops and the like** can turn strange now as well, but ordinary places do so 2.2 times as soon. 15 percent of the ordinary ones never do.

| Strange places | Day 1 | Day 28 | Day 60 |
|---|---|---|---|
| at home, of 484 | 59 | 181 | 325 |
| in the 7 × 7 around the factory | 6 | 19 | 33 |
| 15 courtyards from the factory | 24 % | 49 % | 79 % |
| 80 courtyards from the factory | 56 % | 81 % | 85 % |
| at home with the old chances (042) | 29 | 54 | |

- **Found:** beyond home, strange places stood in lines, one every 11 courtyards. No clinic, shop or the like could stand at the rim of a district of 11 × 11, so all ordinary parts were there, and only those could turn strange: 57 to 78 percent of the rim, 5 to 7 percent of the inside. Now half of the kinds can stand anywhere but in the last row and column, and the others anywhere but in the first. Two of a kind still never touch.

### 064 Strange things creep in where somebody has been (Dec 31)

- **Wanted** (Pavel, Dec 31): places that he has already seen should get stranger too.
- **Decided:** a part of the block keeps its rooms, its furniture and its things (042), but things creep into ten of its corridors, one after the other, the stranger it gets. Which ones, and in which order, is up to chance: cold and heat two each, plaster three, mannequins two, marks on the floor one. Each of them gets worse step by step:
  - Cold: rime along the foot of the wall and a frozen puddle, then all the ice of 062. Only then the player feels it.
  - Heat: streaks of water, then peeling paint and pipes with steam.
  - Plaster (051): patches, then a crust halfway up the wall, then all over the wall and the floor, with hands in it.
  - Mannequins: one, then up to four. Those that stand there already wake up as well (040).
- **One rule:** nothing changes while somebody can see it.
- **How:** `ProjectKhrusch_Creep.lua` looks at four pieces of 8 × 8 squares in every frame and compares what they have on with what they should have. All of it follows from the place, so the same steps backwards take it off again.
- **Tested:** all five kinds in corridors to the east and to the south, up step by step and down again: nothing was left. The same after saving and loading. It takes 0.16 ms a frame, and 3 ms in a frame that changes something.

### 065 Where people live, it stays calm (Dec 31)

- **Wanted** (Pavel, Dec 31): who spends time in a place, or guards it, should keep the strangeness away from there.
- **Decided:** time in the stair hall and the wings of a part makes it calm, completely after 36 hours of the world, and the eight parts around it half as much. Breaking a mannequin there helps too, a double more. When nobody lives there any more, it fades within two weeks. The part where a new character starts is calm.
- **Not in the yard,** because Pavel wants yards to be dangerous (067).
- **How one can tell:** the red lamps stop flickering, ice and plaster go away, mannequins too. There is no number, except in the test window.

### 079 Strange things go out with the rubbish (Jan 1)

- **Wanted** (Pavel, Jan 1): a player should be able to make a place less strange on purpose, by collecting something and taking it to the rubbish room. What lies in that room doesn't count any more.
- **Decided:** one thing lies in every corridor where something has crept in (064), and it shows what: a clock that has stopped, a hot kettle, a hand of plaster, an old doll, somebody's shoes. In any rubbish room, on any floor, in a bin or in a bag, it is harmless for good. Its corridor is back to normal for a month, and the part of the block gets calmer by 0.1.
- **Why one thing for each corridor,** and not many that are counted: one sees what belongs together, and every thing knows where it came from. Counting what lies about in a part would mean looking at some 10,000 squares again and again.
- **Nothing builds up** in the rubbish rooms, and nobody has to burn anything (Pavel, Jan 1). A power plant takes them as fuel, for a day each (078).
- **Mannequins:** to break one calmed a place by 0.15. Now it is 0.05, and its hand brings 0.1 more in a rubbish room.
- **The price:** while somebody carries one that still counts, twice as many mannequins are awake.
- **How one finds them:** they have a pale blue light. In the red light of a corridor one could hardly see them.
- **None is lost for good:** if one doesn't get to a rubbish room, another one lies in its corridor after a week.
- **Still open:** one source of strangeness for a whole area, which one can switch off (`INDUSTRIAL_COURTYARDS.md`).

### 009 Opposite stair halls are connected (Dec 30)

- **Decided:** on the upper floors, whoever steps onto the outer end of a stair hall at the edge stands in the opposite one, on the same floor. On the ground floor it's a choice in the right-click menu. Single player only.
- **Why straight and not mirrored:** a mirrored seam would turn the order of the wings around.
- **Limits:** only the player moves. Zombies, sound and sight end there, and whether something stands in the way on the other side can only be checked when it is loaded. The outside and the roof stay as they are.
- **Rule:** never throw away what a player has changed in order to connect the edges.

### 006 What happens at the edges (Dec 29, replaced by 035)

- **Open then:** a finite block, a smaller one with connected edges, or floors that are made anew when nobody is there.
- **Rule that stays:** floors where somebody lives must not change.

### 024 The ground floor and the roof stay (Dec 25)

- **Decided:** players can still get to the ground floor and the roof.
- **Why:** leaving them out would save only a sixth of the rooms. Four tries in five on the stairs already go in circles, and the sandbox option can close the rest.

### 074 A world can go on after the game was closed or has crashed (Jan 1)

- **Found** while testing version 0.8:
  - After starting the game anew and going on with a saved world, the game ended the world at the first cell where nobody had been. The file that takes away the paths of deer (035) had asked for the map before the game knew it.
  - After a crash, the player stood in a block without rooms, up to black corridors and floors seen from above. The game writes the player and the pieces as it goes along, but the world's data only when somebody sleeps or leaves. So the world looked for him where he was hours ago, and it didn't know which strange parts stood around him.
- **Decided:** the printer writes down what it does in a file of its own, `Zomboid/mod_storage/projectkhrusch/ProjectKhrusch_Bricks_<world>.txt`. It gets a line for every part before anything of it is printed, and one whenever a cell is made or forgotten. When a world loads, all cells are made that were there at the end, in whatever way it ended.
- **Why a file:** scripts can't make the game write its data without writing everything, which stops the game for a second or more.
- **Why not look where he is:** the game knows that from `OnPostMapLoad` on. By then its loader has begun, and one to four pieces stayed without rooms.
- **Costs:** one or two lines in a file every few seconds of walking. It begins anew whenever a world loads whose save knows all of it.
- **Tested:** a world with data from 580 squares ago. All 24,745 squares around the player had the right room, and 64 parts came from the file, some of them strange.

## Zombies

### 016 Our script places all zombies (Dec 24)

- **Decided:** every room counts as visited from the start, and `ProjectKhrusch_IndoorZombies.lua` fills corridors, halls and large rooms before anybody can see them.
- **Why:** the game put up to 40 zombies into one corridor, and filled a whole building in front of the player.
- **Speed:** at most 3 ms a frame, with `createZombie` (1 ms each) instead of `addZombiesInOutfit` (2.5 ms).

### 026 A horde's leader is a point (Dec 24)

- **Decided:** the leader is a position that walks from crossing to crossing and makes a noise only zombies hear.
- **Instead of:** an invisible zombie. Zombies only exist near a player, it could be hit, and it would attack doors and players itself.
- **Also:** its sight, hearing and memory are our own numbers, so bigger hordes can be cleverer.

### 027 Hordes limit their own size (Dec 23)

- **Decided:** a horde leaves 3.6 × (its size / 30)² zombies behind in every corridor.
- **Why:** at about 30 that is as many as it finds, so it stays there without a fixed limit. In a model of the block, hordes ended up with 28 to 35.

### 059 A mannequin in your clothes leads a horde (Dec 31)

- **Wanted** (Pavel, Dec 30): when a mannequin kills somebody, one in his clothes and with his things leads a horde. Nothing hurts it before its zombies are dead, and at most three are active. On Dec 31 he added: also when it only takes him away, because many people don't go on in a world after they have died.
- **Decided:** a mannequin that touches somebody where it is strange enough turns into his double.
  - Tier 3: it has copies of his clothes and his real backpack.
  - Tier 4: it has everything, and he is dead.
  - Whoever dies in the block of anything else gets one as well, with copies of his clothes and a passport. It walks in the same world or in the next one that is begun, until somebody breaks it.
- **Its horde** (026) is one that has no leader, or a new one. It goes to players in 80 instead of 50 percent of its walks, and it is never left behind.
- **The body** is vanilla's mannequin after all (against 021), because it can wear clothes. It takes 15 ms to make and 1 ms to move, and it doesn't show through walls. The game draws it as bright as by day, whatever the light. `setHighlighted` with the colour of the light on its square darkens it, every frame, for 0.07 ms.
- **The things** are in a store: a loose piece of the world, one for each double, that a script saves where nobody ever goes, with a mannequin in it that wears and holds all of it. Bodies in the world hold nothing. So nothing gets lost or is there twice, whenever somebody quits or a place is unloaded.

| Instead of | Why not |
|---|---|
| the things in the world's mod data | it can only hold numbers and words. Condition, holes, and what is in a bag would be gone |
| the body holds them, and goes back into the world at every save | gone after a crash |
| the body stays where it was seen last | the horde would walk on without it |

- **Tested:** death, a new character, saving and loading with the double in sight, and the way back of all 11 things with their contents. A walk of 1,600 squares with two of them: no errors, 0.015 ms a frame.

### 061 The strangest places have mannequins instead of zombies (Dec 31)

- **Wanted** (Pavel, Dec 30): a last tier for the strangest places, without zombies, where nearly all mannequins are awake and a touch kills.
- **Decided:** it is one of the parts with nothing but strange floors (042), at least 15 courtyards from the factory at home. The farther out, the more of them are like this, half of them from 115 courtyards on. For every two zombies that would stand there, one mannequin does, and 9 in 10 are awake.
- **How one can tell:** it is silent, nobody walks there, and the lamps go out more often and for longer.
- **A sandbox option** turns the deadly touch into tier 3.

### 066 Hordes try several gates before they break one (Dec 31)

- **Before:** a horde broke every shut gate on its way.
- **Wanted:** it should take an open way around (`KHRUSCH_SURVIVAL.md`), but not always. Pavel, Dec 31: it may try a couple of gates, and with each one it gets likelier that it breaks the next. A sound can make it break one, and when it chases somebody it doesn't look for other ways.
- **Decided:** the chance is 15 percent at the first gate and 20 more with each one that it leaves. When it goes to a sound, or when a double leads it, it starts at 60. At a gate that it leaves, its followers hit it for ten seconds, so one hears them. Once it has broken into a corridor, it goes all the way through.
- **In a model** with five hordes for 20 days: 1,477 broken gates instead of 1,957, and 60 visits to the player's part of the block instead of 72.
- **Speed:** to find its way, a horde searched all crossings around the player, up to 0.18 seconds in one frame. Now it looks towards its goal first and takes the way that it finds. Everything that hordes do takes 8 ms at most in one frame.
- **Also fixed:** followers could appear behind a shut gate, where they never reached their leader.

### 077 Zombies and hordes grow in number with the sandbox (Jan 1)

- **Found:** our script (016) put as many zombies into a new place on day 60 as on day 1. Elsewhere in the game their number grows, in most presets by half until day 28.
- **Decided:** `ProjectKhruschGrowth()` follows the sandbox's own numbers: population at the start, at the peak, and the peak day. Places that somebody comes to later are that much fuller, and hordes settle at that much bigger a size. A bigger horde is also cleverer, so a home is in more danger after four weeks than on the first day.
- **Stays as it is:** places that somebody has cleared. Only hordes bring zombies there.

## Stairs, doors, light, weather

### 022 Stairs that go in circles (Dec 24)

- **Decided:** down from Б or up from Е, a script moves the player two to four floors, so he comes out on В, Г or Д. One try in five leads out.
- **Why there:** on the first or last step the game changes floors anyway, so nothing flickers. Halfway down, one saw the ground floor first.
- **Instead of:** a few staircases that are open on a given day. Pavel wanted the same chance everywhere.
- **Detail:** it runs in `OnTick`. In `OnPlayerUpdate` the wrong floor showed for one frame.
- **Limits:** zombies walk the real stairs, so a player who is moved shakes them off. Not tried in multiplayer.

### 023 Falls that go in circles (Dec 24)

- **Decided:** whoever jumps down a stairwell falls past at least eight floors and lands on А, hurt as by a straight fall from where he jumped.
- **Why:** Pavel wanted jumping to stay possible, but to end on the first floor. Injuries depend only on the speed at the end, so the script holds the fall at 3.5 floors a second.

### 025 Locks, and keys on zombies (Dec 24)

- **Decided:** half of the flats and 15 percent of the corridors are locked. Keys are on zombies, in drawers and on key rings.
- **Detail:** our doors need the tile property `forceLocked`. From inside a building the game opens any other door, locked or not.

### 044 Bars that open from one side (Dec 30)

- **Wanted** (Pavel, Dec 30): doors that something physical holds shut, and that one opens by hand from one side.
- **Decided:** a gate can have a steel bar on either side. From there it opens like any door, and the bar falls off. From the other side it stays shut. 12 percent of the corridors without a lock have one at the start, mostly on the inside.
- **How:** the bar is a number in the door's mod data. When a player steps next to the door, the script locks it for him or not, depending on his side.
- **Instead of:** asking at the moment he opens it. The E key goes straight to the game, past `ISOpenCloseDoor` and every click handler, so a script can't say no there.
- **What one sees:** we only see the south or east side of a door. A bar there is another picture of the door. One on the far side is a tile of its own on the square behind; the game draws a door nearly transparent for somebody behind it.
- **Other ways in:** a crowbar breaks a lock, in some 20 seconds and loudly, but not a bar.

### 018 A script lights the red lamps (Dec 20 to 24)

- **Decided:** `ProjectKhrusch_EmergencyLights.lua` adds the light of every emergency lamp.
- **Why:** light that belongs to a tile needs power, and the block has none.
- **Speed:** lamps light up together every 400 ms, because the game redraws the surroundings for every new light.

### 007 Two warm lamps on the boiler deck (Dec 29)

- **Decided:** every plant has two warm lamps on level 3, at the stairs and where the walkways meet.
- **Why:** Pavel couldn't make out the deck. More light everywhere would have made the hall flat.
- **Detail:** the generator writes where the plants are into `ProjectKhrusch_Layout.lua`, so the lamps are right on every map size.

### 056 Red lamps give strange places away (Dec 31)

- **Wanted** (Pavel, Dec 30): signs for strange places, such as lamps that flicker sometimes.
- **Decided:** in a part with strange floors a few red lamps near the player flicker every two to five minutes, and beside such a part half as often. Where a part has several strange floors or nothing else (042), they also go out for 4 to 20 seconds, from the far end of the corridor towards him. In the dark he can't see the mannequins, so they may move.
- **Limits:** a lamp changes at most twice a second, for people who can't bear flashes. A sandbox option turns it off.
- **Speed:** `setActive` on the light. One lamp, five or all 30 around the player, twice a second: no difference in the time per frame (16.7 ms).

### 057 Hot and cold floors (Dec 31)

- **Wanted** (Pavel, Dec 30): extreme temperatures as another effect of strangeness.
- **Decided:** in 15, 30 or 50 percent of the parts with strange floors (by the three steps of 042; since 064 it creeps in), one floor of one wing is hot or freezing. One sees it (062), and soon the game's own moodles say so. Where it is strongest, somebody in a T-shirt and jeans gets "Chilly" after 8 seconds, or "Unpleasantly Hot" after 13.
- **Hot:** a heat source of 60 degrees makes 53 degrees in its room, and nothing in the next one. So the script moves one along with the player.
- **Cold:** a heat source can't cool, and the game keeps every room at 22 degrees as long as there is power, whatever the weather is. So the script lowers the temperature of the player's body instead (`CharacterStat.TEMPERATURE`; the game takes over what one sets there), the less the better he is dressed. After a minute somebody naked has 33.5 degrees, in a T-shirt 35, in warm clothes 36, and in winter clothes nothing happens.
- **Instead of:** switching the power off while he is on such a floor. That works too, but then it is off in the whole world.

### 019 A script holds the fog (Dec 20)

- **Decided:** `ProjectKhrusch_Weather.lua` keeps the fog and stops rain, snow and storms, in this world only.
- **Why:** weather isn't part of the map files.

### 067 The yards are deadly (Dec 31)

- **Wanted** (Pavel, Dec 31): yards should be dangerous, "maybe even kinda deadly", so that nobody crosses them on an ordinary trip. He chose fog, and wanted more than poison: burns, illness, broken bones, being moved, something that hunts, and worse sight. This replaces "no monsters in the courtyards" in 030.
- **Decided:** the fog in ordinary yards is thicker than elsewhere, and yellow-green.

| What the fog does | What helps |
|---|---|
| It burns bare skin, one part of the body every three seconds, worse each time | clothes, gloves, something on the head. They wear down a little, but get no holes (Pavel) |
| It makes him cough, then sick, then feverish, and in the end it kills him. He sees less and less | a gas mask with a filter, which lasts about eight minutes. It narrows the view |
| Whoever comes out of the middle finds himself back in it, three times out of four, then less often | staying within six squares of a wall |
| A mannequin hunts him, faster than he walks. Its touch breaks a bone and leaves him in the middle | looking at it, running, a blunt weapon |

- **How deadly:** somebody in a T-shirt who stands in the middle is sick after 20 seconds, has a fever after 30 and is dead after 100. To walk straight across takes 25.
- **How one learns it:** by trying. The mannequin whispers when it is near. At first he said it himself, "I should stay close to the walls", until 068.
- **Clean air:** on farms, or nobody could keep animals (but see 071), on the roof, and where a factory, a power plant or the like takes the place of a yard.
- **Not the neck:** a burn there costs 3.5 of 100 health a second, on an arm 0.3. With it he was dead after 49 seconds, before anything else could happen.
- **Instead of:** crowds of 20 or 30 zombies in the fog. They would cost more time in every frame than all the rest.
- **A sandbox option** turns it off.

### 069 The fumes of a generator fill one floor, not the block (Dec 31)

- **Problem:** a generator that runs indoors makes its whole building poisonous, and for the game the endless block is one building (038). With one in a corridor, somebody two parts away and two floors up lost a health point a second, and was dead in under two minutes.
- **Decided:** the fumes fill the floor of the hall or wing where it runs, with the flats along it. They cost as much health as in the game, a gas mask with a filter helps, and he coughs. On the roof and in a yard it does no harm, as ever.
- **How:** the game notes the poison at the building (`setToxic`), but not in every frame: a script that took the note back saw it once in 686 frames. So it takes it back every time, and remembers the places of the generators that run indoors in the world's mod data. Checked in all six cases, and after loading.
- **Power:** a generator reaches 20 squares around, its own floor and three below, none above. It doesn't heat. So the best place for one is the roof over one's home.

### 078 Power plants can run again (Jan 1)

- **Wanted** (Pavel, Jan 1). The plants had everything but a use.
- **Decided:** three things are broken in each, and each repair shows at once. With a belt for the feed pump one can light the boilers, with a coupling the turbine turns and the plant has light, with a relay the control board works. There, one gives up to six stair halls power, each with its wings and its yard, up to six courtyards away.
- **The parts** are on machines that other big places have: sewing machines, lathes, transmitters. So there is a reason to go there. The log of the last shift says all this. A shovel, a wrench and a screwdriver lie where they are needed.
- **Power for some parts only:** the game notes in each piece of 8 × 8 squares which generators reach it, and a script can note places without a generator (`addGeneratorPos`). Measured: 26 pieces in a millisecond, then all 1,664 squares of a stair hall and its wings had power on every floor, and none beside them. Lights, fridges, stoves and televisions work.
- **Instead of** hidden generators on the roof, the idea of `INDUSTRIAL_COURTYARDS.md`: nothing stands in the world, nothing makes fumes, and the border is exact.
- **Two traps:**
  - When the game loads a piece, it goes through the ones beside it for some 20 frames and drops every such place that has no generator. So the script goes over the parts with power 0.3 seconds after something has loaded, and every 3 seconds. That takes 2 ms. Places above the roof aren't dropped, not even in the save, so it takes them away itself where there is no power.
  - All switches of a room go together. When the next piece with a bit of a stair hall loads, its lamps go off again. So the script looks a second time before it is content.
- **Light:** corridors, stair halls and the plant light up once when they get power. Flats keep their switches as they are.
- **Warmth:** rooms without the grid get nearly as cold as it is outside: -0.4 degrees at -12. A heat source of 29 degrees that goes with the player makes 22, as the grid does.
- **Fuel** counts in hours for one stair hall. Whatever burns in a campfire burns there, for as long as there, a log for six hours. The coal in a plant lasts one hall for two months and six halls for ten days.
- **Calm:** with power a place gets calm in 48 hours, as where people live (065).
- **Danger:** the turbine is loud. Zombies within 45 squares come to it, and two or three times a day all hordes within some distance, at most 400 squares. At first it was every three hours. Then the same five hordes never left, and after five days there were 325 zombies around a home two courtyards away.
- **The board** shows where it is strange: lamps of such halls light up now and then by themselves. Nobody explains it, except in pencil on the log.
- **Worlds stay:** all of it is scripts, so worlds of version 0.9 go on.

### 075 Light switches beside the door (Jan 1)

- **Wanted** (Pavel, Dec 30): switches near the entrance, in sight, and not at the very edge of a wall.
- **Measured** by Codex's `Tools/test_switches.py`, all 364,414 switches of the map files:

| | at most two squares from a door | over furniture | hidden by it | at the end of a wall |
|---|---|---|---|---|
| before | 85.7 % | 33.6 % | 277 | 1.5 % |
| Codex's version | 95.6 % | 12.4 % | 149 | 26.3 % |
| now | 95.6 % | 10.5 % | 84 | no problem any more |

- **Decided:** two squares from the door at most, if there is a free wall. Codex keeps a square beside the door free in many kinds of rooms. Where a bathroom has no free wall, its switch is in the hall, as in real flats; for the game both are one room (002).
- **Our own switch** (`khrusch_switches_01`): vanilla's hangs near one end of its square. So moving switches closer to doors put one in four on the edge of a wall. Ours hangs in the middle, and it looks like those of the time, with one wide key.
- **Left as it is:** switches over kitchen counters, sofas and dresser tops right beside the door. The hidden ones are on strange floors, where furniture stands in the corridor. Halls and corridors have several switches, and doors don't matter there.
- **Order:** switches come after all furniture, also that of the next room, which can hide them too.

### 081 Lamps stay as somebody left them (Jan 1)

- **Problem:** after loading a world, other lamps were on than before. The game keeps in a room whether its light is on, and the rooms of the endless block are made anew with their part of the map (035). Then chance decides: of 314 rooms with their lights on, 89 still had them on.
- **Decided:** `ProjectKhrusch_Lamps.lua` notes what people do with switches, and puts every room with power right when its squares have loaded. Where nobody has touched a switch, chance decides too, but always in the same way: one in four is on.
- **Checked:** every switch of a part of the block was right after loading, and after the player had been far away.
- **Cost:** 0.13 ms a frame on a walk, 9 ms at worst.
- **Not noted:** switches that another mod uses without the game's own action for it.

### 083 Chance without a pattern (Jan 1)

- **Problem:** what `Plan.dice` gives for one place and for the next always differs by the same amount, and so does what it gives for two purposes. So strange places lay in rows from west to east, only 4 of 32 and 14 of 45 strange parts ever turned up on the first day, the same flats were lit on every floor, and fifty courtyards from home 0.6 percent of all places were among the strangest (061), not 4.
- **Decided:** `Plan.chance` stirs the numbers first: it squares them three times, modulo a prime whose square Lua can still hold without rounding. It decides how strange a place is, which strange part it gets, which places are the strangest, and which lamps are lit.
- **What keeps `dice`:** the order of the cards (041) and what creeps into which corridor (064). Otherwise worlds that go on would get half a factory, or ice that nobody takes off.
- **In worlds that go on,** other places are strange than before. What stands where somebody has been stays (042).
- **Tested:** `Tools/lab/kahlua/test_chance.lua` runs in the game's own Lua, without the game. The old function fails it, the new one passes. In the game, in a world of 0.11 that goes on: the same numbers as outside, strange places without rows, 17 of 84 living rooms lit, without a pattern. A new world loads without errors.

### 070 No trodden path along the walls (Dec 31)

- **Problem:** the fog takes people back to the middle of a yard, but not along the walls (067). Since he says nothing any more (068), nothing tells one so.
- **Tried:** a path of bare soil around each yard, and weeds on the two paved ones in the middle.
- **Dropped** (Pavel, Dec 31): nobody would have made such a path while the yards were normal. Whoever walks through the fog may get disoriented, and should find out himself that something isn't right.

## Look and words

### 020 Our own tiles (Dec 20 to 25)

- **Decided:** walls, windows, signs, lamps and machines that vanilla doesn't have are drawn by our tools, from vanilla's sprites or from small 3D models.
- **Why:** no vanilla wall looks like a panel block, and no window is two squares wide.
- **Watch out:** every tileset needs a depth map, or things are drawn in the wrong order. The number 2786 in `mod.info` must be unique among a player's mods.

### 021 Dummies are flat pictures (Dec 24)

- **Decided:** our dummies are tiles, cut from pictures of vanilla's mannequins. A script swaps the tile when nobody looks, so they turn.
- **Instead of:** vanilla's mannequins. They show in the dark, and they are full of clothes. For doubles (059) a script darkens them.

### 040 Mannequins that move are still tiles (Dec 30)

- **Decided:** a mannequin that comes closer is the same tile as before. A script moves it from square to square while its owner can't see it (`ProjectKhrusch_Mannequins.lua`).
- **Instead of:** a zombie with the skin of a mannequin. Codex tried both in the running game (`TASK_MANNEQUINS.md`). With 30 zombies it couldn't get a still pose, silence, or protection from blades.
- **Speed** (main PC): 0.05 ms a frame for 30 of either kind.
- **What counts as seen:** `isCanSee`, which needs light. `isCouldSee` ignores the dark. So in a dark room they may move in front of somebody.
- **Costs:** every weapon needs a rule of its own. Blunt ones have one, long and short. Blades, bullets, fire and explosions do nothing. Pavel doubts that more is worth the work (Jan 1), and one simple rule is easier to learn.

### 047 Mannequins shatter into plaster, and can darken one's sight (Dec 30)

- **Decided:** a broken mannequin becomes a heap of plaster on the floor, with its clothes in it, after a short puff of dust and the sound of breaking ceramics. Before, a bag called "Shattered Mannequin" lay there.
- **The puff** is a tile whose picture changes every 80 ms. If the game closes in the middle of it, the tile goes when the place loads again.
- **The curse on the eyes** (Pavel's idea): everything goes dim but for a circle of 1.5 squares, which opens again over three minutes. It is the circle of the game's search mode with other numbers, so nobody can search for things meanwhile.
- **Tier 3** takes the player away. The printer makes his new place first, some 20 seconds while the game goes on, and by then he can hardly see.

### 060 Mannequins stand beside you all at once (Dec 31)

- **Found:** in the light, and red lamps are light enough, the game shows a player everything within three squares, even behind his back. So a mannequin that moves only unseen stopped at four squares, and a touch only happened in the dark.
- **Decided:** when one has stood within 4.7 squares for two and a half seconds, unseen and with no wall, door or window in between, it is beside him. Whoever turns around in time is safe.
- **Instead of:** letting it walk the last three squares. The player would see it move, and that breaks the one rule they have.

### 082 Mannequins come while you sleep (Jan 1)

- **Wanted** (Pavel, Jan 1): something eerie about them at night, more of it where it is stranger. They needn't become zombies for it, as in his idea of December 30.
- **Decided:**
  - At night, from 22 to 5, twice as many are awake as by day, and twice as many turn to the player.
  - While he sleeps, those that are awake come as far as they can without opening a door. If one is shut, they stand in front of it in the morning. If none is, they stand around his bed.
  - There they do nothing for half an hour, some two minutes at normal speed. But where it is very strange (from 0.9 on), one of them touches him in his sleep.
  - At least one comes if there are any within 45 squares. In ordinary places none does.
- **Why:** they only move while nobody sees them, and nobody does for hours. And now it matters whether a door is shut.
- **How:** an hour and a half after he has fallen asleep, a script looks for the way from his bed across all squares, and puts them where it ends for them. That takes a tenth of a second, while the screen is dark.
- **Instead of** letting them walk: a night takes 15 seconds, and their steps go by real time.
- **Found on the way:** a double (059) that was still waiting stood there without clothes after loading, because the game had saved it without its things. Now it gets its looks back from its store.

### 062 Ice and steam show what a floor is like (Dec 31)

- **Wanted** (Pavel, Dec 31): hot and cold floors (057) should look like it. A second developer drew the pictures (`TASK_FROST.md`).
- **Decided:** when a piece of such a floor loads for the first time, a script lays them onto its walls and its floor, as the game does with cracks and moss. They are saved with the world.
  - Cold: ice on the floor of the corridor, thick rime on its wall, icicles; in flats rime around the windows, and now and then a frozen puddle.
  - Hot: peeling paint, blisters or streaks of water along the corridor, a pipe with steam on one square in 11; in rooms only some streaks.
- **Instead of** parts of the map that have ice in them: any ordinary floor can be one of these by chance, so each would need two more copies.
- **Steam** moves because a script changes the picture of its pipe nine times a second, within 22 squares of the player, for 0.03 ms a frame.
- **Tested:** both kinds in both directions, a floor of kitchens without a corridor, and saving and loading. A floor takes 44 ms to dress and gets about 300 pictures.

### 003 The layout of the power plant (Dec 25)

- **Decided:** one plant makes both power and heat. It takes a courtyard and its four wings: boiler hall, rooms, turbine hall and an open yard, from north to south.
- **Always the same way round,** because the machines are drawn from few sides. The chimney needs nine levels.
- **How many:** one on small maps, four from 24 courtyards per side on.
- **Look again when:** it should be moved or turned. Then all entrances, machines and floor cuts need a check.

### 031 How the plant's machines are drawn (Dec 25)

- **Decided:** `tile_power.py` draws each machine from a 3D model and cuts it into one tile per square and floor. Where a floor is cut, the top is black.
- **Why:** the game hides all floors above the player, so a boiler five floors high has to look right from each of them.
- **Also:** the chimney and the cooling tower have no rooms. Otherwise the game gives them a ceiling and indoor light.

### 037 Steel, concrete and less dirt (Dec 23)

- **Decided:** corridors have green oil paint under streaked whitewash, steel doors and railings, and stencilled white signs. Ordinary wings are fairly clean. Poor wings, poor floors and the factory keep the dirt.
- **Why:** people lived here more or less all right until recently.
- **Instead of:** brown flat doors, colourful floors and grime everywhere, as in the first versions.

### 028 Names belong to the wings (Dec 24)

- **Decided:** wings have names such as ХРУШ-375, painted at both ends of the corridor. Letters run from north to south, numbers from west to east.
- **Instead of:** names for the crossings. A flat's address is its wing, and the keys need one.
- **Detail:** Ё, Й, Ъ, Ы and Ь are left out as in real codes, Ю and Я because two rows would come close to swear words.

### 039 Names belong to the stair halls (Dec 30)

- **Decided** (Pavel, Dec 30): only stair halls have a name, such as ХРФЦ 175: letters from north to south, numbers from west to east, one step per courtyard. The signs in a corridor show only the part that changes, "← 175" and "176 →" or "ХРФЦ →" and "← ХРФЧ". This replaces 028.
- **Why:** with a name for every wing, four of them stand around each stair hall, and there are too many on the walls.
- **Addresses:** the pair of stair halls around a wing, ХРФЦ 175–176, with floor and flat. Keys need them.
- **Instead of:** "175 → 176" on every sign. The sign at each end already says what comes next.
- **Fits 035:** a part of the endless block has exactly one stair hall, so it needs one name.
- **How:** the map files have blank signs where the names belong. `ProjectKhrusch_Names.lua` puts a tile for every single letter and digit in their places. A name has four places for letters and three for digits, so 282 tiles are enough for all names, on both kinds of wall. Another 300 smaller ones are for the notices about places nearby.
- **Instead of:** a tile for every pair of letters, as in 028. That needs a new tile for each new row.

### 045 Places have their names outside, by the gates (Dec 30)

- **Decided** (Pavel, Dec 30): ШКОЛА, ПОЧТА and the like stand in the stair halls, beside the gate that leads there, and nowhere inside. Whoever is inside knows where he is.
- **How:** every stair hall has a blank sign beside each of its four gates. `ProjectKhrusch_Names.lua` fills in what is behind the gate on this floor, because only the game knows which wings meet there.
- **Along with it:** fewer and simpler words everywhere, at most two plates in a corridor (those of rooms that somebody would look for; shops and workshops all have theirs), and names and arrows in the middle of two squares instead of squeezed into one.

### 046 Windows that are only painted (Dec 30)

- **Wanted** (Pavel, Dec 30): strange floors that one can't tell from outside.
- **Decided:** a floor without windows has pictures of the usual ones on its outer wall, with curtains (`khrusch_blind_01`). Inside there is a plain wall.
- **Instead of:** real windows with a wall behind them. The game would let people look in, climb in and break them.

### 084 Flats that show who lived there (Jan 1)

- **Wanted** (Pavel, Dec 15): things in a flat should tell who lived there. Until now a player could hardly tell one ordinary flat from the next.
- **Decided:** one ordinary flat in four is one of sixteen kinds, which Codex drew (`Tools/khrusch_lives.py`, `TASK_FLATS.md`): eight show who lived there, eight what happened there last.
- **Same rooms:** only the furniture differs, so the map keeps its number (041) and worlds that began with 0.9 or later go on. Places where nobody has been yet have the new flats. At the edge of what somebody has seen, a flat can have half of its old and half of its new things.
- **Chosen last,** with chance of their own, so that guests, marks and starting places stay where they were.
- **Their sewing machines have no belt** for a power plant (078), or nobody would have to go to a sewing factory.

### 029 Official texts know nothing of strange floors (Dec 24)

- **Decided:** signs are short, plain and official. Only handwriting may mention the stairs, and only rarely.
- **Why:** this is still Project Zomboid's world, where something terrible happened a short while ago. The strange things came with it.

### 030 No more systems than needed (Dec 24)

- **Decided:** impossible stairs, identical flats and a few strange floors are enough. No crews, no spores, no monsters in the courtyards.
- **Why:** Pavel doesn't want to overload the mod with features. Hordes already move through the corridors.

### 068 The player doesn't comment on what happens (Dec 31)

- **Wanted** (Pavel, Dec 31): no exclamations such as "Why is it so hot in here?", or "Wait... I was going down" on the stairs. One should see what happens, and later feel it by the moodles and his state.
- **Decided:** he says nothing any more. Three lines on the stairs, two on hot and cold floors and five in the yards are gone.
- **Coughing in the yards** stays, because zombies hear it, but without "Cough!" or "Ah-choo!" over his head. The game writes that whenever it lets him cough (`TriggerSneezeCough`), so the script plays the voice and the movement itself. If he catches a cold there, the game does it its own way again.
- **Kept:** the note "It's barred from the other side" when he tries such a door. The game has the same kind of note for barricaded doors. From the south or the east the bar is hidden behind the door, and he would look for a key that doesn't exist.
- **Costs:** nothing tells him now that the fog doesn't take him back along the walls. That may stay so (070).

### 048 Two strange floors in place of the one with all the doors (Dec 30)

- **Decided:** the corridor with a door on every square is gone. Pavel didn't find it eerie, and one could tell it from outside.
- **Instead:** a floor where every flat stands open and a chair in each hall faces the corridor, and one where curtains hang on bare walls.

### 050 A floor full of rats (Dec 31)

- **Wanted** (Pavel, Dec 30): rats or cockroaches, a lot of them, in strange places.
- **Decided:** 76 rats sit in rings around a mannequin under a lamp and look at it. When somebody comes near they run, the closest first, and the rest as the news travels through the rings.
- **Real animals:** 76 of them cost next to nothing (19 ms a frame on the laptop, 18 without them), but creating one takes up to 18 ms, so one is made in each frame while the player is still at the gate.
- **Found:** telling an animal to stay (`setBlockMovement`) doesn't hold it for even a second. So the script stops each of them in every frame, which takes 0.8 ms. Taken off the cell's list of moving things they do sit still, but the game doesn't draw them.
- **They vanish** out of sight, all but six. Otherwise they would stay in the save, 76 for each such floor, and multiply.
- **White tiles:** on a dark floor one can hardly see them.

### 051 Plaster that grows (Dec 31)

- **Wanted** (Pavel, Dec 30): something like flesh or moss that grows on walls. "What color could it be? Red, gray, maybe like somehow related to mannequins, but how?"
- **Decided:** it is plaster, as white and grey as what a mannequin leaves when it shatters. It comes out of walls and floors in knobs, and here and there a hand sticks out of a mound. So nobody has to explain where mannequins come from.
- **Instead of** red flesh, which belongs to other games.
- **Found:** what is part of a wall (`WallOverlay`) must not have a depth map. With one, the game hides it behind the wall. So the same drawings are split into two tilesets, one for floors and one for walls. The screen of the cinema and the barre had the same mistake.

### 052 Marks on the floor (Dec 31)

- **Wanted** (Pavel, Dec 30): labels on the floor that show how strange a place is.
- **Decided:** they are drawn by hand or with a stencil, on the floor of ordinary corridors: hopscotch that goes on to 49, footprints that end, "СТОЯТЬ ЗДЕСЬ", the letter Ё, which no floor has. One corridor in 80 has one, one in four next to a single strange floor and four in ten where a part has several (`P_MARK`).
- **Why few:** whoever has learned what they mean should be glad to see one.

## Tests

### 004 Tests run in a folder of their own (Dec 29)

- **Decided:** a test game gets its own folder for mods, settings and saves with `-cachedir`, and `LAB.safe(true)` protects its character. `KhruschTest.bat` takes the folder from `khrusch_args.txt`.
- **Why:** personal saves and the installed mod stay untouched.
- **Watch out:**
  - The folder needs `mods/reset-mods-42_00.txt`, or the game empties the list of mods.
  - Give every test command a new number. An old one can run again when the game starts.
  - Restart the game after about five worlds, because each one keeps some memory.

### 032 The game isn't decompiled (Dec 24)

- **Decided:** we use the published type stubs, the game's own Lua, Java's profiler and tests in the running game.
- **Why:** Claude's safeguards don't allow it, and so far these sources were enough.
- **Look again when:** the developers publish more.

### 033 The test laptop keeps Windows (Dec 24)

- **Decided:** no Ubuntu on it, which Pavel had asked about.
- **Why:** the mod is played on Windows, and the tests already ran there.

### 076 What friends get (Jan 1)

- **Wanted** (Pavel, Jan 1): let friends try the map. Nobody has played it for weeks yet, and our tests are mostly scripts with God mode.
- **Decided:**
  - The test window (049) is off unless the sandbox option is on.
  - The start screen offers five homes instead of 56 places. Names such as "Strange: rats" gave the surprises away. The test window still jumps to every kind of place.
  - In multiplayer, a window says that the map is for one player.
- **Rule:** friends keep the same map for some weeks. Scripts can change meanwhile, but every new map needs a new world.

### 049 A test window with cheats of its own (Dec 30)

- **Decided:** a small window lists every kind of place and jumps there, and has boxes and buttons for whatever helps with testing. The sandbox option Test window takes it away. It goes before the mod is published.
- **Why cheats of its own:** the game ignores `setGodMod`, `setInvisible`, `setGhostMode` and roles unless it was started with `-debug`. So the script heals the player all the time, and calls `setUseless(true)` on zombies within 30 squares: they stand still and see nobody.
