<p align="center">
  <img src=".github/readme/banner.png" alt="A small rover with big blue eyes on the red sand of Mars, the sun rising behind the hills" width="100%">
</p>

<h1 align="center">Red Dawn</h1>

<p align="center">
  <b>Bring Mars home.</b><br>
  Downloads the raw photos taken by NASA's four Mars rovers, and plays them back like a film.
</p>

<p align="center">
  <a href="https://github.com/cincottash/RedDawn/releases/latest/download/RedDawn.exe"><img src="https://img.shields.io/badge/Download_for_Windows-3B82F6?style=for-the-badge" alt="Download for Windows" height="40"></a>
</p>

<p align="center">
  <a href="docs/README.md"><b>Guide</b></a> ·
  <a href="docs/getting-started.md"><b>Getting started</b></a> ·
  <a href="#linux-experimental"><b>Linux</b></a>
</p>

<p align="center">
  <img src=".github/readme/film.gif" alt="Photos from Perseverance download one sol after another. Then the Photos page plays the flipbook Landing on Mars: the ground comes closer, photo by photo, until the rover touches down" width="100%">
</p>

## How it works

1. **Choose.** Pick a photo folder and the rovers you want: **Curiosity**, **Perseverance**, **Spirit** and
   **Opportunity**.
2. **Download.** Press **Start**. The photos come straight from NASA, sorted by rover, sol (a day on Mars) and camera.
3. **Look.** Open the **Photos** page and browse. Press <kbd>P</kbd>, and photos taken a moment apart play like a film.

## One sol on Mars

<p>
  <picture>
    <source media="(max-width: 600px)" srcset=".github/readme/phone-new.png">
    <img src=".github/readme/row-new.png" alt="It fetches only what's new. Run it again and it adds the photos that are new or missing. Choose the rovers, the cameras and the sols (days on Mars)." width="100%">
  </picture>
</p>

<p>
  <picture>
    <source media="(max-width: 600px)" srcset=".github/readme/phone-browse.png">
    <img src=".github/readme/row-browse.png" alt="Every sol, photo by photo. Open a rover, a sol and a camera, and there are the photos. No digging through folders." width="100%">
  </picture>
</p>

<p>
  <picture>
    <source media="(max-width: 600px)" srcset=".github/readme/phone-details.png">
    <img src=".github/readme/row-details.png" alt="It knows when and where. The time on Earth and on Mars, the rover's place along its route, and where the camera pointed." width="100%">
  </picture>
</p>

<p>
  <picture>
    <source media="(max-width: 600px)" srcset=".github/readme/phone-night.png">
    <img src=".github/readme/row-night.png" alt="It works while you sleep. Set a limit if you like. When it's reached, the download waits, then carries on by itself." width="100%">
  </picture>
</p>

**Also in the box:** favorites with notes · flipbooks saved as animated GIF or WebP · an estimate before you
download · 61 themes · English and Spanish · a command line for scheduled updates

## Download

**[RedDawn.exe](https://github.com/cincottash/RedDawn/releases/latest/download/RedDawn.exe)** for Windows. One file,
nothing to install.

Curiosity and Perseverance need a free API key from [marsvista.dev](https://marsvista.dev). Spirit and Opportunity
need none.

> [!NOTE]
> Windows may warn about an unknown publisher, because the app isn't code-signed. Choose **More info → Run anyway**.

### Linux (experimental)

**[RedDawn-x86_64.AppImage](https://github.com/cincottash/RedDawn/releases/latest/download/RedDawn-x86_64.AppImage)**
is checked automatically before each release, but hasn't been tried much on real Linux desktops. How to start it, and
what it needs: **[Red Dawn on Linux](docs/linux.md)**.

On a Mac, it runs [from the source code](docs/development.md#running-from-the-source-code).

## Guide

**[Getting started](docs/getting-started.md)** · **[Downloading](docs/downloading.md)** ·
**[Photos](docs/photos.md)** · **[Favorites and flipbooks](docs/favorites-and-flipbooks.md)** ·
**[Options](docs/options.md)** · **[Reference](docs/reference.md)** · **[Command line](docs/command-line.md)** ·
**[Building from source](docs/development.md)**

Found a bug or have an idea? [Open an issue](https://github.com/cincottash/RedDawn/issues).

## License

Copyright © 2026 cincottash. [GNU General Public License v3.0](LICENSE): anyone may use, copy, modify and share it; a
modified version must be released under the same license, with its source code. Photos: NASA/JPL-Caltech.
[Credits](docs/reference.md#credits).
