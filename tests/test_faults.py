"""The fault registry: every listed fault meets one contract, and a fault declared only here works end to end, so the
generic code (check, fix, the verification of the written save) really names no fault."""

import pytest
import synth

from cp2077_save_fixer import cli, fixer
from cp2077_save_fixer.faults import FAULTS
from cp2077_save_fixer.faults.base import BROKEN, HEALTHY, NOT_APPLICABLE, REFUSED, Edit, Fault, Verdict
from cp2077_save_fixer.faults.torso import TORSO

STATES = {HEALTHY, BROKEN, REFUSED, NOT_APPLICABLE}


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
