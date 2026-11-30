"""The save report a player pastes into a bug report: easy to read, no play data, made even for saves the tool refuses."""

import json
import tomllib
from pathlib import Path
from urllib.parse import parse_qs, urlparse

import synth

import cp2077_save_fixer
from cp2077_save_fixer import cli, report, save_reader


def folder_with(path, raw, **meta):
    synth.write_folder(path, raw)
    mf = path / "metadata.9.json"
    doc = json.loads(mf.read_text(encoding="utf-8"))
    doc["Data"]["metadata"].update(meta)
    mf.write_text(json.dumps(doc), encoding="utf-8")
    return path


def broken_save(path, **meta):
    raw = synth.make_save(
        [b"a" * 40, synth.female_cc(("underpants",)), b"c" * 30], names=["inventory", save_reader.CC_NODE, "quests"]
    )
    return folder_with(path, raw, **meta)


def lines(text):
    return {k.strip(): v.strip() for k, _, v in (ln.partition(":") for ln in text.splitlines()) if v}


def test_the_version_matches_the_project():
    meta = tomllib.loads((Path(__file__).parents[1] / "pyproject.toml").read_text(encoding="utf-8"))
    assert cp2077_save_fixer.__version__ == meta["project"]["version"]


def test_a_report_names_the_save_the_verdict_the_game_the_body_and_the_torso_groups(tmp_path):
    f = broken_save(tmp_path / "QuickSave-1", initialBuildID="3.0.5813403  P4CL: 1", isModded=True)
    text = report.make(f)
    got = lines(text)
    assert text.splitlines()[0] == f"Cyberpunk 2077 Save Fixer {cp2077_save_fixer.__version__}: save report"
    assert got["Save"] == "QuickSave-1"
    assert got["Tool says"].startswith("broken")
    assert got["Game"] == "2.5 (save version 277)"
    assert got["V created on"] == "game 2.5 (build 5813403)"
    assert got["Body"] == "Female"
    assert got["isModded"] == "yes"
    assert got["FPP_Body"] == "underpants"
    assert got["TPP_Body"] == "body_color, body_color_censored, underpants"


def test_a_build_the_tool_does_not_know_is_shown_as_unknown(tmp_path):
    f = broken_save(tmp_path / "QuickSave-1", initialBuildID="3.0.9999999  P4CL: 1")
    assert lines(report.make(f))["V created on"] == "build 9999999 (a game version this tool does not know)"


def test_node_names_the_tool_has_not_seen_are_listed_with_a_warning(tmp_path):
    raw = synth.make_save(
        [b"a" * 40, synth.female_cc(("underpants",)), b"w" * 9], names=["inventory", save_reader.CC_NODE, "EquipmentEx_Outfits"]
    )
    text = report.make(folder_with(tmp_path / "QuickSave-1", raw))
    assert "EquipmentEx_Outfits" in lines(text)["Unknown nodes"]
    assert "may show which mods" in text


def test_a_report_leaves_out_play_data(tmp_path):
    f = broken_save(tmp_path / "QuickSave-1", playthroughID="secret-id", playthroughTime=3600.0, locationName="Kabuki")
    text = report.make(f)
    assert "secret-id" not in text and "3600" not in text and "Kabuki" not in text


def test_a_save_that_does_not_parse_still_gets_a_report_saying_where_reading_stopped(tmp_path):
    f = broken_save(tmp_path / "QuickSave-1")
    (f / "sav.dat").write_bytes(b"VASC" + b"\x00" * 40)
    got = lines(report.make(f))
    assert got["Tool says"].startswith("refused")
    assert got["Game"] == "2.5 (save version 277)"
    assert "Read stopped" in got


def test_a_folder_without_metadata_still_gets_a_report(tmp_path):
    f = broken_save(tmp_path / "QuickSave-1")
    (f / "metadata.9.json").unlink()
    got = lines(report.make(f))
    assert got["Game"] == "no metadata file"
    assert got["FPP_Body"] == "underpants"


def test_the_github_link_opens_the_broken_save_form_filled_with_the_report(tmp_path):
    text = report.make(broken_save(tmp_path / "QuickSave-1"))
    q = parse_qs(urlparse(report.github_link(text, "QuickSave-1")).query)
    assert q["template"] == ["broken-save.yml"]
    assert q["output"] == [text]
    assert q["title"] == ["Broken save: QuickSave-1"]


def test_the_report_command_prints_it_copies_it_and_gives_both_links(tmp_path, capsys, monkeypatch):
    copied = []
    monkeypatch.setattr(cli, "copy_to_clipboard", lambda t: copied.append(t) or True)
    f = broken_save(tmp_path / "QuickSave-1")
    assert cli.main(["report", str(f)]) == 0
    out = capsys.readouterr().out
    assert copied and copied[0] in out
    assert "copied" in out.lower()
    assert "github.com/AlonRR/cp2077-save-fixer/issues/new" in out
    assert report.NEXUS_BUGS in out


