# ProjectKhrusch - Design Document & Ideas

`HOW_IT_WORKS.md` says how the mod plays today. This file has wishes and proposals, and at its end the first design.

## Strangeness by hand, and floors that change • 2027-01-01 — open proposals

Pavel's ideas of January 1. Nothing of this is built: first he wants to look at how everything works together. How it is today: `HOW_IT_WORKS.md`, "Strangeness".

### Less strange only by hand

**What he wants:** keeping places calm must not become tedious. Taking strange things out and breaking mannequins should make a place less strange. Living there, or power from a plant, should only keep it from growing.

| | Today | Proposed by Claude |
|---|---|---|
| Live there | down to nothing within 36 hours | it stops growing; next door it grows half as fast |
| Give it power from a plant | down to nothing within 48 hours | it stops growing |
| Take a strange thing to a rubbish room | 10 less, worn off after 34 hours | 10 less, and it stays down |
| Break a mannequin | 5 less, worn off after 17 hours | 5 less, and 10 more for its hand in a rubbish room |
| Break a double | 50 less, worn off after a week | 50 less |
| Nobody does anything | what people did wears off by 7 a day | the place grows by about 3 a day |

- **How it could work:** each place has a clock of its own, which stands still while somebody lives there or while it has power.
- **The work in it:** a place at 50 percent has about four things to take out, all of them in one stair hall and its two wings.
- **The first home** begins at 0.
- **Still to decide:** today nothing grows after day 60. Then a place that somebody has cleaned would stay clean for good. Is that right?

### Floors that change

**What he wants:** on day one he walks through an ordinary wing. Later, one of its floors is a small overgrown courtyard that isn't supposed to be there. The same for floors that are there already, but that nobody has looked at.

Today a place is decided once, all six floors together, and never changes (`DECISIONS.md`, 042). Proposed by Claude:

- It only happens while the player is far away, four courtyards or more.
- Above 33 percent one floor changes, above 67 percent several. Floors that he knows go first.
- Never a floor where somebody lives, or where he has left or built something (the rule in 006).
- When the place has been cleaned, the old floor comes back as he left it.
- **The hard part:** the game saves all six floors of a piece together. So one floor would have to be swapped inside pieces that are saved already, with its rooms. One corridor should be the first test.

## Industrial courtyards and farms — open proposals

Give each of seven industrial complexes a recognisable layout. Use tall machine halls, bridges, smaller wells and stacked workshops where the production process calls for them. Build specialised farms around the existing livestock and chicken facilities.

Layer anomalies onto usable buildings. Let players isolate a fault, recover scrap and restore essential services without losing their own changes. Review multiplayer visibility, shared repairs and several effects at one site before choosing an implementation.

See [industrial courtyards, farms and reversible anomalies](INDUSTRIAL_COURTYARDS.md) for floor-plan sketches, recovery scenarios and questions for review.

## Late-game survival and exploration — open proposals

A well-defended home should usually be safe. A player who opens a gate too soon can still expose a whole floor, lose access to supplies and have to regroup elsewhere. Give residents a warning, a way out and a chance to reclaim what they built.

- Investigate how travelling hordes choose gates, remember sounds and arrive at different times. Compare quiet transit with an active pursuit before adding more threats. (Gates: built on December 31, with a rule by Pavel, `DECISIONS.md`, 066.)
- Build on existing mannequins, doubles and the progression of anomalies with world age and distance. Preserve uncertainty about what moves when the player looks away.
- Explore defensible landings, remote warning bells, district power, water treatment and freight lifts beside refuse chutes. Give well-stocked survivors reasons to travel without forcing repetitive upkeep.

Read the [full survival design log and example play sessions](KHRUSCH_SURVIVAL.md) for priorities, alternatives, current behaviour in 0.6 and proposed checks. These ideas are open for discussion.

## Atmosphere proposals • 2026-12-29

