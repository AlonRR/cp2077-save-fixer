# Cyberpunk 2077 save fixer

> **Warning (4 Dec 2026): a save fixed by 0.3.0 can crash the game about 20 seconds into play.** It was seen on two saves
> fixed for the "modded" tag (one of them while driving). The cause is being found, and 0.3.1 will fix it. The tool never changes
> your original save: if a fixed copy (the new ManualSave it wrote) crashes, load the original instead. Until 0.3.1,
> please don't play on a fixed copy. Versions before 0.3.0 write saves the same way and may be affected too.
> Details: `docs/postmortem-0.3.0.md`.

Repairs Cyberpunk 2077 saves that mods left broken: a mod is removed, but the save still carries what it changed. The tool
reads a save, says whether it holds a fault it knows, and writes a fixed copy as a **new** save. The original save is never
changed. It refuses, with the reason, any save it does not fully recognise.

**The faults it fixes today:**
- **V's torso invisible in first person**: the save's character-customization data lacks V's first-person torso entries
  (or holds the third-person torso in their place). The fix puts the two first-person torso entries back in V's skin
  tone. It was seen here after a body-replacer mod was removed, on a V created on game 2.5. Another author reports the
  same fault on characters created before 2.5, with or without mods, and fixed it first:
  [2.5 Invisible Torso Save Fix and Notes for Body Modders](https://www.nexusmods.com/cyberpunk2077/mods/36271). A save
  of that kind is fixed here only if its broken shape is one this tool has seen; otherwise it is refused, and please
  send it.
- **The "modded" tag**: game 2.5 marks a save as modded, with an icon and a warning, when it was made with mods, and the
  mark stays after the mods are removed. A save carries it in two places: `isModded` in its metadata file and a one-byte
  flag in sav.dat's `ModdingSystem` node. The fix clears both, which is what
  [NMST Modded Save Cleaner](https://www.nexusmods.com/cyberpunk2077/mods/36665) does, and nothing else. The tag comes back
  if the game saves again with mods still installed (as NMST reports for 2.5). Unlike the torso fix, this one works on a male
  V's save too.
- **A weather left by a removed weather mod**: a weather mod adds weather states of its own, and a save made in one of
  them crashes on load once the mod is removed (seen with Nova City 2: the save crashed with the mod gone and loaded,
  sunny, with one number changed). A save holds its current weather as a number, a position in the base game's list of 15
  weather states; the fix sets a number past that list to 0, sunny, and nothing else. If you still have the weather mod
  installed you do not need this fix, since the save loads with the mod. A save made with the mod but in one of the
  game's own weathers loads without it and is left alone.

The tool says, for each save, what each fault found (healthy, broken, refused with its reason, not checked with its reason when the fault does not cover that save, or not
applicable), and one
fixed copy has every fixable fault fixed. A save one fault refuses can still have another fixed, with the refused part left
byte for byte as it was.

More faults are added as players send the saves that show them (below).

## Send us your broken saves

**Is a save still broken after a mod was removed, and this tool refused it, called it healthy, or fixed it without curing
it? Please send that save.** Every new
kind of broken save this tool learns to fix comes from a save a player sent: it is measured, its fix is written into the
tool with a test, and the next release fixes saves like it.

- **[Open a broken-save report](https://github.com/AlonRR/cp2077-save-fixer/issues/new?template=broken-save.yml)** and
  attach the save's folder as a zip; or post in the Bugs tab of the tool's Nexus page.
- **To describe the save in one short block**, run `cp2077-save-fixer report <save name>` (or type the name when the tool
  asks at the end): it copies the report and gives the links to paste it into.
- **A game 2.5 save that hangs on the loading screen** (the game closes after about 2 minutes) is wanted too, with or
  without mods. Another author reports the cause: an enemy netrunner's reveal effect left on V after combat, which no
  mod can remove from a save that never loads
  ([HackReveal Save Fix](https://www.nexusmods.com/cyberpunk2077/mods/39327) prevents it in game). A tool working on
  the file could.
- **A save that still crashes on load after the weather fix** is wanted too, with the weather mod's name if you know it.
- A save holds your playthrough (V's appearance, quests, items, choices); send it only if you are fine with that being
  public.

## What it fixes, and what it refuses

**The torso fault** is fixed only in the three broken shapes seen, each of which has loaded in game with the torso back after
the fix:

- game version 2.5 saves (save version 277); 2.31 saves (save version 269) are not checked for this fault (it reads "not checked", not
  "refused"), since it was never seen on one;
- a **female** V whose first-person body group lacks the torso, holding only underpants, body scars and underpants, or a copy of
  the third-person body.

**The modded tag** is cleared in any 2.5 or 2.31 save it can read (a 2.31 save whose flag is 1 while `isModded` is false counts
as tagged) whose `isModded` is true or false and whose `ModdingSystem` node is
5 bytes with a flag of 0 or 1. It was checked on this tool's own saves, and cleared saves load in game, but a
save fixed by 0.3.0 crashed about 20 s into play (`docs/postmortem-0.3.0.md`; `docs/findings.md`, "The modded tag").

**The weather** is fixed in any 2.5 or 2.31 save it can read whose weather node parses and holds a state number of 15 or
more (a 2.31 save is judged by the 2.5 list, since 2.5 is the game that loads it today). It
loaded in game with the number set to 0 (one save, from Nova City 2), and a save still crashing after this fix is wanted
(below). A save with no weather node, more than one, or one this tool cannot read is refused for this fault only
(`docs/findings.md`, "The weather from a removed mod").

It refuses, with the reason, everything else: for the torso, torso groups holding entries it does not know; for any fault, saves whose layout differs in any way
it checks, and game versions other than 2.5 and 2.31. For the torso, a male V's save is "not checked" (a healthy male save
looks like a broken female one, so a fix would damage it), and so reads healthy when the other faults find it healthy. It refuses to run while the game is running.

## Use

Players: download the release zip from [its Nexus page](https://www.nexusmods.com/cyberpunk2077/mods/40127), unpack it and double-click `cp2077-save-fixer.exe` with the game closed. It lists the saves, offers the
broken ones by number and fixes the one chosen; its `README.txt` says the rest. From source, the same commands run with
[uv](https://docs.astral.sh/uv/) (it fetches Python and the one dependency, `lz4`):

```
uv run cp2077-save-fixer check
```

lists every save in the game's saves folder (`%USERPROFILE%\Saved Games\CD Projekt Red\Cyberpunk 2077`) as healthy, broken, refused or not checked. It only reads.

Close the game, then:

```
uv run cp2077-save-fixer fix QuickSave-3
```

writes the fixed copy as the next free `ManualSave-N` beside it and checks the new file by reading it back. Load that save in
the game; keep the original until you have seen what was fixed (the torso back, the modded icon gone, the save loading in sunny weather). `--to <folder>` names the new save folder instead.

Exit codes for `fix`: 0 fixed, 2 refused, 3 nothing to fix.

## How it works

[`docs/findings.md`](docs/findings.md) holds the save layout, the torso shapes and the modded tag this tool's rules rest on.
The game versions and bodies it knows are declared in one file, `src/cp2077_save_fixer/known.py`; each fault is one module in
`src/cp2077_save_fixer/faults/`, listed once in its `__init__.py`.
[`docs/extending.md`](docs/extending.md) says how to add a version, a body or a fault, and what evidence each needs first.

## Release

`uv run --group build python scripts/build_release.py` builds the one-file exe with PyInstaller, runs the exe itself on a
synthetic broken save (check, then fix), and writes `out/release/cp2077-save-fixer-<version>.zip` with the exe,
[`docs/release-readme.txt`](docs/release-readme.txt) and the licence.

## Development

```
uv run pytest
uv run ruff check
uv run ruff format --check
```

The tests build synthetic saves; no real save is ever committed.

`scripts/check.sh` runs ruff and pytest, each judged by its own exit code. `scripts/install-hooks.sh` (once per clone) makes
the pre-push hook run it, and keeps any pre-push hook already there (a secret gate) running first, as `pre-push.gate`.

_Parts of this repository were drafted with the help of an LLM agent; reviewed and verified locally._

## Credits

Other people's work this tool stands on, with each one's licence, is in [`docs/credits.md`](docs/credits.md). In short: the
modded-tag method is that of [NMST Modded Save Cleaner](https://www.nexusmods.com/cyberpunk2077/mods/36665) (MIT; source
https://github.com/strifehart/2077-nmst-modded-save-cleaner); the torso fault was fixed first by
[2.5 Invisible Torso Save Fix and Notes for Body Modders](https://www.nexusmods.com/cyberpunk2077/mods/36271); the loading-freeze
cause is [HackReveal Save Fix](https://www.nexusmods.com/cyberpunk2077/mods/39327)'s; the save format was learned from
WolvenKit, CyberCAT, RelicWriter's format documents, cp2077-nativedb and CyberpunkPythonHacks; the unmodded saves of
[Clean Act 1 - 2 Saves](https://www.nexusmods.com/cyberpunk2077/mods/38517) were the test baseline. The exe bundles Python,
lz4 and PyInstaller's bootloader. No code was copied from any of them.
