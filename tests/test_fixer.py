"""The fixer on strangers' saves: it fixes the shapes it knows, refuses every other one by name, and never writes in place."""

import json
import struct

import pytest
import synth

from cp2077_save_fixer import fixer
from cp2077_save_fixer import save_reader as sr

BROKEN_SHAPES = {
    # FPP_Body as measured in broken female saves (28 Nov 2026)
    "only underpants": ("underpants",),
    "scars and underpants": ("body_scars_02", "underpants"),
    "a copy of TPP_Body": ("body_color", "body_color_censored", "body_tattoo_06", "body_scars_02", "underpants"),
}
FULL_TPP = ("body_color", "body_color_censored", "body_tattoo_06", "body_scars_02", "underpants")


def fpp_options(blob):
    return [e[2] for s in sr.cc_blocks(blob)[2] if s["name"] == "FPP_Body" for e in s["entries"]]


@pytest.mark.parametrize("shape", BROKEN_SHAPES)
def test_each_known_broken_shape_is_diagnosed_and_fixed_to_the_first_person_pair_plus_the_rest(shape):
    blob = synth.female_cc(BROKEN_SHAPES[shape], FULL_TPP)
    d = fixer.diagnose(blob)
    assert d.state == "broken"
    fixed = fixer.fix_blob(blob)
    kept = [o for o in BROKEN_SHAPES[shape] if o not in ("body_color", "body_color_censored")]
    assert fpp_options(fixed) == ["fpp_body_color", "fpp_body_color_censored", *kept]
    assert fixer.diagnose(fixed).state == "healthy"
    assert fixed.endswith(b"TAIL")


def test_a_healthy_female_save_is_healthy_and_fix_blob_refuses_it():
    blob = synth.female_cc(("fpp_body_color", "fpp_body_color_censored", "underpants"))
    assert fixer.diagnose(blob).state == "healthy"
    with pytest.raises(fixer.Refused, match="nothing to fix"):
        fixer.fix_blob(blob)


def test_a_healthy_male_save_is_refused_and_never_rewritten():
    # a working male V stores body_color and body_color_censored in FPP_Body, the very shape a broken female save has
    with pytest.raises(fixer.Refused, match="male"):
        fixer.diagnose(synth.male_cc())


def test_the_doubled_shape_that_crashed_the_game_is_refused():
    blob = synth.female_cc(("fpp_body_color", "fpp_body_color_censored", "body_color", "body_color_censored", "underpants"))
    with pytest.raises(fixer.Refused, match="both"):
        fixer.diagnose(blob)


def test_only_half_the_first_person_pair_is_refused():
    with pytest.raises(fixer.Refused, match="pair"):
        fixer.diagnose(synth.female_cc(("fpp_body_color", "underpants")))


def test_an_unknown_option_in_fpp_body_is_refused():
    f = synth.female()
    odd = synth.entry(0x1234, "some_mod_mesh", "gymfiend_torso", "0100000000000000")
    blob = synth.cc_node([odd, f["underpants"]], [f["body_color"], f["body_color_censored"], f["underpants"]])
    with pytest.raises(fixer.Refused, match="gymfiend_torso"):
        fixer.diagnose(blob)


def test_a_third_person_torso_in_another_tone_than_tpp_body_is_refused():
    blob = synth.female_cc(("body_color", "body_color_censored", "underpants"), fpp_tone="04_ca_almond_00_umber")
    with pytest.raises(fixer.Refused, match="tone"):
        fixer.diagnose(blob)


def test_a_missing_tpp_body_is_refused_by_name():
    f = synth.female()
    blob = synth.cc_node([f["underpants"]], [])
    blob = blob.replace(sr.write_name("TPP_Body"), sr.write_name("XPP_Body"))
    with pytest.raises(fixer.Refused, match="TPP_Body"):
        fixer.diagnose(blob)


def test_an_unparseable_customization_node_is_refused_not_crashed():
    with pytest.raises(fixer.Refused):
        fixer.diagnose(b"\x00" * 15 + b"\xff\xff\xff\x7f")


# --- the container ---


def broken_raw(**kw):
    return synth.save_with_cc(synth.female_cc(("underpants",)), **kw)


def test_a_known_container_is_read():
    raw = broken_raw()
    save = fixer.read_save(raw)
    assert save.cc_blob == synth.female_cc(("underpants",))


@pytest.mark.parametrize("version", [269, 278])
def test_an_unknown_save_version_is_refused(version):
    with pytest.raises(fixer.Refused, match=str(version)):
        fixer.read_save(broken_raw(save_version=version))


def test_a_file_that_is_not_a_save_is_refused():
    with pytest.raises(fixer.Refused, match="VASC"):
        fixer.read_save(b"PNG" + b"\x00" * 100)


def test_a_gap_between_chunks_is_refused():
    raw = bytearray(broken_raw())
    count = struct.unpack_from("<I", raw, 29)[0]
    assert count > 2
    off, csize, dsize = struct.unpack_from("<III", raw, 33 + 12)
    struct.pack_into("<III", raw, 33 + 12, off + 1, csize, dsize)
    with pytest.raises(fixer.Refused, match="chunk"):
        fixer.read_save(bytes(raw))


def test_a_save_without_the_customization_node_is_refused_by_name():
    raw = synth.make_save([b"a" * 90, b"b" * 50])
    with pytest.raises(fixer.Refused, match=sr.CC_NODE):
        fixer.read_save(raw)