- Give ordinary light bulbs a small seeded chance of starting broken. Preserve repairs across revisits and saves. Allow authored exceptions for eerie rooms and protect emergency wayfinding lights.
- Try infrequent, subtle flickers in selected rooms, with a way to disable them. Avoid rapid flashes and repeated global lighting updates.
- Let a loud event in a stair tower carry vertically to other landings. Fade it quickly into adjacent wings. Try a player-only cue first, then separately test zombie reactions, closed doors and the risk of attracting hordes to the wrong floor.

## Mannequins • 2026-12-30

Pavel wants them to grow with strangeness and time, and to be at least as dangerous as zombies. All five rows of the table are built (`DECISIONS.md`, 040, 047, 059 to 061).

**One rule:** a mannequin only moves while nobody can see it. So don't turn your back, keep the light on, close the door before you sleep.

| Place | Awake | What the awake ones do |
|---|---|---|
| Normal | a few | turn to you, nothing else |
| Strange | 1 in 10 | follow you. A touch, tier 1: panic, nausea, tiredness, a random mix |
| Stranger | 1 in 4 | tier 2: sickness or a broken bone as well |
| Very strange | half | tier 3: moved far away as well, at once |
| Strangest, no zombies | nearly all | tier 4: you die, and a mannequin in your clothes leads a horde |
| The fog in a yard | one that hunts you | a broken bone, and you are back in the middle of the yard (`DECISIONS.md`, 067) |

- **Sleeping and awake** ones have the same standard pose. A sleeping one never turns, an awake one faces you every time you look back. That is the only thing that gives it away.
- **How many are awake** depends on how strange the place is, and on how many doubles walk: each makes half as many again awake.
- **After a touch** it shatters into a pile that can be searched for its clothes and things.
- **Sound:** none at all.
- **T-pose:** only in the strangest places, and then all of them at once, in rows. A single one looks like a broken model.
- **Doors:** they don't open or break them. They wait behind them, and wander off after a while. A frozen one can be shoved over.
- **Weapons:** blunt ones work, long and short, but they are loud. Nothing else does (Pavel, January 1: bullets, fire and explosions are hardly worth the work).
- **At night** twice as many are awake, and while you sleep they come: to your door if it is shut, and around your bed if it isn't. Built on January 1 (`DECISIONS.md`, 082).
- **No lost hours** when somebody is moved, for the sake of multiplayer.
- **What gives a strange place away:** the red lamps flicker now and then, in stranger places they go out for longer. Slowly, and with an option to turn it off. Maybe handwriting on the walls later. Built on December 31 (`DECISIONS.md`, 056).
- **Zombies** of places that stay unexplored for a long time could slowly be replaced by mannequins.

