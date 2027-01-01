# ProjectKhrusch test checklist

The map is one block that never ends, with 6 floors and a flat roof. Everybody starts in the home
region, 22 x 22 courtyards with a factory in the middle; `Previews/map_places.png` shows what is
where. `python Tools/build_map.py --courts 23 --endless` builds it into `ProjectKhrusch/common/media/maps/`;
`Tools\Stage-Release.ps1` copies the mod to `Zomboid\mods\ProjectKhrusch`. Restart the game after
that, and start a new world.

Check `Zomboid\console.txt` for errors after each step. Starting the game with `-debug`
(Steam: Properties > Launch options) allows teleporting and ghost mode.

1. Start: ProjectKhrusch shows in Mods with its poster. After enabling it and restarting the
   game, Solo shows Select World with "Khrusch", then a map of the block with a legend and five homes
   to choose from: anywhere, beside the factory, better flats, a dormitory, a run-down wing. There is no
   error box. In the first two you start in a flat's hall, on any floor but the ground floor. Every other
   kind of place in this list ("jump there") is in the test window, which the sandbox option Test window turns on.
2. Looks: walls, doors, windows, floors and furniture appear as in the previews; no red
   question marks or missing walls. Doors, mailboxes, railings and steps don't cut through each
   other or through you. Signs, pipes and cabinets vanish with the wall when it is cut away.
   The wide living-room windows and the narrow kitchen and stair-hall ones open, close and
   break (the wide ones one half at a time), and curtains hang behind a bed that stands
   against the same wall. Outside, seams split the concrete into one panel per room.
3. The block never ends: walk or run in one direction, over the ground floor, the upper floors and the
   roof. There are always stair halls, wings and courtyards ahead, never grass or black nothing. Do you
   ever run against an invisible wall, and for how long? No roof or upper floor hides what you should
   see: along a corridor, through a gate, out of a window. The game never drops to the main menu while
   new places load. Close the game, start it again and go on with the world: everything is as before, and you can
   walk on through ten courtyards or more.
4. Names: only stair halls have one, letters over a number (ХРУШ 374 is north-west of the factory at home).
   Letters go up to the south (ХРУЧ, ХРУШ, ХРУЩ, ХРУЭ, ХРФА), numbers to the east. At each end of a corridor
   an arrow and the part that changes say which hall is there, and that must be true. In about half of the
   corridors a notice says what is nearby, at which hall and on which floor ("ПОЛИКЛИНИКА / ХРУТ 385 В");
   follow one and see whether it is there. Official texts are short and plain. A few people have written on
   the walls of floor Б by hand. What a place is called (ШКОЛА, ПОЧТА) stands beside its gate in the stair
   hall, and nowhere inside.
5. Light: switches turn room lights on and off while the power is on; you can see one in every
   room, at most two squares from its door, and four along a corridor. In a flat, the kitchen shares its light with the room, and the
   bathroom with the hall, where its switch often is. Corridors, stair halls, passages and the factory have red
   emergency lamps that glow dimly, with or without power.
6. Getting around: flat doors, the gates between corridors and crossings, and the stairs. On the
   roof: a booth with a metal door, a concrete floor, and a low parapet you can climb over.
   The stairs go in circles. Walk down from Б or up from Е: usually you come out on В, Г or Д, and the
   only sign of it is the letter on the wall. Does anything flicker on the first step down or on the
   last step up?
   The stairwell: face the railing and hold E to climb over it. You fall past eight floors or more and
   land on А. From Б that hurts a little, from Г more, from Д or Е it kills. A sheet rope can be tied
   to the railing.
   In one try out of five, on any staircase, they lead to the ground floor or the roof instead; the
   sandbox page "Khrusch" sets the chance. From the ground floor and the roof every staircase works as
   usual. The duty roster ("ГРАФИК ДЕЖУРСТВ") on the wall of a housing office (ЖЭК) or a police station
   (ОТДЕЛЕНИЕ МИЛИЦИИ) can be read: right-click it.
