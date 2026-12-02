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

## Test 3: Nova City 2 (none installed)

Decided 1 Dec 2026 (D48, "run it"), after Test 2 found no fault: Enhanced Weather only reached a weather the base game
defines. Nova City 2 (Nexus 12490, version 2.3.2 on the API that day) replaces the game's weather with over 50 states
of its own, and its page says a save made during one of them crashes on load without the mod; its own remedy is a
"Nova City Uninstall" file installed in its place, which loads such a save as sunny. Requirements: RED4ext and redscript
(Mod Settings only to change its settings). It is not compatible with other weather or lighting mods.

1. The port session installs Nova City 2's main file. Load ManualSave-47. Save **N1**, then at once **N1b**.
2. Move the clock on as in Test 2 until the current weather state is one of Nova City's own (not among the base
   game's states), within the same cap. Save **N2**.
3. Quit. Remove Nova City 2 exactly, with no Uninstall file. Start the game and try to load N2; note what happens (the
   page says it crashes). If it loads, save **N3**.
4. Quit. Install the "Nova City Uninstall" file alone. Load N2; note the weather. If it loads, save **N4**.
   Not run for now: the port session found no such file among the mod's 22 files on 1 Dec 2026. The page's text also
   describes a version 2.5 with a RED4ext plugin while its main file is 2.3.2, so the text may run ahead of the files.
5. Remove the Uninstall file too. Nova City 2 stays out of every tier.

Read: N1 against N1b (noise), N1 against N2 (where its state goes; WeatherWorldState first), and N2 against N4 (what
the author's remedy changes when the game writes the save again). If N2 crashes in step 3, it is a broken save that a
fix to the file may repair: a candidate fault for the registry.

## Results (run 1 Dec 2026 by the port session, read here the same day)

All saves were quick saves made by script. Two runs in which V died are kept apart by the port session and not used:
the game writes no save while V is dead, though the save call raises no error. Read with `node_diff` and a script over
`node_bytes`; "noise" is the set of nodes differing between the control pair.

**Test 1 (Equipment-EX), from AutoSave-4, a male V.** The outfit took one item, `Items.Glasses_01_basic_03` (V owned
none of the others asked for); saving and loading the outfit both returned true.
- E1 and E1b: 1,217 nodes, 26 differing (noise). E2: 1,219 nodes, the two new ones `itemData` entries; E3: the same
  1,219 node paths as E2.
- The glasses' TweakDBID (8 bytes as `locate` builds them): once in E1 and E1b (ContainerManager); 21 times in E2, new in
  `inventory` (8), three `itemData` entries (5), ScriptableSystemsContainer (6) and WardrobeSystem (1); 19 in E3, where
  ScriptableSystemsContainer holds 4. The outfit's name was found neither as text nor as a CName.
- The report's "Mod classes" line: E1 and E2 list `EquipmentEx` and `NegotiableAffection`; E3 lists neither, and every
  other namespace is unchanged. So the line shows which script mods ran on the last save.
- The game's equipment areas and slots read the same in E2 and E3. No third-person view was taken.
- **No fault seen:** E3 loads and keeps the item in the game's own nodes; what the mod held goes with its classes.

**Test 2 (Enhanced Weather V6.1), from ManualSave-47, a female V** (AutoSave-4's street killed V in 2 of 4 loads).
- The clock was moved on in 30-minute steps; after 300 game minutes the state was `q306_rainy_night`, an epilogue
  weather of the base game that the mod brings into the open-world cycle. W2 was saved there.
- W1, W1b, W2, W3: 407 nodes each, the same paths. Outside the 24 noise nodes, W2 differs from W1 only in the clock,
  journal, community, item-counter and quest-fact nodes (9 in all).
- WeatherWorldState (143 bytes in all four) names `RuntimeSystemWeather` as its source in all four; no state name is
  stored as text. Which of its fields holds the state is not decoded.
- With the mod removed, W2 loaded, the game reported `q306_rainy_night` again after 15 s, and W3 was saved.
- **The wiki's broken save did not reproduce** with this mod on 2.5: a state the base game defines is no fault once
  the mod is gone. A mod adding a state of its own (Nova City 2) was not tested.

**Test 3 (Nova City 2, 2.3.2), from ManualSave-47, run 1 to 2 Dec 2026 by the port session; steps 1 to 3.**
- The main file is one archive plus a weather list for another mod (WeatherSwitcher, not installed, so left out); it
  has no RED4ext or redscript part. Two lighting mods already installed stayed in, as agreed.
- N1 and N1b were sunny. Moving the clock on, the weather went from sunny to `24h_weather_mist`, one of Nova City's own
  states, after 300 game minutes. N2 was saved there.
- **With Nova City 2 removed, N2 crashed on load**: the game reached the world, then an access violation reading
  address 0xA8 in the game's executable, about 160 s after the load began. The port session keeps the dump. No N3.
- N1, N1b, N2: 407 nodes each, the same paths; outside the 24 noise nodes, N2 differs from N1 only in the nodes play
  time moves (clock, journal, community, stats, item counter, quest facts). The weather source is again named
  `RuntimeSystemWeather`; no state name is stored as text.
- **A lead in WeatherWorldState:** in the 143-byte layout (source `RuntimeSystemWeather`, a 0x94 string marker at
  byte 57), the u32 at byte 53 is 0 in N1 and every sunny test save, 13 in W2 and W3 (`q306_rainy_night`) and 44 in N2
  (mist). Over 100 saves read on 2 Dec 2026 (the game's saves folder and these tests), the field ranges from 0 to 13
  wherever this layout holds, except N2. So it reads as the index of the current state in the weather list, and an
  index past the end of the base game's list as the cause of the crash. Not yet shown: the field's meaning. The
  other layouts (other sources, 120 to 144 bytes) keep it at byte 53 too: the header is fixed and only the source
  names vary (`weather_node.py`, `docs/research/save-format-2026-11-30/weather-node.md`, 9f658e7; 101 of 101 saves
  parse).
- **Next, to test the lead in game:** load N1 without the mod (a control: a save made with the mod, in a base-game
  state), and load `N2w`, a copy of N2 with only that field set to 0, without the mod. Written 2 Dec 2026 by a scratch
  fault through `fix_folder` into the git-ignored `out/experiments/N2w`; it differs from N2 in WeatherWorldState
  alone (and the metadata `name`, `fileSize`).

**The lead tested in game (2 Dec 2026, by the port session, Nova City 2 removed, the same install as the crash):**
- N1 (made with the mod, sunny, index 0) loaded, reported `24h_weather_sunny`, and saved again.
- `N2w` (N2 with byte 53 set from 44 to 0; its metadata `name` set back to N2's before copying in, so only `fileSize`
  differed) loaded, reported `24h_weather_sunny` at load and 15 s later, and saved again.
- So the crash needs a save made in one of the mod's states, not just a save made with the mod, and setting that one
  u32 to 0 cures it, with the weather sunny, as the mod author's Uninstall file is said to do. Index 0 is sunny.
- Not yet known: how long the base game's list is, so where "past its end" starts. Values up to 13 load in a game
  without weather mods (W3); 44 does not.

**T47, in the load menu (2 Dec 2026, by the port session):** ManualSave-49 (tag cleared) shows no modded icon;
AutoSave-4 (tagged) shows it. ManualSave-47 and -48 were not captured (they sit below about 70 entries, and other
windows took the keyboard focus while scrolling). The menu shows 61 h 42 min of play for both, though their metadata
`playTime` reads 51 h 50 min.
