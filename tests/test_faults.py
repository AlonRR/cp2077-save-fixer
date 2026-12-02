"""The fault registry: every listed fault meets one contract, and a fault declared only here works end to end, so the
generic code (check, fix, the verification of the written save) really names no fault."""

import copy
import json

import pytest
import synth

from cp2077_save_fixer import cli, fixer
from cp2077_save_fixer import save_reader as sr
from cp2077_save_fixer.faults import FAULTS
from cp2077_save_fixer.faults.base import BROKEN, HEALTHY, NOT_APPLICABLE, NOT_CHECKED, REFUSED, Edit, Fault, Verdict
from cp2077_save_fixer.faults.torso import TORSO

STATES = {HEALTHY, BROKEN, REFUSED, NOT_APPLICABLE, NOT_CHECKED}


def saves(tmp_path):
    """One folder of each kind of synthetic save, by name."""
    healthy = ("fpp_body_color", "fpp_body_color_censored", "underpants")
    return {
        "broken": synth.write_folder(tmp_path / "broken", synth.save_with_cc(synth.female_cc(("underpants",)))),
        "healthy": synth.write_folder(tmp_path / "healthy", synth.save_with_cc(synth.female_cc(healthy))),
        "male": synth.write_folder(tmp_path / "male", synth.save_with_cc(synth.male_cc()), gender="Male"),
    }


@pytest.mark.parametrize("fault", FAULTS, ids=lambda f: f.name)
def test_every_listed_fault_meets_the_contract(fault, tmp_path):
    assert isinstance(fault, Fault)
    assert fault.name and fault.title and fault.blurb and fault.after_fix
    assert callable(fault.diagnose) and callable(fault.fix)
    for name, folder in saves(tmp_path).items():
        _, _, doc, save = fixer._load(folder)
        v = fault.diagnose(save, doc["Data"]["metadata"])
        assert isinstance(v, Verdict) and v.fault == fault.name, name
        assert v.state in STATES and v.reason, name
        if v.state == BROKEN:
            e = fault.fix(save, doc["Data"]["metadata"], v)
            assert isinstance(e, Edit) and e.line
            assert set(e.meta) <= set(fault.meta_keys)


def test_the_names_are_unique():
    assert len({f.name for f in FAULTS}) == len(FAULTS)
    assert len({f.title for f in FAULTS}) == len(FAULTS)


# a fault declared in this file alone: the "quests" node must not start with b"c"; the fix makes it start with b"d"
def _marker_diagnose(save, meta):
    n = next((n for n in save.nodes if n["name"] == "quests"), None)
    if n is None:
        return Verdict("marker", NOT_APPLICABLE, "no quests node")
    return Verdict("marker", BROKEN if save.node_blob(n["id"])[:1] == b"c" else HEALTHY, "quests starts with c", n["id"])


def _marker_fix(save, meta, verdict):
    return Edit(nodes={verdict.detail: b"d" + save.node_blob(verdict.detail)[1:]}, line="quests now starts with d")


MARKER = Fault("marker", "test marker", "a test marker", "the marker", _marker_diagnose, _marker_fix)


def both(tmp_path):
    return synth.write_folder(tmp_path / "QuickSave-1", synth.save_with_cc(synth.female_cc(("underpants",))))


def test_a_fault_declared_in_a_test_is_checked_and_fixed_beside_the_torso(tmp_path):
    src = both(tmp_path)
    r = fixer.check_folder(src, faults=[TORSO, MARKER])
    assert r.state == BROKEN and [v.state for v in r.verdicts] == [BROKEN, BROKEN]
    done = fixer.fix_folder(src, game_running=lambda: False, faults=[TORSO, MARKER])
    assert "quests now starts with d" in done.text() and "first-person torso entries added" in done.text()
    assert done.after_fix == ["the torso back", "the marker"]
    after = fixer.check_folder(done.destination, faults=[TORSO, MARKER])
    assert after.state == HEALTHY
    s = fixer.read_save((done.destination / "sav.dat").read_bytes())
    assert s.node_blob(next(n["id"] for n in s.nodes if n["name"] == "quests"))[:1] == b"d"
    assert fixer.check_folder(src, faults=[TORSO, MARKER]).state == BROKEN  # the source is untouched


