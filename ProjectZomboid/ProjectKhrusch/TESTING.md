# ProjectKhrusch test checklist

The test map is one block of 3 x 3 courtyards, 6 floors and a flat roof, in a world of its
own. `python Tools/build_map.py` builds it into `ProjectKhrusch/common/media/maps/`;
`Tools\Stage-Release.ps1` copies the mod to `Zomboid\mods\ProjectKhrusch`.

Check `Zomboid\console.txt` for errors after each step. Starting the game with `-debug`
(Steam: Properties > Launch options) allows teleporting and ghost mode.

1. Start: ProjectKhrusch shows in Mods with its poster. After enabling it and restarting the
   game, Solo shows Select World with "Khrusch: test block"; it starts and you spawn in a flat's hall, on any floor.
2. Looks: walls, doors, windows, floors and furniture appear as in the previews; no red
   question marks or missing walls. Upper floors hide when you are inside.
   The wide living-room windows and the narrow kitchen and stair-hall ones open, close and
   break (the wide ones one half at a time), and curtains hang behind a bed that stands
   against the same wall. Outside, seams split the concrete into one panel per room.
3. Light: switches turn room lights on and off while the power is on. Corridors and stair
   halls have red emergency lamps that glow dimly, with or without power.
4. Getting around: flat doors, the section doors between corridors and crossings, the
   stairs, and the well. You can climb over the well's railings and drop to the floor
   below; a sheet rope can be tied to them. The stairs go on up to the roof: a booth with
   a metal door, a concrete floor, and a low parapet you can climb over.
5. Outside: the outer crossings have entrances on the ground floor. Courtyards can only
   be reached through ground-floor windows. Note whether the game grows trees or grass on
   the courtyards and the open ground (B42's world generation).
6. Flats: poor ones (mattresses, boxes), empty ones (fittings only) and abandoned ones
   (junk, darker grime), and whole poor wings or floors.
7. Zombies and loot: how many zombies (up to about 10 per corridor, a few per stair hall, some
   flats empty; densities are at the top of `ProjectKhrusch_IndoorZombies.lua`); after a start
   in a flat, the rest of the block still has zombies (`console.txt` has a line
   "ProjectKhrusch: start building has ..."); kitchens, bathrooms and living rooms hold loot.
8. Performance: loading time, and frame rate in the corridors and crossings. The whole
   block is one building of about 8,800 rooms, as the TIS tools would make it.
