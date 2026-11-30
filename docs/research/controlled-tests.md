# Controlled tests: where a mod writes into a save

Decided 30 Nov 2026 (D18 (a)): find where the top two leads of the web search
(`docs/research/save-break-search-2026-11-30/README.md`) write into a save, by saving with and without the mod on
the user's own game. A fix can be a rule only once the part of the save that holds the fault is known.

## How a test is read

`python -m cp2077_save_fixer.node_diff --innermost A B C ...` lists every node whose bytes differ from the first save.
It only reads the saves. Two ordinary saves differ a lot: two autosaves of one playthrough, minutes apart, differed in
828 of 1,200 nodes (776 innermost; read 30 Nov 2026). So each test starts with a **control pair**, two manual saves
made one after the other with nothing done between them. A node that differs there is noise. The mod's nodes are the
ones that differ only where the mod acted.

Rules: the game is closed whenever saves are read; the tool reads the saves in place and writes nothing; no save is
committed. The mods are toggled in the game's mod manager (the cp2077-2.5-port install) and put back afterwards.

## Test 1: Equipment-EX (installed, 1.3.2)

1. With Equipment-EX on, load any save. Make a manual save (**E1**), then at once another (**E1b**).
2. Open Equipment-EX's wardrobe, make a new outfit and wear it. Make a manual save (**E2**).
3. Quit. Turn Equipment-EX off. Start the game, load E2 and look at V in first and third person. Make a manual
   save (**E3**).
4. Quit and turn Equipment-EX back on.

Read: E1 against E1b (noise), E1 against E2 (where the outfit is written), E2 against E3 (what the game keeps of it
without the mod). What V looked like in step 3 says whether E3 shows a fault.

## Test 2: a weather mod (none installed)

The wiki says a save made in a modded weather state does not load once the mod is gone. The mod: Enhanced Weather V6
(Nexus 3901), one archive mod with nothing required, which turns on weathers the base game cannot reach, such as
Smog (D26, 30 Nov 2026: either would do; this one is simpler than Nova City 2, which needs two more mods). Its last
update, January 2025, targets patch 2.12a, so it is untested on 2.5.

1. Install Enhanced Weather V6. Load any save. Make a manual save (**W1**), then at once another (**W1b**).
2. Wait for, or switch to, a weather the mod adds. Make a manual save (**W2**).
3. Quit. Remove the mod. Start the game and try to load W2. Note whether it loads, and what happens if it does.
   If it loads, make a manual save (**W3**).
4. Leave the mod removed, or keep it, as the install's own plan says.

Read: W1 against W1b, W1 against W2, and W2 against W3 if it exists. If W2 does not load, it is the broken save
itself, and the node that differs between W1 and W2 is the first thing to look at.
