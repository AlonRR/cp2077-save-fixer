"""The write-and-read-back check: fixer.verify_folders(source, fixed) re-reads what a fix wrote from disk and compares it with
the source; fix_folder runs it on its output and removes the output when it fails.

These checks prove the tool's writer agrees with its own reader. They cannot prove the game accepts the save."""

import json

import pytest
import synth

from cp2077_save_fixer import fixer
from cp2077_save_fixer import save_reader as sr
from cp2077_save_fixer.faults.base import Refused

BROKEN_CC = synth.female_cc(("underpants",))


def source(tmp_path):
    """A save with three faults at once: torso, the modded tag (flag and metadata) and an out-of-list weather state."""
    return synth.write_folder(tmp_path / "QuickSave-1", synth.save_with_cc(BROKEN_CC, modding=1, weather=44), is_modded=True)


def fixed(tmp_path):
    src = source(tmp_path)
    fixer.fix_folder(src, dst=tmp_path / "Out", game_running=lambda: False)
    return src, tmp_path / "Out"


def test_a_good_pair_verifies_and_names_what_changed(tmp_path):
    src, out = fixed(tmp_path)
    v = fixer.verify_folders(src, out)
    assert set(v.changed_nodes) >= {sr.CC_NODE, "ModdingSystem", "WeatherWorldState"}
    assert "inventory" not in v.changed_nodes and "quests" not in v.changed_nodes
    assert v.changed_meta == ["isModded"]


def test_a_wrong_filesize_in_the_metadata_is_refused(tmp_path):
    src, out = fixed(tmp_path)
    mf = next(out.glob("metadata.*.json"))
    doc = json.loads(mf.read_text(encoding="utf-8"))
    doc["Data"]["metadata"]["fileSize"] += 1
    mf.write_text(json.dumps(doc), encoding="utf-8")
    with pytest.raises(Refused, match="fileSize"):
        fixer.verify_folders(src, out)


def test_a_wrong_name_in_the_metadata_is_refused(tmp_path):
    src, out = fixed(tmp_path)
    mf = next(out.glob("metadata.*.json"))
    doc = json.loads(mf.read_text(encoding="utf-8"))
    doc["Data"]["metadata"]["name"] = "Other"
    mf.write_text(json.dumps(doc), encoding="utf-8")
    with pytest.raises(Refused, match="name"):
        fixer.verify_folders(src, out)


def test_an_unintended_node_change_is_refused_when_the_edits_are_known(tmp_path):
    src, out = fixed(tmp_path)
    raw = (out / "sav.dat").read_bytes()
    inv = next(n["id"] for n in sr.nodes(raw) if n["name"] == "inventory")
    (out / "sav.dat").write_bytes(sr.rebuild(raw, inv, b"b" * 90))
    mf = next(out.glob("metadata.*.json"))
    doc = json.loads(mf.read_text(encoding="utf-8"))
    doc["Data"]["metadata"]["fileSize"] = (out / "sav.dat").stat().st_size
    mf.write_text(json.dumps(doc), encoding="utf-8")
    old = fixer.read_save((src / "sav.dat").read_bytes())
    edits = {old.cc_index: sr.restore_fpp_torso(old.cc_blob)}
    with pytest.raises(Refused, match="inventory"):
        fixer.verify_folders(src, out, node_edits=edits, meta_edits={"isModded": False})


def test_a_save_that_does_not_parse_is_refused(tmp_path):
    src, out = fixed(tmp_path)
    (out / "sav.dat").write_bytes(b"VASC" + b"\x00" * 40)
    with pytest.raises(Refused):
        fixer.verify_folders(src, out)


def test_a_missing_sav_dat_is_refused(tmp_path):
    src, out = fixed(tmp_path)
    (out / "sav.dat").unlink()
    with pytest.raises(Refused, match="sav.dat"):
        fixer.verify_folders(src, out)


def test_fix_folder_removes_its_output_when_the_read_back_fails(tmp_path, monkeypatch):
    src = source(tmp_path)
    before = {p.name: p.read_bytes() for p in src.iterdir()}

    def bad(*a, **k):
        raise Refused("read-back mismatch")

    monkeypatch.setattr(fixer, "verify_folders", bad)
    with pytest.raises(Refused, match="read-back mismatch"):
        fixer.fix_folder(src, dst=tmp_path / "Out", game_running=lambda: False)
    assert sorted(p.name for p in tmp_path.iterdir()) == ["QuickSave-1"]  # no Out, no .Out.partial
    assert {p.name: p.read_bytes() for p in src.iterdir()} == before


def test_fix_folder_runs_the_read_back_on_a_folder_that_exists_on_disk(tmp_path, monkeypatch):
    seen = {}
    real = fixer.verify_folders

    def spy(s, f, **k):
        seen["files"] = sorted(p.name for p in f.iterdir())
        seen["size"] = (f / "sav.dat").stat().st_size
        return real(s, f, **k)

    monkeypatch.setattr(fixer, "verify_folders", spy)
    fixer.fix_folder(source(tmp_path), dst=tmp_path / "Out", game_running=lambda: False)
    assert "sav.dat" in seen["files"] and any(f.startswith("metadata.") for f in seen["files"])
