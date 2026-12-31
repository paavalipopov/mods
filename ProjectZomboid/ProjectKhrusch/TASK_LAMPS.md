# Task: red lamps that flicker in strange places

A small job of its own for a second developer, on the branch `lamps`. It needs the game. Last changed: December 30, 2026.

Pavel wants strange places to give themselves away by their red emergency lamps: they flicker now and then, and in stranger places they go out for a while. Most of the time they stay on. It must not cost much, and there has to be a way to turn it off.

- **Yours:** `ProjectKhrusch/42.0/media/lua/server/ProjectKhrusch_EmergencyLights.lua`, a new sandbox option in `42.0/media/sandbox-options.txt` and its text in `Translate/EN/Sandbox.json`. Hands off: all other scripts and `Tools/`.
- **First question: what does it cost?** Whenever a light changes, the game draws everything around it again (`DECISIONS.md`, 018). Measure one lamp, five lamps, and a whole corridor, on and off, in milliseconds per frame. Compare `setActive` on the light source with removing and adding it.
- **Then:** only lamps within about 15 squares of a player, on his floor. No fast flashing: at most two changes a second, for people who can't bear it. A flicker every few minutes, an outage of 5 to 20 seconds.
- **How strange a place is** comes from one function, `strangeness(x, y, z)` with 0 to 1. Take the one in `ProjectKhrusch_Mannequins.lua` as a start. Claude will connect the real one.
- Test as in `TASK_MANNEQUINS.md`, "Testing".

## Results

Write here what you measured, with the version of the game, and what is open.
