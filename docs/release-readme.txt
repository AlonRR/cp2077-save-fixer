Cyberpunk 2077 save fixer
=========================

Repairs saves that mods left broken: a mod is removed, but the save still carries what it changed.
It never changes a save: a fix is written as a new ManualSave beside it.

The faults it fixes today:
- V's torso invisible in first person. It was seen after a body-replacer mod was removed; another author reports it
  on characters created before game 2.5, and fixed it first: https://www.nexusmods.com/cyberpunk2077/mods/36271
- The "modded" tag: game 2.5 marks a save made with mods as modded (an icon and a warning), and the mark stays after the
  mods are gone. It sits in two places, `isModded` in the metadata and a flag in the save's `ModdingSystem` data; the fix
  clears both and nothing else, the way NMST Modded Save Cleaner does
  (https://www.nexusmods.com/cyberpunk2077/mods/36665). The tag comes back if the game saves again with mods still
  installed (as NMST reports for 2.5). This works on a male V's save too. Saves fixed by 0.3.0
  crashed in play three times on 4 and 5 Dec 2026; the cause was not found, and it has not come back in later runs.
  A save fixed by this version was played for 11 minutes with no crash. Keep your original save.
- A weather left by a removed weather mod: a weather mod adds weather states of its own, and a save made in one of them
  can crash on load once the mod is removed (seen with Nova City 2). The save holds its weather as a number, a position
  in the base game's list of 15 weather states; the fix sets a number past that list to 0, sunny, and nothing else.
  If you still have the weather mod installed you do not need this fix, since the save loads with the mod. Loaded in
  game on one save (from Nova City 2).
For each save the tool says what each fault found. One fixed copy has every fixable fault fixed.
More faults are added as players send the saves that show them (see "Send us your broken saves").

Use
---
1. Close the game.
2. Double-click cp2077-save-fixer.exe. It lists your saves (from
   %USERPROFILE%\Saved Games\CD Projekt Red\Cyberpunk 2077) as healthy, broken or refused.
   Saves kept somewhere else? Type or paste that folder's full path when it asks.
3. Type the number of a broken save and press Enter. The fixed copy is written as the next free ManualSave-N.
4. Start the game and load that ManualSave. Keep the original until you have seen the fault gone.

From a command prompt:
  cp2077-save-fixer.exe check                  list the saves; reads only
  cp2077-save-fixer.exe check "<folder>"       the same for saves kept in another folder
  cp2077-save-fixer.exe fix QuickSave-3        write a fixed copy of QuickSave-3 as a new save
  cp2077-save-fixer.exe fix QuickSave-3 --to "<full path to a new save folder>"
  cp2077-save-fixer.exe report QuickSave-3     a short report on that save to paste into a bug report; copies it

Send us your broken saves
-------------------------
Is a save still broken after a mod was removed, and this tool refused it, called it healthy, or fixed it without
curing it? Please send that save, so the next version fixes it too: every new kind of broken save the tool learns
comes from a player's save.
  https://github.com/AlonRR/cp2077-save-fixer/issues/new?template=broken-save.yml
Attach the save's whole folder as a zip, or post in the Bugs tab of the tool's Nexus page. A save holds your
playthrough (V's appearance, quests, items, choices); send it only if you are fine with that being public.
To describe the save in a short block, run: cp2077-save-fixer report <save name> (or type the save's name when the
tool asks at the end). It copies the report and shows where to paste it.
A game 2.5 save that hangs on the loading screen (the game closes after about 2 minutes) is wanted too, with or
without mods. So is a save that still crashes after the weather fix.

What it fixes
-------------
The invisible torso, in game version 2.5 saves of a female V whose first-person body group lacks the torso (game 2.31
saves are refused for this fault only: it was never seen on one), and the modded tag and a weather the base game does
not have, in game version 2.5 and 2.31 saves. It refuses, saying why, everything else: for the torso, male V (a healthy
male save looks like a broken female one, so a fix would damage it) and torso data that differs from what it has seen;
for any fault, other game versions, saves whose layout differs from what it has seen, and running while the game is
running.

Before it puts a new save in place it reads it back and checks that nothing but the fixed entries changed.

Credits (full list with licences: docs/credits.md in the source, https://github.com/AlonRR/cp2077-save-fixer):
- NMST Modded Save Cleaner, https://www.nexusmods.com/cyberpunk2077/mods/36665 (source
  https://github.com/strifehart/2077-nmst-modded-save-cleaner, MIT): where the modded tag lives, and how to clear it.
- 2.5 Invisible Torso Save Fix and Notes for Body Modders, https://www.nexusmods.com/cyberpunk2077/mods/36271: fixed
  the torso fault first.
- HackReveal Save Fix, https://www.nexusmods.com/cyberpunk2077/mods/39327: found the cause of the loading-screen freeze.
- The save format was learned from WolvenKit (GPL-3.0), CyberCAT (MIT), RelicWriter's format documents (GPL-3.0),
  cp2077-nativedb (MIT) and CyberpunkPythonHacks (0BSD). No code was copied from any of them.
- Nova City 2, https://www.nexusmods.com/cyberpunk2077/mods/12490: its author documented that a save made in its
  weather crashes once the mod is removed, and that loading it into sunny weather is the remedy.
- Clean Act 1 - 2 Saves, https://www.nexusmods.com/cyberpunk2077/mods/38517: its unmodded saves were the test baseline.
- Bundled in the exe: Python (PSF licence), lz4 (BSD-3-Clause) and PyInstaller's bootloader (GPL-2.0-or-later with the
  exception that allows distributing the programs it builds).

Licence: MIT (LICENSE). Parts of this tool were drafted with the help of an LLM agent; reviewed and verified locally.
