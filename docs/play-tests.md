# Fixed saves played in game

A release carries a fix only once a save that fix wrote has been played in game for at least 600 s with no crash, on the
version being released (D69 (a), 4 Dec 2026; `CLAUDE.md`). Loading a save, or loading it and saving once, is not enough:
0.3.0 shipped a modded-tag fix whose output loaded, showed no icon, and crashed about 20 s into play (`docs/findings.md`).

The play is run by script, not by hand: the port session's unattended harness (repo `cp2077-2.5-port`,
`scripts/controlled-test.py` and `scripts/load-save-test.ps1`, with `-Wander`) loads the save, walks V around, and watches
for a crash report. `tests/test_play_records.py` reads the table below and fails any version after 0.3.0 that lacks a
passing row for every fault in `FAULTS`.

One row per run. Result is `no crash` or `crash` (with the faulting module and offset in Run).

| Version | Fault | Save | Played (s) | Result | Date | Run |
|---|---|---|---|---|---|---|
| 0.4.0 | modded_tag | ManualSave-92 | 518 | no crash | 2026-12-20 | fixer040-92b: longest unbroken play; V died in the game world |
| 0.4.0 | modded_tag | ManualSave-94 | 661 | no crash | 2026-12-20 | fixer040-94 |
| 0.4.0 | weather | ManualSave-93 | 662 | no crash | 2026-12-20 | fixer040-93 |
| 0.4.0 | torso | ManualSave-91 | 663 | no crash | 2026-12-20 | fixer040-91 |
| main f408b4c | torso | ManualSave-90 | 665 | no crash | 2026-12-29 | fixer-issue3-90: the `fpp_nipples_02` shape; torso seen in run fixer-torso-90 |
| 0.4.1 | torso | ManualSave-90 | 665 | no crash | 2026-12-29 | fixer-issue3-90, the run above: 0.4.1 writes the same bytes (D105 (a)) |
| 0.4.1 | torso | ManualSave-91 | 240 | no crash | 2026-12-29 | fixer041-91: does not pass; about 4 min, then V died in the game world; torso seen after a reload |
| 0.4.1 | modded_tag | ManualSave-92 | 585 | no crash | 2026-12-29 | fixer041-92: does not pass; 662 s by the wall clock, 585 s by the game clock |
| 0.4.1 | modded_tag | ManualSave-93 | 664 | no crash | 2026-12-29 | fixer041-93: the same copy also had its tag cleared (D106 (a)) |
| 0.4.1 | weather | ManualSave-93 | 664 | no crash | 2026-12-29 | fixer041-93 |