def test_the_test_fault_alone_fixes_only_what_it_names(tmp_path):
    src = both(tmp_path)
    done = fixer.fix_folder(src, game_running=lambda: False, faults=[MARKER])
    s_old, s_new = fixer.read_save((src / "sav.dat").read_bytes()), fixer.read_save((done.destination / "sav.dat").read_bytes())
    assert s_new.cc_blob == s_old.cc_blob  # the torso was not touched, though broken: its fault was not in the list


def test_every_fault_fixable_is_one_save_two_edits_checked(tmp_path):
    # the written save is checked node by node: a change to a node no fault edited is caught
    src = both(tmp_path)
    save = fixer._load(src)[3]
    cc_fixed = TORSO.fix(save, {"bodyGender": "Female"}, TORSO.diagnose(save, {"bodyGender": "Female"})).nodes
    q = next(n["id"] for n in save.nodes if n["name"] == "quests")
    edits = {**cc_fixed, q: b"d" * 130}
    raw = save.raw
    new = fixer._rebuild(raw, edits)
    fixer.verify_rebuilt(raw, new, edits)
    s2 = fixer.parse_container(new)
    bad = bytearray(s2.data)
    bad[5] ^= 0xFF  # inside "inventory", which no fault edits
    with pytest.raises(fixer.Refused, match="inventory"):
        fixer.verify_data(save, s2.nodes, bytes(bad), edits)
    with pytest.raises(fixer.Refused):
        fixer.verify_rebuilt(raw, new, {**edits, q: b"e" * 130})  # a node that is not the edited bytes


def test_two_faults_may_not_edit_the_same_node(tmp_path):
    clash = Fault(
        "clash", "clash", "a clash", "nothing", lambda s, m: Verdict("clash", BROKEN, "x"), lambda s, m, v: Edit(nodes={1: b""})
    )
    other = Fault(
        "other", "other", "another", "nothing", lambda s, m: Verdict("other", BROKEN, "y"), lambda s, m, v: Edit(nodes={1: b""})
    )
    with pytest.raises(fixer.Refused, match="same"):
        fixer.fix_folder(both(tmp_path), game_running=lambda: False, faults=[clash, other])


def test_the_command_line_names_the_faults_from_the_list(monkeypatch):
    monkeypatch.setattr(cli, "FAULTS", [TORSO, MARKER])
    assert cli._blurbs() == "V's invisible first-person torso and a test marker"


# --- per-fault verdicts ---


def male_folder(tmp_path):
    return synth.write_folder(tmp_path / "QuickSave-2", synth.save_with_cc(synth.male_cc()), gender="Male")


def quests_first_byte(folder):
    s = fixer.parse_container((folder / "sav.dat").read_bytes())
    return s.node_blob(next(n["id"] for n in s.nodes if n["name"] == "quests"))[:1]


def test_a_male_body_leaves_only_the_torso_fault_not_checked(tmp_path):
    src = male_folder(tmp_path)
    r = fixer.check_folder(src, faults=[TORSO, MARKER])
    assert r.state == BROKEN  # the marker is fixable, whatever the torso fault says
    assert [(v.fault, v.state) for v in r.verdicts] == [("torso", NOT_CHECKED), ("marker", BROKEN)]
    done = fixer.fix_folder(src, game_running=lambda: False, faults=[TORSO, MARKER])
    old, new = (
        fixer.parse_container((src / "sav.dat").read_bytes()),
        fixer.parse_container((done.destination / "sav.dat").read_bytes()),
    )
    cc = next(n["id"] for n in old.nodes if n["name"] == "CharacetrCustomization_Appearances")
    assert new.node_blob(cc) == old.node_blob(cc)  # the male torso groups are byte for byte as they were
    assert quests_first_byte(done.destination) == b"d"


