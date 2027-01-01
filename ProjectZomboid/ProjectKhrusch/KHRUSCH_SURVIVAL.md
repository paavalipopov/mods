# ProjectKhrusch | Late-game survival design log

Open proposals for design review. These are design questions and candidate mechanics. No implementation is approved. Research priorities below reflect the discussion and can change.

**Written for version 0.6.** `HOW_IT_WORKS.md` says how it is today. Built since then, each with Pavel's word (`DECISIONS.md`): hordes try several gates before they break one (066), a power plant gives some stair halls power (078), zombies and hordes grow in number with the sandbox (077), lamps give strange places away (056), and mannequins come while one sleeps (082). Still open: a wire with a bell, treated water, a lift beside the refuse chute, bright windows, a fallback home.

## What a successful late game feels like

Players should be able to make a permanent home safe. A bad decision can still force everyone to scatter, lose access to supplies and reclaim the base later. A player who stays home should face occasional, manageable danger. Hoarding is a valid achievement. Avoid automatic raids, arbitrary stockpile loss and daily chores designed to undo it.

Knowledge should help twice. First, learning how the world works should prevent surprises. Later, a veteran should still have to judge timing, direction and acceptable risk. Impatience can turn an understandable situation into a disaster. Never roll an unavoidable failure just because the player has survived a long time.

**World progression is an existing design goal.** Start with plausible events, move through ambiguous psychological horror and allow overt anomalies. Both elapsed time and distance from the map centre influence what players discover as new areas generate or come into view. Keep these axes separate. Compare an early trip to the fringe with a late return to the centre. Decide how visited areas evolve without silently rewriting cleared homes. Preserve the possibility of a mostly grounded playthrough.

## Research order

| Priority | Question | Decision it informs |
|---|---|---|
| First | What actually moves hordes and mannequins today? How do doors, stairs, sound, memory and sight affect them? | Reuse working behaviour and identify the smallest gap. |
| First | Can a passing group threaten a base while leaving credible ways to avoid, escape and recover? | Establish fair consequences before adding stronger enemies. |
| Next | Can players read movement, secure territory and restore utilities? | Give long-term goals and useful warnings without chores. |
| Next | How should mannequin sightings and distant events change with time and distance? | Connect exploration to the existing world progression. |
| Conditional | Dormancy, individual variation, elevators, sensors and workshop uses | Keep only features that change a decision and fit the current game. |
| Defer | Bright windows, detailed multiplayer detection, heavy machinery and additional upkeep | Revisit only with evidence of a gameplay gap. Scheduled attacks are a poor fit. |

## The test case — losing a base without losing the run

A travelling group reaches a junction near a settled floor. Footsteps move along the stairwell. A bell rings on the west landing. A resident wants to bring the last loaded cart through that door. Waiting costs time, taking another route costs effort, and opening the door now could expose the corridor. Someone farther down starts a noisy appliance. The group might turn, split or continue past.

* A prepared household can go quiet, close a fire door, isolate the noisy wing or deliberately draw the group away. A well-built defence can succeed without intervention.
* If the entrance falls, retreat through a second stair or shelter behind an inner barrier. A fallback cache or another apartment becomes valuable. The group can occupy the home and damage barriers. Leave surviving possessions where they were.
* Once the stimulus ends, let the group move on or disperse. The player can scout, divert stragglers and reclaim rooms in stages. Test whether waiting forever or one permanently closed door solves every case.
* Vary the route, group length, nearby noise and available exits. Give players clues to each. A veteran can still mistake a pause between groups for the end of the migration.
* Reject a scenario if an attentive player had no warning, every escape route failed at once, or the only defence is checking every door each morning. Test solo and split households separately.

## Zombies and exploration

**Migration.** Prefer roaming populations over raids on a schedule. Investigate whether the current guide is a sound, invisible target, mannequin or something else. Separate route choice from what individual followers do. A passing group should prefer an open bypass. A group pursuing a visible survivor or persistent sound may press a door. If every path is closed, consider waiting or abandoning a destination. Check the tail of a group after the guide turns. A leader that respects doors does not guarantee followers will.

**Delayed consequences.** A shot in the factory can leave the first room quiet while distant zombies converge on the return stair. Travel time, obstructions, repeated sounds and memory should explain the delay. Check how far ordinary shots attract attention, how long interest lasts, and what happens across floors and unloaded areas before increasing range or adding any extra response. Compare a single shot, a burst and a continuous source. Avoid spawning a second wave behind the player.

