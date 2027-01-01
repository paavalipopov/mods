# ProjectKhrusch - Design Document & Ideas

Every idea for the mod, and what became of it. How the mod plays today is in `HOW_IT_WORKS.md`, and why it is that way in `DECISIONS.md`. Numbers in brackets, such as (063), are entries there.

**Rule:** every idea that Pavel tells gets a line in this list on the same day, also when he only says it in passing. When it is built or dropped, its line moves to another part of the list. No line is deleted.

1. [Pavel's ideas that aren't built](#1-pavels-ideas-that-arent-built)
2. [Other ideas that aren't built](#2-other-ideas-that-arent-built), by Claude and Codex
3. [Dropped, or built in another way](#3-dropped-or-built-in-another-way)
4. [Pavel's ideas that are built](#4-pavels-ideas-that-are-built)
5. Details: [strangeness by hand](#strangeness-by-hand--2027-01-01--open-proposal), [rooms that change](#rooms-that-change--2027-01-01--put-aside), [industrial courtyards](#industrial-courtyards-and-farms--open-proposals), [late game](#late-game-survival-and-exploration--open-proposals), [atmosphere](#atmosphere-proposals--2026-12-29), [mannequins](#mannequins--2026-12-30), [strange floors](#more-for-strange-floors--2026-12-30), [factories](#other-factories--2026-12-30)
6. [The first design](#the-first-design--2026-12-15), as Pavel wrote it

## 1. Pavel's ideas that aren't built

Collected on January 1, 2027, from everything that he has told since December 15.

### Strangeness

| Idea | Told | Where it stands |
|---|---|---|
| What one takes out or breaks makes a place less strange. Living there, or power, only keeps it from growing | Jan 1 | open, [proposal below](#strangeness-by-hand--2027-01-01--open-proposal) |
| Each thing has a weight, each part of the block has a cap of its own, and everything drifts back to what is natural there. So nothing ends on day 60 | Jan 1 | open, in the same proposal |
| A double weighs as much as any other mannequin | Jan 1 | decided for the same proposal |
| It should grow in some way, but not necessarily on the curve of the zombies | Jan 1 | open, in the same proposal |
| Rooms that somebody has explored change later, each at a percentage of its own | Jan 1 | put aside, [details below](#rooms-that-change--2027-01-01--put-aside) |
| Weather, temperature and growth show how strange an explored place is | Jan 1 | partly built: cold, heat, plaster, mannequins and marks creep in since 0.7 (064). Weather doesn't yet, such as mist in a corridor or thicker fog in a yard |
| Something that grows inside, that harms, that a gas mask helps against, and that one can clean away (spores) | Dec 24 | not important for now (Pavel). The fog in the yards does part of it (067) |
| Strange noises | Dec 24 | open, `TOPICS.md`, 6. So far only the hunter in the yards whispers |
| The unsettling ringing that he has heard in the game when there was fog | Dec 20 | he wanted to find out which sound it is, by changing fog and wind in the game. Then the weather script can keep it on |
| Mannequins in a T-pose | Dec 30 | open. Only in the strangest places, and then all of them at once: a single one looks like a broken model |
| Cockroaches | Dec 30 | rats are built instead (050). Cockroaches would only be pictures on the floor |

### The building

| Idea | Told | Where it stands |
|---|---|---|
| A flooded lowest floor: cold, a maze, fish, and the way to other blocks | Dec 15 | open, `TOPICS.md`, 2. Only water stations have water (072) |
| A burning top floor, with weapons and supplies behind the fire | Dec 15 | open |
| Water that one switches on again | Dec 15 | open. Power is built (078) |
| More floors: 12, perhaps up to 32 | Dec 15 | open. "Start with 6" |
| Floors without an end, like the block itself | Dec 30 | possible only while somebody is on the stairs, because the floor that he leaves would be gone (035) |
| Clinics, schools and police stations that one enters on a few floors only: the lowest, one in the middle, the top. Behind those doors a small room for triage, and stairs or lifts of their own | Dec 16 | only the first factory is like that, with doors on А and Г. All others have doors on every floor |
| Police not on the ground floor | Dec 19 | open, with the idea above. Now their duty room is on А |
| Lifts, as scenery | Dec 19 | open |
| Utility floors with generators, boilers and pumps | Dec 15 | open. Power plants have all of that, and stair halls have electrical rooms |
| An industrial district with flats around it | Dec 15 | open. Now factories stand one by one among the flats |
| More kinds of factories and other big buildings | Dec 30 | eight kinds are built. Candidates are in the next list |
| Flats with other floor plans | Dec 15 | open. All have the same one, but for the better flats |
| Flats whose things tell who lived there | Dec 15 | sixteen kinds are drawn on Codex's branch `flats` (January 1), but not on the map yet. `WORKING_ON.md`, 3, says how |
| More wallpapers | Dec 20 | open, "maybe later" |
| Rearranging the furniture of flats himself | Dec 19 | open. He can look at the flats in TileZed (`Templates/`), but the generator doesn't read them back |
| Whole parts that are damaged or half flooded | Dec 15 | only single floors in ruins are built |
| A courtyard with a machine that nobody understands. Rooms that tell one story | Dec 24 | open. Both are from a list of ideas from the game Metal Garden that he liked |

### Living there

| Idea | Told | Where it stands |
|---|---|---|
| Claiming a flat as a safehouse, or a whole part of the block once it is cleared | Dec 15 | open, belongs to multiplayer. For one player, the place where he lives gets calm (065) |
| More zombies where there is blood, an open window or no power, as a reward for keeping a place in order | Dec 15 | open |
| Mould that one grows, cooking with mould and insects, planks and twigs from the water | Dec 15 | open, "later". There are farms (071) |
| Food in flats | Jan 1 | stays as it is, balance later. One wing feeds one person for about a month |
| Televisions and radios, which still have the game's news from Kentucky | Dec 24 | stay as they are for now |

### More than one player

| Idea | Told | Where it stands |
|---|---|---|
| Multiplayer | Dec 15 | open. The endless block and nearly all scripts are for one player |
| Each mannequin belongs to one player, and only he can freeze it by looking at it | Dec 30 | open, [details below](#mannequins--2026-12-30) |

## 2. Other ideas that aren't built

By Claude and Codex. Each needs Pavel's word first.

| Idea | Where it stands |
|---|---|
| A source of strangeness for a whole area, which one finds and switches off | explained to Pavel on January 1, no word yet. `INDUSTRIAL_COURTYARDS.md` |
| A wire with a bell that warns at home | `KHRUSCH_SURVIVAL.md` |
| Something in the yards that is worth the risk | abandoned farms with tools are a first try (071) |
| Something to do in the swimming pool and the printing house | `TOPICS.md`, 3 |
| Sirens that announce a horde and open the gates | open |
| A big horde that remembers where it lost somebody, and comes back there | open |
| Ordinary posters of the time, such as СЛАВА ТРУДУ | would fit 029. Corridors have few posters since Pavel went through them |
| Rubbish chutes that take things down. Lifts that work while there is power | open |
| More big buildings: a covered market, a stadium, garages, a metro station with tunnels, fish ponds in flooded yards, a house of culture with a cinema, a wing with scaffolding that was never finished, a landfill | open, since December 19 |
| Another layout for the big buildings that are there: a foundry, a cold store two floors high, a hall for cloth | `INDUSTRIAL_COURTYARDS.md` |
| Bulbs that are broken from the start. A loud noise in a stair hall that one hears on other floors | [below](#atmosphere-proposals--2026-12-29) |
| Treated water, lit windows that give a home away, a second home to fall back on | `KHRUSCH_SURVIVAL.md` |
| Zombies of places where nobody comes for long turn into mannequins | [below](#mannequins--2026-12-30) |
| What draws a player on, what makes one floor different from the next, what happened to the people, what the block sounds like, how one finds the way | `TOPICS.md` |

## 3. Dropped, or built in another way

| Idea | Whose, when | What became of it |
|---|---|---|
| Mannequins become zombies at night, and zombies become mannequins | Pavel, Dec 30 | dropped (Pavel, Jan 1). They come while one sleeps instead (082) |
| Mannequins instead of all zombies | Pavel, Dec 30 | only in the strangest places (061) |
| Bullets, fire and explosions against mannequins | Pavel, Dec 30 | dropped, hardly worth the work (Pavel, Jan 1). Blunt weapons break them |
| The more often they get somebody, the more of them wake up, and it wears off | Pavel, Dec 30 | each double that walks makes half as many again awake, until it is broken (059) |
| Tentacles or other monsters that stay in the yards | Pavel, Dec 24 | too much work. The fog and a mannequin that hunts (067) |
| Flesh or moss on the walls | Pavel, Dec 30 | plaster that grows (051) |
| An invisible zombie that leads a horde | Pavel, Dec 23 | a point that moves (026) |
| A loop of floors without a ground floor and a roof | Pavel, Dec 25 | both stay (024) |
| Names for stair halls with numbers and letters, then for wings | Pavel, Dec 23 and 24 | only stair halls have names (039) |
| Blocks that are thrown away and made again from scratch | Pavel, Dec 25 | the endless block (035). It lives on in [rooms that change](#rooms-that-change--2027-01-01--put-aside) |
| A bakery | Claude | a whole food plant (Pavel, Dec 31; 043) |
| The character says what he feels | Claude | dropped (Pavel, Dec 31; 068) |
| A trodden path along the walls of the yards | Claude | dropped (Pavel, Dec 31; 070) |
| Yards where it gets calm | Claude | dropped (Pavel, Dec 31). Yards are dangerous |
| Help for somebody who has fallen into water | Claude | dropped (Pavel, Dec 31; 072) |
| Official signs about strange floors and the stairs | Claude | dropped (Pavel, Dec 24). Only handwriting, and rarely (029) |
| A corridor with a door on every square | Claude | replaced, not eerie (Pavel, Dec 30; 048) |
| A room for prams and bicycles in stair halls | Claude | dropped (Pavel, Dec 16) |
| Hours that are gone when a mannequin has taken somebody away | Claude | dropped, for the sake of multiplayer (Pavel, Dec 30) |

## 4. Pavel's ideas that are built

| | Told | Where |
|---|---|---|
| **The block:** a building of cells around small foggy yards, with stair halls in the corners. Flats on both sides of a corridor, each with a view of a yard | Dec 15 | 011, 019 |
| It never ends, its parts come like cards, and the names go on | Dec 25, 30 | 035, 039, 041 |
| Panel walls, square windows with curtains, faded wallpapers, painted halls, steel and concrete, bars with a sun on the lowest windows, less dirt | Dec 19 to 23 | 020, 037 |
| Rich, ordinary, poor, empty and abandoned flats; poor wings; better flats made of two | Dec 19, 24 | `README.md` |
| Laundries, storage rooms and rubbish rooms in the stair halls | Dec 15 | `README.md` |
| Clinics, schools with a gym, police with civil defense and a prison, as whole wings | Dec 16, 24 | 013 |
| Factories, farms, markets with kiosks, kindergartens, offices, a power plant, and the big buildings since December 30 | Dec 16 to 31 | 013, 043, 071 to 073 |
| A roof to walk on, furnished yards | Dec 23, 30 | `README.md` |
| **Getting around:** stairs that go in circles, by chance. Falls that go in circles | Dec 24 | 022, 023 |
| Locked flats and corridors, keys on zombies, bars that open from one side | Dec 24, 30 | 025, 044 |
| Signs that show only what changes, places named outside, few labels in plain words, a map | Dec 23 to 30 | 029, 039, 045 |
| Dim red lamps, light switches beside the door | Dec 20, 30 | 018, 075 |
| **Zombies:** hordes that walk the block, break gates, lose some of their people, and get cleverer with their size | Dec 23, 24 | 026, 027 |
| They try some gates before they break one | Dec 31 | 066 |
| A siren like in an air raid | Dec 23 | `README.md` |
| **Strangeness:** strange and ruined floors, rats, marks on the floor, heat and cold, lamps that flicker, windows that are only painted | Dec 24, 30 | 046, 048, 050 to 052, 056, 057 |
| More of it with time and distance, also where somebody has been | Dec 30, 31 | 042, 063, 064 |
| Calm where somebody lives | Dec 31 | 065 |
| Strange things go out with the rubbish | Jan 1 | 079 |
| **Mannequins** in flats and on strange floors, most asleep. Four tiers of what a touch does, dark eyes, plaster in pieces | Dec 24 to 30 | 040, 047, 060 |
| One in the player's clothes that leads a horde, three at a time | Dec 30, 31 | 059 |
| More to fear from them at night | Jan 1 | 082 |
| **Yards** that are deadly: burns, sickness, a narrow view, being moved, something that hunts | Dec 31 | 067 |
| **A use for power plants** | Jan 1 | 078 |
| **For testing:** a window that jumps to every kind of place, with cheats | Dec 30 | 049 |

## Strangeness by hand • 2027-01-01 — open proposal

**What Pavel wants:** keeping places calm must not become tedious.

- Strange things that one takes out and mannequins that one breaks make a place less strange. Living there, or power from a plant, only keeps it from growing.
- Each thing has a weight. Each part of the block has a cap of its own, and all parts drift back to what is natural there. Then it doesn't matter that nothing grows after day 60.
- It has to grow in some way, but not necessarily on the same curve as the zombies.

**Proposed by Claude,** tried in a model only:

1. **Natural level:** what time and distance make of a part, as today (063). This is its cap. At home on day 60 it is 0 in a third of all parts, and 90 or more in a bit more than a quarter.
2. **Real level:** never above the natural one. What people take out or break brings it down, and then it drifts back up, 2 points a day, until it is natural again. That also works after day 60.
3. **One strange thing is one corridor,** 12.5 points. The first corridor turns strange at 12.5 (today at 6), so a part at 100 has eight of them, with one thing in each. Who takes out all eight gets to 0. So one sees how strange a place still is: as strange as the things that are left. The corridor that was cleaned goes to the end of the queue.

| What one does | Today | Proposed |
|---|---|---|
| Takes a strange thing to a rubbish room | 10 less, worn off after 34 hours | 12.5 less, and it takes 6 days to come back |
| Breaks a mannequin | 5 less, worn off after 17 hours | 3 less |
| Takes its hand to a rubbish room | 10 less, worn off after 34 hours | 3 less |
| Breaks a double | 50 less, 25 next door, worn off after a week | 3 less, like any mannequin, and nothing next door (Pavel, January 1) |
| Lives there | 100 less within 36 hours, half as much next door | it stands still. Next door it grows half as fast |
| Gives it power from a plant | 100 less within 48 hours | it stands still |
| Nothing | grows back by 7 a day | grows back by 2 a day |

**Why mannequins weigh so little:** where they live, about 30 of them stand on one floor.

**How much work that is,** in a model of 48 homes, for a part of the block that one lives in and the eight around it:

| Grows back by | Things to take out in the first month | In the second | In every other month |
|---|---|---|---|
| 1 a day | 2 | 3 | 5 |
| **2 a day** | **3** | **8** | **11** |
| 3.5 a day | 5 | 15 | 19 |
| 7 a day, as now | 10 | 28 | 38 |

That is for somebody who wants no strange corridor at all around him. Who takes out nothing has about 22 of them there from the fourth month on. His own part stays clean without any work, if it was clean when he moved in. Otherwise he has to take out eight things once, at most.

**A curve that doesn't stop,** in place of the straight line to day 60: 90 percent less 78 percent that gets smaller and smaller (`0.90 - 0.78 * exp(-day / 50)`). Strange places at home, of 484:

| Day | 1 | 14 | 28 | 60 | 90 | 120 | 180 |
|---|---|---|---|---|---|---|---|
| Today | 62 | 121 | 185 | 326 | 326 | 326 | 326 |
| Proposed | 65 | 152 | 224 | 323 | 376 | 404 | 428 |

**To decide:**

- Is one thing every two or three days too much, or too little?
- Should the block go on getting stranger after day 60?

## Rooms that change • 2027-01-01 — put aside

**What Pavel wants:** on day one he walks through an ordinary wing. Later, something there is different: one of its floors is a small overgrown courtyard that isn't supposed to be there.

**What he added the same day:**

- Only rooms that somebody has explored need to change, if the game knows which ones those are. Otherwise any room can.
- Each room changes by itself, at a percentage of its own, instead of whole floors at 33 and 67 percent.
- He isn't sure that a place should change back once it has been cleaned. To be thought about later.
- For now it is put aside. It matters more that temperature, growth and the like show how strange a known place is (064).

**How it is today:** what stands at a place is decided once, all six floors together, and never changes (042).

**What is known about doing it:**

- **Which rooms he has explored:** the game's own mark for explored rooms is of no use, because our script sets it everywhere, so that the game doesn't fill rooms with zombies of its own (016). But it also has a mark for every square that the player has seen (`isSeen`, also after loading: tested on January 1). And a list of our own, with every flat that he has been in, would be small.
- **When:** only while he is far away, four courtyards or more.
- **Where never:** in a room where somebody lives, or where he has left or built something (the rule in 006).
- **The hard part:** the game saves all six floors of a piece of 8 × 8 squares together, and rooms are on a list. Furniture, walls and floors of one room can be changed by a script, as plaster and ice are now. Other rooms, such as a courtyard instead of flats, need new entries on that list. One corridor should be the first test.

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

