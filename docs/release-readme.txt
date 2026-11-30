Cyberpunk 2077 save fixer
=========================

Repairs saves that mods left broken: a mod is removed, but the save still carries what it changed.
It never changes a save: a fix is written as a new ManualSave beside it.

The fault it fixes today: V's torso invisible in first person. It was seen after a body-replacer mod was
removed; another author reports it on characters created before game 2.5, and fixed it first:
https://www.nexusmods.com/cyberpunk2077/mods/36271
More faults are added as players send the saves that show them (see "Send us your broken saves").

Use
---
1. Close the game.
2. Double-click cp2077-save-fixer.exe. It lists your saves (from
   %USERPROFILE%\Saved Games\CD Projekt Red\Cyberpunk 2077) as healthy, broken or refused.
3. Type the number of a broken save and press Enter. The fixed copy is written as the next free ManualSave-N.
4. Start the game and load that ManualSave. Keep the original until you have seen the fault gone.

From a command prompt:
  cp2077-save-fixer.exe check                  list the saves; reads only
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
without mods.

What it fixes
-------------
The invisible torso, in game version 2.5 saves of a female V whose first-person body group lacks the torso. It
refuses, saying why, everything
else: male V (a healthy male save looks like a broken female one, so a fix would damage it), other game versions,
saves whose layout or torso data differs from what it has seen, and running while the game is running.

Before it puts a new save in place it reads it back and checks that nothing but the fixed entries changed.

Licence: MIT (LICENSE). Parts of this tool were drafted with the help of an LLM agent; reviewed and verified locally.