def test_a_save_every_fault_leaves_unchecked_or_finds_healthy_has_nothing_to_fix_and_nothing_is_written(tmp_path):
    src = male_folder(tmp_path)
    assert fixer.check_folder(src, faults=[TORSO]).state == NOT_CHECKED
    healthy_marker = Fault("marker", "test marker", "m", "m", lambda s, m: Verdict("marker", HEALTHY, "fine"), _marker_fix)
    assert fixer.check_folder(src, faults=[TORSO, healthy_marker]).state == HEALTHY
    with pytest.raises(fixer.Refused, match="^nothing to fix: first-person torso: .*male"):
        fixer.fix_folder(src, game_running=lambda: False, faults=[TORSO, healthy_marker])
    assert [p.name for p in tmp_path.iterdir()] == ["QuickSave-2"]


def test_a_save_that_is_refused_as_a_whole_has_no_fault_lines(tmp_path):
    src = synth.write_folder(tmp_path / "QuickSave-1", b"PNG" + b"\x00" * 100)
    r = fixer.check_folder(src, faults=[TORSO, MARKER])
    assert r.state == REFUSED and r.verdicts == []
    assert r.text().count("\n") == 0 and "refused:" in r.text()


def test_the_check_prints_each_faults_verdict_under_the_save(tmp_path, capsys, monkeypatch):
    monkeypatch.setattr(fixer, "FAULTS", [TORSO, MARKER])
    both(tmp_path)
    assert cli.main(["check", str(tmp_path)]) == 0
    out = capsys.readouterr().out.splitlines()
    assert out[0] == "QuickSave-1: broken; fixable"
    assert out[1] == "  first-person torso: broken (lacks the first-person torso)"
    assert out[2] == "  test marker: broken (quests starts with c)"
    assert "1 saves: 1 broken, 0 healthy, 0 refused" in "\n".join(out)


def test_the_fix_names_what_each_fault_did_and_what_to_look_for(tmp_path, capsys, monkeypatch):
    monkeypatch.setattr(fixer, "FAULTS", [TORSO, MARKER])
    monkeypatch.setattr(fixer, "is_game_running", lambda: False)
    monkeypatch.setattr(cli, "FAULTS", [TORSO, MARKER])
    src = male_folder(tmp_path)
    assert cli.main(["fix", str(src)]) == 0
    out = capsys.readouterr().out.splitlines()
    assert out[0] == "QuickSave-2: fixed into ManualSave-0. QuickSave-2 is unchanged."
    assert out[1].startswith("  first-person torso: not checked (") and "male" in out[1]
    assert out[2] == "  test marker: fixed, quests now starts with d"
    assert "until you have seen the marker." in out[3]


def test_the_guided_list_numbers_a_save_and_indents_its_fault_lines(tmp_path, capsys, monkeypatch):
    monkeypatch.setattr(fixer, "FAULTS", [TORSO, MARKER])
    monkeypatch.setattr(fixer, "default_saves_folder", lambda: tmp_path)
    both(tmp_path)
    cli.main([], ask=lambda prompt="": "")
    out = capsys.readouterr().out
    assert "  1) QuickSave-1: broken; fixable\n       first-person torso: broken" in out


# a fault that changes a metadata key, declared in this file alone
def _flag_fix(save, meta, verdict):
    return Edit(meta={"flag": True}, line="set the flag")


def flag_fault(name, keys):
    return Fault(
        name, "test " + name, "a flag", "the flag", lambda s, m: Verdict(name, BROKEN, "no flag"), _flag_fix, meta_keys=keys
    )


FLAG = flag_fault("flag", ("flag",))


def test_a_fault_may_change_the_metadata_keys_it_declares_and_nothing_else_changes(tmp_path):
    src = both(tmp_path)
    before = json.loads((src / "metadata.9.json").read_text(encoding="utf-8"))
    done = fixer.fix_folder(src, game_running=lambda: False, faults=[FLAG])
    after = json.loads((done.destination / "metadata.9.json").read_text(encoding="utf-8"))
    m_before, m_after = before["Data"]["metadata"], after["Data"]["metadata"]
    changed = {k for k in m_before.keys() | m_after.keys() if m_before.get(k) != m_after.get(k)}
    assert {"flag", "name"} <= changed <= {"flag", "name", "fileSize"}  # the size only when the nodes changed
    assert m_after["flag"] is True
    assert {k: v for k, v in before.items() if k != "Data"} == {k: v for k, v in after.items() if k != "Data"}


