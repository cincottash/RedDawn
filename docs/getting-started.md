# Getting started

[← Guide](README.md)

Red Dawn downloads the raw photos taken by NASA's four Mars rovers into a tidy folder on your computer. A *sol* is a
day on Mars, counted from the day the rover landed. Photos are organised by rover, sol and camera.

![The Red Dawn window in its default dark theme, after a download: the Download and Photos tabs at the top; the photo folder, API key, rovers and options on the left; library status, progress with the latest photo, Mars Vista usage and the activity log on the right](../.github/screenshot.png)

## Get the app

Download it from the [latest release](https://github.com/cincottash/RedDawn/releases/latest). It needs no Python and
installs nothing.

- **Windows:** download **RedDawn.exe** and double-click it. If Windows shows *"Windows protected your PC"* (the
  program isn't code-signed), click *More info*, then *Run anyway*.
- **Linux (experimental):** see [Red Dawn on Linux](linux.md).
- **macOS:** run it [from the source code](development.md#running-from-the-source-code).

Coming from **Rover Image Scraper** (version 1.6.10 or earlier)? Red Dawn is the same app under a new name. It finds
your settings, favorites, flipbooks, scan results and saved API key by itself, and keeps using the same app data
folder. You can delete the old `RoverImageScraper.exe`.

## First run

<img align="right" width="300" src="../.github/readme/language.png" alt="The first start's question, in English and Spanish: Choose a language, Elige un idioma, with English and Español">

The app first asks which language to use: **English** or **Español** (Spanish). The question is in both, so it can be
read either way. The answer is kept with the settings; see [Language](options.md#language) to change it later.

<br clear="right">

<img align="right" width="380" src="../.github/readme/setup.png" alt="The first-run window: App Data Folder, Don't Keep App Data, and an optional Photo Folder">

Then it asks where to keep its own small files (the [app data folder](options.md#the-app-data-folder): settings, scan
results and request counts) and, optionally, where to save photos. Each can be on any drive.

<br clear="right">

## The API key

Get a free Mars Vista API key at [marsvista.dev](https://marsvista.dev) and paste it into *API Key*. The app keeps it
in your system's credential store (Windows Credential Manager, the macOS Keychain or your Linux keyring), not in a
file. Keep it private: anyone with it can use your Mars Vista quota.

- **Curiosity and Perseverance** (both still exploring Mars) need the key. Their photos are listed by the free
  [Mars Vista API](https://github.com/james-langridge/mars-vista-api), which knows every raw photo NASA has published
  for them. The photos themselves download straight from NASA's image servers.
- **Spirit and Opportunity** (missions ended in 2010 and 2018) need no key. They come from NASA's
  [Planetary Data System (PDS) Imaging Node](https://pds-imaging.jpl.nasa.gov/), NASA's permanent archive of mission
  data.

## Your first download

1. Choose a **photo folder** and paste your **API key**.
2. Tick the **rovers** you want.
3. Click **Quick Scan** to see what's in the folder and what's online.
4. Optionally click **Preview** for an estimate.
5. Click **Start**. If Start is greyed out, the line beside it says what's missing.

Run it again later and it fetches only what's new or still missing, so it can keep a growing collection up to date.

Next: **[Downloading](downloading.md)** · **[Photos](photos.md)**
