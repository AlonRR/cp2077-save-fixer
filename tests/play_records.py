"""Read `docs/play-tests.md`, the record of fixed saves played in game (D69 (a), 4 Dec 2026)."""

MIN_SECONDS = 600
PASS = "no crash"


def parse_play_table(text):
    """The rows of the Markdown table whose header starts `| Version | Fault |`, as dicts."""
    rows, in_table = [], False
    for line in text.splitlines():
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if not line.strip().startswith("|"):
            in_table = False
            continue
        if cells[:2] == ["Version", "Fault"]:
            in_table = True
            continue
        if not in_table or set(cells[0]) <= set("-: "):
            continue
        rows.append({"version": cells[0], "fault": cells[1], "seconds": int(cells[3]), "result": cells[4].lower()})
    return rows


def missing_play_records(text, version, fault_names):
    """The faults with no row for `version` played at least MIN_SECONDS with no crash, in the order given."""
    played = {
        r["fault"]
        for r in parse_play_table(text)
        if r["version"] == version and r["seconds"] >= MIN_SECONDS and r["result"] == PASS
    }
    return [name for name in fault_names if name not in played]
