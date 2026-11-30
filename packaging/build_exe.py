"""Build the desktop app as a single Windows .exe with PyInstaller.

The .exe carries its own private copy of Python and the libraries, so it runs on a computer without Python and
downloads nothing to start. Each build goes into a new dated folder, so earlier builds are never overwritten:

  <out>/build-<date-time>/RedDawn.exe

PyInstaller's scratch files are kept in a temporary folder inside <out> that is removed when the build ends, so
the build folder holds only the .exe.

Run it with Python 3.10 or newer, from the project folder:

  python packaging/build_exe.py --out C:/path/to/builds

If that Python doesn't have the app's libraries and PyInstaller, a build environment is set up for it in
<out>/build-venv the first time (see build_env.py).
"""
from __future__ import annotations

import argparse
import os
import subprocess
import sys
import tempfile
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "rover_scraper")
NAME = "RedDawn"

# Not used by the app; leaving them out keeps the .exe small.
EXCLUDES = ["tkinter", "unittest", "pydoc", "doctest", "pytest", "pyflakes", "setuptools", "pip"]


def build(out: str) -> str:
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    from make_icon import write_ico
    with tempfile.TemporaryDirectory(prefix="pyinstaller-work-", dir=out) as work:
        ico = os.path.join(work, "icon.ico")
        write_ico(ico)                                     # the .exe's own icon (the rocket), not PyInstaller's default
        args = [sys.executable, "-m", "PyInstaller", os.path.join(SRC, "gui.py"),
                "--name", NAME, "--onefile", "--windowed", "--noconfirm", "--clean", "--icon", ico,
                "--paths", SRC,
                "--add-data", f"{os.path.join(SRC, 'check.svg')}{os.pathsep}.",
                "--add-data", f"{os.path.join(SRC, 'check_dark.svg')}{os.pathsep}.",
                "--add-data", f"{os.path.join(ROOT, 'packaging', 'icon.svg')}{os.pathsep}.",
                "--add-data", f"{os.path.join(SRC, 'i18n', 'es.json')}{os.pathsep}i18n",     # the Spanish text
                "--hidden-import", "PySide6.QtSvg",          # draws the tick in checkboxes (an SVG image)
                "--distpath", out, "--workpath", work, "--specpath", work]
        for module in EXCLUDES:
            args += ["--exclude-module", module]
        print("Building the single-file app...", flush=True)
        subprocess.run(args, check=True)
    return os.path.join(out, NAME + ".exe")


def main() -> int:
    p = argparse.ArgumentParser(description="Build RedDawn.exe.")
    p.add_argument("--out", required=True, help="folder for builds; each build gets a new subfolder (~40 MB)")
    args = p.parse_args()
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import build_env
    build_env.ensure(os.path.abspath(args.out))
    out = os.path.join(os.path.abspath(args.out), time.strftime("build-%Y%m%d-%H%M%S"))
    os.makedirs(out)
    exe = build(out)
    print(f"Built: {exe} ({os.path.getsize(exe) / 1024 ** 2:.0f} MB)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
