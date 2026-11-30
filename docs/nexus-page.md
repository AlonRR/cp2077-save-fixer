# Nexus page

Published 30 Nov 2026 at https://www.nexusmods.com/cyberpunk2077/mods/40127 (version 0.1.0, category Utilities), on the
user's go (T6). The page there is the text below in BBCode. Its settings:
- **Generative AI tags:** "AI-Generated" for the mod content and the page text.
- **Third-party credits:** the Python runtime, lz4 and PyInstaller's bootloader, all bundled in the exe.
- **Permissions:** a custom licence stating MIT.

**Quarantine:** Nexus quarantines executables until a person reviews them. VirusTotal found nothing in the zip
(0 of 66 engines). The file stays unavailable until Nexus support reviews it; the request goes by email with the source
link and the build steps. The install steps follow the packaging chosen (D1 (a), 29 Nov 2026: a one-file exe).

---

**Name:** Invisible Torso Save Fixer

**Summary (one line):** Restores V's first-person torso in saves left invisible after a body-replacer mod was removed. Writes a
new save; never touches the original.

**Description:**

Removed a body-replacer mod and now V has no torso in first person, even with every mod off? The mod is gone, but the save still
carries what it changed: the first-person body group in the save's character-customization data has lost V's torso entries. A
mirror, a new skin tone or removing scars and tattoos does not bring them back.

This tool reads a save, puts the two first-person torso entries back in V's own skin tone, and writes the result as a new
manual save. Your original save is never changed.

**Send us your broken saves.** If the tool refuses your save, calls it healthy, or fixes it and the torso is still
invisible, please send that save: every new kind of broken save the tool learns to fix comes from a player's save.
Open a broken-save report on GitHub (https://github.com/AlonRR/cp2077-save-fixer/issues/new?template=broken-save.yml)
and attach the save's folder as a zip, or post in the Bugs tab here with a link to it. A save holds your playthrough
(V's appearance, quests, items, choices); send it only if you are fine with that being public.

What it fixes:
- game version 2.5 saves;
- female V.

What it refuses, saying why:
- male V. A healthy male save stores its body in a way that looks like a broken female one, and no broken male save has been
  seen yet. If you have one, please post in the comments;
- other game versions;
- any save whose layout or torso data differs from what it has seen, so it never guesses on your save;
- running while the game is running.

How to use:
1. Download and unpack the zip anywhere (not into the game folder; it is not a mod and installs nothing).
2. Close the game, then double-click cp2077-save-fixer.exe. It lists your saves as healthy, broken or refused.
3. Type the number of the broken save to fix. The fix is written as a new ManualSave; the original is not touched.
4. Load the new ManualSave it names. Keep the original until you have seen the torso back.

Some antivirus tools flag one-file Python exes by reflex. The source and tests are public (link below) if you would rather run it
from source with uv.

Known limits: tested on the saves of one female playthrough (16 broken saves of three shapes; each shape seen loading with the torso back after the fix), after
removing one body mod. Reports of other saves, especially male or other body mods, are welcome.

Source and tests (MIT): https://github.com/AlonRR/cp2077-save-fixer

**Requirements:** none (no other mod). **Permissions:** (the user's choice; the code is MIT). **Tags:** Utilities, Save Games.
