"""The weather fault: the WeatherWorldState node's state index (byte 53) points past the base game's weather list, which
a weather mod's own state does; the fix sets that one u32 to 0 (sunny). Saves are synthetic, laid out as weather-node.md."""

import json
import struct

import pytest
import synth

from cp2077_save_fixer import cli, fixer
from cp2077_save_fixer.faults import FAULTS
from cp2077_save_fixer.faults.base import BROKEN, HEALTHY, REFUSED
from cp2077_save_fixer.faults.modded_tag import MODDED_TAG
from cp2077_save_fixer.faults.torso import TORSO
from cp2077_save_fixer.faults.weather import WEATHER
from cp2077_save_fixer.weather_states import WEATHER_STATES

HEALTHY_CC = synth.female_cc(("fpp_body_color", "fpp_body_color_censored", "underpants"))
BROKEN_CC = synth.female_cc(("underpants",))


def folder(tmp_path, weather=0, cc=HEALTHY_CC, name="QuickSave-1", **kw):
    return synth.write_folder(tmp_path / name, synth.save_with_cc(cc, weather=weather, **kw))


def odd_folder(tmp_path, nodes, names, nested, name="QuickSave-9"):
    return synth.write_folder(tmp_path / name, synth.make_save(nodes, names=names, nested=nested))


def verdict(path):
    r = fixer.check_folder(path, faults=[WEATHER])
    return r.verdicts[0] if r.verdicts else r


def fixed_save(path, dst, faults=None):
    done = fixer.fix_folder(path, dst=dst, game_running=lambda: False, faults=faults)
    return done, fixer.parse_container((dst / "sav.dat").read_bytes())


def weather_blob(save):
    n = next(n for n in save.nodes if n["name"] == "WeatherWorldState")
    return save.node_blob(n["id"])


def changed_bytes(a, b):
    assert len(a) == len(b)
    return [i for i in range(len(a)) if a[i] != b[i]]


def nodes_with(weather_children):
    """A WorldStateSystem node (8 own bytes) holding the given WeatherWorldState children one after another."""
    nodes = [b"a" * 90, b"w" * 8 + b"".join(weather_children)]
    names = ["inventory", "WorldStateSystem"]
    nested, at = {}, 8
    for c in weather_children:
        nodes.append(c)
        names.append("WeatherWorldState")
        nested[len(nodes) - 1] = (1, at)
        at += len(c)
    return nodes, names, nested


def test_the_weather_fault_is_in_the_registry():
    assert WEATHER in FAULTS and WEATHER.name == "weather" and WEATHER.meta_keys == ()
    assert [f.name for f in FAULTS if f in (TORSO, MODDED_TAG, WEATHER)] == ["torso", "modded_tag", "weather"]


@pytest.mark.parametrize("index", [0, 6, 14])
def test_an_index_inside_the_base_list_is_healthy_and_names_the_state(tmp_path, index):
    v = verdict(folder(tmp_path, weather=index))
    assert v.state == HEALTHY and WEATHER_STATES[index] in v.reason


@pytest.mark.parametrize("index", [15, 44])
def test_an_index_past_the_list_is_broken_and_says_why(tmp_path, index):
    v = verdict(folder(tmp_path, weather=index))
    assert v.state == BROKEN
    assert str(index) in v.reason and "weather mod" in v.reason and "crash" in v.reason


def test_the_fix_changes_exactly_the_four_bytes_at_53(tmp_path):
    src = folder(tmp_path, weather=0x01020304)  # all four bytes set, so all four must change
    done, new = fixed_save(src, tmp_path / "Out", faults=[WEATHER])
    old = fixer.parse_container((src / "sav.dat").read_bytes())
    assert changed_bytes(weather_blob(old), weather_blob(new)) == [53, 54, 55, 56]
    assert weather_blob(new)[53:57] == b"\x00\x00\x00\x00"
    # in the whole file's data too: four bytes, and only the weather node and its enclosing parent hold them
    assert len(changed_bytes(old.data, new.data)) == 4
    for n in old.nodes:
        if n["name"] not in ("WeatherWorldState", "WorldStateSystem"):
            assert old.node_blob(n["id"]) == new.node_blob(n["id"])
    assert done.state == "fixed"


def test_the_fix_line_names_the_old_index_sunny_and_that_the_mod_needs_no_fix(tmp_path):
    done, _ = fixed_save(folder(tmp_path, weather=44), tmp_path / "Out", faults=[WEATHER])
    text = done.text()
    assert "44" in text and "sunny" in text
    assert "still have" in text and "mod" in text
    assert verdict(tmp_path / "Out").state == HEALTHY


