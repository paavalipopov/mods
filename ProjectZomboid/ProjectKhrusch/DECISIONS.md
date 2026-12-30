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

Partially superseded by 009 for single-player stair halls. The size and regeneration proposals remain open.

The user asked how to balance load times, variety and repetition. A finite block, a smaller block with connected opposite edges and regenerating unused floors remain alternatives. Measure transition time and persistence of players, bases, zombies and loot before choosing. Keep occupied areas intact.

## 007 • Plant lighting • 2026-12-29

Pavel requested a legible boiler deck. The development choice was two warm level-three lights at the stair and junction per plant. Uniform brightness would flatten the interior. A fixed coordinate prototype worked on only one map. The generator exports origins and the existing lamp queue handles load events. Both lights were present at noon and night at one full-map plant. Recheck after stair or rail sprite changes and on return after unloading.

## 008 • Periodic movement stalls • 2026-12-29

Pavel requested an investigation of stalls every eight squares. Main-thread samples show ChunkSaveWorker calling IsoMetaGrid.saveToBufferMap and savePart. The median distance between sampled save groups was 7.4–8.3 squares per route. The development decision is to keep normal saves and the two logical rooms per flat. Fewer rooms could reduce serialization work at the cost of lighting and loot behavior. Test an isolated variant before changing the default. Revisit if a supported incremental room-save mechanism becomes available.

## 009 • Opposite halls • 2026-12-30

Pavel asked for an apparently endless block. The implementation choice is straight horizontal wrapping on both axes. A mirrored seam would reverse the ordering of towers. Straight pairing preserves floor, direction of travel and cross-axis coordinates. A player crosses by stepping outward onto the central three tiles at an upper hall end. Ground-floor players can choose a context action or use the exterior door normally. Roof travel stays unchanged.

The underlying map is finite. A single-player transfer lands one tile inside the opposite hall. It moves the player only. Zombies, audio, sight lines and thrown objects do not cross. A loaded destination is checked for obstructions. Distant unloaded destinations cannot be checked this way. Revisit before release if construction blocks an arrival, pursuit breaks immersion or a networked version is planned. Do not discard distant player changes to implement wrapping.
