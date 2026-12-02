"""A save whose metadata fileSize differs from its sav.dat is a save edited outside the game (D60 (a), 2 Dec 2026):
read as usual with a note, never refused for the size alone."""

import json

import pytest
import synth

from cp2077_save_fixer import cli, fixer, report


def set_meta(folder, **changes):
    mf = folder / "metadata.9.json"
    doc = json.loads(mf.read_text(encoding="utf-8"))
    for k, v in changes.items():
        if v is KeyError:
            doc["Data"]["metadata"].pop(k)
        else:
            doc["Data"]["metadata"][k] = v
    mf.write_text(json.dumps(doc), encoding="utf-8")


def broken(path, size=None):
    f = synth.write_folder(path, synth.save_with_cc(synth.female_cc(("underpants",))))
    if size is not None:
        set_meta(f, fileSize=size)
    return f


def healthy(path, size=None):
    f = synth.write_folder(path, synth.save_with_cc(synth.female_cc(("fpp_body_color", "fpp_body_color_censored", "underpants"))))
    if size is not None:
        set_meta(f, fileSize=size)
    return f


def test_a_stale_file_size_is_diagnosed_as_usual_and_carries_a_note(tmp_path):
    f = broken(tmp_path / "QuickSave-1", size=12345)
    real = (f / "sav.dat").stat().st_size
    r = fixer.check_folder(f)
    assert r.state == "broken"
    assert "edited outside the game" in r.note and "12345" in r.note and f"{real} bytes" in r.note
    assert "edited outside the game" in r.text()


def test_a_healthy_stale_save_is_healthy_with_the_note(tmp_path):
    r = fixer.check_folder(healthy(tmp_path / "AutoSave-0", size=1))
    assert r.state == "healthy" and "fileSize (1)" in r.note
    assert "edited outside the game" in r.text()


def test_a_save_with_a_matching_size_has_no_note(tmp_path):
    r = fixer.check_folder(broken(tmp_path / "QuickSave-1"))
    assert r.note == "" and "edited outside" not in r.text()


@pytest.mark.parametrize("bad", ["1", None, 1.5, True, KeyError], ids=["string", "null", "float", "bool", "missing"])
def test_a_file_size_that_is_not_an_integer_is_still_refused(tmp_path, bad):
    f = broken(tmp_path / "QuickSave-1")
    set_meta(f, fileSize=bad)
    r = fixer.check_folder(f)
    assert r.state == "refused" and "fileSize" in r.reason


def test_a_damaged_sav_dat_with_a_stale_size_is_still_refused_by_the_parser(tmp_path):
    f = broken(tmp_path / "QuickSave-1", size=5)
    (f / "sav.dat").write_bytes(b"PNG" + b"\x00" * 100)
    assert fixer.check_folder(f).state == "refused"


def test_the_report_carries_the_note(tmp_path):
    text = report.make(broken(tmp_path / "QuickSave-1", size=12345))
    assert any(ln.startswith("Note") and "edited outside the game" in ln for ln in text.splitlines())


def test_fix_writes_the_true_size_of_the_new_sav_dat(tmp_path):
    f = broken(tmp_path / "QuickSave-1", size=12345)
    r = fixer.fix_folder(f, game_running=lambda: False)
    new = r.destination
    meta = json.loads((new / "metadata.9.json").read_text(encoding="utf-8"))["Data"]["metadata"]
    assert meta["fileSize"] == (new / "sav.dat").stat().st_size != 12345
    after = fixer.check_folder(new)
    assert after.state == "healthy" and after.note == ""
    assert json.loads((f / "metadata.9.json").read_text(encoding="utf-8"))["Data"]["metadata"]["fileSize"] == 12345


def test_fix_of_a_stale_healthy_save_exits_3_and_writes_nothing(tmp_path, capsys, monkeypatch):
    monkeypatch.setattr(cli.fixer, "is_game_running", lambda: False)
    healthy(tmp_path / "AutoSave-0", size=1)
    assert cli.main(["fix", str(tmp_path / "AutoSave-0")]) == 3
    assert "nothing to fix" in capsys.readouterr().out
    assert [p.name for p in tmp_path.iterdir()] == ["AutoSave-0"]
