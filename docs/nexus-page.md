# Nexus page

Published 30 Nov 2026 at https://www.nexusmods.com/cyberpunk2077/mods/40127 (version 0.1.0, category Utilities), on the
user's go (T6). The page there is the text below in BBCode. Its settings:
- **Generative AI tags:** "AI-Generated" for the mod content and the page text.
- **Third-party credits:** the Python runtime, lz4 and PyInstaller's bootloader, all bundled in the exe.
- **Permissions:** a custom licence stating MIT.

The tool is a save fixer, and the invisible torso is its first fault, not its name (the user, 30 Nov 2026). The page
was renamed from "Invisible Torso Save Fixer" the same day. Its description, image and file were replaced with this
framing; the first file is archived and the first image hidden.

The torso bullet names both reported routes to the fault and links the other author's fix, which came first (D20 (a),
D21 (a), 30 Nov 2026). The release readme says the same from the next release on; the v0.1.0 zip keeps its old text.
The live page took the new summary and bullet the same day (checked through the API, below), and the request for
saves that hang on the loading screen (D29 (a), 30 Nov 2026).

**Release 0.3.0 text (put on the live page with 0.3.0, A58 (2 Dec 2026)):** the description below names the modded tag as the second fault and the weather
left by a removed weather mod as the third, and carries a Credits section (D41 (a), 30 Nov 2026: "make sure to attribute them as well as other mods we use"). It went
live on 2 Dec 2026 with the version and summary, checked through the API (version 0.3.0, the new summary, a description
of 8040 characters naming the weather fault and the v0.3.0 release).

**Editing the page:** the full description is saved only from the editor's "View source" mode. A text box holding the
BBCode exists outside that mode too, and changing it saves nothing. Nexus's public API returns the live text without a
key (`GET https://api.nexusmods.com/v3/games/cyberpunk2077/mods/40127`), so check an edit there.

The file is the v0.1.0 release zip, built from tag `v0.1.0` (commit 2ec229c), and the same zip is on the GitHub release:
https://github.com/AlonRR/cp2077-save-fixer/releases/tag/v0.1.0

**v0.2.0 (30 Nov 2026, D38 (a)):** uploaded as an update of the 0.1.0 file, which is archived; the mod's version
reads 0.2.0. Right after upload the page said the file is not yet available, virus scanning in progress. The same zip
is the GitHub release v0.2.0 (SHA-256 d504614725996fb0884531fff67929ef941a67be691befcf96738b68a824962e).

**v0.3.0 (2 Dec 2026, A58):** uploaded as an update of the 0.2.0 file, which is archived, with a five-line changelog
from `docs/release-notes-0.3.0.md`; the mod's version reads 0.3.0. Right after upload the page said virus scanning is in
progress. The same zip is the GitHub release v0.3.0 (SHA-256
c7a613f317d34f21704621133e3c59126282f52e9111c4fc92bbe987010d90e7, 8336294 bytes).

**v0.4.0 (20 Dec 2026, A92):** uploaded as an update of the 0.3.0 file, which is archived, with a five-line changelog from
`docs/release-notes-0.4.0.md`. Right after upload the page said virus scanning is in progress. The same zip is the GitHub
release v0.4.0 (A91; SHA-256 4dd552abd1bca5063b611b97ab464210f812bb6e0e8242e5588e71d59987f82b, 8341966 bytes). The live page
took the version, the modded-tag bullet, step 2 and the release link below the same day, checked through the API.
On the edit page's Files tab, the zip goes to the hidden file input that belongs to the row's "Update" button; the form
it opens guesses the next version (0.3.1 here) and leaves "Archive existing file" unticked, so set both.

**v0.4.1 (29 Dec 2026, A108):** uploaded as an update of the 0.4.0 file, which is archived, with a three-line changelog from
`docs/release-notes-0.4.1.md`. The same zip is the GitHub release v0.4.1 (A107; SHA-256
7663bc2d96fdc5154f98ce6b1ac53dd5c140555a5e50e846609b82cfafecf864, 8342036 bytes). The live page took the version, the
modded-tag bullet, the release link and the known limits below the same day, checked through the API. The form guessed 0.4.1
by itself; "Archive existing file" still has to be ticked.