7. Courtyards: every wing has a passage to the ones on either side of it, through doors you can see
   through. Most have a playground, laundry lines, benches, trees or beds; about one in six is nearly
   empty. Barred windows can't be broken or climbed through.
   They are deadly: the fog is yellow-green, and
   - bare skin burns, and a burn needs a bandage. In full clothes nothing burns;
   - you cough, get sick, see less and less, and die within two minutes if you stay. With a gas mask and a
     filter you breathe freely, but you see less to the sides;
   - when you walk out of the middle, you are often back in it. Close to a wall that never happens;
   - after 12 seconds a mannequin comes for you. It stands still while you look at it, and in the fog you
     only see seven squares far. Its touch breaks a bone and leaves you in the middle.
   Is it too deadly, or not enough? Can one learn how it works without being told? On farms and on the roof
   the air is clean. The box "Yards are harmless" in the test window turns it off.
8. Flats: poor ones (mattresses, boxes), empty ones (fittings only) and abandoned ones
   (junk, darker grime), and whole poor wings or floors. Baths, showers and basins give water.
9. Zombies: up to about 10 per corridor, a few per stair hall, some flats empty; densities are at
   the top of `ProjectKhrusch_IndoorZombies.lua`. `console.txt` has a line "ProjectKhrusch: went over
   1154 buildings ..." for a world and "... zombies placed around a new character". None should appear
   in front of you, not even when you see into a wing or a stair hall for the first time.
10. Loot: coats and shoes in halls, clothes, books and dishes in rooms, mail in the mailboxes; no
   scrap metal or tools in flats, except by chance.
11. Siren: walking into a new part of the block sometimes sets off an air-raid siren on the roof,
   and zombies come. No house alarm rings. In a `-debug` game, `ProjectKhruschSiren(x, y, z)` in
   the Lua console sounds it at a square. Is it loud enough outside and through the walls?
12. Performance: loading time, and frame rate in the corridors, the crossings and the factory. Does it
   stutter when you run through new corridors? After a long walk, does it stay as fast as before?
13. Places (clinic, school, police, market and the single floors): their walls have a colour
   of their own, their name stands beside the gate in the stair hall, and the zombies there wore the
   right clothes. Look at:
   - the market: you see the floor below through the opening upstairs, the two flights between the
     floors work, shop windows are clear glass;
   - the school's gym: two floors high, with a balcony over it;
   - the police: the duty room and the passport office on А, detectives and the armoury on Б, the civil
     defense post on В, its shelter on Г, and the cells above it in two tiers, dimly lit by red lamps,
     most barred doors unlocked, some open;
   - the offices: typewriters and lamps stand on their desks, drawing boards in rows, the computer's
     cabinets along the walls, a model of the block in the design bureau;
   - a floor of better flats (СПЕЦЖИЛФОНД): two flats in one, a red runner in the corridor.
   - the sewing factory (jump there): six halls full of
     sewing machines. Does the game stutter in there? Are the zombies mostly women?
   - the food plant (ПИЩЕКОМБИНАТ; jump there): six floors, each with another trade. Can one tell the floors apart?
     Is there too much food, or too little? Does the game stutter in there?
   - the swimming pool (БАССЕЙН; jump there): a dry basin as deep as a floor, and its edge has no railing. Do you see
     the edge in time? Do zombies fall in when they come for you, and do you get out by the steps in the north? Climb
     the diving tower too.
   - the water station (ВОДОКАНАЛ; jump there): dark water on А, В and Г. Can you fill a bottle from it (it must be
     boiled)? The game offers fishing there as well: should that stay? Does it look like water? Do you see the
     bridges on Д and Е in time, and the water below from them? There are gas masks and filters in the chlorine stores.
   - the radio plant (РАДИОЗАВОД; jump there): a tower in an open hall, with bridges on other sides on each floor. Do you
     find the way up? Does it stutter in the assembly hall?
   - the printing house (ТИПОГРАФИЯ; jump there): presses two floors high, and a flat with two walls among the shelves.
     Do the nine mannequins in the toy workshop (floor Б) look right?
