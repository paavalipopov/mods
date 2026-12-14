---
navigation:
  title: Pump
  icon: "indrec:pump"
  position: 3
item_ids:
  - indrec:pump
---

# Pump

<ItemImage id="indrec:pump" scale="3" />

The <ItemImage id="indrec:pump" scale="0.5" /> Pump takes fluid from below it, one bucket per second, using 20 EU per bucket.
Like a well, it reaches straight down through any blocks, up to 128 blocks deep, so it can stand on a floor or a platform above the fluid.

The fluid goes into the Pump's tank and from there into tanks, pipes and machines on its sides and top,
like a <ItemImage id="indrec:geothermal_generator" scale="0.5" /> Geothermal Generator, which can power the Pump in return.
Empty buckets and fluid cells in its top slot get filled.

## Choosing the Fluid

The buttons on the left of the Pump's screen show the fluids below it, nearest first, with their depth.
The Pump starts with the nearest one; click another to pump that instead. The one it pumps has a yellow frame.
It only takes the new fluid once its tank holds none of the old one.

## Upgrades

The Pump takes the same upgrades as the processing machines, in the panel on the right of its screen:

- <ItemImage id="indrec:overclocker_upgrade" scale="0.5" /> Overclocker Upgrade - pumps faster, using more energy per bucket
- <ItemImage id="indrec:energy_upgrade" scale="0.5" /> Energy Upgrade - stores more energy
- <ItemImage id="indrec:transformer_upgrade" scale="0.5" /> Transformer Upgrade - accepts energy of a higher Tier

## Endless Sources

Before pumping, the Pump counts the source blocks connected to the fluid below it.
A body of 4096 or more, like a Nether lava sea or an ocean, is endless: the Pump takes fluid from it without removing any blocks.

## Area

Smaller pools get drained, starting with the block farthest from the Pump.
The area button on the right of the Pump's screen sets where it drains: only its own chunk, or the 3x3 chunks around it, matching a chunk loader's area.
Inside the area it takes the pool's source blocks at any depth; the part of the pool outside the area stays.
Press F3 + G to see chunk borders.

<Recipe id="indrec:crafting/pump"/>
