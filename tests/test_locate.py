"""Tests for locate: which nodes of a save hold a name, in the forms the game stores names in."""

import struct
import zlib

from synth import make_save

from cp2077_save_fixer import locate


def tdbid(name):
    return struct.pack("<IB", zlib.crc32(name.encode()), len(name))


def test_forms_are_plain_text_and_a_record_id():
    f = locate.forms("Items.money")
    assert f["text"] == b"Items.money"
    assert f["record"] == tdbid("Items.money")  # crc32 then length, as measured on Items.money in inventory


def test_a_name_stored_as_text_is_found_in_its_node():
    raw = make_save([b"xx fpp_body_color yy", b"nothing here"], names=["appearance", "quests"])
    hits = locate.find(raw, "fpp_body_color")
    assert [(h.form, h.path, h.count) for h in hits] == [("text", "appearance", 1)]


def test_a_record_stored_as_its_id_is_found_and_counted():
    rec = tdbid("AIQuickHackStatusEffect.HackReveal")
    raw = make_save([b"a" * 8, b"z" + rec + b"z" + rec], names=["inventory", "effects"])
    hits = locate.find(raw, "AIQuickHackStatusEffect.HackReveal")
    assert [(h.form, h.path, h.count) for h in hits] == [("record", "effects", 2)]


def test_an_absent_name_finds_nothing():
    raw = make_save([b"a" * 30], names=["inventory"])
    assert locate.find(raw, "Items.money") == []


def test_main_prints_each_hit_and_says_when_there_are_none(tmp_path, capsys):
    p = tmp_path / "sav.dat"
    p.write_bytes(make_save([b"-- Items.money --"], names=["inventory"]))
    assert locate.main([str(p), "Items.money", "Nothing.here"]) == 0
    out = capsys.readouterr().out
    assert "inventory" in out and "text" in out
    assert "Nothing.here: not found" in out
