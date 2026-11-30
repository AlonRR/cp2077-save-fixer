"""Tests for node_diff: which of a save's nodes differ between saves, to see where a mod writes into a save."""

import struct

from synth import make_save, write_folder

from cp2077_save_fixer import node_diff as nd
from cp2077_save_fixer import save_reader as sr


def flat(datas, names):
    return make_save(datas, names=names)


def test_identical_saves_differ_nowhere():
    a = flat([b"a" * 40, b"b" * 70], ["inventory", "quests"])
    assert nd.diff([a, a]) == []


def test_a_changed_node_is_reported_with_its_sizes():
    a = flat([b"a" * 40, b"b" * 70], ["inventory", "quests"])
    b = flat([b"a" * 40, b"B" * 75], ["inventory", "quests"])
    rows = nd.diff([a, b])
    assert [(r.path, r.sizes, r.same) for r in rows] == [("quests", [70, 75], [True, False])]


def test_a_node_only_one_save_has_is_reported_missing_in_the_other():
    a = flat([b"a" * 40], ["inventory"])
    b = flat([b"a" * 40, b"w" * 20], ["inventory", "EquipmentEx_Outfits"])
    rows = nd.diff([a, b])
    assert [(r.path, r.sizes, r.same) for r in rows] == [("EquipmentEx_Outfits", [None, 20], [True, False])]


def test_same_named_siblings_are_matched_by_their_order():
    a = flat([b"x" * 10, b"y" * 10, b"z" * 10], ["item", "item", "item"])
    b = flat([b"x" * 10, b"Y" * 10, b"z" * 10], ["item", "item", "item"])
    assert [r.path for r in nd.diff([a, b])] == ["item#1"]


def test_a_child_node_is_named_by_its_parents_path():
    raw = flat([b"p" * 8, b"c" * 12, b"q" * 6], ["parent", "child", "after"])
    ns = sr.nodes(raw)
    tpos = struct.unpack_from("<I", raw, len(raw) - 8)[0]
    ns[0]["child"], ns[0]["next"], ns[1]["next"] = 1, 2, -1  # child under parent, then "after" beside parent
    nested = raw[:tpos] + sr.node_table_bytes(ns) + struct.pack("<I", tpos) + b"ENOD"
    assert set(nd.node_bytes(nested)) == {"parent", "parent/child", "after"}


def test_innermost_drops_a_parent_whose_change_a_child_already_shows():
    rows = [nd.Row("a", [1, 2], [True, False]), nd.Row("a/b", [1, 2], [True, False]), nd.Row("ab", [1, 2], [True, False])]
    assert [r.path for r in nd.innermost(rows)] == ["a/b", "ab"]


def test_the_first_save_is_the_reference_for_every_column():
    a = flat([b"a" * 10], ["weather"])
    b = flat([b"b" * 10], ["weather"])
    rows = nd.diff([a, b, a])
    assert rows[0].same == [True, False, True]


def test_a_save_folder_reads_its_sav_dat(tmp_path):
    raw = flat([b"a" * 10], ["weather"])
    folder = tmp_path / "ManualSave-1"
    write_folder(folder, raw)
    assert nd.read_save(folder) == raw
    assert nd.read_save(folder / "sav.dat") == raw


def test_main_prints_one_line_per_differing_node(tmp_path, capsys):
    paths = []
    for k, data in enumerate((b"a" * 10, b"b" * 12)):
        p = tmp_path / f"s{k}.dat"
        p.write_bytes(flat([b"same", data], ["inventory", "weather"]))
        paths.append(str(p))
    assert nd.main(paths) == 0
    out = capsys.readouterr().out
    assert "weather" in out and "inventory" not in out
    assert "1 of 2 nodes differ" in out
