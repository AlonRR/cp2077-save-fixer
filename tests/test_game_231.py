"""Game 2.31 saves (save version 269): the container reads, the modded tag and the weather are checked and fixed, the
torso fault refuses them with its own reason (only 2.5 female saves are known for it), and a version not in the list is
still refused whole. Saves are synthetic, laid out as 2.5's are: the measurement of 36 real 2.31 saves found the same
container (docs/findings.md, "Game 2.31 saves")."""

import json

import pytest
import synth

from cp2077_save_fixer import fixer, known
from cp2077_save_fixer import save_reader as sr
from cp2077_save_fixer.faults import FAULTS
from cp2077_save_fixer.faults.base import BROKEN, HEALTHY, REFUSED

V231 = 269
BROKEN_CC = synth.female_cc(("underpants",))  # a torso fault, which a 2.5 save would have fixed
HEALTHY_CC = synth.female_cc(("fpp_body_color", "fpp_body_color_censored", "underpants"))


def folder(tmp_path, cc=HEALTHY_CC, version=V231, tag=False, name="QuickSave-1", gender="Female", **kw):
    raw = synth.save_with_cc(cc, save_version=version, **kw)
    return synth.write_folder(tmp_path / name, raw, gender=gender, save_version=version, is_modded=tag)


def by_fault(report):
    return {v.fault: v for v in report.verdicts}


def test_game_231_is_in_the_list_under_its_save_version():
    assert {g.save_version: g.name for g in known.GAMES}[V231] == "2.31"


def test_a_2_31_container_parses(tmp_path):
    raw = (folder(tmp_path) / "sav.dat").read_bytes()
    save = fixer.parse_container(raw)
    assert [n["name"] for n in save.nodes][:3] == ["inventory", sr.CC_NODE, "quests"]


def test_a_2_31_save_is_checked_by_the_other_faults_not_refused_whole(tmp_path):
    report = fixer.check_folder(folder(tmp_path, modding=0, weather=0))
    # the torso's refusal makes the overall state refused, as for a male V (the existing rule), but the save is read
    assert report.state == REFUSED and report.verdicts
    assert [v.fault for v in report.verdicts] == [f.name for f in FAULTS]
    assert by_fault(report)["modded_tag"].state == HEALTHY
    assert by_fault(report)["weather"].state == HEALTHY


def test_the_torso_fault_refuses_a_2_31_save_with_its_own_reason_even_when_the_shape_is_a_broken_one(tmp_path):
    report = fixer.check_folder(folder(tmp_path, cc=BROKEN_CC, modding=0, weather=0))
    torso = by_fault(report)["torso"]
    assert torso.state == REFUSED
    assert "2.31" in torso.reason and "2.5" in torso.reason
    assert report.state == REFUSED  # nothing else broken: the save as a whole is not fixable
    assert any("2.31" in what for title, what in report.rows if "torso" in title)


def test_the_same_save_as_2_5_has_its_torso_fixed(tmp_path):
    report = fixer.check_folder(folder(tmp_path, cc=BROKEN_CC, version=277, modding=0, weather=0))
    assert by_fault(report)["torso"].state == BROKEN


def test_the_torso_refusal_does_not_stop_the_tag_and_the_weather_being_fixed(tmp_path):
    src = folder(tmp_path, cc=BROKEN_CC, tag=True, modding=1, weather=44)
    before = fixer.check_folder(src)
    assert before.state == BROKEN
    assert {k: v.state for k, v in by_fault(before).items()} == {"torso": REFUSED, "modded_tag": BROKEN, "weather": BROKEN}
    done = fixer.fix_folder(src, tmp_path / "Out", game_running=lambda: False)
    old = fixer.parse_container((src / "sav.dat").read_bytes())
    new = fixer.parse_container((done.destination / "sav.dat").read_bytes())
    changed = [n["name"] for n, m in zip(old.nodes, new.nodes, strict=True) if old.node_blob(n["id"]) != new.node_blob(m["id"])]
    assert sorted(changed) == ["ModdingSystem", "WeatherWorldState", "WorldStateSystem"]  # the customization node is kept
    meta = json.loads(next(done.destination.glob("metadata.*.json")).read_text(encoding="utf-8"))["Data"]["metadata"]
    assert meta["isModded"] is False and meta["saveVersion"] == V231
    after = fixer.check_folder(done.destination)
    states = {k: v.state for k, v in by_fault(after).items()}
    assert states["modded_tag"] == HEALTHY and states["weather"] == HEALTHY and states["torso"] == REFUSED


def test_a_2_31_save_with_the_flag_set_and_isModded_false_counts_as_tagged(tmp_path):
    # 7 of the 36 real 2.31 saves read hold this shape: the tag is "flag or isModded"
    verdict = by_fault(fixer.check_folder(folder(tmp_path, tag=False, modding=1, weather=0)))["modded_tag"]
    assert verdict.state == BROKEN and "flag 1" in verdict.reason


def test_a_2_31_save_left_in_a_removed_mods_weather_is_judged_by_the_2_5_list(tmp_path):
    verdict = by_fault(fixer.check_folder(folder(tmp_path, modding=0, weather=15)))["weather"]
    assert verdict.state == BROKEN
    assert by_fault(fixer.check_folder(folder(tmp_path / "b", modding=0, weather=14)))["weather"].state == HEALTHY


@pytest.mark.parametrize("version", [270, 268, 0])
def test_a_version_not_in_the_list_is_still_refused_whole(tmp_path, version):
    assert version not in {g.save_version for g in known.GAMES}
    src = folder(tmp_path, version=version, modding=0, weather=0)
    report = fixer.check_folder(src)
    assert report.state == REFUSED and report.verdicts == [] and "not one this tool knows" in report.reason
    with pytest.raises(fixer.Refused, match="not one this tool knows"):
        fixer.parse_container((src / "sav.dat").read_bytes())
    with pytest.raises(fixer.Refused):
        fixer.fix_folder(src, tmp_path / "Out", game_running=lambda: False)
