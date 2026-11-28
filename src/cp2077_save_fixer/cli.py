"""cp2077-save-fixer: find and fix Cyberpunk 2077 saves where V's torso is invisible after a body mod was removed.

  cp2077-save-fixer check [FOLDER ...]   read only: list each save as healthy, broken (fixable) or refused, with why.
                                         FOLDER is a save folder or the saves folder; default the game's saves folder.
  cp2077-save-fixer fix SAVE [--to NEW]  write a fixed copy of SAVE (a save folder, or a save's name in the game's
                                         saves folder) to a new save, by default the next free ManualSave-N.
                                         SAVE itself is never changed. Close the game first.

Exit codes for fix: 0 fixed, 2 refused, 3 nothing to fix.
"""

import argparse
import sys
from pathlib import Path

from cp2077_save_fixer import fixer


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
        return 2
    print(r.text())
    print(f"Load {r.destination.name} in the game; keep {path.name} until you have seen the torso back.")
    return 0


def main(argv=None):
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
