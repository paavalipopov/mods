# ProjectKhrusch decisions

## 001 • Map packaging • Existing implementation

Put generated map files under common/media/maps/ProjectKhrusch. Keep version-specific tiles and Lua under 42.0. The build documentation requires the shared map path for discovery. Revisit after testing discovery in a newer game version.

## 002 • Room count • Existing implementation

The original profiling work linked traversal pauses to the number of rooms. Joining a kitchen to the adjoining room and a bathroom to the hall reduces the count without removing visible partitions. The spaces now share lights. Compare traversal time, lighting and loot before separating them again.

## 003 • Plant layout • Recovered design

The combined heat and power plant uses a courtyard and four adjacent wings. The user requested the facility. The generator chose a fixed orientation because equipment has a restricted set of rendered views. It places one plant when space permits, or up to four from 24 courtyards per side. The chimney needs nine levels, beyond the six occupied floors. Moving or rotating the site requires checking all entrances, machinery views and floor cuts.

## 004 • Test isolation • Testing decision

A stale Lua command can run when a profile starts. Use a disposable cachedir and a fresh command ID. Build 42 cleared the mod list when the reset marker was absent. Confirm the new ID in the isolated console and check the actual player square before recording a gameplay pass.

## 005 • Renderer memory • Recovery decision, 2026-12-29

A worker per processor exhausted memory while drawing power machinery on Windows. Use at most two render workers. This costs time on larger machines. Cache the index before dispatching map checks because Python pool workers cannot launch their own pool. Revisit the limit after measuring peak memory on representative machines.

## 006 • World boundaries • Open

The user asked how to balance load times, variety and repetition. A finite block, a smaller block with connected opposite edges and regenerating unused floors remain alternatives. Measure transition time and persistence of players, bases, zombies and loot before choosing. Keep occupied areas intact.
