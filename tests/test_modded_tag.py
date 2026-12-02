"""The modded-tag fault: a save is tagged when the metadata's isModded is true or the ModdingSystem node's flag byte is 1
(as NMST Modded Save Cleaner's source reads it); the fix clears both, and only both."""

import json
import struct

import pytest
import synth

from cp2077_save_fixer import cli, fixer
from cp2077_save_fixer import save_reader as sr
from cp2077_save_fixer.faults import FAULTS
from cp2077_save_fixer.faults.base import BROKEN, HEALTHY, NOT_APPLICABLE, NOT_CHECKED, REFUSED
from cp2077_save_fixer.faults.modded_tag import MODDED_TAG
from cp2077_save_fixer.faults.torso import TORSO

HEALTHY_CC = synth.female_cc(("fpp_body_color", "fpp_body_color_censored", "underpants"))
BROKEN_CC = synth.female_cc(("underpants",))


def folder(tmp_path, cc=HEALTHY_CC, flag=0, tag=False, name="QuickSave-1", gender="Female", **kw):
    return synth.write_folder(tmp_path / name, synth.save_with_cc(cc, modding=flag, **kw), gender=gender, is_modded=tag)


def verdict(path, faults=(MODDED_TAG,)):
    r = fixer.check_folder(path, faults=list(faults))
    return r.verdicts[0] if r.verdicts else r


def fixed_save(path, dst, faults=None):
    done = fixer.fix_folder(path, dst=dst, game_running=lambda: False, faults=faults)
    meta = json.loads((dst / "metadata.9.json").read_text(encoding="utf-8"))["Data"]["metadata"]
    return done, fixer.parse_container((dst / "sav.dat").read_bytes()), meta


def flag_of(save):
    n = next(n for n in save.nodes if n["name"] == "ModdingSystem")
    return save.node_blob(n["id"])


def test_the_modded_tag_is_in_the_registry_after_the_torso():
    names = [f.name for f in FAULTS]  # a list may grow; these two stay in this order
    assert names.index("torso") < names.index("modded_tag")
    assert TORSO in FAULTS and MODDED_TAG in FAULTS
    assert MODDED_TAG.meta_keys == ("isModded",)


@pytest.mark.parametrize(
    ("flag", "tag", "state"),
    [(0, False, HEALTHY), (1, False, BROKEN), (0, True, BROKEN), (1, True, BROKEN)],
    ids=["untagged", "flag only (sticky)", "metadata only", "both"],
)
def test_all_four_combinations_of_the_flag_and_isModded(tmp_path, flag, tag, state):
    assert verdict(folder(tmp_path, flag=flag, tag=tag)).state == state


@pytest.mark.parametrize(("flag", "tag"), [(1, False), (0, True), (1, True)], ids=["flag only", "metadata only", "both"])
def test_the_fix_clears_the_flag_and_isModded_and_changes_nothing_else(tmp_path, flag, tag):
    src = folder(tmp_path, flag=flag, tag=tag)
    done, new, meta = fixed_save(src, tmp_path / "Out", faults=[MODDED_TAG])
    old = fixer.parse_container((src / "sav.dat").read_bytes())
    assert flag_of(new) == synth.modding_node(0)  # the node's own index is kept, the flag byte is 0
    assert meta["isModded"] is False
    # every other node is byte for byte the same
    other = [n["id"] for n in old.nodes if n["name"] != "ModdingSystem"]
    assert [new.node_blob(i) for i in other] == [old.node_blob(i) for i in other]
    assert verdict(tmp_path / "Out").state == HEALTHY
    assert done.state == "fixed" and "modded" in done.text()


def test_only_what_is_set_is_cleared(tmp_path):
    # a save tagged in the metadata alone keeps its node bytes; a node-only save keeps isModded false, untouched
    src = folder(tmp_path, flag=0, tag=True)
    _, new, _ = fixed_save(src, tmp_path / "A", faults=[MODDED_TAG])
    assert new.data == fixer.parse_container((src / "sav.dat").read_bytes()).data
    src = folder(tmp_path, flag=1, tag=False, name="QuickSave-2")
    _, _, meta = fixed_save(src, tmp_path / "B", faults=[MODDED_TAG])
    before = json.loads((src / "metadata.9.json").read_text(encoding="utf-8"))["Data"]["metadata"]
    assert meta["isModded"] is False and {k for k in meta if meta[k] != before.get(k)} <= {"name", "fileSize"}


def test_the_fix_says_the_tag_comes_back_if_the_game_saves_with_mods_installed(tmp_path):
    done = fixer.fix_folder(folder(tmp_path, flag=1, tag=True), dst=tmp_path / "Out", game_running=lambda: False)
    text = done.text()
    assert "comes back" in text and "mods" in text
    assert done.after_fix == ["the modded icon gone"]


def test_a_missing_node_refuses_a_tagged_save_and_leaves_an_untagged_one_alone(tmp_path):
    raw = synth.make_save([b"a" * 90, HEALTHY_CC], names=["inventory", sr.CC_NODE])
    tagged = synth.write_folder(tmp_path / "A", raw, is_modded=True)
    v = verdict(tagged)
    assert v.state == REFUSED and "ModdingSystem" in v.reason
    untagged = synth.write_folder(tmp_path / "B", raw, is_modded=False)
    assert verdict(untagged).state == NOT_APPLICABLE


