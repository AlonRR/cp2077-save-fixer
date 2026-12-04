"""D69 (a), 4 Dec 2026: a release needs each fix played in game, not only loaded.

0.3.0 shipped a fix whose output crashed about 20 s into play; every in-game check before it loaded a save and at most
saved once. So a version after 0.3.0 passes only when `docs/play-tests.md` records, for that version and for every fault
in `FAULTS`, a save the fix wrote played for at least 600 s with no crash. The play is run by script (the port session's
harness), never by the user's own play.
"""

import tomllib
from pathlib import Path

from play_records import MIN_SECONDS, missing_play_records, parse_play_table

from cp2077_save_fixer.faults import FAULTS

ROOT = Path(__file__).resolve().parent.parent
LAST_UNGATED = (0, 3, 0)  # the release this gate was made after; it carries the crash

TABLE = """\
| Version | Fault | Save | Played (s) | Result | Date | Run |
|---|---|---|---|---|---|---|
| 0.3.1 | torso | a fixed copy | 600 | no crash | 2026-12-05 | run-1 |
| 0.3.1 | weather | a fixed copy | 900 | no crash | 2026-12-05 | run-2 |
| 0.3.1 | modded_tag | a fixed copy | 120 | no crash | 2026-12-05 | run-3 |
| 0.3.1 | modded_tag | another copy | 700 | crash | 2026-12-05 | run-4 |
| 0.3.0 | modded_tag | old | 900 | no crash | 2026-12-01 | run-0 |
"""


def _version():
    with open(ROOT / "pyproject.toml", "rb") as fh:
        text = tomllib.load(fh)["project"]["version"]
    return text, tuple(int(p) for p in text.split("."))


def test_parse_reads_every_row():
    rows = parse_play_table(TABLE)
    assert len(rows) == 5
    assert rows[0] == {"version": "0.3.1", "fault": "torso", "seconds": 600, "result": "no crash"}


def test_a_short_play_or_a_crash_does_not_count():
    missing = missing_play_records(TABLE, "0.3.1", ["torso", "weather", "modded_tag"])
    assert missing == ["modded_tag"]


def test_a_record_of_another_version_does_not_count():
    assert missing_play_records(TABLE, "0.3.2", ["torso"]) == ["torso"]


def test_no_table_means_every_fault_is_missing():
    assert missing_play_records("", "0.3.1", ["torso", "weather"]) == ["torso", "weather"]


def test_min_seconds_is_ten_minutes():
    assert MIN_SECONDS == 600


def test_this_version_has_every_fix_played_in_game():
    text, parts = _version()
    if parts <= LAST_UNGATED:
        return  # 0.3.0 and before predate the gate; 0.3.0 is the release that shipped the crash
    path = ROOT / "docs" / "play-tests.md"
    table = path.read_text(encoding="utf-8") if path.exists() else ""
    missing = missing_play_records(table, text, [f.name for f in FAULTS])
    assert not missing, (
        f"version {text}: no {MIN_SECONDS} s in-game play with no crash recorded in docs/play-tests.md for {missing}"
    )
