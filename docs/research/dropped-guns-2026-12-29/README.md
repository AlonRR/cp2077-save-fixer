# Dropped heavy machine guns in a save (29 Dec 2026)

A comment on the Nexus page asked for dropped heavy machine guns (HMGs) to be cleaned out, saying they pile up by the hundreds or
thousands and take up save space. Read only: no save was edited and the game was not run.

Saves read: 109 of 109 parsed (106 local, from 3 playthroughs, so not independent; 3 from players). Counted twice, by two scripts.

## Measured
- A dropped item is one `ItemDropStorage` child of `ItemDropStorageManager`, with an `itemData` child. Every HMG there was
  `Items.Preset_HMG_Military`.
- HMG drops: in 8 of 109 saves, at most 2 in one save, at most 306 bytes.
- All dropped items: at most 40 in one save, about 12.4 KB decompressed. 9 of 109 saves hold exactly 40 and none holds more, so a cap
  of 40 is likely (inferred; not documented anywhere found).
- Emptying the whole store would shrink `sav.dat` by at most 8,056 bytes (0.25 %).
- An entry has no owner, so a gun the player dropped cannot be told from one a dead enemy dropped.
- Drops do go away: one HMG is gone in the next save of a continuous pair. Why was not found.
- Control: `Items.money` was found in all 109 saves, a made-up record name in none.

## Layout
- `ItemDropStorageManager`: u32 node index, u32 count, the child nodes, 4 bytes.
- `ItemDropStorage`: u32 node index, packed string `None`, 5 bytes, position (3 x int32), rotation (4 x float), u32 item count, then per
  item a header (TweakDBID 8 bytes, seed 4, 3 bytes) and an `itemData` child. Field names from WolvenKit's `ItemDropStorageParser.cs`.

## What removing one would take (inferred)
Cut both nodes, lower the count, delete two node-table rows, renumber every later node, then fix sizes, offsets and chunks. The item's
`StatsSystem` record would be left behind. This tool cannot do it today: `rebuild` refuses nodes with children, and
`verify_folders` needs the same node tree. It would be its first change to the tree, so a medium risk.

## How far play style explains this
- **The HMG count: possibly all of it.** 106 of the 109 saves are one player's, who may seldom drop HMGs. So "at most 2" says little about
  a player who drops them all the time (the user's point, 29 Dec 2026).
- **The limit of 40: unlikely.** In play order, all 3 local playthroughs climb to between 25 and 40 and then stay there, up and down,
  for the rest of the playthrough. The two other players' saves hold 38, 40 and 40. Three people's saves stop at the same number.

## Not settled
- No save with many HMGs was seen; one from a player who has them would confirm or refute the cap.
- Whether a gun can also stay in the world outside this store.
