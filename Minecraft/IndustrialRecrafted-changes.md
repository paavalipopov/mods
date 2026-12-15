# Industrial Recrafted: our changes from upstream

The fork in `Minecraft/IndustrialRecrafted` starts from upstream `master` at 335f1da (2026-11-15), the code released as 1.1.0. On 2026-12-15 upstream had no newer commits.

Each section below is one change that could go upstream as a pull request of its own, so the maintainer can take some and leave others. The fixes come first, then changes to how the mod plays, the interface, and new content. Registrations, translations, config and the guide's `energy.md` collect lines from several changes, so a pull request takes only its own lines from those files.

Commits are in this repository. Java paths are under `src/main/java/com/portingdeadmods/indrec/`, and resource paths under `src/main/resources/assets/indrec/`. Tests are GameTests in `Minecraft/Tools/gametests`.

Add every new change to the fork here, in the same commit or right after it.

## Fixes

### Charge Pad gave free energy
- The Charge Pad charged worn armor by up to 8,192 EU per piece per tick whatever it held, because `forceDrainEnergy` stops at 0. An unpowered pad charged armor for free. Now it gives only the energy it holds.
- Commit c393f76: `content/blockentities/ChargePadBlockEntity.java`.
- Test: `BatteryGameTests.chargePadsOnlyGiveTheEnergyTheyHold`.

### Battery slots ran once per screen opening
- Battery slots only worked once a machine's screen had been opened: `MachineMenu.addSlot` registered each `ChargingSlot` on the block entity, and nothing removed them. After a load, a battery in a machine did nothing until someone opened the screen. Every opening then added one more charging pass per tick until the chunk unloaded, so in a chunk that stays loaded the rate kept growing. Energy was conserved. Now each block entity declares its battery slots with `addChargingSlot(slot, mode)`, and screens no longer register them.
- Commit 06828e2: `api/blockentities/MachineBlockEntity.java`, `api/menus/MachineMenu.java`, and the 14 block entities with battery slots.
- Tests: `BatteryGameTests.batterySlotsWorkWithoutAScreen`, `openScreensDoNotSpeedUpBatterySlots`.

### Active batteries passed energy back and forth
- An active battery charged every electric item in the main inventory, other batteries included. Two active batteries traded energy every 3 ticks, and an active battery drained into inactive ones. Batteries now skip batteries. The charging also ran on the client; now it runs on the server only.
- Commit 720c605: `content/items/electric/BatteryItem.java`. The commit also has the armor and offhand change below, so a pull request would split it.
- Test: `BatteryGameTests.batteriesDoNotChargeOtherBatteries`.

### Untranslated battery tooltip
- The "Charging: " label was a hard-coded English string. It's now a translation (`IRTranslations.BATTERY_CHARGING`, with Russian). The commit also adds a hint line, "Shift + Right-Click to switch", and shows the new state on the action bar when switched, as the drills do.
- Commit af91a08: `BatteryItem.java`, `registries/IRTranslations.java`, `datagen/assets/IRRuRuLangProvider.java`.

### Shift-clicking into machines
- Shift-clicked items go into the first machine slot that takes them, and every processing machine's input slot takes anything, so a battery landed in the input slot. Electric items now go into battery slots first. The Macerator, Extractor and Canning Machine also left their battery slot out of shift-clicking (`getMergeableSlotCount` counted 3 machine slots of their 4), and the Solar Panel counted 3 of its 1, so shift-clicking moved items within the player's own inventory.
- Commit 1bae8d8: `api/menus/MachineMenu.java`, and the Macerator, Extractor, Canning Machine and Solar Panel menus in `content/menus/`.
- Test: `MachineGameTests.shiftClickUsesMachineSlots`.

## Performance

Each of these is independent and changes nothing a player sees, except the last: tanks on screens update twice a second.

### Recipe lookups on every energy change
- `MachineBlockEntity.onEuChanged` looked up the machine's recipe again on every energy change, on the server and the client, so a running machine searched its recipes at least twice a tick. Stored energy only matters to recipes that make energy (they need room for it), so only those machines look again.
- Commit 4d81707: `api/blockentities/MachineBlockEntity.java`.
- Tests: `MachineGameTests.maceratorsFinishRecipes`, `geothermalGeneratorsRestartWhenDrained`.

### Idle machines saved every tick
- A machine without a recipe reset its progress and called `setChanged()` every tick, which marks the chunk for saving and updates comparators around it. Now that happens only when the progress changes.
- Commit 4d81707: `api/blockentities/MachineBlockEntity.java`.

