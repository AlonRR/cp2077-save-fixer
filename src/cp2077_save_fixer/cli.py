"""cp2077-save-fixer: find and fix Cyberpunk 2077 saves that removed mods left broken (see the README for the faults it knows).

  cp2077-save-fixer check [FOLDER ...]   read only: list each save as healthy, broken (fixable), refused or not checked, with why.
                                         FOLDER is a save folder or the saves folder; default the game's saves folder.
  cp2077-save-fixer fix SAVE [--to NEW]  write a fixed copy of SAVE (a save folder, or a save's name in the game's
                                         saves folder) to a new save, by default the next free ManualSave-N.
                                         SAVE itself is never changed. Close the game first.
  cp2077-save-fixer report SAVE          print a short report on SAVE to paste into a bug report, copy it, and give
                                         the links to send it to. SAVE is a folder or a save's name, as for fix.

Run with no arguments (as when the exe is double-clicked) it checks the game's saves folder, lists the broken saves,
fixes the one chosen, and at the end offers a report on any save. When that folder is missing or holds no saves it asks
for another, and another can be typed at each of its questions.

Exit codes for fix: 0 fixed, 2 refused, 3 nothing to fix. For report: 0 made, 2 no such save.
"""

import argparse
import os
import shutil
import subprocess
import sys
import webbrowser
from pathlib import Path

from cp2077_save_fixer import fixer, report
from cp2077_save_fixer.faults import FAULTS

REPORT_URL = "https://github.com/AlonRR/cp2077-save-fixer/issues/new?template=broken-save.yml"
MAX_LINK = 7000  # a longer link may be refused by the browser or the site
ASK_FOR_SAVES = (
    "Is a save still broken after a mod was removed, and this tool refused it, called it healthy, or fixed it without\n"
    f"curing it? Please send that save, so the next version fixes it too: {REPORT_URL}\n"
    "(or the Bugs tab of the tool's Nexus page). A 2.5 save that hangs on the loading screen is wanted too.\n"
    "To make a short report to paste there: cp2077-save-fixer report <save name> (or type the name when the tool asks)."
)


def _blurbs():
    """What the tool fixes, in words, from the fault list: "a", "a and b", "a, b and c"."""
    names = [f.blurb for f in FAULTS]
    return names[0] if len(names) == 1 else ", ".join(names[:-1]) + " and " + names[-1]


def _saves_in(folder):
    folder = Path(folder)
    if (folder / "sav.dat").is_file():
        return [folder]
    return sorted((p for p in folder.iterdir() if (p / "sav.dat").is_file()), key=lambda p: p.name.lower())


def check(folders):
    folders = folders or [fixer.default_saves_folder()]
    reports = []
    for f in folders:
        if not Path(f).is_dir():
            print(f"{f}: no such folder")
            continue
        for save in _saves_in(f):
            r = fixer.check_folder(save)
            reports.append(r)
            print(r.text())
    n = {s: sum(1 for r in reports if r.state == s) for s in ("broken", "healthy", "refused", "not checked")}
    skipped = f", {n['not checked']} not checked" if n["not checked"] else ""
    print(f"\n{len(reports)} saves: {n['broken']} broken, {n['healthy']} healthy, {n['refused']} refused{skipped}")
    if n["broken"]:
        print("To fix one, close the game and run: cp2077-save-fixer fix <save name>   (it writes a new save beside it)")
    print("\n" + ASK_FOR_SAVES)
    return 0


def _resolve(save, saves=None):
    """A save folder from a folder path or a save's name in `saves` (default: the game's saves folder); None (said) when
    there is none."""
    path = Path(save)
    if not path.is_dir() and not path.is_absolute() and len(path.parts) == 1:
        path = (saves or fixer.default_saves_folder()) / save
    if not (path / "sav.dat").is_file():
        print(f"{save}: no save folder there (expected a folder holding sav.dat)")
        return None
    return path


def windows_clipboard_bytes(text):
    """Text as the Windows clipboard holds it (CF_UNICODETEXT): UTF-16LE, no byte order mark, ending in a NUL."""
    return text.encode("utf-16-le") + b"\x00\x00"


