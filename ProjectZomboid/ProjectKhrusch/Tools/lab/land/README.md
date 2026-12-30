# The land that never ends, unfinished

Scripts for decision 035, not part of the mod yet. They run in a test copy that has the 7 × 7 map (`build_map.py --courts 7`):

- `Plan.lua` goes to `42.0/media/lua/shared/ProjectKhrusch_Plan.lua`, `Layout_7.lua` replaces `ProjectKhrusch_Layout.lua` there, and `Printer.lua` goes to `42.0/media/lua/server/ProjectKhrusch_Printer.lua`, and `Animals.lua` to `42.0/media/lua/server/metazones/ProjectKhrusch_Animals.lua`. Remove `ProjectKhrusch_Edges.lua`.
- `start.lua`, sent from the main menu, makes a new world. `state.lua` checks the squares around the character: rooms, containers, zombies, memory. `walk.lua` moves him through the block (`LAB.dx`, `LAB.dy`, `LAB.speed`, `LAB.len`) and says how long each step of the printer took. `view.lua` takes pictures in a stair hall and its wings after the floors above have been seen (`LAB.hall`, `LAB.floor`): nothing may be covered. Before a jump, call `ProjectKhruschPrintAround(x, y)`.

Next: walk in all directions, save and load; then names from single letters and digits; then teach stairs, locks, hordes, siren and zombies the new land.