### Cable transports with nothing to send
- Generators and storage units asked the cable network to transport energy every tick, even with none stored. Now they skip it.
- Commit 4d81707: `api/blockentities/GeneratorBlockEntity.java`, `content/blockentities/EnergyStorageBlockEntity.java`.

### Item energy lookups wrote a component
- Every energy capability lookup on an item wrote its capacity back into the item's components, and lookups happen every tick for items in machines and inventories and every frame for batteries on screen. Now it writes only when the configured capacity changed.
- Commit 4d81707: `handlers/energy/ItemEnergyHandlerWrapper.java`.

### Redundant energy packets
- A machine already sends its energy to nearby players when it changes. On top of that, energy spreading sent the receiving neighbor's energy on every fill, the Basic Generator sent its own every tick even when idle, and storage units sent theirs on every output. These three are gone.
- Commit 8a1060f: `api/blockentities/MachineBlockEntity.java`, `content/blockentities/BasicGeneratorBlockEntity.java`, `content/blockentities/EnergyStorageBlockEntity.java`.

### Tank updates every tick
- Tanks have no packet of their own, so a changed tank sends the whole block entity to nearby players. A Geothermal Generator burning lava or a pump moving fluid did that every tick. Now it's at most every 10 ticks.
- Commit 8a1060f: `api/blockentities/MachineBlockEntity.java`.

## How the mod plays

### IndustrialCraft 2's energy tier rule
- Receivers used to refuse energy two or more tiers below their own (`EnergyHandler.isValidTier`), so Low-tier solar couldn't fill a High-tier Basic Energy Storage Unit. As in IndustrialCraft 2, lower tiers now always flow in. Overvoltage is unchanged: one tier above is tolerated, two or more burns. Battery slots follow the same rule: items of the machine's tier or lower, and one tier above. Transformer sides keep their own strict rule.
- Commit 7362bdc: `api/energy/EnergyHandler.java`, `api/blockentities/MachineBlockEntity.java` (`isValidChargingItem`), `guides/indrec/guide/energy.md`.
- Tests: `EnergyTierGameTests` (3 of 4).

### Burnt machines stop burning
- A burnt machine showed flames and played fire sounds until repaired. Now that lasts 15 seconds (`MachineBlockEntity.BURNING_TICKS`), then the machine only smokes. The time is saved as `burnt_time`; machines that burnt before count as burnt long ago.
- Commit 20fb9f8: `api/blockentities/MachineBlockEntity.java`, `api/blocks/MachineBlock.java`.
- Test: `EnergyTierGameTests.burntMachinesStopBurningAfterAWhile`.

### Active batteries charge armor and the offhand
- An active battery charges the held item first, then the offhand, worn armor and the rest of the inventory. It used to charge the main inventory only.
- Commit 720c605, with the back-and-forth fix: `BatteryItem.java`.
- Test: `BatteryGameTests.activeBatteriesChargeHeldItemsAndArmor`.

### Empty batteries stack to 64
- `BatteryItem.getMaxStackSize` is 64 while a battery holds no energy and 1 once it holds any; the item's default `max_stack_size` stays 1. The items of a stack share one energy component, so `ItemEnergyHandlerWrapper` refuses to charge or drain a stack of more than one. Battery slots hold one item: `ChargingSlot` for screens, and `slotLimit` in the five machines whose battery slots pipes and hoppers reach (Battery Box and storage units, solar panels, Basic Generator, Electric Furnace, Geothermal Generator). Switching a battery off now removes the `active` component instead of storing false, so it stacks with new ones again.
- Commits b3e210a and 93f9490: `BatteryItem.java`, `handlers/energy/ItemEnergyHandlerWrapper.java`, `content/menus/ChargingSlot.java`, and those five machines' block entities.
- Tests: `BatteryGameTests.emptyBatteriesStack`, `stackedBatteriesTakeNoCharge`, `batterySlotsTakeOneBattery`.

## Interface

### Energy line on every machine screen
- Every machine screen shows its energy limit above the inventory label. Machines show "Input N EU/t (Tier)", which a Transformer Upgrade raises. Generators show "Output N EU/t (Tier)" with what they make, and storage shows its tier's output. `MachineScreen.getEnergyLine()` gives the line; screens can move it.
- Commits e5d928f and 24f0396: `api/client/screens/MachineScreen.java`, the Basic Generator, Battery Box, Geothermal Generator, Matter Fabricator and Solar Panel screens in `client/screens/`, translations.

