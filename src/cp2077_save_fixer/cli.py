"""cp2077-save-fixer: find and fix Cyberpunk 2077 saves that removed mods left broken (today: V's invisible torso).

  cp2077-save-fixer check [FOLDER ...]   read only: list each save as healthy, broken (fixable) or refused, with why.
                                         FOLDER is a save folder or the saves folder; default the game's saves folder.
  cp2077-save-fixer fix SAVE [--to NEW]  write a fixed copy of SAVE (a save folder, or a save's name in the game's
                                         saves folder) to a new save, by default the next free ManualSave-N.
                                         SAVE itself is never changed. Close the game first.

Run with no arguments (as when the exe is double-clicked) it checks the game's saves folder, lists the broken saves and
fixes the one chosen.

Exit codes for fix: 0 fixed, 2 refused, 3 nothing to fix.
"""

import argparse
import sys
from pathlib import Path

from cp2077_save_fixer import fixer

REPORT_URL = "https://github.com/AlonRR/cp2077-save-fixer/issues/new?template=broken-save.yml"
ASK_FOR_SAVES = (
    "Is a save still broken after a mod was removed, and this tool refused it, called it healthy, or fixed it without\n"
    f"curing it? Please send that save, so the next version fixes it too: {REPORT_URL}\n"
    "(or the Bugs tab of the tool's Nexus page). A 2.5 save that hangs on the loading screen is wanted too."
)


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
    n = {s: sum(1 for r in reports if r.state == s) for s in ("broken", "healthy", "refused")}
    print(f"\n{len(reports)} saves: {n['broken']} broken, {n['healthy']} healthy, {n['refused']} refused")
    if n["broken"]:
        print("To fix one, close the game and run: cp2077-save-fixer fix <save name>   (it writes a new save beside it)")
    print("\n" + ASK_FOR_SAVES)
    return 0


def fix(save, to=None):
    path = Path(save)
    if not path.is_dir() and not path.is_absolute() and len(path.parts) == 1:
        path = fixer.default_saves_folder() / save
    if not (path / "sav.dat").is_file():
        print(f"{save}: no save folder there (expected a folder holding sav.dat)")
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
    print(f"Load {r.destination.name} in the game; keep {path.name} until you have seen the torso back.")
    return 0


def guided(ask=input):
    """No arguments: check the game's saves folder, offer the broken saves by number, fix the one chosen."""
    folder = fixer.default_saves_folder()
    print(
        "Cyberpunk 2077 save fixer: repairs saves that removed mods left broken (today: V's invisible first-person torso).\n"
        "It never changes a save; a fix is written as a new one.\n"
    )
    if not folder.is_dir():
        print(f"No saves folder at {folder}.")
        ask("Press Enter to close.")
        return 2
    reports = [fixer.check_folder(s) for s in _saves_in(folder)]
    for r in reports:
        if r.state != "broken":
            print(r.text())
    broken = [r for r in reports if r.state == "broken"]
    if not broken:
        print(f"\nNo broken saves among the {len(reports)} in {folder}.")
        print("\n" + ASK_FOR_SAVES)
        ask("Press Enter to close.")
        return 0
    print("\nBroken saves (fixable):")
    for k, r in enumerate(broken, 1):
        print(f"  {k}) {r.text()}")
    reply = ask("\nClose the game first. Number of the save to fix (Enter for none): ").strip()
    code = 0
    if not reply:
        print("Nothing fixed; nothing written.")
    elif reply.isascii() and reply.isdecimal() and 1 <= int(reply) <= len(broken):
        code = fix(str(broken[int(reply) - 1].folder))
        if code == 0:
            print("\n" + ASK_FOR_SAVES)
    else:
        print(f"{reply!r} is not one of the numbers; nothing written.")
        code = 2
    ask("Press Enter to close.")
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
    args = ap.parse_args(argv)
    if args.cmd == "check":
        return check(args.folders)
    return fix(args.save, args.to)


if __name__ == "__main__":
    sys.exit(main())