**Stealth and variation.** Verify B42 sight and hearing before relying on either. Compare walking and sneaking behind a corner with the same approach in clear view. Test one distracted zombie and a group. Candidate variations include persistent searchers, sensitive listeners, wanderers, followers, local lingerers and slow responders. Retain only differences a player can observe and act on. Dormant figures among bodies, furniture or dark rooms should give a clue and a chance to withdraw. Avoid routine corpse inspections.

**Returning home.** A difficult expedition need not be detected explicitly. The player can retreat along a cleared route, close partitions and stop making noise. Existing pursuit should continue. If extra events exist, consider withholding optional surprises while a chase is still resolving. Compare a quiet return, a noisy return and a player who never left. No immunity at the doorstep.

## Mannequins and strange events

The current game already has dangerous mannequins. See the research notes before proposing changes. Keep three questions separate.

1. Can ordinary dressed mannequins create uncertainty through silhouettes, curtains, shop displays, fallen poses or a real zombie among them?
2. Can selected mannequins turn, disappear, regroup or approach while unseen? A corridor of figures facing the same apartment may be enough. Preserve player-owned displays unless explicitly enabled. In multiplayer, check all observers.
3. Do existing dangerous figures already attract or guide zombies? Possible extensions include gathering points, sounds, disturbance on removal or deliberate diversion. Decide whether moving a figure would create a trivial permanent lure. Avoid adding attacks before understanding current threats.

Investigate the game's distant gunshots and similar ambient events. Possible clues include knocking, a radio message, an unexpected light, a machine starting, a blocked stair or a crowd facing one direction. Some should lead to real discoveries. Distinguish sounds the player hears from sounds zombies investigate. Let some events remain unexplained.

## Home, territory and warnings

* Progress from apartment to corridor, floor, stairs and adjacent blocks. Physical barriers, sightlines and alternative exits should explain safety. A secured landing can protect several rooms. Avoid a permanently safe radius or an invisible occupation score.
* Base activity means observable effects of living there. Repeated use of one entrance could concentrate traffic through actual door noise or sightings. Drop the idea if it needs zombies to know a hidden usage count. Construction, generators and corpses are reasons to review existing systems first. Isolation, disposal and quieter work should buy lasting benefits.
* A wire across a landing could ring a labelled bell back at base when something crosses. It must detect movement even if zombies never open a door. Start with a direction and a sound, not an exact enemy count. Consider cans, door indicators, observation points or powered circuits only if the simple warning helps. Check false alarms from residents and whether the alarm itself draws attention.
* Bright windows and curtains may be useful in multiplayer. Low priority. Do not assume zombies currently recognise occupied windows.

## Reasons to leave a well-stocked home

Restoration should improve daily life while basic survival remains viable. Review vanilla fuel, wear, food, water and maintenance first. Skip extra decay, recurring fees and mandatory replacement cycles.

| Place | Possible gain | Cost or decision |
|---|---|---|
| Power plant | Restore selected blocks, lighting and refrigeration | Energised TVs or devices could draw passing hordes. Can the player isolate circuits or shut down a section? |
| Waterworks or well | Pump and treat water after shutoff, possibly handle wastewater | Choose what needs power. Retain rain collection and manual supply. Avoid a mandatory sanitation routine. |
| Lift and refuse landing | Move freight and make repeated floors easier to recognise | Sketch a smaller chute room beside a lift. Preserve refuse access, stair clearance and an unpowered escape. |
| Food complex and sewing factory | Food preservation, milling, textiles and protective clothing | Check which processes exist. Prefer useful trips, stock and repair opportunities over invented industrial simulation. |
| Pool, labs and warehouses | Water reserves, knowledge, spares and transport equipment | Give clues about where to look. A survivor may choose to travel without needing a crisis. |
| Workshop | Powered tools if supported by this B42 build | Skip if absent. Decorative machines alone do not justify a new system. |

## Design references

