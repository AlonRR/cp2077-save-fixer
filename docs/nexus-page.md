# Nexus page draft

For the user to publish; nothing here is uploaded by the tool's sessions. The install steps follow the packaging chosen
(open question in the session); they are written for the uv form and change if a frozen exe is chosen.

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
1. Install uv (https://docs.astral.sh/uv/), then download and unpack this tool.
2. In the tool's folder, run `uv run cp2077-save-fixer check`. It lists your saves as healthy, broken or refused, and changes
   nothing.
3. Close the game. Run `uv run cp2077-save-fixer fix <save name>`, for example `fix QuickSave-3`.
4. Load the new ManualSave it names. Keep the original until you have seen the torso back.

Known limits: tested on the saves of one female playthrough (16 broken saves fixed; fixed saves of that playthrough loaded with the torso back), after
removing one body mod. Reports of other saves, especially male or other body mods, are welcome.

Source and tests: (link to the public repository, if published).

**Requirements:** none (no other mod). **Permissions:** (the user's choice). **Tags:** Utilities, Save Games.
