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
committed. The mods are taken out and put back by the cp2077-2.5-port session, which manages the install (its D141,
D142), with the game closed and the files checked; not through Vortex, which holds only a stale Equipment-EX 1.2.9
entry while 1.3.2 was installed by that repo's own installer (the port session, 1 Dec 2026).

**Run unattended by the port session (from 1 Dec 2026, on the user's word to it), with these substitutions agreed by
this session the same day:** saves made by script through the game's save call (quick saves if a manual-save call
does not work on 2.5), every save of a test made the same way and copied out before its slot can rotate; the outfit
made through Equipment-EX's OutfitSystem calls (equip an item, save and load an outfit) instead of the wardrobe UI;
"look at V" as first- and third-person screenshots, plus the equipped items per slot where a call gives them; weather
by forwarding the clock until the game's current weather state is one that is not among the vanilla `24h_weather_*`
states, within a cap, and not by forcing a state with `SetWeather` (`local-saves.md` Q3: the node stores the weather's
source by name, so a forced state would be stored like a quest's, not like the mod's own weather). If the cap is hit,
Test 2 stops and the user decides whether to play it himself. The saves are copied to the port repo's git-ignored
`out/controlled-tests/` with a note per save (name, step, current weather state or outfit and item names), read only
from there.

## Test 1: Equipment-EX (installed, 1.3.2)

Three mods import Equipment-EX with no guard (Negotiable Affection, and with it its Client List and Negotiable Third
Person; measured by the port session). Without Equipment-EX their scripts most likely fail to compile, and that launch
would run with no script mods at all, so E3 would differ in every script mod's data. So they come out and go back
together with it (D44 (a), 1 Dec 2026): the save keeps each script mod's data under its own class namespace, so E2
against E3 can still tell Equipment-EX's from Negotiable Affection's.

1. With Equipment-EX on, load any save. Make a manual save (**E1**), then at once another (**E1b**).
2. Open Equipment-EX's wardrobe, make a new outfit and wear it. Make a manual save (**E2**).
3. Quit. The port session takes Equipment-EX, Negotiable Affection, its Client List and Negotiable Third Person out. Start the game, load E2 and look at V in
   first and third person. Make a manual save (**E3**).
4. Quit. The port session puts them back.

Read: E1 against E1b (noise), E1 against E2 (where the outfit is written), E2 against E3 (what the game keeps of it
without the mod). What V looked like in step 3 says whether E3 shows a fault.

## Test 2: a weather mod (none installed)

The wiki says a save made in a modded weather state does not load once the mod is gone. The mod: Enhanced Weather V6
(Nexus 3901), one archive mod with nothing required, which turns on weathers the base game cannot reach, such as
Smog (D26, 30 Nov 2026: either would do; this one is simpler than Nova City 2, which needs two more mods). Its last
update, January 2025, targets patch 2.12a, so it is untested on 2.5.

1. The port session installs Enhanced Weather V6.1 (Nexus 3901, file 99646). Load any save. Make a manual save (**W1**), then at once another (**W1b**).
2. Wait for, or switch to, a weather the mod adds. Make a manual save (**W2**).
3. Quit. The port session removes the mod, exactly. Start the game and try to load W2. Note whether it loads, and
   what happens if it does. If it loads, make a manual save (**W3**).
4. The mod stays removed: it is in none of the install's tiers.

Read: W1 against W1b, W1 against W2, and W2 against W3 if it exists. If W2 does not load, it is the broken save
itself, and the node that differs between W1 and W2 is the first thing to look at.
