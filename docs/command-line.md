# Command line

[← Guide](README.md)

The same downloads can run from a terminal, which is handy for scheduled updates. It runs from the source code: first
follow [Running from the source code](development.md#running-from-the-source-code), which creates the `.venv` folder
these commands use. Commands are run from the project folder; in the examples, replace `C:\path\to\MarsPhotos` with
your photo folder (on macOS or Linux, a path such as `~/MarsPhotos`). The folder must already exist.

```bat
:: First download into an empty folder (everything for all four rovers: well over a million photos and
:: several hundred gigabytes)
.venv\Scripts\python rover_scraper\main.py "C:\path\to\MarsPhotos"

:: Preview what would be downloaded, without writing anything
.venv\Scripts\python rover_scraper\main.py "C:\path\to\MarsPhotos" --dry-run

:: Update a folder that already has photos (adds missing photos only)
.venv\Scripts\python rover_scraper\main.py "C:\path\to\MarsPhotos" --allow-existing

:: Only one rover, only some sols
.venv\Scripts\python rover_scraper\main.py "C:\path\to\MarsPhotos" --allow-existing --rovers perseverance --sol-min 1000 --sol-max 1100
```

On macOS or Linux, use `.venv/bin/python rover_scraper/main.py ...`.

| Option | Meaning |
|---|---|
| `--rovers` | Comma-separated: `curiosity`, `perseverance`, `spirit`, `opportunity` (default: all four) |
| `--sol-min`, `--sol-max` | Sol range to check (default: all sols) |
| `--dry-run` | Show what would be downloaded; write nothing |
| `--allow-existing` | Required to add to a folder that already contains rover photos |
| `--new-only` | Only download sols newer than the newest one in the folder; don't check existing sols for gaps |
| `--cameras` | Comma-separated camera names to include, e.g. `NAVCAM,MAST` (default: all) |
| `--max-files N` | Download at most N photos per period (a rolling window); waits, then continues |
| `--per` | The period for `--max-files`: `minute`, `hour` (default) or `day` |
| `--workers` | Parallel downloads (default 6) |
| `--verbose` | Also list every sol checked and every photo saved or skipped |
| `--report <file>` | Save a JSON summary of the run |
| `--retry-unavailable` | Try again the photos NASA wouldn't send on earlier runs |

The command line writes in English. (The desktop app takes `--language en` or `--language es` to show one language for
that run only, without changing the saved choice.)

The command line uses the key saved by the desktop app. Without the app, set it as an environment variable instead,
then open a new terminal: `setx MARSVISTA_API_KEY your_key_here` on Windows, or `export MARSVISTA_API_KEY=your_key_here`
in your shell profile on macOS and Linux.
