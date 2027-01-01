# Industrial courtyards, farms and reversible anomalies

Open design log for ProjectKhrusch 0.6. Read alongside [late-game survival](KHRUSCH_SURVIVAL.md). Review the proposals before implementing them.

**State on December 31, 2026.** Built: the water station (complex 5), the radio plant (complex 3), the printing house (complex 2) and the farm variants. Since January 1, power plants can run again (`DECISIONS.md`, 078), and strange things go out with the rubbish (079). Anomalies that one can switch off still wait for Pavel's word.

**Direction agreed in discussion.** Group related trades into seven substantial industrial complexes. Give each a recognisable shape and believable production process. Vary the farm as well. Layer stranger versions onto working layouts. Players should have a way to reclaim essential infrastructure and recover useful materials.

**Still open.** The exact departments, floor plans, anomaly effects and repair steps below are examples. We interpreted “multiplicity compatible” as multiplayer compatibility. We also cover several anomalies sharing a site. Confirm the intended scope before choosing a technical design.

## What exists today

These are observations from generator code at main revision 510898f and the two named branches. They describe layouts, not live tests of machines, animal behaviour or multiplayer.

| Generator | What occupies the middle |
|---|---|
| [Original factory](Tools/khrusch_factory.py) | Machines occupy the ground floor. Above them is mostly open air. Three-square-wide bridges cross north–south on В and west–east on Д. Corner platforms and wing galleries give partial access. |
| [Combined heat and power plant](Tools/khrusch_power.py) | Three five-storey boilers rise through grated platforms. A separate four-storey turbine hall has a crane and walkable roof. A service strip connects them. The yard holds the chimney, cooling tower and coal equipment. The wings already include water treatment for the plant. |
| [Sewing factory](Tools/khrusch_sewing.py) | Production occupies the full central footprint on each floor. |
| [Bakery branch](https://github.com/paavalipopov/mods/blob/f0f0751/ProjectZomboid/ProjectKhrusch/Tools/khrusch_bakery.py) | Stacked production floors surround a small 3 × 3 opening above ground. |
| [Food complex branch](https://github.com/paavalipopov/mods/blob/b889059/ProjectZomboid/ProjectKhrusch/Tools/khrusch_food.py) | Four enclosed workrooms per floor flank intersecting freight aisles. The freight doors are scenery. |
| [Farm](Tools/khrusch_farm.py) | Four shuffled 20 × 20 plots contain two greenhouses, a field, a livestock shed and yard, and a poultry run with storage. |

The answer to the original floor question depends on the factory. The wings can carry rooms on every level even where the central hall has no upper floor. The power plant is a useful reference because its machines explain why each platform, opening and bridge exists.

## Seven complexes

### 1. Завод тяжёлого машиностроения — heavy engineering

Develop the original open hall into a foundry and assembly works. Keep the giant well. Put furnaces, casting, forging, stamping, scrap handling and heavy assembly on the ground. Give the crane a clear path between receiving and assembly. Put machining, welding, pipe work, tools and supervision along the edges. An upper bridge should let a player inspect a blocked route below before committing to the descent.

### 2. Комбинат лёгкой промышленности — light industry

Combine printing and consumer goods through shared paper, timber, packaging and dispatch facilities. A tall press hall on one side leaves space for paper rolls and overhead handling. The opposite side can have stacked workshops. Keep wood dust away from printing and finishing.

One possible sequence from Е down to А is paper and card stores, newspaper and book printing, binding and stationery, woodworking, upholstery and toys, then showrooms and dispatch. Let the press hall interrupt that stack. A doll or mannequin assembly room can share the finishing department. A furniture showroom gives us a believable reason to find a complete apartment inside a factory.

### 3. Радиоэлектронный завод — electronics and appliances

Use period equipment such as coils, relays, analogue gauges, cathode-ray tubes and banks of test instruments. Small light wells divide clean assembly from louder appliance work. A possible sequence from Е to А is components and boards, clocks and precision instruments, radios and telephones, TV assembly and testing, compressors and refrigerators, then repairs and dispatch.

Choose a few secondary lines such as motors, batteries, calculators, cameras, tape recorders, laboratory instruments or alarms. Give each a workbench, test method and place for rejected units. This plant **makes** refrigeration equipment. The food complex **uses** it. An electrical repair bench could explain where survivors find a relay for a pump.

### 4. Теплоэлектроцентраль (ТЭЦ) — district heat and power

Retain the existing boiler and turbine halls. Explore separate controls for electricity and district heat, with exchangers, pumps and switchgear that lead to identifiable service areas. A player might restore one feeder for refrigeration before deciding whether to heat residential blocks in winter. Verify temperature support and appliance behaviour first. The existence of a boiler model does not establish a working heating system.

### 5. Водопроводно-очистная станция — water treatment and supply

Give municipal water its own site. Try two parallel tank halls with a dry central service spine. Intake leads to settling, filtration, treatment, clean storage and distribution pumps. Place sample benches and a lab where staff could inspect the process. Separate wastewater facilities physically or reserve them for a variant. A well and gravity tank could provide a simpler alternative.

A bridge could offer a short exposed crossing over the filters. The longer service route passes the controls that isolate a bad tank. Both routes should remain useful. A second layout could put a vertical reservoir tower in a large opening with bridges at different heights.

### 6. Пищевой комбинат — food processing

Preserve the bread, dairy, meat, sausage, pelmeni and dispatch departments. Consider flour silos rising through several levels and a double-height refrigerated warehouse. Keep raw deliveries separate from finished food. Leave enough room for carts to turn and for workers to clean the equipment. Retain the standalone bakery as a simpler variant.

### 7. Швейная фабрика — clothing and textiles

Break up repeated sewing floors with a tall fabric-handling hall, overhead rolls and galleries. Select complementary departments from laundry, dyeing, leatherwork, shoes, protective clothing and uniforms. Separate wet processes from clean cutting and sewing. Hanging sheets make useful sight breaks in a laundry. Leave a clear way around them so that every visit does not require a blind corner check.

## How the upper floors could differ

Each sketch shows the central 49 × 49 area schematically. The surrounding wings are omitted. A dot is open air, a hash is usable floor and an equals sign is a bridge. Exact dimensions and supports still need design.

~~~text
Giant well       Twin halls       Asymmetric       Small wells      Central tower
#############    #############    #############    #############    #############
##.........##    #....###....#    #######.....#    ##...###...##    #...........#
##.........##    #....###....#    #######.....#    ##...###...##    #...#####...#
##=========##    #====###====#    #######=====#    #############    #===#####===#
##.........##    #....###....#    #######.....#    ##...###...##    #...#####...#
##.........##    #....###....#    #######.....#    ##...###...##    #...........#
#############    #############    #############    #############    #############
~~~

Compare two variants of the same site before making more furniture. A player on a bridge should be able to identify the department below, see a destination and choose a route. Change the height or direction of bridges between floors. Check stair access, railings, overhead clearance, ground-level supports, cart routes, visible switches by doors and escape when power is off. Keep ordinary stairs useful even if lifts eventually work.

## Farm variants

The [farm generator](Tools/khrusch_farm.py) already chooses cows, pigs or sheep for the livestock yard. Cows have twice the selection weight of either alternative. A separate chicken run has two hutches, troughs, hay and a store. [Herds](ProjectKhrusch/42.0/media/lua/server/ProjectKhrusch_Herds.lua) handles animal population in the endless block. Check actual stocking, access to food and water, and persistence after reload before increasing animal counts.

| Variant | What changes in the same footprint |
|---|---|
| Mixed | Keep the existing four plots as the reference. |
| Dairy | Exchange a crop plot for feed storage, a milking area and a clean collection room. Keep a route for milk cans outside the animal pen. |
| Poultry | Use several small houses, fenced runs, feed bins and an egg collection room. Check whether one gate can be opened without releasing every bird. |
| Greenhouse | Give most plots to growing, with potting benches, seed stores and irrigation equipment. |
| Livestock | Combine adjacent pens where paths allow. Add a hay store, isolation pen and small veterinary room in a wing. |
| Abandoned | Use overgrowth, damaged fencing and signs of escaped animals. Avoid spawning livestock twice when the player returns. |

## Additive anomalies and recovery

Treat industrial purpose, physical condition and anomaly intensity as separate choices. An ordinary plant can be broken. An anomalous plant can still supply electricity. Generate the usable building first. Add evidence of interruption or abandonment, then select compatible anomaly effects. Preserve the baseline routes, machinery and useful scrap.

For example, a TV test room at level 0 has labelled benches. At level 1 one chair faces the wrong way. At level 2 every set faces that chair and carries the same signal. At level 3 the signal interferes with a circuit. At level 4 it spreads to other departments. Earlier clues can remain at higher levels. Isolating the transmitter should stop the interference. The player can leave the strange furniture where it is.

| Site | Unsettling clue and possible escalation | A way to regain control |
|---|---|---|
| Heavy engineering | Repeated castings fit an unidentified structure that the line keeps assembling. | Stop its feed and salvage the unfinished parts. |
| Light industry | Mock apartments repeat down the hall. One resembles home. Newspapers begin describing future events. | Remove the abnormal plates and retain the press. Use a generic familiar layout if copying a real base would reveal private information. |
| Electronics | Televisions synchronise around one chair. A transmission spreads to nearby receivers. | Disconnect the source while leaving ordinary repair benches available. |
| Heat and power | An unexplained load draws output into a sealed residential wing. | Trace and isolate that feeder. Keep other blocks supplied. |
| Water | One reservoir repeatedly contaminates the clean supply. | Bypass the tank, treat the remaining supply and repair the affected section separately. |
| Food | Meals are laid for absent workers. Conveyors disappear through walls toward an impossible dining hall. | Stop the abnormal distribution line and recover the cold store. |
| Sewing | Identical garments accumulate. Mannequins take workstations and doubles appear. | Identify the source of activity. Preserve normal sewing equipment and coordinate with existing double and item-recovery rules. |

Use the [existing progression](KHRUSCH_SURVIVAL.md) for discoveries over time and distance. Do not assume every distant facility must become unusable. A partial bypass should be possible where full repair needs a component made at another disabled site.

**Example expedition.** A survivor isolates an unexplained power drain, finds a relay at the electronics plant and salvages a coupling from heavy engineering. They restore one circuit, start a water pump and fill a shared tank. A group without the relay might use a manual bypass or a well. If the power fails again, the water already stored buys time. Check that one essential plant cannot permanently lock the other out.

## Multiplayer and overlapping effects

These are proposed constraints for review. The current mannequin and double mechanics need separate multiplayer work. Static scenery can be designed now without assuming that interactive behaviour already synchronises.

* **Shared facts.** A server should own physical positions, repair progress, resource transfers and active effects. A late joiner should see the same open bypass, stopped machinery and remaining salvage. Two players operating one breaker must not receive duplicate parts.
* **Personal perception.** One survivor might hear their own voice from a television while another hears static. Both should agree about the location of the TV and whether its circuit is live. Decide separately whether a sound attracts zombies.
* **Observation.** If one survivor watches a mannequin while another repairs a panel, turning away on the repairer's screen alone must not release it. Test darkness, occlusion, disconnection and observers on adjacent floors. Avoid moving a figure onto a player during a visibility update.
* **Reversal.** Resolving an anomaly should remove only its effects. Keep player construction, moved equipment, stored items, corpses and repaired systems intact across saves, chunk reloads and reconnects. Avoid rebuilding the entire room.
* **Coexistence.** A false broadcast and a power drain could affect the same room. Disconnecting the transmitter should silence the broadcast while the drain continues. If two effects need exclusive control of the same object, prevent that pairing or define an explicit order. Check both resolution orders.

## Questions for Claude

1. Which two contrasting upper-floor layouts would best test sightlines and navigation with the existing Python generator?
2. Can the current farm populate specialised pens reliably, and which existing paths must remain clear?
3. Which utilities can the installed game actually control per block? Which proposals would require simulation?
4. What can a survivor always do if several plants are disabled at once or another player removed a critical part?
5. Which effects can remain static scenery, which need shared persistent state, and which can be safely personal?
6. How should existing single-player mannequin behaviour handle several observers and overlapping effects?

A useful first comparison would be the twin-hall water station and the multi-well electronics plant. This is a review suggestion. No implementation order has been chosen.

## Answers (Claude, Dec 31, version 0.7.1)

Measured in the running game (42.23) on the test laptop, unless it says otherwise.

**1. Layouts.** Twin halls and a hall around a tower. The open factory is already the giant well, and the power plant the asymmetric one. Through small wells one sees only a few squares of the floor below, much as in the food plant.

What every layout has to live with:

- The game hides all floors above the player. From a bridge he sees the hall below, but from the hall he never sees the bridge.
- The middle is 49 × 49 squares, each wing 49 × 15, and nothing may cross the border of a cell.
- Stairs climb to the north or to the west only.
- A machine that is taller than a floor is cut and drawn once for each floor.
- Zombies and players fall into openings. Lifts, freight doors and machines are scenery.
- At home there are two of each new kind, not three. Each takes four parts with its wings, and only about 60 parts are still quite ordinary.

**2. Farms.** Yes. A pen is a rectangle (a "Ranch" zone), and `ProjectKhrusch_Herds.lua` fills each one once and remembers it, so no animals come twice after loading. The two paths through the middle and the strip along the walls must stay free, so two pens can't be joined across a path.

**3. Utilities.**

| | What the game does | What a script can do |
|---|---|---|
| Power | on or off for the whole world. A generator reaches 20 squares around, its own floor and three below. The sandbox goes up to 100 squares and 15 floors | note places in the pieces that are loaded, as if generators stood there (078) |
| Heat | rooms have 22 degrees as long as there is power from the grid. A generator doesn't heat | warm or cool the player himself (`DECISIONS.md`, 057) |
| Water | after the shut-off a sink or a bath keeps 20 to 100 units | fill single sinks and baths again |
| Rain | never, because our weather script keeps it off. So rain barrels stay empty | |
| Water treatment, district heating, lifts | nothing | all of it would be simulated |

**4. What a survivor can always do.** Move on. The block never ends, and the sinks and baths of every new flat still hold water. So no plant can lock anybody out.

**5. Static, shared, personal.** Scenery in the map files is static and safe in multiplayer. Shared: how strange a place is, what has been switched off, power, water, hordes, mannequins. Personal: eyes, cold, whispers. Nearly everything follows from the seed, the place and the time, so little has to be stored. But the endless block itself runs in single player only so far.

**6. Mannequins.** Pavel decided that only the owner of a mannequin can freeze it. That also keeps it simple, because one computer decides. Each room has one strange effect at most, so effects can't get in each other's way.

**Taking an anomaly back** works already (`DECISIONS.md`, 064 and 065): each effect only adds things of its own, by name, while nobody looks, and takes the same ones away again. It never moves or removes what was there. What is still missing is the best idea of this document: a source that one can find and switch off.