@pytest.mark.parametrize(
    "node",
    [b"\x03\x00\x00\x00", b"\x03\x00\x00\x00\x01\x00", b"\x03\x00\x00\x00\x02", b"\x03\x00\x00\x00\xff"],
    ids=["4 bytes", "6 bytes", "flag 2", "flag 255"],
)
def test_a_node_that_is_not_five_bytes_with_a_0_or_1_flag_is_refused(tmp_path, node):
    src = synth.write_folder(tmp_path / "A", synth.save_with_cc(HEALTHY_CC, modding=node), is_modded=False)
    v = verdict(src)
    assert v.state == REFUSED and "ModdingSystem" in v.reason


def test_two_nodes_or_a_node_with_children_are_refused(tmp_path):
    two = synth.make_save(
        [b"a" * 90, HEALTHY_CC, synth.modding_node(1, 2), synth.modding_node(0, 3)],
        names=["inventory", sr.CC_NODE, "ModdingSystem", "ModdingSystem"],
    )
    assert verdict(synth.write_folder(tmp_path / "A", two, is_modded=True)).state == REFUSED
    raw = synth.save_with_cc(HEALTHY_CC, modding=1)
    ns = [dict(n) for n in sr.nodes(raw)]
    ns[3]["child"] = 0
    tpos = len(raw) - 8 - len(sr.node_table_bytes(sr.nodes(raw)))
    child = raw[:tpos] + sr.node_table_bytes(ns) + raw[-8:]
    v = verdict(synth.write_folder(tmp_path / "B", child, is_modded=True))
    assert v.state == REFUSED and "child" in v.reason


@pytest.mark.parametrize("tag", ["true", 1, 0, None, [], "yes"], ids=["string", "int 1", "int 0", "null", "list", "word"])
def test_an_isModded_that_is_not_a_bool_is_refused(tmp_path, tag):
    src = folder(tmp_path, flag=1, tag=tag)
    assert verdict(src).state == REFUSED


def test_a_metadata_without_isModded_is_refused(tmp_path):
    src = synth.write_folder(tmp_path / "A", synth.save_with_cc(HEALTHY_CC, modding=1), is_modded=None)
    v = verdict(src)
    assert v.state == REFUSED and "isModded" in v.reason


def test_the_torso_and_the_tag_are_fixed_into_one_save(tmp_path):
    src, both = folder(tmp_path, cc=BROKEN_CC, flag=1, tag=True), [TORSO, MODDED_TAG]
    r = fixer.check_folder(src, faults=both)
    assert r.state == BROKEN and [v.state for v in r.verdicts] == [BROKEN, BROKEN]
    done, new, meta = fixed_save(src, tmp_path / "Out", faults=both)
    assert fixer.check_folder(tmp_path / "Out", faults=both).state == HEALTHY
    assert meta["isModded"] is False and flag_of(new) == synth.modding_node(0)
    assert [t for t, _ in done.rows] == ["first-person torso", "modded tag"]
    assert done.after_fix == ["the torso back", "the modded icon gone"]


def test_a_save_the_torso_fault_refuses_can_still_have_its_tag_cleared_and_keeps_its_torso_bytes(tmp_path):
    src = synth.write_folder(tmp_path / "Male", synth.save_with_cc(synth.male_cc(), modding=1), gender="Male", is_modded=True)
    r = fixer.check_folder(src, faults=[TORSO, MODDED_TAG])
    assert r.state == BROKEN and [v.state for v in r.verdicts] == [NOT_CHECKED, BROKEN]
    _, new, meta = fixed_save(src, tmp_path / "Out", faults=[TORSO, MODDED_TAG])
    old = fixer.parse_container((src / "sav.dat").read_bytes())
    cc = next(n["id"] for n in old.nodes if n["name"] == sr.CC_NODE)
    assert new.node_blob(cc) == old.node_blob(cc)
    assert meta["isModded"] is False and flag_of(new) == synth.modding_node(0)


def test_the_torso_fault_alone_leaves_a_tagged_save_tagged(tmp_path):
    src = folder(tmp_path, cc=BROKEN_CC, flag=1, tag=True)
    _, new, meta = fixed_save(src, tmp_path / "Out", faults=[TORSO])
    assert meta["isModded"] is True and flag_of(new) == synth.modding_node(1)


def test_a_healthy_untagged_save_is_healthy_and_nothing_to_fix(tmp_path, capsys, monkeypatch):
    monkeypatch.setattr(fixer, "is_game_running", lambda: False)
    src = folder(tmp_path)
    assert fixer.check_folder(src).state == HEALTHY
    assert cli.main(["fix", str(src)]) == 3


def test_a_tag_in_a_save_only_the_tag_fault_can_fix_is_fixed_from_the_command_line(tmp_path, capsys, monkeypatch):
    monkeypatch.setattr(fixer, "is_game_running", lambda: False)
    src = folder(tmp_path, flag=1, tag=True)
    assert cli.main(["check", str(tmp_path)]) == 0
    assert "  modded tag: broken (" in capsys.readouterr().out
    assert cli.main(["fix", str(src)]) == 0
    out = capsys.readouterr().out
    assert "  modded tag: fixed, " in out and "  first-person torso: healthy (" in out
    assert struct.unpack("<I", synth.modding_node(1)[:4])[0] == 3  # the helper's index matches the node's place


def test_the_guided_run_introduces_both_faults(tmp_path, capsys, monkeypatch):
    monkeypatch.setattr(fixer, "default_saves_folder", lambda: tmp_path / "none")
    cli.main([], ask=lambda prompt="": "")
    out = capsys.readouterr().out
    assert f"(today: {cli._blurbs()})" in out
    assert "V's invisible first-person torso" in out and "the modded tag" in out
