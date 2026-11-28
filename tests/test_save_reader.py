"""Tests for scripts/save-reader.py: reading and rebuilding a Cyberpunk 2077 sav.dat, and restoring V's first-person torso."""

import struct

import lz4.block as lz4
import pytest

from cp2077_save_fixer import save_reader as sr


def test_packed_ints_and_names_round_trip():
    for v in (0, 5, 63, 64, 200, 9000, -3, -63, -64, -300):
        b = sr.write_packed_int(v)
        assert sr.packed_int(b, 0) == (v, len(b))
    b = sr.write_name("FPP_Body")
    assert b[0] == 0x88 and sr.read_name(b, 0) == ("FPP_Body", len(b))


def entry(h, app, opt, pad):
    return struct.pack("<Q", h) + sr.write_name(app) + sr.write_name(opt) + bytes.fromhex(pad)


def section(name, entries, pairs=b"\x00\x00\x00\x00"):
    return sr.write_name(name) + struct.pack("<i", len(entries)) + b"".join(entries) + pairs


def body_block(fpp_entries):
    under = entry(0xFC2EF5F21975982A, "female_001", "underpants", "0100000000000000")
    tpp = [
        entry(0xC09462753272511B, "t0_000_pwa_base__04_ca_almond_00_umber", "body_color", "0100000001000000"),
        entry(0x54FF86AE95EC2795, "t0_000_pwa_base__04_ca_almond_00_umber", "body_color_censored", "0100000000000000"),
        under,
    ]
    return struct.pack("<i", 2) + section("FPP_Body", fpp_entries + [under]) + section("TPP_Body", tpp)


def cc_node(block3):
    """A minimal CharacetrCustomization_Appearances blob: header, one first-block section, an empty second block, block3, tail."""
    head = struct.pack("<ii", 379, 1) + b"\x00" + struct.pack("<i", 13) + b"\x00\x00" + struct.pack("<i", 1)
    first = section("TPP", [entry(1, "h0_x", "skin_type_01", "0000000000000000")])
    return head + first + struct.pack("<i", 0) + block3 + b"TAIL"


def test_a_missing_first_person_torso_is_restored_with_the_third_person_skin_tone():
    blob = cc_node(body_block([]))
    fixed, added = sr.restore_fpp_torso(blob)
    assert added == 2
    secs = sr.cc_blocks(fixed)[2]
    fpp = next(s for s in secs if s["name"] == "FPP_Body")
    assert [(e[1], e[2], e[3]) for e in fpp["entries"]] == [
        ("t0_000_pwa_fpp__04_ca_almond_00_umber", "fpp_body_color", "0100000001000000"),
        ("t0_000_pwa_fpp__04_ca_almond_00_umber", "fpp_body_color_censored", "0100000000000000"),
        ("female_001", "underpants", "0100000000000000"),
    ]
    assert [e[0] for e in fpp["entries"][:2]] == [0xCF10E7EA3B92F2B8, 0xFA87785195E2E894]
    assert fixed.endswith(b"TAIL")


def test_a_save_that_has_its_first_person_torso_is_left_alone():
    have = [entry(0xCF10E7EA3B92F2B8, "t0_000_pwa_fpp__01_ca_pale", "fpp_body_color", "0100000001000000")]
    blob = cc_node(body_block(have))
    assert sr.restore_fpp_torso(blob) == (blob, 0)


def make_save(nodes_data, chunk=64):
    """A synthetic sav.dat: header, FZLC table, 4ZLX chunks of `chunk` bytes, then EDON node table and trailer."""
    base = 200
    data = b"".join(nodes_data)
    pieces = [data[i : i + chunk] for i in range(0, len(data), chunk)]
    body, table, off = b"", [], base
    for p in pieces:
        c = b"4ZLX" + struct.pack("<I", len(p)) + lz4.compress(p, store_size=False)
        table.append((off, len(c), len(p)))
        body += c
        off += len(c)
    head = b"VASC" + b"\x15\x01\x00\x00" + b"\x00" * 19 + b"FZLC" + struct.pack("<I", len(table))
    head += b"".join(struct.pack("<III", *t) for t in table)
    head += b"\x00" * (base - len(head))
    nt = b"EDON" + sr.write_packed_int(len(nodes_data))
    o = base
    for k, nd in enumerate(nodes_data):
        nt += sr.write_name(f"node{k}") + struct.pack("<iiii", k + 1 if k + 1 < len(nodes_data) else -1, -1, o, len(nd))
        o += len(nd)
    tpos = base + len(body)
    return head + body + nt + struct.pack("<I", tpos) + b"ENOD"


def test_rebuilding_with_a_longer_node_shifts_the_later_nodes_and_keeps_the_rest():
    nodes_data = [bytes([65 + k]) * (50 + 30 * k) for k in range(4)]
    raw = make_save(nodes_data)
    new = sr.rebuild(raw, 1, nodes_data[1] + b"EXTRA")
    ns = sr.nodes(new)
    base, data = sr.decompress(new)
    got = [data[n["offset"] - base : n["offset"] - base + n["size"]] for n in ns]
    assert got == [nodes_data[0], nodes_data[1] + b"EXTRA", nodes_data[2], nodes_data[3]]
    assert [n["name"] for n in ns] == ["node0", "node1", "node2", "node3"]
    assert new[:23] == raw[:23]


