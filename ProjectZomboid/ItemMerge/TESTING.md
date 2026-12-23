# ItemMerge test checklist

Built from 42.23.0 scripts. After a game update, run `Tools\update_pz_media.cmd`, then in `Tools`:
`build_data.py pz_media_src`, then rebuild from the review sheet's Changes tab:
`export_changes.py <the tab, read in parts>` and `gen_mod.py ../ItemMerge/42.0`, then
`audit_materials.py`. The script overrides copy whole vanilla blocks, so stale ones would
undo the update's changes to those items and recipes.

Check `console.txt` for script or Lua errors after each step.

1. Start: console.txt lists `mod "ItemMerge" overrides media/scripts/generated/...` for the
   patched game files, with no "Duplicate ... in recipe" error and no warning that the
   patched files are from another game build. A new world must load (a script error stops it).
2. Tags: a Lighter refills; Pliers work in a metalworking recipe that wants
   Metalworking Pliers; the Hacksaw is accepted where a Wood Saw or Small Hacksaw
   was required; the Claw Hammer works in smithing. The Pen works where a pencil is
   needed (it took the crayons' tags), the Spoon where a fork is, and the Sponge where
   a toilet brush is. Right-clicking a pistol with an empty chamber offers to chamber a loose round.
3. Recipes: Forge_Scissors still makes Crude Scissors (kept apart: iron);
   ReplaceSmallSawBlade accepts a Hacksaw. Gold is silver now: scrapping gold
   jewelry gives Silver Fragments, and forging a cup, spoon, mask, coin or lantern
   from a gold sheet gives the silver one. Cooking in a Copper Saucepan gives the
   copper saucepan back; seed paste made in a bowl gives the bowl back. A Gardening
   Trowel binds onto a stick as the hand fork spear, and reclaiming it gives the trowel;
   a coffee machine fills a Drinking Glass. Forging forks gives spoons; chopping a log
   gives twigs, not splinters. Cakes, pies, muffins and biscuits all take the Baking Tray
   and give it back. A candy package gives hard candies and peppermint candy; opening
   mac and cheese gives Pasta. Disinfecting a rag and a molotov still take whiskey
   or vodka from any bottle.
4. Loot: new world, open kitchens and garages: no Disposable/BBQ lighters,
   Ball-peen hammers, razors, receipts or gold ingots (silver ones instead); ammo
   boxes and weapon bags still come filled and turn into the kept bag with their
   contents. Offices hold Sheets of Paper instead of paperwork, mail, menus and letters;
   kitchens have no ladles, spatulas, whisks, forks, baking pans, muffin trays or plastic
   cups; no ID cards anywhere, but a new character still starts with their own named ID
   card. No crayons, toilet paper, dental floss, toilet or grill brushes, hot water bottles,
   cologne, letter openers, wood splinters, doilies, measuring tapes, thimbles, stethoscopes, heavy chains, scanner modules, tuning forks or string; bells and latches spawn as Scrap Metal, loupes as Magnifying Glasses. Water bottles always hold water,
   never seltzer. One kind each of soda can, 2 L soda, milk, liquor, fortified wine,
   wine, beer bottle and key ring; candy in five tiers. Kidney beans spawn again.
5. Conversion: debug-spawn a Ball-peen Hammer into a crate and take it, or into your
   inventory: about a second after you stand idle it becomes a Claw Hammer with the
   same condition and mod data `ItemMergeFrom = Base.BallPeenHammer`. Queue "take and
   wear" on a merged-away watch: you end up wearing it (worn and held items convert
   only once put away). A found Fountain, Multi-Color or Spiffo pen becomes a Pen. Food never converts; a found bottle of rum turns into a Bottle
   of Liquor that still holds rum.
6. Filters: Mod Options > Item Merge and Hide has six switches (jewelry, underwear,
   cosmetics, novelty clothing, keepsakes, clutter), all on. Loot windows leave those
   items out (your own inventory never does); a Show filtered / Hide filtered button
   appears when a container has some, and Loot all leaves hidden ones behind. Its
   button disappears when only hidden items remain. Zombie wallets, balls and plush
   toys hide with keepsakes; mirrors and perfume with cosmetics; swimwear with
   underwear; surgical caps, chef hats, ties and aprons with novelty clothing; trophies,
   specimen cases and the Eye of Cthulhu with keepsakes.
7. Unwanted: right-click an item > Set Unwanted: it disappears and a separate Show
   unwanted / Hide unwanted button appears. Turn Hide jewelry off, mark one ring type
   unwanted: other rings show, that one hides until Show unwanted.
8. Sandbox page "Item Merge": with Merge item variants off, loot spawns the old variants
   and nothing converts; with Remove clutter off, receipts and razors spawn again.
9. Multiplayer (host in-game): a friend's looted old items convert a few seconds after
   they stop moving; switching filters affects only their own loot windows. A corpse
   lists each item once and every item can be taken; its clothes keep their own names
   until someone picks them up.
10. Old test saves from 0.1 (single player): the first load clears the Unwanted marks
   0.1 set on the character's hidden groups.
11. Names: kept items show plain names from the mod's Translate/EN/ItemName.json: Pen,
   Marker, Key Ring, Saw, Baseball Cap, Military Jacket, Chips, Candy Bar, Snack Cake,
   Cookie, Sugar, Frozen Treat, Can of Soda, Bottle of Liquor, Fortified Wine, Wine, Box
   of Wine. Every other item keeps its game name (a broken file would show raw keys like
   Base.Pen).
12. Cooking: Peppermint candy goes on an ice cream cone (it took that use from mint candy);
   sugar, jam, pasta and cooked eggs work in every recipe their merged variants did.
13. Spawn lists: foraging finds only kept items (no BBQ Apron or Black Apron from a
   clothing find). Zombies' attached weapons and bags are kept items (no ball-peen hammer
   or plain ALICE pack), and so is story clutter on party tables and in laundry rooms.
