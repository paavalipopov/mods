# Tests for the block that never ends

They run in a test copy of the mod with `KhruschLab.lua` in it (`../run.sh` sends them). Copy this folder and `run.sh` into the test game's folder as `tests/`, because `again.sh` and `menu.sh` look for the game's `console.txt` one level up.

- `menu.sh` waits for the main menu. `start.lua` makes a new world there, with the character at a square of the box, and `continue.lua` goes on with the latest one. `again.sh` goes back to the menu and does either, without starting the game anew. Start it anew after five or six worlds, because each one keeps some memory.
- `state.lua`: rooms, containers and zombies on all squares around the character, and what the printer has done.
- `walk.lua`: moves her through the block (`LAB.dx`, `LAB.dy`, `LAB.speed`, `LAB.len`, `LAB.z`) and says how long she was held, how long the frames took and what each step of the printer cost.
- `memory.lua` and `lists.lua`: what stays in memory, and how long the game's own lists are.
- `places.lua`: pictures of places (`LAB.stops`). `view.lua`: pictures in a stair hall and its wings after the floors above have been seen; nothing may be covered.
- `signs.lua`: are any names still blank?
- `herds.lua`: animals on farms. `mannequins.lua`: what mannequins around her do for half a minute.
- `die.lua` ends her life. After "Continue with new character" and a click on a place, `accept.lua` makes the next one.

Before a jump, call `ProjectKhruschPrintAround(x, y)`.
