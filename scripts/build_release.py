"""Build the release: a one-file exe (PyInstaller), smoke-tested on a synthetic broken save, zipped with its readme.

  uv run --group build python scripts/build_release.py

Writes out/release/cp2077-save-fixer-<version>.zip. Exits non-zero if the exe fails its smoke test.
"""

import shutil
import subprocess
import sys
import tempfile
import tomllib
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "out"
NAME = "cp2077-save-fixer"


def build_exe():
    work = OUT / "pyinstaller"
    shutil.rmtree(work, ignore_errors=True)
    subprocess.run(
        [
            sys.executable,
            "-m",
            "PyInstaller",
            "--onefile",
            "--console",
            "--noconfirm",
            "--clean",
            "--name",
            NAME,
            "--distpath",
            str(work / "dist"),
            "--workpath",
            str(work / "build"),
            "--specpath",
            str(work),
            str(ROOT / "src" / "cp2077_save_fixer" / "__main__.py"),
        ],
        check=True,
    )
    return work / "dist" / f"{NAME}.exe"


def smoke(exe):
    """Run the exe itself on a synthetic broken save: check sees it broken, fix writes a healthy new save."""
    sys.path.insert(0, str(ROOT / "tests"))
    import synth

    from cp2077_save_fixer import fixer

    with tempfile.TemporaryDirectory() as tmp:
        saves = Path(tmp)
        synth.write_folder(saves / "QuickSave-1", synth.save_with_cc(synth.female_cc(("underpants",))))
        out = subprocess.run([str(exe), "check", str(saves)], capture_output=True, text=True, check=True).stdout
        if "1 saves: 1 broken" not in out:
            sys.exit(f"smoke: check did not report the broken save:\n{out}")
        dst = saves / "ManualSave-0"
        r = subprocess.run(
            [str(exe), "fix", str(saves / "QuickSave-1"), "--to", str(dst)], capture_output=True, text=True, check=False
        )
        if fixer.is_game_running():
            if r.returncode != 2 or "running" not in r.stdout:
                sys.exit(f"smoke: with the game running, fix did not refuse:\n{r.stdout}{r.stderr}")
            print("smoke: the game is running; fix refused as it must (the fix path is covered by the tests)")
            return
        if r.returncode != 0:
            sys.exit(f"smoke: fix failed ({r.returncode}):\n{r.stdout}{r.stderr}")
        state = fixer.check_folder(dst).state
        if state != "healthy":
            sys.exit(f"smoke: the fixed save reads as {state}")
        print("smoke: check and fix passed on a synthetic broken save")


def main():
    version = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))["project"]["version"]
    exe = build_exe()
    smoke(exe)
    rel = OUT / "release"
    rel.mkdir(parents=True, exist_ok=True)
    z = rel / f"{NAME}-{version}.zip"
    with zipfile.ZipFile(z, "w", zipfile.ZIP_DEFLATED) as zf:
        zf.write(exe, f"{NAME}/{NAME}.exe")
        zf.write(ROOT / "docs" / "release-readme.txt", f"{NAME}/README.txt")
        zf.write(ROOT / "LICENSE", f"{NAME}/LICENSE.txt")
    print(f"{z} ({z.stat().st_size // 1024} KiB)")


if __name__ == "__main__":
    main()