def _windows_copy(text):
    """Set the clipboard through the Win32 API. clip.exe needs a byte order mark to read UTF-16, and then pastes it
    as an invisible U+FEFF before the text (seen 30 Nov 2026)."""
    import ctypes
    from ctypes import wintypes

    user32, kernel32 = ctypes.WinDLL("user32", use_last_error=True), ctypes.WinDLL("kernel32", use_last_error=True)
    user32.OpenClipboard.argtypes, user32.SetClipboardData.argtypes = [wintypes.HWND], [wintypes.UINT, wintypes.HANDLE]
    user32.SetClipboardData.restype = wintypes.HANDLE
    kernel32.GlobalAlloc.argtypes, kernel32.GlobalAlloc.restype = [wintypes.UINT, ctypes.c_size_t], wintypes.HGLOBAL
    kernel32.GlobalLock.argtypes, kernel32.GlobalLock.restype = [wintypes.HGLOBAL], ctypes.c_void_p
    kernel32.GlobalUnlock.argtypes, kernel32.GlobalFree.argtypes = [wintypes.HGLOBAL], [wintypes.HGLOBAL]
    data = windows_clipboard_bytes(text)
    handle = kernel32.GlobalAlloc(0x0002, len(data))  # GMEM_MOVEABLE
    if not handle:
        return False
    ptr = kernel32.GlobalLock(handle)
    if not ptr:
        kernel32.GlobalFree(handle)
        return False
    ctypes.memmove(ptr, data, len(data))
    kernel32.GlobalUnlock(handle)
    if not user32.OpenClipboard(None):
        kernel32.GlobalFree(handle)
        return False
    try:
        user32.EmptyClipboard()
        if not user32.SetClipboardData(13, handle):  # CF_UNICODETEXT; the clipboard owns the memory once set
            kernel32.GlobalFree(handle)
            return False
    finally:
        user32.CloseClipboard()
    return True


def copy_to_clipboard(text):
    """Put text on the clipboard; False (never an exception) when this machine has no way to."""
    try:
        if sys.platform == "win32":
            return _windows_copy(text)
        else:
            tools = (["pbcopy"], ["wl-copy"], ["xclip", "-selection", "clipboard"])
            cmd = next((t for t in tools if shutil.which(t[0])), None)
            if cmd is None:
                return False
            data = text.encode("utf-8")
        return subprocess.run(cmd, check=False, input=data, capture_output=True, timeout=10).returncode == 0
    except (OSError, subprocess.SubprocessError):
        return False


def open_link(url):
    webbrowser.open(url)


def make_report(save, saves=None):
    """Print the report for SAVE, copy it, show both links. Returns the GitHub link worth opening, or None."""
    path = _resolve(save, saves)
    if path is None:
        return None
    text = report.make(path)
    print("\n" + text + "\n")
    if copy_to_clipboard(text):
        print("The report is copied: paste it into your bug report.")
    else:
        print("The report could not be copied; select the block above and copy it by hand.")
    link = report.github_link(text, path.name)
    if len(link) > MAX_LINK:
        link = report.ISSUE_URL
        print("The report is too long for a link, so this GitHub link opens the form empty; paste the report into it:")
    else:
        print("Report it on GitHub (the form opens with the report filled in):")
    print(f"  {link}")
    print(f"Or in the Bugs tab of the Nexus page:\n  {report.NEXUS_BUGS}")
    return link


def fix(save, to=None):
    path = _resolve(save)
    if path is None:
        return 2
    try:
        r = fixer.fix_folder(path, dst=to)
    except fixer.Refused as e:
        if str(e).startswith("nothing to fix"):
            print(f"{path.name}: {e}")
            return 3
        print(f"{path.name}: refused: {e}")
        print("\n" + ASK_FOR_SAVES)
        return 2
    print(r.text())
    print(f"Load {r.destination.name} in the game; keep {path.name} until you have seen {' and '.join(r.after_fix)}.")
    return 0


def _typed_folder(text):
    """The folder a player typed or pasted by its full path (Explorer's "Copy as path" adds quotes), or None."""
    path = Path(os.path.expandvars(text.strip().strip('"').strip()))
    return path if path.is_absolute() and path.is_dir() else None


def _has_saves(folder):
    """True when folder holds saves, or is one; when not, says so."""
    try:
        found = folder.is_dir() and bool(_saves_in(folder))
    except OSError as e:
        print(f"{folder} could not be read ({e.strerror}).")
        return False
    if not found:
        print(f"No saves in {folder}.")
    return found


