# Post-mortem: 0.3.0 shipped a fix whose output crashes in play

Written 4 Dec 2026. The cause of the crash is not known yet. This is about how a release went out without the check that
would have caught it. The evidence behind each line, with dates and the sessions' own words, was gathered from both
working sessions' transcripts, git and these docs.

## What happened

- 0.3.0 (tag v0.3.0, 2 Dec 2026) added two fixes: the modded tag and a removed mod's weather. It went to GitHub and Nexus.
  It had 14 GitHub downloads by 4 Dec; the Nexus file was still in its virus scan.
- On 4 Dec the user played a save the tool had fixed (ManualSave-50, a fix of an edited 2.31 save). It loaded, showed no
  modded icon, and crashed about 20 s into play. Its unfixed source played fine.
- A fix of the unedited ManualSave-10 (ManualSave-51) crashed the same way by hand (T66; Q70 confirmed the save). Under the
  port session's script, which loads the save and teleports V around, 51 ran 300 s three times without a crash, so the
  script does not yet reproduce hand play (`docs/findings.md`).
- Every fixed save gets the same treatment: the container is rebuilt and recompressed, the tag is cleared, `isModded` is
  set false, and the metadata is rewritten. Four saves that take these apart one at a time (ManualSave-52 to -55) are
  being played by script.

## Why it was not caught

1. **Every gate said "load", none said "play".**
   - The rule in `CLAUDE.md` and `docs/extending.md` was "a fixed copy loaded in game". The release approval (A58, 2 Dec)
     was "once the 2.31 fix of ManualSave-31 loads in game".
   - All of them were met to the letter. None asked whether the game keeps running.
2. **No fixed save was ever played for long.**
   - Before the 0.3.0 tag, 8 saves written by this code were loaded in game.
   - 3 have a measured time in play: about 24, 24 and 36 s of game clock. They ran in the port session's harness: a check
     at 15 s, then one save.
   - None was played for over a minute, and no rebuilt save is known to have been played for minutes or hours. The user's
     first playthrough moved on to a male V, whose saves this code never rebuilt.
   - A crash at about 20 s sits right at the edge of that window. The harness saves did survive it, so the crash may not
     be certain on every save, which is one more reason to play for minutes.
3. **Known risks did not reach the user as questions.**
   - On 30 Nov, an agent's checklist named two things as never tested on their own: the whole-container recompression
     and the rewritten metadata layout.
   - Neither was asked under an ID (the user's rule: "a gap is a question until shown otherwise"). Neither was tested
     alone until 4 Dec.
   - The open point "a save made from a cleared copy with no mods installed" was disclosed in A58 and released open.
4. **"Checked in game" claimed more than was done.**
   - The release notes and the Nexus page say "Checked in game", which was true only in the sense of "it loads". No
     public text gave a play time.
   - Meanwhile `README.md` and `docs/release-readme.txt` (which ships in the zip) still said at the tag that the cleared
     save "has not been loaded in game yet". The release text contradicted itself.
5. **The release went ahead of its own check.**
   - The version commit (29484f4) and the first zip came before the last in-game load (ManualSave-31's fix).
   - The zip was then rebuilt after the "not checked" change, with no further in-game load of the final exe's output.
6. **The tool's own read-back could not help.**
   - 0.3.0's `fix_folder` already re-read what it wrote, and confirmed that only the intended nodes and keys differ.
   - That proves the writer agrees with the reader, not that the game accepts the save. The output that crashed passed
     it.

I recommended each release step. The gates were mine to propose, and I proposed load checks.

## What changed (4 Dec 2026)

- **A release needs each fix played, by script** (D69 (a), `CLAUDE.md`):
  - Each fix a release carries is played for at least 600 s with no crash on a save it wrote, recorded in
    `docs/play-tests.md`.
  - `tests/test_play_records.py` fails any version after 0.3.0 that lacks a passing row for every fault in `FAULTS`.
    With the version set to 0.3.1 it failed, naming all three faults.
  - The play runs in the port session's unattended harness (it loads the save, walks V around, and watches for a crash
    report), never by the user's own play.
- **Checks before every push** (D64 (a)): `scripts/install-hooks.sh` installs a pre-push hook that runs the machine's
  secret gate, then `scripts/check.sh` (ruff and pytest). A push goes ahead only if both pass.
- **Round-trip and read-back** (D65 (b)):
  - `tests/test_round_trip.py`, a property test, checks that a rebuild changes only the nodes a fix edits.
  - `fixer.verify_folders` re-reads every written folder from disk, and `fix_folder` refuses and removes its output on
    any mismatch. `scripts/verify_pair.py` runs the same check on any pair of folders.
  - These check the tool against itself, not against the game (point 6).

## Still to do

- Find the cause from the scripted runs, fix it test first, and play the fixed output for 600 s before 0.3.1.
- The public 0.3.0: a warning went up on 4 Dec (D67 (a)) and came down on 5 Dec (D76 (c)), after 6 later deaths and
  longer runs, the unfixed source's included, did not crash. Testing stopped with the cause not found
  (`docs/findings.md`).
- Correct the stale "not loaded in game yet" lines in `README.md` and `docs/release-readme.txt` in 0.3.1.
