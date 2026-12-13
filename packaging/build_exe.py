"""Build the desktop app as a single Windows .exe with PyInstaller.

The .exe carries its own private copy of Python and the libraries, so it runs on a computer without Python and
downloads nothing to start. Each build goes into a new dated folder, so earlier builds are never overwritten:

  <out>/build-<date-time>/RedDawn.exe

PyInstaller's scratch files are kept in a temporary folder inside <out> that is removed when the build ends, so
the build folder holds only the .exe.

The .exe carries Windows' version details, so Task Manager and the file's Properties show "Red Dawn" and the version
instead of a blank. The version is --version (the release workflow passes the release's number) or, without it,
worked out from git (for example 1.6.14-2-gabc1234: two commits after v1.6.14).

Run it with Python 3.10 or newer, from the project folder:

  python packaging/build_exe.py --out C:/path/to/builds [--version 1.6.15]

If that Python doesn't have the app's libraries and PyInstaller, a build environment is set up for it in
<out>/build-venv the first time (see build_env.py).
"""
from __future__ import annotations

import argparse
import os
import re
import subprocess
import sys
import tempfile
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "rover_scraper")
NAME = "RedDawn"                 # the file name: RedDawn.exe
TITLE = "Red Dawn"               # the name Windows shows (Task Manager, the file's Properties)
AUTHOR = "cincottash"

# Not used by the app; leaving them out keeps the .exe small.
EXCLUDES = ["tkinter", "unittest", "pydoc", "doctest", "pytest", "pyflakes", "setuptools", "pip"]


def git_version() -> str:
    """The version from the newest release tag, for builds made outside the release workflow: "1.6.14" on a
    release's own commit, "1.6.14-2-gabc1234" two commits later, "-dirty" added for changes not committed yet,
    "0.0.0" without git or tags."""
    try:
        r = subprocess.run(["git", "describe", "--tags", "--dirty", "--match", "v[0-9]*.[0-9]*.[0-9]*"], cwd=ROOT,
                           capture_output=True, text=True, timeout=30)
    except (OSError, subprocess.SubprocessError):
        return "0.0.0"
    return r.stdout.strip().lstrip("v") if r.returncode == 0 and r.stdout.strip() else "0.0.0"


def version_info(version: str) -> str:
    """PyInstaller's version file: the details Windows shows for the .exe. Windows' numeric version needs four
    numbers, so "1.6.15-test.42" becomes 1.6.15.0 there; the text fields keep the full version."""
    nums = [int(n) for n in re.findall(r"\d+", version.split("-")[0])[:3]]
    nums += [0] * (4 - len(nums))
    fields = {"CompanyName": AUTHOR, "FileDescription": TITLE, "FileVersion": version, "InternalName": NAME,
              "LegalCopyright": f"© {AUTHOR}. GNU GPL v3.", "OriginalFilename": NAME + ".exe",
              "ProductName": TITLE, "ProductVersion": version}
    strings = ",\n".join(f"          StringStruct({k!r}, {v!r})" for k, v in fields.items())
    return f"""VSVersionInfo(
  ffi=FixedFileInfo(filevers={tuple(nums)}, prodvers={tuple(nums)}, mask=0x3f, flags=0x0, OS=0x40004,
                    fileType=0x1, subtype=0x0, date=(0, 0)),
  kids=[
    StringFileInfo([
      StringTable('040904B0', [
{strings}
      ])
    ]),
    VarFileInfo([VarStruct('Translation', [1033, 1200])])
  ]
)
"""


def build(out: str, version: str) -> str:
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    from make_icon import write_ico
    with tempfile.TemporaryDirectory(prefix="pyinstaller-work-", dir=out) as work:
        ico = os.path.join(work, "icon.ico")
        write_ico(ico)                                     # the .exe's own icon (the rocket), not PyInstaller's default
        details = os.path.join(work, "version_info.txt")
        with open(details, "w", encoding="utf-8") as f:
            f.write(version_info(version))
        args = [sys.executable, "-m", "PyInstaller", os.path.join(SRC, "gui.py"),
                "--name", NAME, "--onefile", "--windowed", "--noconfirm", "--clean", "--icon", ico,
                "--version-file", details,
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
    p.add_argument("--version", help="the version Windows shows for the .exe, such as 1.6.15 (default: from git)")
    args = p.parse_args()
    version = (args.version or git_version()).lstrip("v")
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import build_env
    build_env.ensure(os.path.abspath(args.out))
    out = os.path.join(os.path.abspath(args.out), time.strftime("build-%Y%m%d-%H%M%S"))
    os.makedirs(out)
    exe = build(out, version)
    print(f"Built: {exe} ({os.path.getsize(exe) / 1024 ** 2:.0f} MB), version {version}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