def test_a_fault_that_changes_a_metadata_key_it_did_not_declare_is_refused(tmp_path):
    sneaky = flag_fault("sneak", ())
    with pytest.raises(fixer.Refused, match="flag"):
        fixer.fix_folder(both(tmp_path), game_running=lambda: False, faults=[sneaky])
    assert [p.name for p in tmp_path.iterdir()] == ["QuickSave-1"]


@pytest.mark.parametrize(
    "tamper",
    [
        lambda m: m.update(isModded=True),  # a key no fault changed
        lambda m: m.pop("flag"),  # the fault's own key missing
        lambda m: m.update(flag=False),  # the fault's own key with another value
        lambda m: m.update(name="QuickSave-1"),  # the name left as the source's
        lambda m: m.update(fileSize=1),
        lambda m: m.update(extra=1),  # a key added
    ],
    ids=["other key", "key missing", "wrong value", "name", "size", "added key"],
)
def test_the_metadata_of_a_written_save_is_checked_against_the_original(tamper):
    old = {"name": "QuickSave-1", "fileSize": 10, "isModded": False}
    new = {**old, "flag": True, "name": "ManualSave-0", "fileSize": 11}
    fixer.verify_metadata(old, new, {"flag": True}, "ManualSave-0", 11)  # the honest result passes
    tamper(new)
    with pytest.raises(fixer.Refused):
        fixer.verify_metadata(old, new, {"flag": True}, "ManualSave-0", 11)


def test_a_changed_byte_outside_every_node_is_caught(tmp_path):
    # data that no node covers is still compared, as a whole
    a, c = b"a" * 90, b"c" * 130
    raw = synth.make_save(
        [a, b"GAPGAPGAP", synth.female_cc(("underpants",)), c], names=["inventory", "gap", sr.CC_NODE, "quests"]
    )
    ns = [dict(n) for n in sr.nodes(raw)]
    tpos = len(raw) - 8 - len(sr.node_table_bytes(ns))
    keep = [n for n in ns if n["name"] != "gap"]
    for k, n in enumerate(keep):
        n["id"], n["next"] = k, k + 1 if k + 1 < len(keep) else -1
    raw = raw[:tpos] + sr.node_table_bytes(keep) + raw[-8:]
    old = fixer.parse_container(raw)
    cc = locate_cc(old)
    edits = {cc: TORSO.fix(old, {"bodyGender": "Female"}, TORSO.diagnose(old, {"bodyGender": "Female"})).nodes[cc]}
    new = fixer._rebuild(raw, edits)
    fixer.verify_rebuilt(raw, new, edits)
    s2 = fixer.parse_container(new)
    bad = bytearray(s2.data)
    bad[90 + 3] ^= 0xFF  # inside the gap
    with pytest.raises(fixer.Refused, match="only the edited nodes"):
        fixer.verify_data(old, s2.nodes, bytes(bad), edits)


def locate_cc(save):
    return next(n["id"] for n in save.nodes if n["name"] == sr.CC_NODE)


@pytest.mark.parametrize("what", ["a key in the metadata", "a key beside the metadata"])
def test_the_metadata_file_as_written_is_checked_after_writing_it(tmp_path, monkeypatch, what):
    real = json.dump

    def tampered(doc, fh, **kw):
        doc = copy.deepcopy(doc)
        if what == "a key in the metadata":
            doc["Data"]["metadata"]["playTime"] = 12345
        else:
            doc["Extra"] = 1
        real(doc, fh, **kw)

    monkeypatch.setattr(fixer.json, "dump", tampered)
    src = both(tmp_path)
    with pytest.raises(fixer.Refused, match="metadata"):
        fixer.fix_folder(src, game_running=lambda: False, faults=[TORSO])
    assert [p.name for p in tmp_path.iterdir()] == ["QuickSave-1"]
