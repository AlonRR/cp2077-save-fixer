# cp2077-save-fixer 0.2.0

## For players

- **Report a broken save.** `cp2077-save-fixer.exe report <save name>` (or type the save's name when the tool asks at the end of the guided run) writes a short description of the save, copies it to the clipboard, and prints a GitHub link that opens the bug form with it filled in, plus the Nexus Bugs tab as the other place to paste it. The report describes the save; it does not contain it.
- **Saves that hang on loading are wanted.** A game 2.5 save that hangs on the loading screen (the game closes after about 2 minutes), with or without mods, is now asked for in the tool's output, the readme and the Nexus page.
- **The pages name both routes to the invisible torso fault** and credit the other author who fixed it first: https://www.nexusmods.com/cyberpunk2077/mods/36271
- Still fixes one fault: the invisible torso in game 2.5 saves of a female V. It never changes a save; the fix is a new ManualSave beside it.

## For developers

- `node_diff` (which nodes differ between two saves) and `locate` (which nodes hold a name) ship in the package. They are research tools, not player features.
- New findings and research notes under `docs/`.
