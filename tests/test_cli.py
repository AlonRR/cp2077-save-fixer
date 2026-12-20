"""The command line a player uses: check (read only) and fix (to a new folder), with plain messages and exit codes."""

import io
import sys

import synth

from cp2077_save_fixer import cli


def broken(path):
    return synth.write_folder(path, synth.save_with_cc(synth.female_cc(("underpants",))))


def healthy(path):
    return synth.write_folder(
        path, synth.save_with_cc(synth.female_cc(("fpp_body_color", "fpp_body_color_censored", "underpants")))
    )


def test_check_on_the_saves_folder_lists_each_save_and_counts_them(tmp_path, capsys):
    broken(tmp_path / "QuickSave-1")
    healthy(tmp_path / "AutoSave-0")
    (tmp_path / "EnabledMods.json").write_text("{}")
    assert cli.main(["check", str(tmp_path)]) == 0
    out = capsys.readouterr().out
    assert "QuickSave-1: broken" in out and "AutoSave-0: healthy" in out
    assert "2 saves: 1 broken, 1 healthy, 0 refused" in out
    assert "fix" in out  # tells the player the next step


def test_check_with_no_folder_reads_the_default_saves_folder(tmp_path, capsys, monkeypatch):
    broken(tmp_path / "QuickSave-1")
    monkeypatch.setattr(cli.fixer, "default_saves_folder", lambda: tmp_path)
    assert cli.main(["check"]) == 0
    assert "QuickSave-1: broken" in capsys.readouterr().out


def test_fix_writes_a_new_save_and_says_where(tmp_path, capsys, monkeypatch):
    monkeypatch.setattr(cli.fixer, "is_game_running", lambda: False)
    broken(tmp_path / "QuickSave-1")
    assert cli.main(["fix", str(tmp_path / "QuickSave-1")]) == 0
    out = capsys.readouterr().out
    assert "fixed into ManualSave-0" in out
    assert (tmp_path / "ManualSave-0" / "sav.dat").is_file()


def test_fix_by_save_name_looks_in_the_default_saves_folder(tmp_path, capsys, monkeypatch):
    monkeypatch.setattr(cli.fixer, "is_game_running", lambda: False)
    monkeypatch.setattr(cli.fixer, "default_saves_folder", lambda: tmp_path)
    broken(tmp_path / "QuickSave-1")
    assert cli.main(["fix", "QuickSave-1"]) == 0
    assert (tmp_path / "ManualSave-0").is_dir()


def test_fix_of_a_healthy_save_writes_nothing_and_exits_3(tmp_path, capsys, monkeypatch):
    monkeypatch.setattr(cli.fixer, "is_game_running", lambda: False)
    healthy(tmp_path / "AutoSave-0")
    assert cli.main(["fix", str(tmp_path / "AutoSave-0")]) == 3
    assert "nothing to fix" in capsys.readouterr().out
    assert [p.name for p in tmp_path.iterdir()] == ["AutoSave-0"]


def test_fix_of_a_refused_save_exits_2_with_the_reason(tmp_path, capsys, monkeypatch):
    monkeypatch.setattr(cli.fixer, "is_game_running", lambda: False)
    # a female V's metadata over a male body's entries: the torso fault covers the save and refuses its shape
    synth.write_folder(tmp_path / "AutoSave-0", synth.save_with_cc(synth.male_cc()), gender="Female")
    assert cli.main(["fix", str(tmp_path / "AutoSave-0")]) == 2
    out = capsys.readouterr().out
    assert "refused" in out and "male" in out.lower()


REPORT = "github.com/AlonRR/cp2077-save-fixer/issues"


def test_check_asks_for_saves_it_refuses_or_gets_wrong(tmp_path, capsys):
    # new save breaks are found from players' reports (30 Nov 2026): every listing says where to send one
    synth.write_folder(tmp_path / "AutoSave-0", synth.save_with_cc(synth.male_cc()), gender="Male")
    assert cli.main(["check", str(tmp_path)]) == 0
    assert REPORT in capsys.readouterr().out


def test_the_request_asks_for_saves_that_hang_on_the_loading_screen(tmp_path, capsys):
    # D29 (a), 30 Nov 2026: a 2.5 save that never finishes loading can only be repaired in the file
    synth.write_folder(tmp_path / "AutoSave-0", synth.save_with_cc(synth.male_cc()), gender="Male")
    assert cli.main(["check", str(tmp_path)]) == 0
    assert "loading screen" in capsys.readouterr().out


