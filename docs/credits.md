# Credits

This tool stands on other people's work. What each project gave, what we took from it, and under what licence. No code was
copied from any of them; the code here is written from their documentation and from reading real saves. (If code is ever
copied from an MIT or 0BSD project, its licence notice goes into a `THIRD_PARTY_NOTICES` file in the same commit.)

Licences below are as the project's repository states them (read 1 Dec 2026). A Nexus page's licence is not recorded here:
the pages were read for what they say about the fault, not for their permissions, and nothing was copied from them.

## The faults

- **First-person torso (the first fault):** [2.5 Invisible Torso Save Fix and Notes for Body Modders](https://www.nexusmods.com/cyberpunk2077/mods/36271)
  (Nexus 36271) fixed this fault first, for characters created before 2.5. This tool's fix was measured on its own saves, but
  the page is the earlier work and the place to look for that route.
- **The modded tag (the second fault):** [NMST Modded Save Cleaner](https://www.nexusmods.com/cyberpunk2077/mods/36665)
  (Nexus 36665; source: https://github.com/strifehart/2077-nmst-modded-save-cleaner, MIT). It found that a save marks itself
  modded in two places, `isModded` in the metadata and a one-byte flag in sav.dat's `ModdingSystem` node, and that clearing only
  the first does not last. The fix here clears the same two things; we read its source and wrote our own code.
- **The weather from a removed mod (the third fault):** [Nova City 2](https://www.nexusmods.com/cyberpunk2077/mods/12490)
  (Nexus 12490). Its author documented on the mod's page that a save made in its weather crashes once the mod is removed,
  and that loading it into sunny weather is the remedy. We measured where the save keeps its weather (a number in the
  weather node, byte 53) and that setting it to 0 loads the save, sunny; the fix is written from that, not from the mod.
  [WolvenKit](https://github.com/WolvenKit/WolvenKit) (below) was read for the base game's weather list.
- **The loading-screen freeze (reported, not yet fixed here):** [HackReveal Save Fix](https://www.nexusmods.com/cyberpunk2077/mods/39327)
  (Nexus 39327) found its cause, an enemy netrunner's reveal effect left on V, and prevents it in game.

## The save format

What the container and the nodes look like was learned from these projects' documentation and source, then checked against
saves here. We read them; we copied nothing.

- [WolvenKit](https://github.com/WolvenKit/WolvenKit) (GPL-3.0): the save readers, and the RED4 type knowledge behind them.
- [CyberCAT](https://github.com/WolvenKit/CyberCAT) (MIT) and [CyberCAT-SimpleGUI](https://github.com/Deweh/CyberCAT-SimpleGUI)
  (MIT for its own code): save parsers and editors, which show the node layouts.
- [RelicWriter](https://github.com/hendy643/RelicWriter) (GPL-3.0): its format documents, which list node layouts checked
  against saves of game 2.5.
- [cp2077-nativedb](https://github.com/rayshader/cp2077-nativedb) (MIT): the dump of the game's classes and properties.
- [CyberpunkPythonHacks](https://github.com/fmwviormv/CyberpunkPythonHacks) (0BSD): a Python save reader, which showed how
  the generic system data is laid out.

## Test saves

- [Clean Act 1 - 2 Saves - All Lifepaths - Male and Female V](https://www.nexusmods.com/cyberpunk2077/mods/38517) (Nexus 38517):
  its unmodded saves were the clean baseline the modded saves were compared with. They are not in this repository; the tests
  build synthetic saves.

## What the exe bundles

- [Python](https://www.python.org/) (PSF licence), the runtime.
- [lz4](https://github.com/python-lz4/python-lz4) (BSD-3-Clause), the compression the game's saves use.
- [PyInstaller](https://pyinstaller.org/) (GPL-2.0-or-later with the exception that allows distributing the programs it builds),
  which packs the exe; its bootloader is part of the exe.
