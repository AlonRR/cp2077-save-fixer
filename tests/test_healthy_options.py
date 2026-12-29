"""FPP_Body options seen only beside a whole first-person torso: such a save is healthy, and a broken one holding them is
still refused, because how the fault changes them was never measured (GitHub issue 1, 20 Dec 2026)."""

import pytest
import synth

from cp2077_save_fixer.faults import torso

NIPPLE = synth.entry(0x745895ECD3D7E6C6, "female_i0_002_fpp__nipple__" + synth.TONE, "fpp_nipples_03", "0100000001000000")


def cc(*before):
    e = synth.female()
    fpp = [*(e[o] for o in before), NIPPLE, e["underpants"]]
    return synth.cc_node(fpp, [e["body_color"], e["body_color_censored"], e["underpants"]])


def test_the_option_beside_a_whole_first_person_torso_is_healthy():
    d = torso.diagnose(cc("fpp_body_color", "fpp_body_color_censored"))
    assert d.state == "healthy" and "fpp_nipples_03" in d.fpp


@pytest.mark.parametrize("before", [(), ("body_color", "body_color_censored"), ("fpp_body_color",)])
def test_the_option_without_one_is_still_refused(before):
    with pytest.raises(torso.Refused, match="fpp_nipples_03"):
        torso.diagnose(cc(*before))


def test_an_option_never_seen_is_refused_beside_a_whole_torso():
    e = synth.female()
    odd = synth.entry(1, "x", "fpp_other_01", "0100000001000000")
    fpp = [e["fpp_body_color"], e["fpp_body_color_censored"], odd, e["underpants"]]
    with pytest.raises(torso.Refused, match="fpp_other_01"):
        torso.diagnose(synth.cc_node(fpp, [e["body_color"], e["body_color_censored"], e["underpants"]]))



# --- fpp_nipples_02: measured beside a missing torso (GitHub issue 3, 29 Dec 2026), so it is kept like a tattoo ---

NIPPLE_02 = synth.entry(0x745895ECD3D7E6C6, "female_i0_001_fpp__nipple__" + synth.TONE, "fpp_nipples_02", "0100000001000000")


def cc_02(*before):
    e = synth.female()
    fpp = [*(e[o] for o in before), NIPPLE_02, e["underpants"]]
    return synth.cc_node(fpp, [e["body_color"], e["body_color_censored"], e["body_tattoo_06"], e["underpants"]])


def test_a_save_left_with_only_the_option_is_broken_and_fixed():
    blob = cc_02()
    assert torso.diagnose(blob).state == "broken"
    fixed = torso.fix_blob(blob)
    assert torso.diagnose(fixed).fpp == ["fpp_body_color", "fpp_body_color_censored", "fpp_nipples_02", "underpants"]
    assert fixed == cc_02("fpp_body_color", "fpp_body_color_censored")


def test_option_02_beside_a_whole_first_person_torso_is_healthy():
    assert torso.diagnose(cc_02("fpp_body_color", "fpp_body_color_censored")).state == "healthy"
