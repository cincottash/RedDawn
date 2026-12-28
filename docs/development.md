# Development

[← Guide](README.md)

## Running from the source code

Needed for the [command line](command-line.md), and on macOS. You need **Python 3.10 or newer**
([python.org](https://www.python.org/downloads/)) and [Git](https://git-scm.com/downloads). Once, set up a private
Python environment in the project's `.venv` folder with the libraries the app needs:

```bat
git clone https://github.com/cincottash/RedDawn
cd RedDawn
py -3 -m venv .venv
.venv\Scripts\pip install -r requirements.txt
```

Then start the desktop app from the project folder with:

```bat
.venv\Scripts\python rover_scraper\gui.py
```

On macOS or Linux, use `python3 -m venv .venv`, `.venv/bin/pip` and `.venv/bin/python`. If `py -3` or `python3` picks a
Python older than 3.10, name the version instead, such as `py -3.12` or `python3.12`.

## The standalone app

The desktop app is packaged with [PyInstaller](https://pyinstaller.org) into one file per system, attached to each
[release](https://github.com/cincottash/RedDawn/releases). Each carries its own private copy of Python and the libraries
it needs, so it runs without Python and downloads nothing to start. The standalone app is the desktop app only; the
command line runs from the source code.

- **Windows: `RedDawn.exe`** (about 45 MB). Each time it starts it unpacks itself into Windows' temporary folder (about
  90 MB); that copy is removed when it closes. Task Manager and the file's *Properties* show it as Red Dawn, with its
  version.
- **Linux (experimental): `RedDawn-x86_64.AppImage`** (about 70 MB). See [Red Dawn on Linux](linux.md).

## Building it yourself

You need Python 3.10.1 or newer and a copy of the project (`git clone`, as above). No other setup is needed: the first
build sets up its own Python environment with the libraries and PyInstaller, in `build-venv` inside the `--out` folder
(a minute or two, about 250 MB). Later builds into the same folder reuse it, and update it when the requirements change.
If the Python you run it with already has them installed, it's used as is.

The Windows `.exe`, on Windows, from the project folder:

```bat
py -3 packaging\build_exe.py --out C:\path\to\builds
```

The Linux AppImage, on 64-bit Linux, from the project folder, with
[appimagetool](https://github.com/AppImage/appimagetool/releases). It runs on distributions at least as new as the one
it's built on:

```sh
python3 packaging/build_appimage.py --out ~/builds --appimagetool /path/to/appimagetool
```

Each build goes into a new dated subfolder of `--out`. The release builds use Python 3.10. A `.exe` built by hand takes
its version from git (for example `1.6.14-2-gabc1234`: two commits after v1.6.14); `--version 1.6.15` sets it instead.

## Checking a build

Both options work on the finished apps, and neither opens a window or uses your settings:

- `--self-check` tries the parts a build could lack without it showing at the start (the Spanish texts, picture formats,
  flipbook export, HTTPS, key storage) and lists them. The Windows `.exe` prints nothing on the command line:
  `RedDawn.exe --self-check result.txt` writes the list to a file.
- `--screenshot window.png` draws the window into a picture.

## Automatic builds and releases

`.github/workflows/build-apps.yml` builds both apps on GitHub (the `.exe` on Windows, the AppImage on Ubuntu 22.04) and
checks that each has all its parts and starts:

- **Pull requests:** builds are kept for 14 days as downloads on the run's page (*Actions* tab), so changes can be tried
  before merging. Nothing is published.
- **Every merge into `main`:** the same, then a release is published with both apps, tagged with the next version
  (v1.3.0 → v1.3.1 → v1.3.2, and so on). For a bigger step, put `[minor]` (v1.4.0) or `[major]` (v2.0.0) in the pull
  request's title (or its commit's title). The version is settled before the builds, so the `.exe` carries it; merges
  made in quick succession each get their own number, and *Latest* always marks the highest version.
- **A version tag pushed by hand** (`git tag v2.0.0` then `git push origin v2.0.0`) publishes exactly that version.

## Code layout

All program code is in `rover_scraper/`:

- `gui.py`: the desktop app. `main.py` and `cli.py`: the command line.
  `cards.py`: cards that are dragged, locked and resized (and the panels' edges).
- `api.py`: the Mars Vista client. `pds.py`: NASA's archive, for Spirit and Opportunity.
- `scraper.py`: checks sols and downloads what's missing. `plan.py`: works out what a sol is missing.
- `download.py`: downloads that never overwrite existing files.
- `scan.py`: Library Status (quick scan and full check).
- `ratelimit.py`: counts Mars Vista requests, and the optional download limit.
- `photo_page.py`: the Photos page. `photo_library.py`: finds the photos in the folder.
  `count_cache.py`: keeps the photo counts between starts. `image_read.py`: reads photos without making the window wait
  for the disk. `photo_details.py`: looks up when and where photos were taken, and keeps the details.
  `favorites.py`: favorites and saved flipbooks. `flipbook.py`: the flipbook player and its controls.
  `flipbook_export.py`: saving a flipbook as an animated GIF or WebP file.
- `slow_moments.py`: notes the moments the window stops responding, and what it was doing.
- `self_check.py`: checks that a packaged app has all its parts.
- `state.py`: the app data folder, and the photos NASA won't serve. `settings.py`: the app's saved settings.
- `language.py`: the app's language: `T("…")` gives a text in the language in use, from `i18n/es.json` (each entry: the
  English, its Spanish, and a note where the same English means two things).
- `check.svg` and `check_dark.svg`: the tick drawn in checkboxes (white, or dark on light accent colors).

Packaging: `packaging/build_exe.py` (Windows), `packaging/build_appimage.py` (Linux), `packaging/build_env.py` (sets up
the build's Python environment when needed), `packaging/make_icon.py` and `packaging/icon.svg` (the app icon), and
`packaging/requirements-build.txt` (the build tools, pinned).