**The leader** (Pavel's idea, tier 4, and since December 31 also tier 3): the mannequin in the player's clothes, with his things, leads a horde. Built on December 31 (`DECISIONS.md`, 059). Whoever died of something else gets one too, so that people who start again after a death meet him.

- Our hordes already follow a point that walks the corridors (`DECISIONS.md`, 026). The mannequin is its body when somebody is near, so it costs one more figure.
- Without zombies it goes looking for some.
- Nothing hurts it while it leads zombies. Once they are dead, it can be smashed, and the things are back.
- It freezes when somebody looks at it, but its zombies don't.
- **Three at a time** are active. Further ones stand where the player died and look like any other mannequin. When one of the three is destroyed, the next one wakes up. (Pavel, 2026-12-30)

**Multiplayer:** every mannequin belongs to one player, and only he freezes it by looking (Pavel, 2026-12-30). So one computer decides alone, his, and nobody has to ask what everybody else sees. The game does the same with zombies. The others may see it move, and have to warn him. To decide: who owns one that nobody has met yet (the nearest player?), and what it does when its owner leaves or sleeps. The endless block only works in single player so far.

To test first: moving a zombie silently and only while unseen, cancelling the damage of blades, what the flicker costs.

The skin works (42.23): about a second after `createZombie`, `getHumanVisual():setSkinTextureName("M_Mannequin_White")` (or `F_`, `_Black`), no hair and beard, `removeBlood()`, `getBodyVisuals():clear()`, then `resetModel()`. Earlier, the game's own dressing undoes it.

## More for strange floors • 2026-12-30

- **Rats** (Pavel): built on December 31 (`DECISIONS.md`, 050). Later perhaps gnawed furniture and droppings. Cockroaches would only be pictures on the floor.
- **Plaster growth** (Pavel asked for something like meat moss; this is Claude's proposal): grey-white, like lime on a damp wall, with a dull pink of skin where it is cracked. Mannequins grow out of it. Three steps with strangeness: patches in corners; a crust on walls and floors, with a hand or half a face; whole walls, and mannequins that are only half finished. The more of it, the more of them are awake. Broken, it puffs like they do. The first two steps are built as a floor of its own (`DECISIONS.md`, 051).
- **Extreme temperatures** (Pavel): built on December 31 (`DECISIONS.md`, 057), with ice and steam (062).
- **Labels on the floor** (Pavel), neutral or harmful: a hopscotch that doesn't stop at 10; footprints before a door, facing it; an arrow like all others that leads to a bare wall; another floor's letter; chalk outlines of chairs where none stand; "СТОЯТЬ ЗДЕСЬ" in front of nothing. Built on December 31 (`DECISIONS.md`, 052), without the chalk outlines.
- **A long table** laid for forty in one room. Built on December 31.

## Other factories • 2026-12-30

The same factory stands in several places of the endless block, which is part of the spookiness. There is a sewing factory (ШВЕЙНАЯ ФАБРИКА) too, since December 30. Later a bakery (ХЛЕБОЗАВОД) and a swimming pool (БАССЕЙН). Then the first one could stay the only one of its kind.

The pool is there. The bakery has grown into a food plant (Pavel, December 31), and that is in the block since version 0.7.

## The first design • 2026-12-15

Everything from here on is Pavel's first design, as it was. What became of it:

| First design | Today |
|---|---|
| 4 to 10 floors, a block that covers the whole world | six floors and a roof, without an end (`DECISIONS.md`, 035) |
| A flooded lowest floor with fish | not built. Water stations have real water (072). `TOPICS.md`, 2 |
| A burning top floor | not built |
| Cold below, hot above | cold and heat creep into single corridors where the block gets strange (057, 064) |
| Power that one switches on again | power plants (078) |
| Water that one switches on again | not built |
| Courtyards in the mist | the fog is there, and it is deadly (019, 067) |
| Locked floors, keys on zombies | built, with bars and crowbars too (025, 044) |
| No farming but mould | farms in some yards, with greenhouses (071) |
| Flats whose things tell who lived there | four kinds of flats. `TASK_FLATS.md` has more |
| More zombies where there is blood, an open window or no power | not built |
| Several kinds of blocks | 484 parts with places, ruins and strange floors |

## Project Vision
A Project Zomboid map mod featuring a self-contained industrial apartment complex with unique environmental challenges, resource scarcity mechanics, and floor-based survival progression.

---

## Map Design

### Core Concept
**Single Tiled Block Apartment Building** - Self-contained multi-floor appartment building, tiled to cover the whole world.

### Architecture
- **Total Floors**: 4-10 floors (balance TBD)
- **Aesthetic**: Industrial, grey, concrete
- **Layout**: Residential units radiate from central courtyard
- **Central Courtyard**: Outdoor space with tight window access
  - **Purpose**: Natural light, balancing resource accessibility vs. zombie density
  - **Design**: The courtyard shouldn't look too big from inside, so it's an idea for how to balance the number of units.
  
### Key Zones

#### The Lowest Floor (Flooded)
- **Hazard**: Water flooding entire floor
- **Resources**: Fishing zones (primary food source)
- **Challenge**: Potentially maze-like navigation through the flooded floor, locked reinfoced doors and so on.
- **Progression**: Allows access to adjacent apartment blocks
- **Temperature**: Freezing cold for challenge

#### Mid Floors (Habitable, MVP)
- **Baseline Floor**: Standard apartment living area
- **Resources**: Residential loot (kitchens, bathrooms, bedrooms, living areas)
- **Temperature**: Moderate, balanced
- **Challenge**: Normal zombie pressure from default spawning

#### Upper Floor (Burning)
- **Hazard**: Continuous fire/heat hazard (blocks safe access to valuable areas)
- **Valuables Locked Behind**: 
  - Power restoration system (enables electricity to lower floors)
  - Water restoration system (enables plumbing to lower floors)
  - Weapons/ammunition cache
  - Emergency supplies
- **Temperature**: Scorching hot
- **Challenge**: Requires a rare extinguisher or lots of water from the bottom floor to explore. May require some kind of disabling fire spawning.

### Central Stairwell
- **Structure**: Large, indoor stairwell connecting all floors
- **Access Control**: Some floors have reinforced locked doors blocking stairwell access, some have them opened or broken. 
- **Challenge**: Forces players to explore other floors, or lure zombies into breaking them, or looking for keys.
- **Atmosphere**: More industrial, like a maintenence floor, claustrophobic, confined space for zombie encounters

---

## Environmental Systems

### Temperature Mechanics
**Floor-Based Temperature Variation**
- **Lower Floors**: Freezing cold (-40°C equivalent)
  - Requires warm clothing for survival
  - Hypothermia risk
  
- **Mid Floors**: Moderate (baseline seasonal)
  - Comfortable with standard clothing
  
- **Upper Floors**: Scorching hot (+50°C equivalent)
  - Fire hazard amplifies heat
  - Heat exhaustion risk
  - Limits the time spendable there, but the fire is greater danger.

**Implementation**: Use player floor position to modify ambient temperature via Lua event hooks. (Will this work in multiplayer?)

### Atmosphere & Lighting
- **Outdoor Courtyard**: Always misty/dark (reduced visibility)
  - Creates survival tension
  - Fog reduces sight lines to external threats
  - Dark ambiance (no consistent bright lighting)

### Climate
- Standard seasonal variation (inherit from game)
- Extreme internal temperatures compensate for outdoor mildness

---

## Zombie Mechanics

### Behavior
- **Default Vanilla Behavior**: No modifications to core zombie AI
  - Zombies break windows as normal (intended challenge)
  - Presents survival pressure without artificial changes
  - Familiar mechanics for players

### Spawning
- **Phase 1 (Current)**: Default spawn logic
  - Standard zombie population mechanics
  - No custom triggers
  
- **Phase 2 (Future Enhancement)**: Custom spawn detection
  - Spawn triggers: Blood stains on floor
  - Spawn triggers: Broken/opened windows
  - Spawn triggers: No power supply (enables alarms/systems)
  - Creates reward for housekeeping safe areas, and looting everything else.

---

## Item Spawning & Resources

### Item Distribution Strategy
- **System**: Standard game item spawner with strategically placed containers
- **Apartment Design**: Single-room units with loot determined by abstract former inhabitant
  - NOT using room-type auto-spawn system
  - Each unit has mixed furniture (kitchen area, bed, chair, storage)
  - Loot varies by inhabitant profile (some units are richer, some bare, some hoarded goods)
  - Variation via Lua procedural content placement (see Procedural Variation section)

### Resource Scarcity
- **Food**: Primarily fishing (renewable)
- **Water**: Initially no supply, restorable via restoration system on upper floor. Plus the lower floor
- **Wood/Materials**: Primarily via dismantling furniture and structures
- **Tools, Ammunition, other resources**: Link to vanilla difficulty setting. Maybe create loot rooms on the bottom and top floors.

### Fishing Mechanics
- **Location**: Flooded lower floor(s)
- **Catch Types**: Fish species (food), occasional trash items
- **Equipment**: Fishing rod (standard) or makeshift fishing rod
- **Sustainability**: Primary renewable food source
- **Future**: Custom fishing items (planks, twigs from water?)

### Farming Status
- **Effectively disabled**: Can't grow on concrete.
- **Future Phase 2**: 
  - Mold farming
  - Cooking from mold and insects.

### Wood & Material Acquisition
- **Primary**: Dismantling furniture, walls, fixtures. Since no outdoors, there's no trees.
  
- **Secondary**: Fishing (custom items)
  - Fish for planks/twigs from flooded areas
  - Creative interpretation of scavenging
  
- **Tertiary**: Bottom floor forageable items
  - Water-resistant items on flooded floor
  - Unusual materials from water exposure

---

## Progression & Survival Path

### Early Game (Settlement & Looting)
1. Clear some mid floor apartments, gain basic items (clothes, some instruments)
2. Loot available resources (kitchens, bathrooms, living areas)
3. Dismantling for construction materials
4. Survive zombie pressure. Since it's a single buidling, the player has to be aware of the sound they make.

### Mid Game (Expansion & Infrastructure)
1. Secure locked floors (clear zombies, establish safe zones, open locked doors)
2. Begin infrastructure restoration (water, power systems on upper floor)
3. Start fishing 
4. Strengthen defenses (board windows, reinforce doors)
5. Travel to other blocks.

### Late Game (Mastery & Luxury)
1. Attempt upper floor power/water restoration (high risk, high reward)
2. Access weapons cache and ammunition
3. Establish sustainable food production (fishing + mold farming)
4. Set up safe bocks.

---

## Balancing Mechanics

### Survivor Density Control
- **Multiple Hazards**: Flooded lower floor + burning upper floor + zombies on other floors.
- **Locked Floors**: Challenges exploration

### Resource Balance
- **No Farming**: Fishing is mandatory for long-term food
- **Limited Wood**: Forces careful construction choices

### Difficulty Curve
- **Early**: Standard survival (looting, fishing, zombie encounters)
- **Mid**: Infrastructure challenge (navigate hazards, unlock new areas)
- **Late**: Comfort optimization (less about survival, more about thriving)

---

## Implementation Phases

### Phase 1 (MVP): Playable Survival Loop
**Goal**: Single building, minimum 3 floors (flooded + habitable + burning), survive via fishing + looting
- [ ] Map design in TileZed 
  - 6 floors total: 1 flooded, 4 habitable mid-floors, 1 burning top
  - Simple apartment layout (single-room units)
  - Central courtyard (tight window design for balance) -- there are no tight windows in PZ. I told before that the courtyard should LOOK tight and that the way to determine the floor size
  - Central stairwell with locked doors on some floors
- [ ] Item distribution
  - Basic containers in apartments
  - Fishing zones on flooded floor
  - Loot rooms on bottom and top floors
- [ ] Basic fishing functionality (vanilla PZ system)
- [ ] Floor-based temperature system (Lua hooks)
  - Lower floors: freezing
  - Mid floors: moderate
  - Upper floors: scorching
- [ ] Survival baseline (looting + fishing = viable)
- [ ] Stairwell access control (locked doors, some open/broken)
- [ ] **Single apartment layout** with static loot distribution

### Phase 2 (Complexity & Features)
- [ ] Procedural apartment variation (Lua content randomization - Approach A)
  - Randomized furniture placement per unit
  - Inhabitant-based loot profiles
  - Randomized window/door damage states
- [ ] Custom spawn triggers (blood, windows, power)
  - Reward housekeeping, punish careless looting
- [ ] Mold farming system (for food diversity) this is for later
- [ ] Advanced cooking recipes (unconventional ingredients) this is for later
- [ ] Simple power/water restoration mechanics
  - Interact with switch on upper floor → enables infrastructure to lower floors

### Phase 3 (Polish & World Expansion)
- [ ] Multiple apartment template layouts (Approach B)
  - 3-5 structural variations
  - Random template selection per unit
- [ ] Atmospheric improvements (misty forced weather)
- [ ] Alternate block types (damaged, partially flooded variations)
- [ ] Adjacent block connections via flooded floor maze
- [ ] Balancing passes
- [ ] Hidden items/easter eggs
- [ ] Extended loot distributions

---

## Technical Feasibility

### ✅ Confirmed Viable
- Multi-floor apartment building (TileZed + BuildingEd)
- Floor-based temperature variation (Build 42+ temperature simulation). also, let's stick to b41 now, it is more stable
- Fishing mechanics (vanilla PZ system)
- Item container spawning (room type auto-spawn)
- Dismantling for resources (vanilla recipes)
- Flooded water areas (TileZed terrain editor)

### ⚠️ Requires Planning
- Flooded floor maze pathfinding 
  - can be postponed to later phases, I can start with some desolate maintenence floor with large flooding blocking easy travel
- Persistent fire on upper floor (may need custom hazard system)
  - check if fire can be spawned on clock using some flag (like disabled power on the floor)
- Locked door progression
  - should be doable with basic instruments, vanilla map has dynamicly closed doors

### 🔍 Deferred/Unknown
- Misty outdoor atmosphere (may require visibility mods)
  - it's just forced weather
- Custom fishing items (planks/twigs from water)
- Mold farming mechanics

---

## Design Goals

1. **Self-Contained Challenge**: Single building = complete survival scenario
2. **Environmental Risk**: Temperature, flooded areas, and fire create distinct zones
3. **Resource Dependency**: Fishing + dismantling + looting = survival loop
4. **Progression**: Multiple phases (early settlement → late infrastructure restoration)
5. **Atmosphere**: Industrial, grey, claustrophobic, challenging

---

## Notes & Decisions TBD

- [ ] Final floor count (4, 6, 8, or 10 floors?)
  lets start with 6
- [ ] Unit density per floor (how many apartments total?)
  let me figure it out later. is there a level editor for this, can I sketch it somewhere? or is it mostly code?
- [ ] Which floor(s) are flooded? (entire bottom or just 1-2 floors?)
  only the bottom floor
- [ ] Which floor(s) are burning? (top floor or top 2-3?)
  only the top floor
- [ ] Key distribution
  game should take care of it, zombies sometimes spawn with keys
- [ ] Power/water restoration complexity (simple switch or multi-step?)
  simple switch, we can make it more elaborate later
- [ ] Adjacent block accessibility (immediate or late-game content?)
  we can start with simple connections between stairwell exits on the bottom floor
- [ ] Custom spawn triggers: priority for Phase 2?
  yes
- [ ] Fishing item customization: planks/twigs from water mechanics?
  later

---

## Procedural Variation & Block Generation

### Strategy for Apartment Variation

**Approach A: TileZed Structure + Lua Procedural Content (MVP Phase 1)**
- **TileZed**: Create single apartment layout template (walls, doors, basic furniture placement)
  - Done once per floor type
  - Single source of truth for structure
- **Lua**: Procedurally vary the contents at runtime
  - Randomly place/remove furniture based on inhabitant profile
  - Vary loot distribution (some units rich, some bare, some hoarded)
  - Randomly damage/board windows
  - Randomly condition of fixtures (broken stove, boarded bed, etc.)
  
**Advantages**: Fast MVP implementation, infinite variation without redoing TileZed  
**Disadvantages**: Limited to content variation, not structural layout variation

**Approach B: Multiple Apartment Templates in TileZed (Phase 3)**
- **TileZed**: Create 3-5 apartment layout variations
  - Small unit, medium unit, large unit
  - Different furniture arrangements
  - Some damaged/boarded up from start
- **Lua**: Randomly select which template populates each unit
  - Mix and match layouts within a floor
  - Creates more visual/structural variety
  
**Advantages**: Full layout variation, immersive differences  
**Disadvantages**: More TileZed upfront work, harder to maintain consistency

### Block Variation (Phase 3)
- Create alternate block types (damaged block, partially flooded, different wear levels)
- Mix block types when tiling the world
- Each block variation has different loot/hazard profiles

### Recommended Implementation Path
1. **MVP (Phase 1)**: Approach A - Single TileZed layout + Lua procedural content variation
2. **Phase 3**: Upgrade to Approach B - Multiple templates + random selection
3. **Phase 3+**: Add alternate block types for world-scale variation