## New content

### Pump
- IndustrialCraft 2's pump. It reaches straight down through any blocks (config `depth`, 128) and lists up to 3 fluids in that column as buttons, to choose which to pump. It drains the chosen pool farthest block first, within its chunk or 3x3 chunks, and leaves pools of 4,096 or more sources untouched as endless. It has an 8,000 mB tank, fills buckets and cells, pushes fluid to neighbours, and lets pipes pull. It takes Overclocker, Energy and Transformer upgrades. Config category `blocks.pump`.
- Commits a282ae6, 73c5e07, f1fd098, 942ab93, 6ae70de, 8e6dc5a, 80d6118, 5be1fa0: `content/blockentities/PumpBlockEntity.java`, `content/menus/PumpMenu.java`, `client/screens/PumpScreen.java`, registrations, datagen, `textures/block/pump_*.png`, `textures/gui/pump.png`, `guides/indrec/guide/pump.md`.
- Tests: `PumpGameTests` (12).

### LV, MV and HV solar arrays
- 8, 64 and 512 EU/t (Low, Medium, High) with buffers of 32,000, 256,000 and 2,048,000 EU. Each is crafted from 8 of the tier below around a transformer. They reuse the solar panel's block entity, menu and screen. Config keys `lv_solar_array`, `mv_solar_array`, `hv_solar_array`.
- Commits 267bc44, 7ce2902, b2cf52c: registrations, datagen, `textures/block/*_solar_array_top.png`, `guides/indrec/guide/energy.md`.
- Tests: `SolarArrayGameTests` (4).

### Miner, Mining Pipe, OD and OV scanners
- IndustrialCraft 2's miner. It lays Mining Pipe downwards and digs with the drill in its tool slot (Mining Drill, Diamond Drill or Mining Laser speeds). It keeps ore drops only (`c:ores`) and, with a scanner, reaches ores beside the shaft (OD 5x5, OV 9x9). It stops at bedrock and at block entities, pushes its output into neighbouring inventories, and without a drill pulls its pipes back and fills the shaft. The OD and OV scanners also work in hand, counting ores below the player. Config categories `blocks.miner` and `items.scanner`.
- Commits a5d5f3c, b290519, 15c13e8: `content/blockentities/MinerBlockEntity.java`, `content/menus/MinerMenu.java`, `client/screens/MinerScreen.java`, `content/blocks/MiningPipeBlock.java`, `content/items/electric/ScannerItem.java`, registrations, datagen, the pipe's block state and models, textures, `guides/indrec/guide/miner.md`.
- Tests: `MinerGameTests` (6).

## Not for upstream
- The `-fork.N` version suffix in `gradle.properties` (a1e90b7, ea1b7c8, 6f30816).
- `Minecraft/Datapacks/indrec_vanilla_ores`, Research Lab 191's ore choices.
- `Minecraft/Releases/IndustrialRecrafted`, our published builds and their updater.

## Outside the mod
- GameTests: upstream has none. Ours (38) live in `Minecraft/Tools/gametests` with an init script that adds them for one run; upstream would need a test source set for them.
- Transport-Lib 1.1.0 registers a client-only debug renderer in development runs, so `runServer` and `runGameTestServer` crash. `Minecraft/Tools/transport-lib-fix` patches the jar for our runs. The fix to suggest to Transport-Lib: register it only `if (FMLEnvironment.dist.isClient())`.

## Upstream issues left as they are
- Machines tick on clients as well as on the server (PDL's `ContainerBlock.getTicker` returns a ticker on both sides), so clients run every machine's recipe progress too.
- Machines send energy and progress to every player near them, not only to those with the machine's screen open.
- `ToolboxContents.withSelected` takes any index a client sends, so a modified client could save a toolbox with a selected slot that doesn't exist.
- At startup the log shows a missing mixin refmap, a clash with Balm's `SlotMixin` over `setX` and `setY`, and missing models for the bio fuel fluid block. All harmless.
- Datagen saves some recipes under the `minecraft` namespace (tin smelting, nuggets, the bronze block, several machine recipes).
- `gradle.properties` says 1.0.5 for the code released as 1.1.0.
- `IREnergyBarWidget` draws its tooltip inside `renderWidget`, so widgets drawn later can cover it. `PumpScreen` works around the same problem in PDL's `FluidTankWidget`.
