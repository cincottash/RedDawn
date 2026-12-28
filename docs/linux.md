# Red Dawn on Linux (experimental)

[← Guide](README.md)

The Linux app is checked automatically before each release, but not yet tried much on real Linux desktops: please
[report](https://github.com/cincottash/RedDawn/issues) what doesn't work.

## Start it

1. Download **[RedDawn-x86_64.AppImage](https://github.com/cincottash/RedDawn/releases/latest/download/RedDawn-x86_64.AppImage)**
   (an [AppImage](https://appimage.org), about 70 MB: one file, nothing to install).
2. Run `chmod +x RedDawn-x86_64.AppImage`, then start it (or tick *Allow executing file as program* in its *Properties*
   and double-click it).

## What it needs

- **64-bit Intel/AMD Linux from about 2022 on:** Ubuntu 22.04 or newer, Debian 12, Fedora 36 and similar.
- **FUSE:** if it says FUSE is missing, install it (`sudo apt install libfuse2` on Ubuntu/Debian) or run the app with
  `--appimage-extract-and-run`.
- **A keyring for the API key:** it's kept in your desktop's keyring (GNOME Keyring or KWallet); without one, the key
  has to be entered each session.

The [app data folder](options.md#the-app-data-folder) is suggested in `~/.local/share/RedDawn/`.

On another kind of computer, or an older Linux, run it
[from the source code](development.md#running-from-the-source-code).