[Valve on pacing](https://cdn.cloudflare.steamstatic.com/apps/valve/2009/ai_systems_of_l4d_mike_booth.pdf) suggests alternating pressure and recovery. [Subnautica design talk](https://www.gdcvault.com/play/1025745/The-Design-of-Subnauticann) suggests using signals and curiosity to give direction. Apply both cautiously in a persistent sandbox.

## Research notes

### GitHub main 510898f, version 0.6

Read the [current Lua sources](https://github.com/paavalipopov/mods/tree/510898f/ProjectZomboid/ProjectKhrusch/ProjectKhrusch/42.0/media/lua/server). These findings supersede the earlier assumptions above. The separate mannequins branch lacks later changes. This is source evidence, not a playtest.

* **Mannequins and Dummies** already implement harmless figures, turning and unseen pursuit. Darkness matters. An awake figure can wait behind a shut door or close the last gap suddenly. Blunt impacts shatter them loudly. Blades do not. Contact escalates from distress and visual effects to illness or injury, then displacement and finally death. Disabling MannequinsKill reduces tier 4 to tier 3. The scripts guard against multiplayer. Review warning signs for a sudden close or lethal touch before making them harder.
* **Doubles** already implements the most interesting link. A tier 3 double wears the survivor’s clothes and carries their backpack. Tier 4 can take everything. Death can also create a double. It leads a horde, stops under observation while followers keep moving, and resists damage until its followers are gone. The player can then smash it and recover its contents. Up to three walk at once and increase mannequin activity. Keep ordinary mannequin displays distinct. Test whether holding a double in view while an ally or a solo survivor diverts followers is viable. Start with solo sightlines.
* **Hordes** moves an invisible noise source between crossings. Larger groups have better senses, longer searches and more patience. Near players the leader waits for followers, including on stairs. At a gate it calls from beyond the barrier and adds damage while followers press it. Distant groups can record broken gates for later removal. This applies to route gates. Do not assume apartment doors use that logic.
* **First design experiment.** Compare the same junction during transit, investigation and confirmed pursuit. Give an unprovoked leader a cheap open detour before calling through a gate. Distinguish a recent last sighting from a passing sound. Apply the same rule to distant simulation. Check gate damage after leaving and returning. Never grant blanket door immunity. Test lone vanilla stragglers separately.
* **Existing sound path.** Hordes listens to OnWorldSound, ignores its own calls, filters sources and compares planar distance plus eight squares per floor against scaled sound radius. A new qualifying event can replace the pending sound. The code remembers search locations. MEMORY = 45 scales with group intelligence and governs lost-player search. It is not vanilla zombie memory. Compare the actual source, radius, selected destination and time of first and last arrival. Check whether a small later noise displaces a shot before increasing radius.
* [Plan.strangeness](https://github.com/paavalipopov/mods/blob/510898f/ProjectZomboid/ProjectKhrusch/ProjectKhrusch/42.0/media/lua/shared/ProjectKhrusch_Plan.lua#L188) already distinguishes remote areas where mannequins can replace zombie danger. Preserve that contrast. The following section covers the time component.

### Progression confirmed on main

[Printer](https://github.com/paavalipopov/mods/blob/510898f/ProjectZomboid/ProjectKhrusch/ProjectKhrusch/42.0/media/lua/server/ProjectKhrusch_Printer.lua#L311) passes world age to [Plan.settle](https://github.com/paavalipopov/mods/blob/510898f/ProjectZomboid/ProjectKhrusch/ProjectKhrusch/42.0/media/lua/shared/ProjectKhrusch_Plan.lua). Plan.chance combines age in 720-hour units with the larger of the two coordinate offsets from the centre, up to a cap. Settle returns early for assigned locations. Use that existing progression for new discoveries. A return visit should feel different because of movement, sound or events. The exact point when a location is assigned can precede the player's first view.

### Installed game and mod references

Read-only inspection of the local game files. Exact build patch and live behaviour remain unverified.

* The installed projectzomboid.jar contains IsoZombie symbols RespondToSound, delayedSound, getSandboxMemoryDuration and getSoundAttract. WorldSoundManager contains getBiggestSoundZomb and getWeatherHearingMultiplier. These are leads for inspection, not proof of timing, selection rules or Lua access. Vanilla challenge scripts reference ZombieLore.Hearing, Sight, Memory and ThumpNoChasing. Record actual sandbox values and weather in any comparison. Check the native response with the custom leader absent before changing either layer.
* The game includes a StandingDrillPress recipe for converting a steel ingot to a pierced ingot in media/scripts/generated/entities/blacksmith/craftRecipes/recipes_blacksmith_standingdrill.txt. The recipe alone establishes neither a usable powered station nor an electricity requirement. Leave workshop progression out for now. Power plant loot exists in ProjectKhrusch_Loot.lua. No working district restoration was established.
* The game defines MotionSensor and sensor-equipped explosives. That does not establish a reusable, harmless remote bell. For a first design test, ask whether one west-landing signal changes the player's decision. Avoid building a surveillance system. Check a silent TV, an audible TV, a distant meta gunshot and a player shot separately for audible playback, OnWorldSound and actual arrivals.
* [Wandering Zombies](https://steamcommunity.com/sharedfiles/filedetails/?id=2983905789) offers a useful constraint. Move existing zombies and account for the loaded area. Its author flags interaction with custom barrier attacks. Compare the transition across loaded boundaries before adding another movement controller.
* [Visual Sound Cues](https://steamcommunity.com/sharedfiles/filedetails/?id=3779020636) uses direction and distance to convey sounds. Borrow the idea of a readable direction for an accessible warning, perhaps a flashing west indicator next to the bell. Preserve uncertainty about numbers. These are design references only. Workshop availability and compatibility are uncertain. Neither mod was installed or tested.

### Smallest useful future comparison

Use one repeatable junction with a closed route gate, an open bypass and a separate apartment door. Run it with a lone ordinary zombie, a leader-led group and a double-led group. Compare silence, one unseen shot, repeated shots and a visible survivor who breaks sight. Repeat one floor above. Record first alert, chosen route, first and last arrival, barrier damage, time to abandon search and whether the route becomes usable again. Repeat the quiet case across an unload and reload. If the native delay already creates a risky return, keep it. If only the guided group fails, investigate its sound selection and gate choice first.

These findings have not been tested in a live game.

## Examples for design review

These are hypothetical play sessions. The research notes above describe what the code already does. Each example asks what a player could learn and what could still go wrong after they learn it.

### The quiet gate and the impatient resident

A group reaches a crossing. The north gate is shut. The east corridor leads around the same wing. A resident watching through a side window sees the first few zombies turn east. The resident can stay inside, slip out by the south stair or open the north gate to fetch a cart.

The middle of the group is slower than the front. A veteran who mistakes a lull for the end opens the gate in view of a straggler. If the group turns back, the resident can sacrifice the outer corridor, close an inner partition and retreat. A second survivor might already be outside. They need a meeting point and supplies that do not depend on getting home.

Now repeat with a gunshot behind the gate. A leader that investigates the shot has a reason to persist. Check whether it gives up when the evidence grows stale. If every passing group attacks the gate, the detour has no value. If a single shut gate defeats every pursuit, the player has solved the encounter forever.

### The long way back from the factory

A player fires one shotgun shell in the dairy. Nearby zombies arrive quickly. A second group on a lower floor must reach a stair, climb and turn down the right corridor. While the player searches the cheese room, footsteps begin below the usual exit. Taking the other stair means leaving a heavy crate behind.

Try the same journey with a quiet weapon, then with several shots. Compare how many zombies arrive, which landings they use and how long the route remains dangerous. A long delay is convincing when the player can trace it to a real journey. A group appearing in a locked room the player just searched breaks that trust.

On the way home, the survivor can stop, listen and shut a partition behind them. A clean escape earns a quiet evening. A noisy retreat may bring company. Avoid a system that silently cancels pursuit or sends a fresh attack because the player crossed a home boundary.

### A familiar corridor with one unfamiliar detail

A seated figure wears a factory coat. Its head shifts at a noise. A cautious survivor backs away and taps a door from a safe distance. A hurried survivor squeezes past carrying supplies. The warning should be visible or audible before contact. If every body needs a ritual inspection, reduce how often this happens.

Try a different version with ordinary zombies. One follows the last sound farther than the rest. Another stays near a doorway. The useful question is whether a player changes their route or timing. Drop a variation if it only makes a zombie take longer to kill.

For stealth, repeat the approach behind a solid corner, in open light and past a distracted group. If a survivor is detected, identify whether sight, footsteps, a follower or the horde guide caused it. Avoid balancing a new enemy around an unexplained detection.

### A display, an observer and a double

On the first visit, a shop has an ordinary display of workers in identical coats. One figure is a zombie. On a later visit, an awake mannequin has turned toward the corridor while the player was away. Farther out, the player recognises their own distinctive jacket and pack on a double at the back of a horde.

The three encounters ask different questions. Can I identify a threat? Can I trust the room when I look away? Can I recover my belongings without losing sight of the double? Before adding another power, test whether a solo player can keep the double in view, draw followers around a corner and still find a way out.

A possible extension is a group of figures facing a closed door. Sometimes the door conceals a discovery. Sometimes the figures are the entire event. If every display is a reliable treasure marker, the mystery disappears. If a player can put a mannequin outside a base and divert every horde indefinitely, reconsider movable lures.

### A home that can shrink and grow

A player has secured an apartment, the landing and a workshop across the hall. A west alarm rings. They close the workshop door and retreat to the apartment. A friend returning by the east stair can still reach the fallback room. Later the residents watch the corridor, lead the remaining zombies away and recover the workshop.

Use a tripwire that rings a bell back at the apartment to test the value of early warning. A short ring identifies the west landing. A lamp could convey the same information without requiring the player to hear it. The signal does not identify who crossed, how many remain or whether the way is clear. A resident returning home can trigger it too. Check whether frequent false alarms make players disable it.

A quiet household should sometimes sleep through a passing migration with no damage. A household that saws boards beside an open landing may attract attention. Repeated use of an entrance only matters if something actually hears or sees it. Keep bright windows and curtains as a possible multiplayer clue. Do not charge an invisible penalty for living at home.

### Restoring one block at a time

The plant is ready to restart. A survivor wants refrigeration at home and water on the upper floors. They can first inspect the district, switch off unattended TVs and choose a small circuit. Or they can energise the whole wing immediately. If appliances genuinely emit sounds that attract zombies, a passing group may stop to investigate.

One interesting failure would be a noisy apartment two floors below the base. The survivor can isolate that section, go downstairs to silence the device or leave the group to disperse. Test whether the game actually resumes appliance operation after an outage before designing around this example. Power should not act as a magical beacon.

A well or treatment plant could fill a shared tank while powered. After a blackout, the remaining water gives residents time to decide whether to repair the supply, collect rain or move. A drained tank should have an understandable cause. Consider wastewater only if it adds a distinct decision. Repeatedly clearing the same blockage would add maintenance without much choice.

### The lift beside the refuse chute

A player recognises the service landing by the narrow refuse hatch beside a wide lift door. With power restored, they can move a heavy load of flour upstairs in one trip. If the lift is unavailable, they can cache the load and carry a smaller amount by stair. Keep the hatch usable with a cart parked nearby.

Compare a compact shared landing with the current chute room. Check door swings, sightlines, the queue for a loaded cart, access to the light switch and a clear route to the stair. A layout sketch can establish whether this is worth pursuing before any work on lift behaviour.

### A reason to travel after winter

A survivor has enough canned food for months. A radio message mentions a cold store beside the railway. They could ignore it, search the food complex for preserving equipment, visit the sewing factory for protective material or look for pump parts in a warehouse. The reward should give them a new option at home. Their existing supplies remain useful.

A pool could become a reserve of untreated water. A laboratory could contain a maintenance diagram that identifies the right pump. A workshop might offer a process unavailable with hand tools, but only if the installed build supports it. Check the real recipes and loot before promising any of these rewards.

### Same world, different journeys

Compare four journeys using the same world seed. A central block assigned early should remain recognisable months later. An early expedition far from the centre can encounter anomalies sooner. A late discovery near the centre can reflect elapsed time. A late discovery at the fringe can combine both influences. Compare locations when they are assigned, since generation may happen before the player sees them.

A distant gunshot could precede a crowd crossing the next courtyard. A radio fragment could lead to a lit window in an otherwise dark block. A knock from a locked flat might have no explanation. Give the player enough consistency to investigate real clues without requiring every odd sound to mark a quest.

### Questions for the next review

1. What evidence should justify a leader abandoning an open detour and pressing a closed gate?
2. How can a resident tell the difference between a passing crowd, a search and a direct pursuit?
3. After evacuation, what can the player observe that tells them it is worth attempting to return?
4. Does the current double already create enough pressure for a solo survivor? Which existing warnings are too easy to miss?
5. Which first restoration would change daily life most, water, refrigeration or freight access? What useful fallback remains when it fails?