def _ask_folder(ask):
    """Ask where the saves are until a folder holding some is given; None when the player gives up."""
    while True:
        reply = ask(
            "\nAre your saves somewhere else? Type or paste the full path of the folder they are in, or press Enter to close: "
        ).strip()
        if not reply:
            return None
        folder = _typed_folder(reply)
        if folder is None:
            print(f"{reply!r} is not a folder's full path.")
        elif _has_saves(folder):
            return folder


def _offer_report(ask, saves):
    """The last prompt of the guided run: a save's name makes a report, Enter closes, and another saves folder is returned."""
    name = ask(
        "\nType a save's name for a report to paste into a bug report, the full path of another saves folder to check it,"
        " or press Enter to close: "
    ).strip()
    if not name:
        return None
    folder = _typed_folder(name)
    if folder and not (folder / "sav.dat").is_file():
        return folder if _has_saves(folder) else saves
    link = make_report(str(folder or name), saves)
    if link and ask("Open the GitHub form in your browser now? (y/N): ").strip().lower() in ("y", "yes"):
        open_link(link)
    ask("Press Enter to close.")
    return None


def _choose(broken, saves, ask):
    """Offer the broken saves by number and fix the one chosen: (exit code, the other saves folder typed instead or None)."""
    print("\nBroken saves (fixable):")
    for k, r in enumerate(broken, 1):
        print(f"  {k}) " + "\n     ".join(r.text().splitlines()))
    reply = ask(
        "\nClose the game first. Number of the save to fix, or the full path of another saves folder (Enter for none): "
    ).strip()
    if not reply:
        print("Nothing fixed; nothing written.")
        return 0, None
    if reply.isascii() and reply.isdecimal() and 1 <= int(reply) <= len(broken):
        code = fix(str(broken[int(reply) - 1].folder))
        if code == 0:
            print("\n" + ASK_FOR_SAVES)
        return code, None
    folder = _typed_folder(reply)
    if folder:
        return 0, folder if _has_saves(folder) else saves
    print(f"{reply!r} is not one of the numbers; nothing written.")
    return 2, None


def _guided_in(saves, ask):
    """Check one saves folder and offer its broken saves: (exit code, the next folder to check or None to close)."""
    reports = [fixer.check_folder(s) for s in _saves_in(saves)]
    for r in reports:
        if r.state != "broken":
            print(r.text())
    broken = [r for r in reports if r.state == "broken"]
    code = 0
    if broken:
        code, other = _choose(broken, saves, ask)
        if other:
            return code, other
    else:
        print(f"\nNo broken saves among the {len(reports)} in {saves}.")
        print("\n" + ASK_FOR_SAVES)
    return code, _offer_report(ask, saves)


def guided(ask=input):
    """No arguments: check the game's saves folder, or another the player gives, and fix the broken save chosen."""
    print(
        f"Cyberpunk 2077 save fixer: repairs saves that removed mods left broken (today: {_blurbs()}).\n"
        "It never changes a save; a fix is written as a new one.\n"
    )
    saves = fixer.default_saves_folder()
    if not saves.is_dir():
        print(f"No saves folder at {saves}.")
        saves = _ask_folder(ask)
    elif not _has_saves(saves):
        saves = _ask_folder(ask)
    code = 2
    while saves:
        code, saves = _guided_in(saves, ask)
    return code


def main(argv=None, ask=input):
    if argv is None:
        argv = sys.argv[1:]
    # a save name the console's code page cannot print must not fail the run (after a save was written)
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(errors="backslashreplace")
    if not argv:
        return guided(ask)
    ap = argparse.ArgumentParser(
        prog="cp2077-save-fixer", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    sub = ap.add_subparsers(dest="cmd", required=True)
    c = sub.add_parser("check", help="list saves as healthy, broken or refused (read only)")
    c.add_argument("folders", nargs="*")
    f = sub.add_parser("fix", help="write a fixed copy of a save to a new save")
    f.add_argument("save")
    f.add_argument("--to", help="the new save folder (default: the next free ManualSave-N beside the save)")
    r = sub.add_parser("report", help="print a short report on a save to paste into a bug report, and copy it")
    r.add_argument("save")
    args = ap.parse_args(argv)
    if args.cmd == "check":
        return check(args.folders)
    if args.cmd == "report":
        return 0 if make_report(args.save) else 2
    return fix(args.save, args.to)


if __name__ == "__main__":
    sys.exit(main())