def test_a_refused_fix_says_where_to_send_the_save(tmp_path, capsys, monkeypatch):
    monkeypatch.setattr(cli.fixer, "is_game_running", lambda: False)
    synth.write_folder(tmp_path / "AutoSave-0", synth.save_with_cc(synth.male_cc()), gender="Female")
    assert cli.main(["fix", str(tmp_path / "AutoSave-0")]) == 2
    assert REPORT in capsys.readouterr().out


def test_with_no_arguments_and_no_broken_save_it_says_where_to_send_one(tmp_path, capsys, monkeypatch):
    monkeypatch.setattr(cli.fixer, "default_saves_folder", lambda: tmp_path)
    healthy(tmp_path / "AutoSave-0")
    assert cli.main([], ask=lambda p="": "") == 0
    assert REPORT in capsys.readouterr().out


def test_fix_of_a_missing_folder_exits_2(tmp_path, capsys, monkeypatch):
    monkeypatch.setattr(cli.fixer, "is_game_running", lambda: False)
    assert cli.main(["fix", str(tmp_path / "nope")]) == 2
    assert "no save folder" in capsys.readouterr().out


def answers(*replies):
    it = iter(replies)
    return lambda prompt="": next(it)


def test_with_no_arguments_it_lists_the_broken_saves_and_fixes_the_one_chosen(tmp_path, capsys, monkeypatch):
    monkeypatch.setattr(cli.fixer, "is_game_running", lambda: False)
    monkeypatch.setattr(cli.fixer, "default_saves_folder", lambda: tmp_path)
    healthy(tmp_path / "AutoSave-0")
    broken(tmp_path / "QuickSave-1")
    broken(tmp_path / "QuickSave-2")
    assert cli.main([], ask=answers("2", "")) == 0
    out = capsys.readouterr().out
    assert "1) QuickSave-1" in out and "2) QuickSave-2" in out and "AutoSave-0" in out
    assert "QuickSave-2: fixed into ManualSave-0" in out
    assert (tmp_path / "ManualSave-0").is_dir() and not (tmp_path / "ManualSave-1").exists()


def test_with_no_arguments_an_empty_answer_fixes_nothing(tmp_path, capsys, monkeypatch):
    monkeypatch.setattr(cli.fixer, "is_game_running", lambda: False)
    monkeypatch.setattr(cli.fixer, "default_saves_folder", lambda: tmp_path)
    broken(tmp_path / "QuickSave-1")
    assert cli.main([], ask=answers("", "")) == 0
    assert "nothing written" in capsys.readouterr().out
    assert [p.name for p in tmp_path.iterdir()] == ["QuickSave-1"]


def test_with_no_arguments_a_digit_that_is_not_a_number_fixes_nothing(tmp_path, capsys, monkeypatch):
    # adversarial run 30 Nov 2026: "²" passed str.isdigit() and int() raised
    monkeypatch.setattr(cli.fixer, "is_game_running", lambda: False)
    monkeypatch.setattr(cli.fixer, "default_saves_folder", lambda: tmp_path)
    broken(tmp_path / "QuickSave-1")
    assert cli.main([], ask=answers("²", "")) == 2
    assert "nothing written" in capsys.readouterr().out
    assert [p.name for p in tmp_path.iterdir()] == ["QuickSave-1"]


def test_a_save_name_the_console_cannot_print_does_not_fail_after_writing(tmp_path, monkeypatch):
    # adversarial run 30 Nov 2026: a Hebrew folder name on a cp1252 pipe raised UnicodeEncodeError after the save was written
    monkeypatch.setattr(cli.fixer, "is_game_running", lambda: False)
    out = io.TextIOWrapper(io.BytesIO(), encoding="cp1252")
    monkeypatch.setattr(sys, "stdout", out)
    broken(tmp_path / "שמירה")
    assert cli.main(["fix", str(tmp_path / "שמירה"), "--to", str(tmp_path / "ManualSave-0")]) == 0
    assert (tmp_path / "ManualSave-0" / "sav.dat").is_file()


def test_with_no_arguments_and_no_broken_save_it_says_so_and_waits_to_close(tmp_path, capsys, monkeypatch):
    monkeypatch.setattr(cli.fixer, "default_saves_folder", lambda: tmp_path)
    healthy(tmp_path / "AutoSave-0")
    asked = []
    assert cli.main([], ask=lambda p="": asked.append(p) or "") == 0
    assert "no broken saves" in capsys.readouterr().out.lower()
    assert asked and "close" in asked[-1].lower()


