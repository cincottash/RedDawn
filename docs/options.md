# Options

[← Guide](README.md)

## Cards

Every card can fold to its title bar with its *Hide* link (*Show* opens it again), and the app remembers which are
folded. Cards can also be **dragged** to another place, in their column or the other one (Activity above Progress, or
into the left column): take a card by its title or any empty part of it. The card shows faint where it will land, and
the other cards slide aside to make room. A column scrolls while a card is held near its top or bottom.

- The **padlock** in a card's title row locks that card at the top of its column: it stays there, and the other cards
  move below it. Several locked cards stack in the order they were locked. Click the padlock again to unlock the card.
- Tick **Lock Cards** in the top bar to keep every card where it is.
- Drag the **edge between the columns** to make the left one wider or narrower (double-click it for the usual width).
- The order, the columns, the padlocks and the width are kept; *View > Reset View Options* puts them back.

## Every menu item

<img src="../.github/readme/menu_file.png" alt="The File menu with its Settings submenu"> <img src="../.github/readme/menu_download.png" alt="The Download menu">

<img src="../.github/readme/menu_help.png" alt="The Help menu">

- **File:** Choose Photo Folder… (Ctrl+O), Open Photo Folder, Import Favorites… (see
  [Favorites](favorites-and-flipbooks.md#favorites)), **Settings** (Language: English or Español; Change App Data
  Folder…; Reset Settings to Defaults…), Quit (Ctrl+Q).
- **Download:** Start, Pause, Stop, Quick Scan, Full Check… and Preview (the same as the buttons), *Get Details for
  Downloaded Photos…* (see [Photos](photos.md#when-and-where-each-photo-was-taken)), and *Retry Photos Unavailable at
  NASA (Next Run)*, which tries all photos NASA wouldn't send again on the next run.
- **View:** Download Page (Ctrl+1), Photos Page (Ctrl+2), Theme, **Units** (Data: Auto, KB, MB, GB or TB; Speed: Auto,
  KB/s, MB/s or Mbit/s; Speed Averaged Over: 5, 10, 30 or 60 seconds), Show Activity Log, Detailed Activity Log (a
  line for every sol checked and every photo saved or skipped), Lock Cards (the same as the box in the top bar),
  Window Opacity, Reset View Options.
- **Help:** Mars Vista Website, Open App Data Folder, Report a Problem (the project's GitHub issues), About.

## Resetting

*Reset Settings to Defaults* resets rovers, cameras, the sol ranges, parallel downloads, the download limit and the
retry option. The photo folder, the API key, the language, the app data folder, scan results and request counts are
kept.

View options have their own reset: *Reset View Options* puts units, speed averaging, the theme, the activity log,
folded cards, the order and columns of the cards, Lock Cards and the cards' padlocks, the widths of the panels, window
opacity, the thumbnail size and the order of the sols list back to their defaults. Favorites and flipbooks are never
reset.

## Themes

<img align="right" width="380" src="../.github/readme/menu_theme.png" alt="View > Theme: the Space, Dark Themes and Light Themes groups, then Match Operating System, with the Space themes open">

*View > Theme* has 61 themes in three groups (**Space**, made for this app; **Dark Themes**; **Light Themes**), then
**Match Operating System**. The app starts in *Dark*.

Point at a theme to see it on the window; click to keep it. Closing the menu without clicking goes back to the theme
you had.

<br clear="right">

## Language

![The Red Dawn window in Spanish: Descarga and Fotos tabs, Bloquear tarjetas, the Carpeta de fotos, Clave de API, Róveres and Opciones cards, Estado de la biblioteca, Progreso, Uso de la API de Mars Vista and Actividad, with the activity log in Spanish](../.github/readme/screenshot-es.png)

The app speaks **English** or **Spanish** (neutral Latin American Spanish). Choose it at the first start, or any time
in *File > Settings > Language* (each language is listed under its own name: *English*, *Español*). The choice is saved
at once; the app offers to restart, since the window shows the new language after a restart.

Everything the window shows is translated: pages, cards, menus, messages, tooltips, the activity log, camera names and
month names. Your folders, flipbook names and notes stay as you wrote them, and switching the language keeps the order
of the cards and which ones are folded. Qt's own buttons and dialogs (Yes, No, Cancel, the file picker) follow the
language too. Technical error details from NASA's or Mars Vista's servers stay as the server sent them. Numbers keep
the same format in both languages (`1,203,410`). *Reset Settings to Defaults* keeps the language.

## Window opacity

![View > Window Opacity: an Opacity slider at 100 %](../.github/readme/menu_opacity.png)

*View > Window Opacity* makes the whole app see-through: the window, its menus and dropdown lists, dialogs and
tooltips. Everything changes as the slider moves (30–100 %). While it's below 100 %, *Browse…* opens the app's own
folder picker instead of the system's, because the system's can't be see-through.

## The app data folder

The app keeps a few files of its own in its *app data folder*, never in your photo folder:

- settings, scan results and Mars Vista request counts;
- the list of photos unavailable at NASA (`unavailable.json`);
- the photo details looked up for the Photos page (`photo_details.db`). They grow with your library: roughly
  200–250 MB once all of Curiosity's and Perseverance's photos have theirs;
- the Photos page's photo counts (`photo_counts.db`), so they show at once at the next start, and only folders that
  changed are counted again;
- your favorites and flipbooks (`favorites.json`);
- `slow_moments.log`: if the window ever stops responding for half a second or more, it notes when, for how long and
  what the app was doing (at most 256 KB), which helps find the cause.

*Help > Open App Data Folder* opens it.

**Where it is:** you choose the folder on first run; it can be on any drive. The suggested place is
`%LOCALAPPDATA%\RedDawn\` on Windows and `~/.local/share/RedDawn/` on macOS and Linux. Which folder you chose is
remembered for your user account (in the Windows registry under `HKCU\Software\RedDawn`, or in
`~/.config/RedDawn/data_folder` on macOS and Linux), and the command line uses the same folder. A folder chosen while
the app was called Rover Image Scraper (remembered under `RoverImageScraper`) is found and kept, wherever it is.

**To move it**, use *File > Settings > Change App Data Folder*: the files are copied (the originals are left where they
were) and the app restarts.

**To keep nothing between launches**, tick *Don't Keep App Data* in that window. Settings, scan results and counters
then live in a temporary folder that's deleted when the app closes, and every launch starts fresh. The trade-off:
request counts restart at zero each time, so the app can't keep you under Mars Vista's limits across restarts, and
photos unavailable at NASA are tried again on each run. Downloaded photos are always kept.
