"""The lists in known.py: each entry holds to the same rules, and the code around them is generic, shown by a game
version and a body declared here alone, which work end to end without touching known.py."""

import re

import pytest
import synth

from cp2077_save_fixer import fixer, known
from cp2077_save_fixer import save_reader as sr

FIXABLE = [b for b in known.BODIES if not b.refuse]


def test_game_versions_and_body_names_are_unique():
    versions = [g.save_version for g in known.GAMES]
    names = [b.name for b in known.BODIES]
    assert len(set(versions)) == len(versions) and len(set(names)) == len(names)
    assert len({b.gender for b in known.BODIES}) == len(known.BODIES)


def test_a_game_refuses_only_faults_that_exist_and_says_why():
    from cp2077_save_fixer.faults import FAULTS

    for g in known.GAMES:
        for fault, why in g.refuse.items():
            assert fault in {f.name for f in FAULTS} and why.strip()


@pytest.mark.parametrize("body", known.BODIES, ids=lambda b: b.name)
def test_each_body_either_refuses_with_a_reason_or_declares_its_whole_torso(body):
    re.compile(body.marks)
    if body.refuse:
        assert body.refuse.strip()
        return
    assert len(body.tpp_torso) == 2 and len(body.fpp_torso) == 2 and len(body.underpants) == 2
    re.compile(body.extras)
    for p in body.tpp_torso + body.fpp_torso:
        assert re.search(body.marks, p.app), f"{p.app} does not carry {body.name}'s mark"
        assert len(bytes.fromhex(p.flags)) == 8 and 0 <= p.hash < 2**64
    opts = [p.option for p in body.tpp_torso + body.fpp_torso]
    assert len(set(opts)) == 4 and body.underpants[1] not in opts


@pytest.mark.parametrize("app", ["t0_000_pma_base__01_ca_pale", "scars_pma_001__01_ca_pale", "male_001"])
def test_each_kind_of_male_appearance_marks_a_male_body(app):
    # real male saves hold all three kinds; one alone, in a female save, refuses it as male
    assert known.MALE.refuse and re.search(known.MALE.marks, app)
    f = synth.female()
    odd = synth.entry(0x1234, app, "body_scars_01", "0000000000000000")
    blob = synth.cc_node([odd, f["underpants"]], [f["body_color"], f["body_color_censored"], f["underpants"]])
    with pytest.raises(fixer.Refused, match="male V"):
        fixer.diagnose(blob)


@pytest.mark.parametrize("body", FIXABLE, ids=lambda b: b.name)
def test_no_other_body_claims_a_fixable_bodys_torso(body):
    for other in known.BODIES:
        if other is not body:
            assert not any(re.search(other.marks, p.app) for p in body.tpp_torso + body.fpp_torso), other.name


# --- a game version and a body declared only here ---

TEST_GAME = known.Game(999, "9.9-test")
TEST_BODY = known.Body(
    name="testbody",
    gender="Testbody",
    marks=r"_tst_",
    tpp_torso=(
        known.Part("body_color", 0x1111, "t0_000_tst_base__", "0100000001000000"),
        known.Part("body_color_censored", 0x2222, "t0_000_tst_base__", "0100000000000000"),
    ),
    fpp_torso=(
        known.Part("fpp_body_color", 0x3333, "t0_000_tst_fpp__", "0100000001000000"),
        known.Part("fpp_body_color_censored", 0x4444, "t0_000_tst_fpp__", "0100000000000000"),
    ),
    underpants=("test_001", "underpants"),
    extras=r"body_freckles_\d+",
)


def test_body_cc(fpp_options, tone="07_test_tone"):
    e = {p.option: synth.entry(p.hash, p.app + tone, p.option, p.flags) for p in TEST_BODY.tpp_torso + TEST_BODY.fpp_torso}
    e["underpants"] = synth.entry(0x5555, "test_001", "underpants", "0100000000000000")
    e["body_freckles_02"] = synth.entry(0x6666, "w__" + tone, "body_freckles_02", "0000000000000000")
    return synth.cc_node([e[o] for o in fpp_options], [e["body_color"], e["body_color_censored"], e["underpants"]])


test_body_cc.__test__ = False  # a builder, not a test


@pytest.fixture
def registered(monkeypatch):
    monkeypatch.setattr(known, "GAMES", [*known.GAMES, TEST_GAME])
    monkeypatch.setattr(known, "BODIES", [*known.BODIES, TEST_BODY])


def fix_end_to_end(tmp_path, blob, gender, save_version):
    raw = synth.save_with_cc(blob, save_version=save_version)
    src = synth.write_folder(tmp_path / "QuickSave-1", raw, gender=gender, save_version=save_version)
    assert fixer.check_folder(src).state == "broken"
    report = fixer.fix_folder(src, game_running=lambda: False)
    assert fixer.check_folder(report.destination).state == "healthy"
    return fixer.read_save((report.destination / "sav.dat").read_bytes()).cc_blob


@pytest.mark.parametrize(
    "shape", [("underpants",), ("body_freckles_02", "underpants"), ("body_color", "body_color_censored", "underpants")]
)
def test_a_body_declared_only_here_is_diagnosed_and_fixed_end_to_end(registered, tmp_path, shape):
    fixed = fix_end_to_end(tmp_path, test_body_cc(shape), "Testbody", 277)
    fpp = next(s for s in sr.cc_blocks(fixed)[2] if s["name"] == "FPP_Body")
    kept = [o for o in shape if o not in ("body_color", "body_color_censored")]
    assert [e[2] for e in fpp["entries"]] == ["fpp_body_color", "fpp_body_color_censored", *kept]
    assert [e[1] for e in fpp["entries"][:2]] == ["t0_000_tst_fpp__07_test_tone"] * 2
    assert [e[0] for e in fpp["entries"][:2]] == [0x3333, 0x4444]


def test_a_game_version_declared_only_here_is_read_and_fixed_end_to_end(registered, tmp_path):
    fix_end_to_end(tmp_path, synth.female_cc(("underpants",)), "Female", 999)


def test_without_the_declaration_that_version_and_body_are_refused(tmp_path):
    with pytest.raises(fixer.Refused, match="9.9-test|999"):
        fixer.read_save(synth.save_with_cc(synth.female_cc(("underpants",)), save_version=999))
    with pytest.raises(fixer.Refused, match="one body"):
        fixer.diagnose(test_body_cc(("underpants",)))


def test_metadata_naming_another_known_body_than_the_entries_is_refused(registered, tmp_path):
    src = synth.write_folder(tmp_path / "QuickSave-1", synth.save_with_cc(synth.female_cc(("underpants",))), gender="Testbody")
    with pytest.raises(fixer.Refused, match="female body"):
        fixer.fix_folder(src, game_running=lambda: False)


def test_entries_of_two_fixable_bodies_in_one_save_are_refused(registered):
    blob = test_body_cc(("underpants",))
    with pytest.raises(fixer.Refused, match="one body"):
        fixer.diagnose(blob.replace(b"t0_000_tst_base__07_test_tone", b"t0_000_pwa_base__07_test_tone", 1))