def test_a_save_with_two_customization_nodes_is_refused():
    blob = synth.female_cc(("underpants",))
    raw = synth.make_save([blob, blob], names=[sr.CC_NODE, sr.CC_NODE])
    with pytest.raises(fixer.Refused, match="2"):
        fixer.read_save(raw)


def test_the_check_of_a_written_save_catches_a_changed_byte_in_another_node():
    raw = broken_raw()
    save = fixer.read_save(raw)
    fixed = fixer.fix_blob(save.cc_blob)
    new = sr.rebuild(raw, save.cc_index, fixed)
    fixer.verify_rebuilt(raw, new, fixed)  # the honest rebuild passes
    s2 = fixer.read_save(new)
    bad_data = bytearray(s2.data)
    bad_data[5] ^= 0xFF  # inside "inventory", a node the fix must not touch
    with pytest.raises(fixer.Refused, match="inventory"):
        fixer.verify_data(save, s2.nodes, bytes(bad_data), fixed)


# --- folders ---


def test_fix_writes_the_next_free_manual_save_and_leaves_the_source(tmp_path):
    saves = tmp_path / "saves"
    raw = broken_raw()
    src = synth.write_folder(saves / "QuickSave-3", raw)
    synth.write_folder(saves / "ManualSave-7", broken_raw())
    before = {p.name: p.read_bytes() for p in src.iterdir()}
    report = fixer.fix_folder(src, game_running=lambda: False)
    dst = saves / "ManualSave-8"
    assert report.destination == dst
    assert {p.name: p.read_bytes() for p in src.iterdir()} == before
    new = (dst / "sav.dat").read_bytes()
    m = json.loads((dst / "metadata.9.json").read_text(encoding="utf-8"))["Data"]["metadata"]
    assert m["name"] == "ManualSave-8" and m["fileSize"] == len(new) and m["bodyGender"] == "Female"
    assert (dst / "screenshot.png").read_bytes() == b"png"
    assert fixer.diagnose(fixer.read_save(new).cc_blob).state == "healthy"
    assert sorted(p.name for p in saves.iterdir()) == ["ManualSave-7", "ManualSave-8", "QuickSave-3"]
    assert "2 first-person torso entries added" in report.text()


def test_fix_to_a_named_folder_refuses_one_that_exists(tmp_path):
    src = synth.write_folder(tmp_path / "QuickSave-3", broken_raw())
    (tmp_path / "ManualSave-1").mkdir()
    with pytest.raises(fixer.Refused, match="exists"):
        fixer.fix_folder(src, dst=tmp_path / "ManualSave-1", game_running=lambda: False)


def test_fix_refuses_while_the_game_runs_and_writes_nothing(tmp_path):
    src = synth.write_folder(tmp_path / "QuickSave-3", broken_raw())
    with pytest.raises(fixer.Refused, match="running"):
        fixer.fix_folder(src, game_running=lambda: True)
    assert [p.name for p in tmp_path.iterdir()] == ["QuickSave-3"]


def test_metadata_saying_male_is_refused_even_if_the_entries_look_female(tmp_path):
    src = synth.write_folder(tmp_path / "QuickSave-3", broken_raw(), gender="Male")
    with pytest.raises(fixer.Refused, match="male"):
        fixer.fix_folder(src, game_running=lambda: False)


def test_metadata_whose_file_size_does_not_match_is_refused(tmp_path):
    src = synth.write_folder(tmp_path / "QuickSave-3", broken_raw())
    meta = json.loads((src / "metadata.9.json").read_text(encoding="utf-8"))
    meta["Data"]["metadata"]["fileSize"] += 1
    (src / "metadata.9.json").write_text(json.dumps(meta), encoding="utf-8")
    with pytest.raises(fixer.Refused, match="fileSize"):
        fixer.fix_folder(src, game_running=lambda: False)


def test_a_failed_fix_leaves_no_partial_folder(tmp_path, monkeypatch):
    src = synth.write_folder(tmp_path / "QuickSave-3", broken_raw())

    def corrupt(raw, index, blob):
        out = bytearray(sr.rebuild(raw, index, blob))
        return bytes(out[:-12]) + b"XXXX" + bytes(out[-8:])

    monkeypatch.setattr(fixer.sr, "rebuild", corrupt)
    with pytest.raises(fixer.Refused):
        fixer.fix_folder(src, game_running=lambda: False)
    assert [p.name for p in tmp_path.iterdir()] == ["QuickSave-3"]


def test_check_folder_reports_each_state_without_writing(tmp_path):
    synth.write_folder(tmp_path / "A", broken_raw())
    synth.write_folder(
        tmp_path / "B", synth.save_with_cc(synth.female_cc(("fpp_body_color", "fpp_body_color_censored", "underpants")))
    )
    synth.write_folder(tmp_path / "C", synth.save_with_cc(synth.male_cc()), gender="Male")
    before = sorted(p.relative_to(tmp_path) for p in tmp_path.rglob("*"))
    states = {r.folder.name: r.state for r in map(fixer.check_folder, sorted(tmp_path.iterdir()))}
    assert states == {"A": "broken", "B": "healthy", "C": "refused"}
    assert sorted(p.relative_to(tmp_path) for p in tmp_path.rglob("*")) == before


def test_bytes_between_the_last_chunk_and_the_node_table_are_refused():
    raw = broken_raw()
    tpos = struct.unpack_from("<I", raw, len(raw) - 8)[0]
    bad = raw[:tpos] + b"JUNK" + raw[tpos:-8] + struct.pack("<I", tpos + 4) + b"ENOD"
    with pytest.raises(fixer.Refused, match="node table"):
        fixer.read_save(bad)
