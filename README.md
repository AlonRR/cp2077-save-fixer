# Cyberpunk 2077 save fixer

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
- A save holds your playthrough (V's appearance, quests, items, choices); send it only if you are fine with that being
  public.

## What it fixes, and what it refuses

For the invisible torso, it fixes only the three broken shapes it has seen, each of which has loaded in game with the torso
back after the fix:

- game version 2.5 saves (save version 277);
- a **female** V whose first-person body group lacks the torso, holding only underpants, body scars and underpants, or a copy of
  the third-person body.

It refuses, with the reason, everything else: male V (a healthy male save looks like a broken female one, so a fix would damage
it), other game versions, saves whose layout differs in any way it checks, and torso groups holding entries it does not know. It
refuses to run while the game is running.

## Use

Players: download the release zip from [its Nexus page](https://www.nexusmods.com/cyberpunk2077/mods/40127), unpack it and double-click `cp2077-save-fixer.exe` with the game closed. It lists the saves, offers the
broken ones by number and fixes the one chosen; its `README.txt` says the rest. From source, the same commands run with
[uv](https://docs.astral.sh/uv/) (it fetches Python and the one dependency, `lz4`):

```
uv run cp2077-save-fixer check
```

lists every save in the game's saves folder (`%USERPROFILE%\Saved Games\CD Projekt Red\Cyberpunk 2077`) as healthy, broken or
refused. It only reads.

Close the game, then:

```
uv run cp2077-save-fixer fix QuickSave-3
```

writes the fixed copy as the next free `ManualSave-N` beside it and checks the new file by reading it back. Load that save in
the game; keep the original until you have seen the torso back. `--to <folder>` names the new save folder instead.

Exit codes for `fix`: 0 fixed, 2 refused, 3 nothing to fix.

## How it works

[`docs/findings.md`](docs/findings.md) holds the save layout and the torso shapes this tool's rules rest on. The game
versions and bodies it knows are declared in one file, `src/cp2077_save_fixer/known.py`;
[`docs/extending.md`](docs/extending.md) says how to add one, and what evidence it needs first.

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

_Parts of this repository were drafted with the help of an LLM agent; reviewed and verified locally._
