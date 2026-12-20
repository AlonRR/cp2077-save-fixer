# cp2077-save-fixer 0.4.0

## For players

- **Every fix was played in game before this release**, not only loaded: one fixed save for each of the three faults, at
  least 11 minutes each on game 2.51 with mods installed, with no crash. The runs are in `docs/play-tests.md`.
  - Saves fixed by 0.3.0 crashed in play three times on 4 and 5 December 2026. The cause was not found, and the crash has
    not come back in later runs, so these runs do not prove it is gone. Keep your original save, and please report a crash.
- **Saves in another folder:** the double-click version now asks for a folder when it finds no saves, and you can type or
  paste another folder's full path at any of its questions.
- **A healthy save is no longer refused** because its V has one more body option (`fpp_nipples_03`) beside a whole
  first-person torso.
- **Saves edited by another tool** are now read. When the size written in a save's metadata does not match the save, the
  tool says so in a note instead of refusing it.
- **Each fixed copy is read back and compared with your original** right after it is written. If anything but the fix
  differs, the tool keeps nothing and says why.
- Still never changes a save: the fix is a new ManualSave beside it. A save that is still broken after the fix is wanted:
  see the readme for where to send it.

## For developers

- `tests/test_play_records.py` fails a version with no 600 s play record for each fault (`docs/play-tests.md`).
- `scripts/verify_pair.py` compares any fixed folder with its source.
- `healthy_extras` in `known.py` lists options accepted only beside a whole first-person torso.
- Mutation testing: `mutation.toml` and `mutation-changed.toml` (`docs/extending.md`).
- `docs/postmortem-0.3.0.md`: how 0.3.0 shipped a fix that crashed in play.
