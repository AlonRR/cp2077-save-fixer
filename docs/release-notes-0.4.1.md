# cp2077-save-fixer 0.4.1

## For players

- **One more kind of invisible torso is fixed.** A save that lost V's first-person torso but kept one body option
  (`fpp_nipples_02`) was refused by 0.4.0. A player sent two such saves, and this version fixes both. One of them was
  loaded in game before and after the fix: the torso was missing before, and is back after.
- **Every fix was played in game again:** two fixed saves, 11 minutes each on game 2.51 with mods installed, with no crash.
  One had the torso and the modded tag fixed, the other the weather and the tag. The runs are in `docs/play-tests.md`.
- Nothing else changes in what the tool fixes. If 0.4.0 fixed your save, you do not need this version.
- Still never changes a save: the fix is a new ManualSave beside it. A save that is still broken after the fix is wanted:
  see the readme for where to send it.

## For developers

- `fpp_nipples_02` joins the options kept in place when the torso pair is put back (`extras` in `known.py`).
- `scripts/install-hooks.sh` installs the secret-scan kit's own hook when a kit is configured.