14. Farms: crops grow and can be picked, in the fields and (at any time of the year) in the
   greenhouses; the greenhouse roof is glass, seen from above too; troughs can be filled, hens live
   in the hutches, and cows, pigs or sheep in the yard. The fences' gates open. There are six kinds to jump to:
   mixed, dairy, poultry, greenhouses, livestock and abandoned. Do they look different enough? The abandoned one has
   the fog of the yards.
15. Loot in places: medicine in the clinic, food in canteens and grocers' shops, books in the
   library, guns only behind the armoury's door, tinned beef and condensed milk in the shelter's
   food reserve.
16. The in-game map (M): the home region in the game's colours, with the names of stair halls and places in
   Cyrillic letters once zoomed in. Beyond it the map is empty. In the dark it doesn't open (the game's sandbox option "Map needs
   light"): go to a lit room or switch on a torch. The presets Rising and Outbreak also allow the mini-map.
17. Hordes: the sandbox page "Khrusch" has three options for them. In a `-debug` game,
   `ProjectKhruschHorde(x, y, z, 15)` in the Lua console brings one to the corridor nearest to a
   square; `console.txt` says what it does ("ProjectKhrusch: horde ..."). Do its zombies walk
   together, take the stairs, come after you, lose you and walk on? At a shut gate they mostly hit it for
   ten seconds and go somewhere else; the more gates they have left, the likelier they break one (in two or
   three minutes). Behind your own gate, can you tell what they are doing? When they chase you, they
   always break it. Do they leave the doors of flats alone that they only pass? Does a
   big one lose its slow ones? One of 10 should forget you after 18 seconds, one of 60 after 90.
18. Strange and ruined floors: few near the factory at home, more with time and distance. Jump to one of
   the entries "Strange: ..." and "Ruined: ...", which take you to any floor of that kind.
   - Things creep in: ice, heat, plaster, mannequins or marks in corridors that were ordinary before, worse
     from week to week, but never while you look. The test window has a button for each, for ten days more
     ("10 days later"), and for making the place calmer or stranger. Where you live for a day or two, all of
     that goes away, next door a bit less. Does the block get strange too fast, or too slowly?
   - Is it dark enough to be uneasy, but not too dark to walk? The burnt floor has red lamps only.
   - The mannequins: look at one, look away for a few seconds and look back. Some turn to you, and here some
     come closer, but you should never see one move. If you don't turn around, it stands four squares behind you,
     and two and a half seconds later right beside you. Its touch brings panic, sickness or tiredness, and it falls
     to pieces, which hold its clothes. A blunt weapon breaks them. Is that too much?
   - Bricked-up flats: on each side of the corridor one doorway has been broken open. From that flat, holes in
     the walls lead to all the others.
   - Survivors: their food boxes should be nearly empty.
   - Identical flats: the same number on every door, and only a chair in one of them.
   - Rats: they sit in rings around a mannequin and look at it. They run when you come closer than five squares, or
     eight when you run; if you sneak, you get as close as three.
   - Plaster: it grows out of walls and floors, and here and there a hand sticks out.
   - The laid table: the whole floor is one hall with a table for forty. The candles burn, and one plate is empty.
   - The red lamps: in a part with strange floors, and beside one, a few of them flicker every few minutes, and in the
     strangest parts they go out for up to 20 seconds. The test window has buttons for both. Is it too much?
   - Hot and cold floors: there is ice on the floor and rime on the walls, or peeling paint and pipes with steam. In
     ordinary clothes a moodle comes after about ten seconds. Undress or dress up, or leave.
   - The strangest places, far from home: no zombies, only mannequins, nearly all of them awake. A touch kills. The test
     window takes you to one ("Strangest of all: no zombies"). Can one get through at all?
   - Marks on the floor of ordinary corridors (a hopscotch, footprints that end, a letter): they are rare, and more
     common beside a strange floor. Did you see any, and did you wonder what they mean?
   Which ones are boring, or don't belong here? Are there too many, or too few?
