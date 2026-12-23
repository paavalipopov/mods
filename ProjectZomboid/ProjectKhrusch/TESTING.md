# ProjectKhrusch test checklist

The map is one block of 9 x 9 courtyards on 3 x 3 cells, 6 floors and a flat roof, with a
factory in the middle, in a world of its own. `python Tools/build_map.py` builds it into
`ProjectKhrusch/common/media/maps/`; `Tools\Stage-Release.ps1` copies the mod to
`Zomboid\mods\ProjectKhrusch`. Restart the game after that, and start a new world.

Check `Zomboid\console.txt` for errors after each step. Starting the game with `-debug`
(Steam: Properties > Launch options) allows teleporting and ghost mode.

1. Start: ProjectKhrusch shows in Mods with its poster. After enabling it and restarting the
   game, Solo shows Select World with "Khrusch", then a choice of where to start: anywhere, or
   beside the factory. You start in a flat's hall, on any floor.
2. Looks: walls, doors, windows, floors and furniture appear as in the previews; no red
   question marks or missing walls. Doors, mailboxes, railings and steps don't cut through each
   other or through you. Signs, pipes and cabinets vanish with the wall when it is cut away.
   The wide living-room windows and the narrow kitchen and stair-hall ones open, close and
   break (the wide ones one half at a time), and curtains hang behind a bed that stands
   against the same wall. Outside, seams split the concrete into one panel per room.
3. Cell borders, at x or y = 256 and 512: the gate at the end of a corridor there works from both
   sides. Known: from about 24 squares away, the next cell's roof covers the corridor's far end.
4. Names: a crossing's walls say its name and floor; the arrows at a corridor's ends name the
   right crossings. Numbers go up to the east, letters to the south (ХРУЧ, ХРУШ, ХРУЩ, ХРУЭ, ХРФА).
5. Light: switches turn room lights on and off while the power is on; you can see one in every
   room, and four along a corridor. Corridors, stair halls, passages and the factory have red
   emergency lamps that glow dimly, with or without power.
6. Getting around: flat doors, the gates between corridors and crossings, the stairs, and the
   well. You can climb over the well's railings and drop to the floor below; a sheet rope can
   be tied to them. The stairs go on up to the roof: a booth with a metal door, a concrete
   floor, and a low parapet you can climb over.
7. Outside: the outer crossings have entrances on the ground floor, and every wing has a passage
   to the courtyards on either side of it, through doors you can see through. Barred windows
   can't be broken or climbed through.
   Note whether the game grows trees or grass on the courtyards and the open ground.
8. Flats: poor ones (mattresses, boxes), empty ones (fittings only) and abandoned ones
   (junk, darker grime), and whole poor wings or floors. Baths, showers and basins give water.
9. Zombies: up to about 10 per corridor, a few per stair hall, some flats empty; densities are at
   the top of `ProjectKhrusch_IndoorZombies.lua`. `console.txt` has a line "ProjectKhrusch:
   prepared 9 buildings ..." for a new world and "ProjectKhrusch: start building has ..." for a
   new character.
10. Loot: coats and shoes in halls, clothes, books and dishes in rooms, mail in the mailboxes; no
   scrap metal or tools in flats, except by chance.
11. Siren: walking into a new part of the block sometimes sets off an air-raid siren on the roof,
   and zombies come. No house alarm rings. In a `-debug` game, `ProjectKhruschSiren(x, y, z)` in
   the Lua console sounds it at a square. Is it loud enough outside and through the walls?
12. Performance: loading time, and frame rate in the corridors, the crossings and the factory.
