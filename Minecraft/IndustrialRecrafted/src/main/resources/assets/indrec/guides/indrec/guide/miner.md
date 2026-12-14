---
navigation:
  title: Miner
  icon: "indrec:miner"
  position: 4
item_ids:
  - indrec:miner
  - indrec:mining_pipe
  - indrec:od_scanner
  - indrec:ov_scanner
---

# Miner

<ItemImage id="indrec:miner" scale="3" />

The <ItemImage id="indrec:miner" scale="0.5" /> Miner digs a shaft one block wide straight down, as deep as bedrock.
In every block it digs it lays a <ItemImage id="indrec:mining_pipe" scale="0.5" /> Mining Pipe, so the shaft becomes a column of pipes;
the lowest pipe, the tip, is where it works. Each block of depth takes one pipe, which you get back at the end.

It needs:

- Mining Pipes in its top slot
- A drill in its middle slot. The <ItemImage id="indrec:basic_drill" scale="0.5" /> Basic Drill takes 10 seconds per block, the <ItemImage id="indrec:advanced_drill" scale="0.5" /> Advanced Drill 3.3 seconds and the <ItemImage id="indrec:mining_laser" scale="0.5" /> Mining Laser a tenth of a second. The drill doesn't use its own charge
- Energy: 200 EU per block with the Basic Drill, 330 with the Advanced Drill, 250 with the Mining Laser

## Scanners

Without a scanner, the Miner only digs its shaft. With one in its bottom slot, it first mines the ores around the tip on every layer:
the <ItemImage id="indrec:od_scanner" scale="0.5" /> OD Scanner in a 5x5 area, the <ItemImage id="indrec:ov_scanner" scale="0.5" /> OV Scanner in 9x9.

Used by hand, a charged scanner counts the ores below you, down to the bottom of the world: the OD Scanner gives the number in 5x5 for 50 EU,
the OV Scanner lists the ores in 9x9 for 250 EU.

## What It Keeps

The Miner keeps only ores; the rest of the shaft is crushed. The ores go into its output slots and from there into chests and other inventories on its sides and top.
Pipes can also take them out. It goes through water and lava by laying pipe in them, and it stops at bedrock and at blocks that hold things, like chests and spawners.

## Pulling the Pipes Up

Take the drill out and the Miner pulls its pipes back up into its top slot. Put blocks like Cobblestone in that slot instead and it fills the shaft with them on the way up, putting the pipes into its output.

## Upgrades

The Miner takes the same upgrades as the processing machines: Overclocker Upgrades make it faster for more energy, Energy Upgrades store more, and a Transformer Upgrade lets it take energy of a higher Tier.

<Recipe id="indrec:crafting/miner"/>
<Recipe id="indrec:crafting/mining_pipe"/>
<Recipe id="indrec:crafting/od_scanner"/>
<Recipe id="indrec:crafting/ov_scanner"/>