def test_rebuilding_with_the_same_node_gives_the_same_data_and_table():
    nodes_data = [b"x" * 100, b"y" * 300]
    raw = make_save(nodes_data)
    new = sr.rebuild(raw, 0, nodes_data[0])
    assert sr.decompress(new)[1] == sr.decompress(raw)[1]
    assert sr.nodes(new) == sr.nodes(raw)


def test_fix_torso_writes_a_new_slot_with_its_name_and_file_size_and_leaves_the_source(tmp_path):
    import json

    blob = cc_node(body_block([]))
    nodes_data = [b"a" * 40, blob, b"c" * 70]
    raw = make_save(nodes_data)
    ns = sr.nodes(raw)
    ns[1]["name"] = "CharacetrCustomization_Appearances"
    tpos = struct.unpack_from("<I", raw, len(raw) - 8)[0]
    raw = raw[:tpos] + sr.node_table_bytes(ns) + struct.pack("<I", tpos) + b"ENOD"
    src = tmp_path / "QuickSave-1"
    src.mkdir()
    (src / "sav.dat").write_bytes(raw)
    (src / "screenshot.png").write_bytes(b"png")
    meta = {"Data": {"metadata": {"name": "QuickSave-1", "fileSize": len(raw)}}}
    (src / "metadata.9.json").write_text(json.dumps(meta), encoding="utf-8")
    dst = tmp_path / "ManualSave-40"
    added = sr.fix_torso_dir(str(src), str(dst))
    assert added == 2
    assert (src / "sav.dat").read_bytes() == raw
    new = (dst / "sav.dat").read_bytes()
    m = json.loads((dst / "metadata.9.json").read_text(encoding="utf-8"))["Data"]["metadata"]
    assert m["name"] == "ManualSave-40" and m["fileSize"] == len(new)
    assert (dst / "screenshot.png").read_bytes() == b"png"
    with pytest.raises(FileExistsError):
        sr.fix_torso_dir(str(src), str(dst))


def test_third_person_torso_entries_in_the_first_person_group_are_replaced_not_doubled():
    # ManualSave-36 (28 Nov 2026): FPP_Body held the third-person torso, tattoo and scars; adding the first-person torso beside
    # them gave a shape no working save has (ManualSave-41), and the game crashed loading a save soon after
    tone = "01_ca_pale_00_warm_ivory"
    wrong = [
        entry(0xC09462753272511B, "t0_000_pwa_base__" + tone, "body_color", "0100000001000000"),
        entry(0x54FF86AE95EC2795, "t0_000_pwa_base__" + tone, "body_color_censored", "0100000000000000"),
        entry(0x079F563CC5A33B34, "w__" + tone, "body_tattoo_06", "0000000000000000"),
    ]
    blob = cc_node(body_block(wrong))
    fixed, added = sr.restore_fpp_torso(blob)
    assert added == 2
    fpp = next(s for s in sr.cc_blocks(fixed)[2] if s["name"] == "FPP_Body")
    tpp_tone = "04_ca_almond_00_umber"  # body_block's TPP_Body: the first-person torso takes TPP_Body's tone
    assert [(e[1], e[2]) for e in fpp["entries"]] == [
        ("t0_000_pwa_fpp__" + tpp_tone, "fpp_body_color"),
        ("t0_000_pwa_fpp__" + tpp_tone, "fpp_body_color_censored"),
        ("w__" + tone, "body_tattoo_06"),
        ("female_001", "underpants"),
    ]


def test_fix_torso_in_place_backs_up_the_original_first_and_keeps_the_folder_name(tmp_path):
    import json

    nodes_data = [b"a" * 40, cc_node(body_block([])), b"c" * 70]
    raw = make_save(nodes_data)
    ns = sr.nodes(raw)
    ns[1]["name"] = sr.CC_NODE
    tpos = struct.unpack_from("<I", raw, len(raw) - 8)[0]
    raw = raw[:tpos] + sr.node_table_bytes(ns) + struct.pack("<I", tpos) + b"ENOD"
    saves, backup = tmp_path / "saves", tmp_path / "backup"
    src = saves / "QuickSave-9"
    src.mkdir(parents=True)
    (src / "sav.dat").write_bytes(raw)
    (src / "metadata.9.json").write_text(
        json.dumps({"Data": {"metadata": {"name": "QuickSave-9", "fileSize": len(raw)}}}), encoding="utf-8"
    )
    assert sr.fix_torso_in_place(str(src), str(backup)) == 2
    assert (backup / "QuickSave-9" / "sav.dat").read_bytes() == raw
    new = (src / "sav.dat").read_bytes()
    assert new != raw
    m = json.loads((src / "metadata.9.json").read_text(encoding="utf-8"))["Data"]["metadata"]
    assert m["name"] == "QuickSave-9" and m["fileSize"] == len(new)
    assert sr.fix_torso_in_place(str(src), str(backup)) == 0  # already fixed: nothing written, the backup kept
    assert (backup / "QuickSave-9" / "sav.dat").read_bytes() == raw
