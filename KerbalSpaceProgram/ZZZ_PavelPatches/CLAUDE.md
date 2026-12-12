# ZZZ_PavelPatches

Personal ModuleManager patches for Kerbal Space Program 1.12.5: the Cheeky cheat kit and a vanilla tank-contents switch. Stats below were checked on 2026-11-29 against the last full Module Manager run (2026-11-04).

## Install

- KSP 1.12.5 (GOG) at `C:\Games\Kerbal Space Program`.
- `GameData\ZZZ_PavelPatches` is a junction to this folder in `C:\Users\paava\mods`, so edits here are what the game loads. KSP ignores the `.md` files.
- Edit through the `mods` checkout, not through the game's folder.
- All other mods are installed and updated through CKAN (39 modules); change them only through patches here.
- Mods these patches depend on:
  - ModuleManager 4.2.3
  - B9PartSwitch
  - ReStock / ReStock+
  - TweakScale (+ Companion, KSP-Recall)

## Files

| File | What it does |
|------|--------------|
| `CheekyParts.cfg` | Clones 17 stock/ReStock+ parts into the Cheeky cheat kit, plus one IVA clone |
| `CheekyTweakScale.cfg` | Puts TweakScale sliders back on Cheeky parts; 100% = the baked size |
| `CheekyEvaJetpack.cfg` | Lightens the stock EVA jetpack and buffs the suits' jetpack thrust and burn rate |
| `PavelVanillaTankTypes.cfg` | Defines B9 tank types: LF/Ox, LF, Ox, Mono, Xenon |
| `PavelVanillaTankSwitch.cfg` | Adds a "Tank contents" switcher to every LF+Ox tank |

## Cheeky kit (`CheekyParts.cfg`)

Settings shared by all 17 parts:

- `TechRequired = start`, `cost = 1`, `entryCost = 0`, title `Cheeky …`.
- Size is baked with `rescaleFactor` (scale `f` taken from the TinyProbe craft).
- Mass is `0.01` except the probe core (`0.1`), `cheekyTank` (`0.1`) and the shield (`0.5`).
- A `:FINAL` block sets on every part:
  - `maxTemp = 100000`
  - `skinMaxTemp = 200000`
  - `emissiveConstant = 0.95`
  - `crashTolerance = 100`
- Per-part `breakingForce` / `breakingTorque` are `2000`.
- The same `:FINAL` block strips the TweakScale module inherited from the source part.

| Part | Source | `rescaleFactor` | Key stats |
|------|--------|-----------------|-----------|
| `cheekyProbeCore` | `restock-drone-core-0625-1` (RC-XS1) | 1.0 | torque 1.25; antenna 4.3e10; EC 50; Mono 40 |
| `cheekyTank` | `restock-fuel-tank-probe-2` (PRBE-4) | 1.5 | LF/Ox 68/84 (see tank switch) |
| `cheekySphereTank` | `restock-fueltank-sphere-0625-1` | 0.5 | LF/Ox 9/11 |
| `cheekyEngine` | `radialEngineMini_v2` (Spider) | 0.75 | thrust 60; Isp 48000 vac / 39000 ASL |
| `cheekyRCS` | `RCSblock_01_small` (RV-1X) | 0.625 (stock value, f = 1) | thrusterPower 1.0; Isp 48000 / 36000 |
| `cheekyBattery` | `batteryPack` (Z-100) | 0.6 | EC 1000 |
| `cheekyCell` | `FuelCell` | 0.55 | EC out 12.5/s; LF 0.0002808/s, Ox 0.0003431/s; EC store 400 |
| `cheekyAntenna` | `RelayAntenna100` (RA-100) | 0.104 | antennaPower 1.08e11 |
| `cheekySolarFlat` | `solarPanels5` (OX-STAT) | 0.75 | chargeRate 6 |
| `cheekySolar` | `solarPanels1` (SP-W) | 0.52 | chargeRate 21 |
| `cheekyDrogue` | `radialDrogue` (Mk12-R) | 0.4 | — |
| `cheekyChute` | `parachuteRadial` (Mk2-R) | 0.25 | — |
| `cheekyShield` | `InflatableHeatShield` | 0.25 | thermalMassModifier 100; heatConductivity 0.01 |
| `cheekySeat` | `seatExternalCmd` | 1.0 | — |
| `cheekyCupola` | `cupola` | 0.25 | torque 1.25; EC 50; Mono 40 |
| `cheekyCockpit` | `mk1pod_v2` | 0.5 | 1 crew; torque 1.25; EC 50; Mono 40; `minimumCrew = 0` |
| `cheekyWing` | `winglet3` | 0.25 | thermalMassModifier 8 |

How the cockpit seat works:

- `CrewCapacity = 1` is forced, again at `:FINAL`.
- `@INTERNAL { @name = cheekyCockpit_IVA }` points to a `+INTERNAL[mk1pod_IVA]` clone whose `InternalSeat.kerbalScale` is `0.5`.
- Never use `%INTERNAL { name = … }` on a part that already has an INTERNAL: it leaves two `name =` keys and breaks the seats.

## TweakScale sliders (`CheekyTweakScale.cfg`)

- Runs at `:FINAL`, after `CheekyParts.cfg` (alphabetical order), so it re-adds sliders after the inherited ones are stripped.
- Every slider uses `defaultScale = 100`, so 100% is the baked size.
- Slider type and exponents by group:
  - Probe core, tanks, battery, fuel cell: `free` (volume, exponent 3).
  - Engine, RCS: `free` with mass exponent 2.5.
  - Antenna, chutes, solar, shield, wing: `free_square`.
  - Cupola, cockpit: `free_square` with `CrewCapacity` exponent 0, so the seat survives shrinking.
- The seat gets no slider.

## Tank switch (`PavelVanillaTankSwitch.cfg`)

- Targets every part with LF and Ox and no engine module.
- Runs only when B9PartSwitch is installed and CryoTanks is not.
- Hit 86 parts on the last run, including `cheekyTank` and `cheekySphereTank`.
- Replaces the LF/Ox resources with a B9 `fuelSwitch` module of the same total volume.
- Subtypes: LF/O (0.45 / 0.55), LF, Ox, Mono, Xenon (15.75 units per volume).
- Side effect: `cheekyTank` becomes 152 volume → LF 68.4 / Ox 83.6 instead of 68/84.

## EVA jetpack (`CheekyEvaJetpack.cfg`)

- `evaJetpack`: mass 0.0001, cargo volume 1.
- All `kerbalEVA*` suits (4 on the last run): `linPower = 12.945` (×1.5), `PropellantConsumption = 0.000125` (÷200).

## Crafts (`saves\default\Ships\VAB\`)

The crafts stay in the game's save folder and are not in this repository.

| Craft | Notes |
|-------|-------|
| `TinyProbe.craft` | The original: stock parts, sized with TweakScale |
| `CHEAT-TinyProbe.craft` | Cheeky version saved before the sliders existed (no TweakScale modules) |
| `Cheeky TinyProbe.craft` | Near-duplicate of the CHEAT version |
| `Auto-Saved Ship.craft` | Newest (2026-11-05); same ship with slider modules |

- All three Cheeky crafts use 13 part types, every Cheeky part except shield, seat, cupola and wing.
- In `.craft` files, part names use dots for underscores (`RCSblock.01.small` = `RCSblock_01_small`).

## Workflow

- After editing a cfg:
  - Close KSP.
  - Delete `ModuleManager.ConfigCache`, `ConfigSHA`, `Physics` and `TechTree` from `GameData`. `clear-mm-cache.bat` in the game root (not in this repository) does it; from Claude's shell, ask for delete permission on the game folder first.
  - Launch KSP.
- To check that the patches applied:
  - In `Logs\ModuleManager\ModuleManager.log`, look for `Applying … ZZZ_PavelPatches` lines.
  - In `KSP.log`, look for `Compiling Part '…/cheeky…'`.
- To clone a scaled part:
  - Compute `f = currentScale / defaultScale` from the part's TweakScale module in the craft.
  - Multiply `f` into any existing `rescaleFactor` (e.g. RCS is already 0.625).
  - Bake stats with the default TweakScale exponents:
    - Mass and resources: f³
    - Engine and RCS thrust: f^2.5
    - Solar `chargeRate` and `antennaPower`: f²
    - Reaction-wheel torque and converter rates: f³
- To swap a stock part for a Cheeky part in a craft:
  - Rename the `part =` stem and every `link` / `attN` / `srfN` reference to it.
  - Remove that part's TweakScale module and `modMass`.
  - Keep the layout as it is.

## Known issues

- TweakScale logs `negative dryCost` for `cheekyProbeCore`: `cost = 1` is below the value of its 40 Mono. Raise the cost to ~60 to silence it.
- `cheekyShield` sets `emissiveConstant = 0.99`, but the shared `:FINAL` block (`%emissiveConstant = 0.95`) overrides it to 0.95.
- TweakScale warns about "unholy characters" for `cheekyEngine`. The cause is the space in the stock path `liquidEngineLV-1R _v2`; it is harmless.
- Older notes say the cockpit/cupola hatch shrinks with the model, so EVA may fail even though seating works. Not re-tested.
- The `ArgumentException: Invalid path` and KSPCF "Terminating stock loader coroutine" exceptions in `KSP.log` are normal startup noise.