19. Locks: about half of the flats are locked, and now and then the gates at both ends of a corridor.
   Without the key, "Open Door" is grey in the door's menu, and E only rattles it. Zombies, drawers and
   key rings have keys: "ХРУЩ 375-6, 05Б" opens flat 05Б in the wing between the halls ХРУЩ 375 and 376 (even
   numbers are across from the painted ones), "ХРУЩ 375-6, Б (gates)" the gates of that corridor, "... (cells)"
   the cells of the prison there. Your own flat is open, and your key marked "(home)" says where it is.
   The sandbox page "Khrusch" sets how many are locked.
20. Bars: some gates have a steel bar across. From its side the gate opens and the bar falls off. From the
   other side it doesn't open, and a note over your head says why. Right-click lays the bar across or takes it off. It is still
   there after loading. With a crowbar, a locked door has "Force the lock" in its menu: some 20 seconds of
   banging, and it is open for good.
21. Mannequins: a blunt weapon makes one burst into a puff of dust, with a sound, and a heap of plaster with
   its clothes in it stays on the floor. A touch can make everything dim but for a small circle, which
   opens again over three minutes.
   Doubles: in the test window, "Curse 3" takes you away without your backpack, and "Curse 4" kills you. From then on a
   mannequin in your clothes leads a horde through the block. Make a new character in the same world, or begin a new
   world: it is there too. "My double and its horde" brings it near you. As long as its zombies are around, nothing
   hurts it. Then break it with something blunt: is everything back that you had? Whoever dies of anything else in the
   block comes back like that as well, in his clothes and with his passport.
22. Every new map needs a new world. In an older one the mod says so and prints nothing.
23. The test window comes only with the sandbox option Test window, on the page Khrusch. At the top left, it opens when the mouse is on its title. Each click on a kind of place goes
   to the next one of that kind; the game stands still for some seconds meanwhile. The boxes stay as they
   are after loading.

## A power plant that runs

The quick way: a world with the sandbox option Test window, then "Power cut" and "Power plant runs". The nearest plant runs, and the stair hall you are in has power if it is at most six courtyards away. The long way, which is the one to play:

1. In the control room (В) of a plant (ТЭЦ), right-click the desk: the shift log says what is broken, and the board shows it.
2. Right-click a sewing machine, a lathe (factory) and a transmitter (radio plant, Е): each has one part. Lathes want a wrench, transmitters a screwdriver. Afterwards that machine has none any more.
3. Fit the belt at a pump beside the coal mills (А), the coupling at a turbine (Б), and the relay in the relay room (Б).
4. Boilers (А): wood and the like go in by the game's own menu, coal with a shovel. Light them with matches and something that burns. The hall in front of them glows, and you hear the fire. With the coupling, the turbine hums and lamps go on all over the plant.
5. On the board, click halls. They and the lines east and south of them light up, six at most. Go there: corridors and the stair hall are lit, switches, fridges and stoves work, and next door it is as dark as before. In the winter it is warm.
6. Walk away for ten courtyards and come back, save and load, let the fuel run out, light the boilers again: each time the lamps are as they should be.
7. Stay for a few hours: zombies come to the turbine, and now and then a horde.

## Nights

1. Sleep in a strange part of the block with a mannequin on the same floor, and shut the door first. In the morning it stands in front of it, or some do. The red lamps that flicker say where it is strange.
2. The same with the door open: they stand around your bed when you wake up, and do nothing for about two minutes.
3. The quick way: the button "Night visit" in the test window does it at once, wherever it is strange ("Stranger") and there are some ("Mannequins").
4. Lamps: with power, switch some on and some off, save, load. They are as you left them.
5. Let zombies break a door near you. The game must not stand still.

## Things for the rubbish room

1. In a corridor, with the test window: "Cold", "Hot", "Plaster", "Mannequins" or "Marks". A thing lies there in a pale blue light: a clock, a kettle, a hand, a doll, shoes. In the game it is the same wherever something has crept in.
2. Take it to the rubbish room of any stair hall, and drop it or put it into a bin. The red lamps flicker, its tooltip says "Just rubbish now", and the corridor is normal when you come back.
3. Break a mannequin with a blunt weapon: in the heap is a hand. It counts as well.
4. Burn one in a boiler: fuel for 24 hours.