def test_with_no_arguments_a_save_name_at_the_end_makes_its_report(tmp_path, capsys, monkeypatch):
    monkeypatch.setattr(cli, "copy_to_clipboard", lambda t: True)
    opened = []
    monkeypatch.setattr(cli, "open_link", opened.append)
    monkeypatch.setattr(cli.fixer, "default_saves_folder", lambda: tmp_path)
    broken_save(tmp_path / "QuickSave-1")
    replies = iter(["", "QuickSave-1", "y", ""])
    assert cli.main([], ask=lambda prompt="": next(replies)) == 0
    out = capsys.readouterr().out
    assert "save report" in out
    assert opened and "issues/new" in opened[0]


def test_a_clipboard_that_fails_is_said_and_the_links_still_come(tmp_path, capsys, monkeypatch):
    monkeypatch.setattr(cli, "copy_to_clipboard", lambda t: False)
    assert cli.main(["report", str(broken_save(tmp_path / "QuickSave-1"))]) == 0
    out = capsys.readouterr().out
    assert "could not be copied" in out
    assert report.NEXUS_BUGS in out


def test_a_link_too_long_to_carry_the_report_opens_the_empty_form(tmp_path, capsys, monkeypatch):
    monkeypatch.setattr(cli, "copy_to_clipboard", lambda t: True)
    monkeypatch.setattr(cli, "MAX_LINK", 100)
    assert cli.main(["report", str(broken_save(tmp_path / "QuickSave-1"))]) == 0
    out = capsys.readouterr().out
    assert "paste the report" in out
    assert "&output=" not in out


def test_a_report_of_a_missing_save_exits_2(tmp_path, capsys):
    assert cli.main(["report", str(tmp_path / "nope")]) == 2
    assert "no save folder" in capsys.readouterr().out


def test_windows_clipboard_text_has_no_byte_order_mark():
    # 30 Nov 2026: clip fed UTF-16 with a BOM put U+FEFF at the start of every paste
    data = cli.windows_clipboard_bytes("Save: é")
    assert data == "Save: é".encode("utf-16-le") + b"\x00\x00"
    assert not data.startswith(b"\xff\xfe")


def test_a_report_gives_each_faults_verdict(tmp_path):
    got = lines(report.make(broken_save(tmp_path / "QuickSave-1")))
    assert got["Tool says"] == "broken (fixable)"
    assert got["First-person torso"] == "broken (lacks the first-person torso)"


def test_a_report_of_a_save_refused_as_a_whole_says_why_on_the_verdict_line(tmp_path):
    f = broken_save(tmp_path / "QuickSave-1")
    (f / "sav.dat").write_bytes(b"PNG" + b"\x00" * 100)
    got = lines(report.make(f))
    assert got["Tool says"].startswith("refused:") and "fileSize" in got["Tool says"]
    assert "First-person torso" not in got


def with_systems(path, blob, **meta):
    raw = synth.make_save(
        [b"a" * 40, synth.female_cc(("underpants",)), blob],
        names=["inventory", save_reader.CC_NODE, "ScriptableSystemsContainer"],
    )
    return folder_with(path, raw, **meta)


def test_the_report_lists_the_namespaces_of_mod_classes_in_the_scriptable_systems(tmp_path):
    blob = b"\x00gameScriptable\x00ModAlpha.Outfits.Wardrobe\x00ModAlpha.Other\x00ModBeta.Thing\x00Plain\x00"
    got = lines(report.make(with_systems(tmp_path / "QuickSave-1", blob, isModded=True)))
    assert got["Mod classes"] == "ModAlpha, ModBeta"


def test_the_report_says_none_when_the_scriptable_systems_hold_no_dotted_class_names(tmp_path):
    got = lines(report.make(with_systems(tmp_path / "QuickSave-1", b"\x00gameScriptable\x00Plain\x00 version 2.5.1 \x00")))
    assert got["Mod classes"] == "none"


def test_the_report_says_when_the_save_has_no_scriptable_systems_node(tmp_path):
    assert lines(report.make(broken_save(tmp_path / "QuickSave-1")))["Mod classes"] == "no ScriptableSystemsContainer node"


def test_every_label_in_a_report_is_there_once(tmp_path):
    # the metadata's isModded line and the modded-tag fault's line once shared the label "Modded tag"
    f = with_systems(tmp_path / "QuickSave-1", b"\x00ModAlpha.Thing\x00", isModded=True)
    labels = [ln.split(":")[0] for ln in report.make(f).splitlines() if ":" in ln and not ln.startswith(" ")]
    assert len(labels) == len(set(labels)) and "Modded tag" in labels and "isModded" in labels


def test_stray_bytes_that_look_like_a_dotted_name_are_not_a_namespace(tmp_path):
    # real saves hold 240 kB of binary there: "t.T" between two odd bytes is chance, not a class name
    blob = b"\x07\x91t.T\x13 ab.cd text.like\x00 xy.z\x00ModAlpha.Thing\x00"
    got = lines(report.make(with_systems(tmp_path / "QuickSave-1", blob)))
    assert got["Mod classes"] == "ModAlpha"