def test_the_broken_reason_also_says_the_mod_makes_it_load(tmp_path):
    assert "still" in verdict(folder(tmp_path, weather=44)).reason


def test_the_metadata_keys_stay_as_they_were(tmp_path):
    src = folder(tmp_path, weather=44)
    fixed_save(src, tmp_path / "Out", faults=[WEATHER])
    before = json.loads((src / "metadata.9.json").read_text(encoding="utf-8"))["Data"]["metadata"]
    after = json.loads((tmp_path / "Out" / "metadata.9.json").read_text(encoding="utf-8"))["Data"]["metadata"]
    assert {k for k in after if after[k] != before.get(k)} <= {"name", "fileSize"}


def test_no_weather_node_is_refused_for_this_fault_only(tmp_path):
    src = synth.write_folder(tmp_path / "QuickSave-2", synth.save_with_cc(HEALTHY_CC, weather=None))
    v = verdict(src)
    assert v.state == REFUSED and "weather" in v.reason
    assert fixer.check_folder(src, faults=[TORSO]).verdicts[0].state == HEALTHY


def test_two_weather_nodes_are_refused(tmp_path):
    w = synth.weather_node(44)
    v = verdict(odd_folder(tmp_path, *nodes_with([w, w])))
    assert v.state == REFUSED and "2" in v.reason


def test_a_weather_node_with_children_is_refused(tmp_path):
    w, kid = synth.weather_node(44), b"kid"
    nodes = [b"a" * 90, b"w" * 8 + w + kid, w + kid, kid]
    names = ["inventory", "WorldStateSystem", "WeatherWorldState", "inner"]
    v = verdict(odd_folder(tmp_path, nodes, names, {2: (1, 8), 3: (2, len(w))}))
    assert v.state == REFUSED and "child" in v.reason


@pytest.mark.parametrize(
    "bad",
    [
        synth.weather_node(44)[:40],
        synth.weather_node(44)[:-1],
        synth.weather_node(44)[:57] + b"\x01\x02\x03\x04\x05\x06\x07\x08",
    ],
    ids=["short", "no trailer", "garbled sources"],
)
def test_a_node_that_does_not_parse_is_refused(tmp_path, bad):
    v = verdict(odd_folder(tmp_path, *nodes_with([bad])))
    assert v.state == REFUSED and "weather" in v.reason


def test_a_node_of_that_name_under_another_parent_is_not_the_weather_node(tmp_path):
    w = synth.weather_node(44)
    nodes = [b"a" * 90, b"w" * 8 + w, w]
    v = verdict(odd_folder(tmp_path, nodes, ["inventory", "OtherSystem", "WeatherWorldState"], {2: (1, 8)}))
    assert v.state == REFUSED


def test_the_whole_fix_folder_round_trip_with_the_other_faults_present(tmp_path):
    src = folder(tmp_path, weather=44, cc=BROKEN_CC, modding=1)
    old = fixer.parse_container((src / "sav.dat").read_bytes())
    r = fixer.check_folder(src)
    assert {v.fault: v.state for v in r.verdicts} == {"torso": BROKEN, "modded_tag": BROKEN, "weather": BROKEN}
    dst = tmp_path / "Fixed"
    done = fixer.fix_folder(src, dst=dst, game_running=lambda: False)
    assert done.state == "fixed"
    new = fixer.parse_container((dst / "sav.dat").read_bytes())
    assert struct.unpack_from("<I", weather_blob(new), 53)[0] == 0
    assert {v.state for v in fixer.check_folder(dst).verdicts} == {HEALTHY}
    # the weather fix alone leaves the torso and the tag as they were
    _, alone = fixed_save(src, tmp_path / "W", faults=[WEATHER])
    assert [v.state for v in fixer.check_folder(tmp_path / "W", faults=[TORSO]).verdicts] == [BROKEN]
    assert [v.state for v in fixer.check_folder(tmp_path / "W", faults=[MODDED_TAG]).verdicts] == [BROKEN]
    assert old.node_blob(1) == alone.node_blob(1)


def test_the_command_line_names_the_weather_fault(tmp_path, capsys):
    cli.main(["check", str(folder(tmp_path, weather=44))])
    assert "weather" in capsys.readouterr().out.lower()