**Quarantine:** Nexus quarantines executables until a person reviews them. VirusTotal found nothing in the zip
(0 of 66 engines). The file stays unavailable until Nexus support reviews it; the request goes by email with the source
link and the build steps. Sent 30 Nov 2026 (T14); Nexus support's automatic reply opened ticket 283317. It asks that
the request come from the account's email and name the username (it names DaOcelot); a reply to that email adds to
the ticket. The first came from another address, so the request was sent again from the account's own address the
same day, naming ticket 283317 (T32). The install steps follow the packaging chosen (D1 (a), 29 Nov 2026: a one-file exe).

**Warning added (D67 (a), 4 Dec 2026):** the paragraph opening the description below, on the live page, the GitHub
v0.3.0 release and the README, after saves fixed by 0.3.0 crashed in play (`docs/postmortem-0.3.0.md`). Removed
from all three (D76 (c), 5 Dec 2026), after later runs did not reproduce the crash (`docs/findings.md`).

---

**Name:** Cyberpunk 2077 Save Fixer

**Summary (one line):** Repairs saves that mods left broken, as a new save; the original is never touched. Fixes today:
V's invisible torso, the "modded" tag, and a removed weather mod's crash. Save still broken? Please send it.

**Description:**

Removed a mod, and the save still shows what it changed? A mod can leave its changes inside your save, so they stay after
the mod is gone, even with every mod off. This tool reads a save, says whether it holds a fault it knows, and writes a
fixed copy as a new manual save. Your original save is never changed, and any save it does not fully recognise is refused
with the reason, so it never guesses on your save.

