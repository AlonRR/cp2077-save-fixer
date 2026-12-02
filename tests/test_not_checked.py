"""A fault that does not cover a save is "not checked", not "refused": a save every fault that covers it finds healthy
reads healthy overall. A fault that covers the save but meets a shape it does not know stays refused."""

import pytest
import synth

from cp2077_save_fixer import cli, fixer
from cp2077_save_fixer.faults.base import BROKEN, HEALTHY, NOT_CHECKED, REFUSED
from cp2077_save_fixer.faults.torso import TORSO

HEALTHY_CC = synth.female_cc(("fpp_body_color", "fpp_body_color_censored", "underpants"))


def states(report):
    return {v.fault: v.state for v in report.verdicts}


def make(tmp_path, cc, gender="Female", version=277, name="QuickSave-1", tag=False, **kw):
    raw = synth.save_with_cc(cc, save_version=version, **kw)
    return synth.write_folder(tmp_path / name, raw, gender=gender, save_version=version, is_modded=tag)


def test_the_state_constant_is_not_checked():
    assert NOT_CHECKED == "not checked"


def test_a_healthy_2_31_save_reads_healthy_with_the_torso_not_checked(tmp_path):
    r = fixer.check_folder(make(tmp_path, HEALTHY_CC, version=269, modding=0, weather=0))
    assert states(r) == {"torso": NOT_CHECKED, "modded_tag": HEALTHY, "weather": HEALTHY}
    assert r.state == HEALTHY
    assert r.text().splitlines()[0] == "QuickSave-1: healthy (first-person torso not checked)"
    assert any(t == "first-person torso" and w.startswith("not checked (") and "2.31" in w for t, w in r.rows)


def test_a_healthy_male_2_5_save_reads_healthy_with_the_torso_not_checked(tmp_path):
    r = fixer.check_folder(make(tmp_path, synth.male_cc(), gender="Male", modding=0, weather=0))
    assert states(r)["torso"] == NOT_CHECKED
    assert r.state == HEALTHY
    assert "male" in dict(r.rows)["first-person torso"]


def test_a_male_save_with_the_tag_broken_reads_broken_and_is_fixed(tmp_path):
    src = make(tmp_path, synth.male_cc(), gender="Male", tag=True, modding=1, weather=0)
    assert fixer.check_folder(src).state == BROKEN
    done = fixer.fix_folder(src, tmp_path / "Out", game_running=lambda: False)
    assert done.state == "fixed"
    assert fixer.check_folder(done.destination).state == HEALTHY


def test_a_torso_refusal_for_an_odd_shape_still_reads_refused(tmp_path):
    # a female V's metadata over a male body's entries: the torso fault covers the save but does not know this shape
    r = fixer.check_folder(make(tmp_path, synth.male_cc(), gender="Female", modding=0, weather=0))
    assert states(r)["torso"] == REFUSED and r.state == REFUSED
    # a body name the tool has never seen
    r = fixer.check_folder(make(tmp_path, HEALTHY_CC, gender="Other", name="QuickSave-2", modding=0, weather=0))
    assert states(r)["torso"] == REFUSED and r.state == REFUSED


def test_fix_of_a_healthy_save_with_a_not_checked_fault_says_nothing_to_fix(tmp_path):
    src = make(tmp_path, HEALTHY_CC, version=269, modding=0, weather=0)
    with pytest.raises(fixer.Refused, match="^nothing to fix"):
        fixer.fix_folder(src, tmp_path / "Out", game_running=lambda: False)
    assert not (tmp_path / "Out").exists()


def test_a_save_no_fault_could_check_reads_not_checked_with_the_reasons(tmp_path):
    r = fixer.check_folder(make(tmp_path, synth.male_cc(), gender="Male"), faults=[TORSO])
    assert r.state == NOT_CHECKED
    assert r.text().splitlines()[0] == "QuickSave-1: not checked"
    assert "male" in r.reason


def test_the_cli_counts_not_checked_saves_apart_and_still_asks_for_broken_saves(tmp_path, capsys):
    make(tmp_path, HEALTHY_CC, version=269, name="AutoSave-0", modding=0, weather=0)
    make(tmp_path, HEALTHY_CC, name="AutoSave-1", modding=0, weather=0)
    make(tmp_path, synth.female_cc(("underpants",)), gender="Female", name="AutoSave-2", modding=0, weather=0)
    assert cli.main(["check", str(tmp_path)]) == 0
    out = capsys.readouterr().out
    assert "AutoSave-0: healthy (first-person torso not checked)" in out
    assert "3 saves: 1 broken, 2 healthy, 0 refused" in out
    assert cli.ASK_FOR_SAVES in out


def test_the_cli_fix_of_a_not_checked_healthy_save_exits_3(tmp_path, capsys, monkeypatch):
    monkeypatch.setattr(fixer, "is_game_running", lambda: False)
    src = make(tmp_path, HEALTHY_CC, version=269, modding=0, weather=0)
    assert cli.main(["fix", str(src)]) == 3
    assert "nothing to fix" in capsys.readouterr().out
