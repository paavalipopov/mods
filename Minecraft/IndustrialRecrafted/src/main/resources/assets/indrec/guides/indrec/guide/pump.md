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
Place it right above the fluid. It also looks down through up to 32 blocks of air, like a hose.

The fluid goes into the Pump's tank and from there into tanks, pipes and machines on its sides and top,
like a <ItemImage id="indrec:geothermal_generator" scale="0.5" /> Geothermal Generator, which can power the Pump in return.
Empty buckets and fluid cells in its top slot get filled.

## Endless Sources

Before pumping, the Pump counts the source blocks connected to the fluid below it.
A body of 4096 or more, like a Nether lava sea or an ocean, is endless: the Pump takes fluid from it without removing any blocks.

## Area

Smaller pools get drained, starting with the block farthest from the Pump.
The button in the Pump's screen sets where it drains: only its own chunk, or the 3x3 chunks around it, matching a chunk loader's area.
Press F3 + G to see chunk borders.

<Recipe id="indrec:crafting/pump"/>