**Faults it fixes today:**
- **V's torso invisible in first person.** The save's character-customization data has lost V's first-person torso
  entries; a mirror, a new skin tone or removing scars and tattoos does not bring them back. The fix puts the two
  entries back in V's own skin tone. For game version 2.5 saves of a female V (on a male V's or a game 2.31 save this fault
  reads "not checked", since it was never seen on one). It was seen here after a body-replacer
  mod was removed, on a V created on 2.5. Another author reports the same fault on characters created before 2.5, with
  or without mods, and fixed it first: 2.5 Invisible Torso Save Fix and Notes for Body Modders
  (https://www.nexusmods.com/cyberpunk2077/mods/36271). A save of that kind is fixed here only if its broken shape is
  one this tool has seen; otherwise it is refused, and please send it.
- **The "modded" tag.** Works on game 2.5 and 2.31 saves (a 2.31 save whose flag is set while `isModded` is false counts as
  tagged). Game 2.5 marks a save as modded, with an icon and a warning, when it was made with mods, and the
  mark stays after the mods are gone. A save carries it in two places: `isModded` in its metadata and a one-byte flag in
  its `ModdingSystem` data, which the game uses to tag the save again. The fix clears both and nothing else, the way
  NMST Modded Save Cleaner does (https://www.nexusmods.com/cyberpunk2077/mods/36665). The tag comes back if the game saves
  again with mods still installed (as NMST reports for 2.5). This works on a male V's save too. Checked in game: fixed saves
  (game 2.5 and 2.31) load and show no modded icon in the load menu, and a save fixed by 0.4.1 was played for 11 minutes
  on game 2.51 with no crash. Saves fixed by 0.3.0 crashed in play three times; the cause was not found and it has not
  come back in later runs, so keep your original save.
- **A weather left by a removed weather mod.** A weather mod adds weather states of its own, and a save made in one of
  them can crash on load once the mod is removed (seen with Nova City 2). A save holds its current weather as a number,
  a position in the base game's list of 15 weather states (game 2.5's, which also judges a 2.31 save: 2.5 is the game that loads
  it today, and a 2.31 save left in a removed mod's weather cannot be re-saved as 2.5). The fix sets a number past that
  list to 0, sunny, and nothing
  else, so the save loads in sunny weather. If you still have the weather mod installed you do not need this fix, since
  the save loads with the mod; a save made with the mod but in one of the game's own weathers loads without it and is left
  alone. Checked in game: a save that crashed without Nova City 2 loads after the fix. Still crashing after this fix? Please send that save.

The tool tells you, for each save, what each fault found. One fixed copy has every fixable fault fixed; a fault the tool
refuses is left byte for byte as it was.

More faults are added as players send the saves that show them.

**Send us your broken saves.** If a save is still broken after a mod was removed, and the tool refuses it, calls it
healthy, or fixes it without curing it, please send that save: every new kind of broken save the tool learns to fix
comes from a player's save. Open a broken-save report on GitHub
(https://github.com/AlonRR/cp2077-save-fixer/issues/new?template=broken-save.yml) and attach the save's folder as a zip,
or post in the Bugs tab here. A save holds your playthrough (V's appearance, quests, items, choices); send it only if
you are fine with that being public. To describe the save in a short block, run `cp2077-save-fixer report <save name>`
(or type the save's name when the tool asks at the end): it copies the report for you to paste.

A game 2.5 save that hangs on the loading screen (the game closes after about 2 minutes) is wanted too, with or without
mods. Another author reports the cause: an enemy netrunner's reveal effect left on V after combat, which no mod can
remove from a save that never loads (HackReveal Save Fix, https://www.nexusmods.com/cyberpunk2077/mods/39327, prevents
it in game). A tool working on the file could.

What it does not check: the torso fault on a male V's save (a healthy male save stores its body in a way that looks
like a broken female one, and no broken male save has been seen yet; if you have one, please send it, above) or on a
game 2.31 save. The other faults are checked on those saves all the same.

What it refuses, saying why:
- game versions other than 2.5 and 2.31;
- any save whose layout or data differs from what it has seen;
- running while the game is running.

How to use:
1. Download and unpack the zip anywhere (not into the game folder; it is not a mod and installs nothing).
2. Close the game, then double-click cp2077-save-fixer.exe. It lists your saves as healthy, broken or refused.
   Saves kept somewhere else? Type or paste that folder's full path when it asks.
3. Type the number of the broken save to fix. The fix is written as a new ManualSave; the original is not touched.
4. Load the new ManualSave it names. Keep the original until you have seen the fault gone.

Some antivirus tools flag one-file Python exes by reflex. The source and tests are public (link below) if you would rather
run it from source with uv. The same zip is also on the GitHub release page:
https://github.com/AlonRR/cp2077-save-fixer/releases/tag/v0.4.1

Known limits: tested on the saves of one female playthrough (16 broken saves of three shapes; each shape seen loading with
the torso back after the fix), after removing one body mod, on a player's save of a fourth shape (torso back too), and
against 247 adversarial save variants built the way mods and save tools change saves. Reports of other saves are welcome.

Source and tests (MIT): https://github.com/AlonRR/cp2077-save-fixer

**Credits.** Full list with licences: https://github.com/AlonRR/cp2077-save-fixer/blob/main/docs/credits.md
- NMST Modded Save Cleaner (https://www.nexusmods.com/cyberpunk2077/mods/36665; source
  https://github.com/strifehart/2077-nmst-modded-save-cleaner, MIT): where the modded tag lives and how to clear it.
- 2.5 Invisible Torso Save Fix and Notes for Body Modders (https://www.nexusmods.com/cyberpunk2077/mods/36271): fixed the
  torso fault first.
- HackReveal Save Fix (https://www.nexusmods.com/cyberpunk2077/mods/39327): found the cause of the loading-screen freeze.
- Nova City 2 (https://www.nexusmods.com/cyberpunk2077/mods/12490): its author documented, on the mod's page, that a save
  made in its weather crashes once the mod is removed, and that loading it into sunny weather is the remedy.
- The save format was learned from WolvenKit (GPL-3.0), CyberCAT (MIT), RelicWriter's format documents (GPL-3.0),
  cp2077-nativedb (MIT) and CyberpunkPythonHacks (0BSD). No code was copied from any of them.
- Clean Act 1 - 2 Saves (https://www.nexusmods.com/cyberpunk2077/mods/38517): its unmodded saves were the test baseline.
- Bundled in the exe: Python (PSF licence), lz4 (BSD-3-Clause) and PyInstaller's bootloader (GPL-2.0-or-later with the
  exception for the programs it builds).

Parts of this tool were drafted with the help of an LLM agent; reviewed and verified locally.

**Requirements:** none (no other mod). **Tags:** Utilities, Save Games.