## Combined heat and power plant

Use the seven-courtyard fixture and the default seed for a plant at courtyard (2, 5). Run the following from the mod source directory.

    python Tools/test_plant.py
    python Tools/build_map.py --courts 7 --no-previews --jobs 2
    python Tools/check_map.py --courts 7 --jobs 2
    python Tools/draw_place.py "power plant" plant-interior.png --levels 0,1,2 --scale 0.35

The fixture covers nine cells. Check for a zero problem count and the power plant spawn (224, 432, 1). The three-courtyard fixture lacks a plant. Its origin is (24, 24), while horde discovery currently assumes (64, 64).

Test the isolated copy with a protected character. Check the turbine gallery, boiler gratings, control room, switchgear, outside yard, upper roof and wing connections. Record room, floor and position at each stop. Reject black, stale or duplicate screenshots. A position match alone cannot establish visible lighting or correct depth ordering.

Building a fixture also rewrites MapLabel.json for its dimensions. Generate the default map and its labels together before preparing a full release.

### Fast plant checks

Use a separate development copy. Run the following twice to check tile reuse. A change to Python inputs, game media, dependencies or tile outputs can trigger a rebuild. Use a normal build before release.

    python Tools/build_map.py --courts 3 --no-factory --jobs 1 --no-previews --reuse-tiles
    python Tools/check_map.py --courts 3 --no-factory --jobs 1

Expect one cell, 3,720 rooms, 146,551 reachable squares, zero problems and spawn (56,200,1). Include the generated shared ProjectKhrusch_Layout.lua when staging. The regular three-courtyard fixture still has a factory. The small plant passed offline checks. Check in-game horde discovery at origin (24,24) separately.

### Full-map movement baseline

Use a fresh protected character on the 33×33 build. Prepend `LAB.corridorBaseline=true` to Tools/lab/runs.lua in the same command. All eight routes keep scripts enabled. Routes 5–8 revisit routes 1–4. Route 3 avoids the club, so compare paired routes within this test. Wait for the final over marker. Run Tools/lab/corridors.py with the console path and Tools/lab/profile.py with the matching Java recording and console. Verify the recording clock against elapsed wall time before correcting drift.

On Build 42.23.0 with 404,579 rooms and a 3 GB heap, four 200-square routes at five squares per second gave 356 frames above 100 ms on fresh routes and 52 on revisits. Worst frames were 523 and 176 ms. Room saves accounted for 2.3–4.5% of main-thread samples. Sample shares cannot establish individual pause durations. Repeat in different orders before drawing conclusions about optimizations.

### Opposite stair halls

Use Tools/lab/edges.lua on an isolated full map with the generated layout. This test uses LAB.put to step onto thresholds. Wait for "edge checks complete" and inspect the five positions. West and east at y=263 on floor 2 should land at x=2189 and 65. North and south at x=263 on floor 4 should land at y=2189 and 65. The ground-floor west door should remain at (64,263,0).

On Build 42.23.0 all four landings were stable after 3.5 seconds. A separate pathfinding walk from (68,263,3) to the west threshold reached the east hall on floor 3. At ground level, right-click on the exit mat and select "Continue through the block". The west-to-east round trip preserved an opened door in the same session. Still test saving and reopening, blocked landings, split-screen and zombies in pursuit. Multiplayer crossings are disabled.

### Version 0.13: flats that show who lived there

Checked without the game only (084). One ordinary flat in four has them. Jump to a few wings with the test window and look into the flats.

- Suitcases, the birthday table, paint cans, stacks of tins and drying racks (`khrusch_lives_01`) look right from all four sides, and nothing stands in a wall.
- Desks, tool cabinets and bedside tables have something in them.
- A sewing machine in a flat offers no belt. One in a sewing factory does.
- An old world goes on. Where nobody has been yet there are new flats, and at the edge of what somebody has seen a bed may be cut in two.