def test_with_no_arguments_a_missing_saves_folder_is_reported(tmp_path, capsys, monkeypatch):
    monkeypatch.setattr(cli.fixer, "default_saves_folder", lambda: tmp_path / "none")
    assert cli.main([], ask=answers("")) == 2
    assert "saves folder" in capsys.readouterr().out


# the double-click run with saves kept somewhere else (D85 (a), 20 Dec 2026, from a player's request)


def listening(asked, *replies):
    it = iter(replies)
    return lambda prompt="": asked.append(prompt) or next(it)


def test_a_missing_saves_folder_asks_for_another_and_fixes_there(tmp_path, capsys, monkeypatch):
    monkeypatch.setattr(cli.fixer, "is_game_running", lambda: False)
    monkeypatch.setattr(cli.fixer, "default_saves_folder", lambda: tmp_path / "none")
    broken(tmp_path / "else where" / "QuickSave-1")
    asked = []
    # quoted, as Explorer's "Copy as path" gives it
    assert cli.main([], ask=listening(asked, f'"{tmp_path / "else where"}"', "1", "")) == 0
    assert "folder" in asked[0].lower()
    assert "QuickSave-1: fixed into ManualSave-0" in capsys.readouterr().out
    assert (tmp_path / "else where" / "ManualSave-0").is_dir()


def test_a_saves_folder_holding_no_saves_asks_for_another(tmp_path, capsys, monkeypatch):
    (tmp_path / "empty").mkdir()
    monkeypatch.setattr(cli.fixer, "default_saves_folder", lambda: tmp_path / "empty")
    healthy(tmp_path / "other" / "AutoSave-0")
    assert cli.main([], ask=answers(str(tmp_path / "other"), "")) == 0
    out = capsys.readouterr().out
    assert f"No saves in {tmp_path / 'empty'}" in out and "AutoSave-0" in out


def test_a_typed_folder_without_saves_is_said_and_asked_again(tmp_path, capsys, monkeypatch):
    monkeypatch.setattr(cli.fixer, "default_saves_folder", lambda: tmp_path / "none")
    (tmp_path / "empty").mkdir()
    assert cli.main([], ask=answers(str(tmp_path / "empty"), "not a folder", "")) == 2
    out = capsys.readouterr().out
    assert f"No saves in {tmp_path / 'empty'}" in out and "not a folder" in out


def test_another_folder_can_be_typed_at_the_number_prompt(tmp_path, capsys, monkeypatch):
    monkeypatch.setattr(cli.fixer, "is_game_running", lambda: False)
    monkeypatch.setattr(cli.fixer, "default_saves_folder", lambda: tmp_path / "a")
    broken(tmp_path / "a" / "QuickSave-1")
    broken(tmp_path / "b" / "QuickSave-7")
    assert cli.main([], ask=answers(str(tmp_path / "b"), "1", "")) == 0
    assert "QuickSave-7: fixed into ManualSave-0" in capsys.readouterr().out
    assert [p.name for p in (tmp_path / "a").iterdir()] == ["QuickSave-1"]


def test_another_folder_can_be_typed_at_the_last_prompt(tmp_path, capsys, monkeypatch):
    monkeypatch.setattr(cli.fixer, "default_saves_folder", lambda: tmp_path / "a")
    healthy(tmp_path / "a" / "AutoSave-0")
    healthy(tmp_path / "b" / "AutoSave-9")
    assert cli.main([], ask=answers(str(tmp_path / "b"), "")) == 0
    assert "AutoSave-9" in capsys.readouterr().out


def test_an_empty_folder_typed_over_a_list_keeps_the_list(tmp_path, capsys, monkeypatch):
    monkeypatch.setattr(cli.fixer, "default_saves_folder", lambda: tmp_path / "a")
    broken(tmp_path / "a" / "QuickSave-1")
    (tmp_path / "empty").mkdir()
    assert cli.main([], ask=answers(str(tmp_path / "empty"), "", "")) == 0
    out = capsys.readouterr().out
    assert f"No saves in {tmp_path / 'empty'}" in out and out.count("1) QuickSave-1") == 2


def test_a_report_by_name_looks_in_the_folder_in_use(tmp_path, capsys, monkeypatch):
    monkeypatch.setattr(cli.fixer, "default_saves_folder", lambda: tmp_path / "none")
    monkeypatch.setattr(cli, "copy_to_clipboard", lambda text: True)
    healthy(tmp_path / "b" / "AutoSave-9")
    assert cli.main([], ask=answers(str(tmp_path / "b"), "AutoSave-9", "n", "")) == 0
    out = capsys.readouterr().out
    assert "The report is copied" in out and "no save folder there" not in out
