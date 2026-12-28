# Reference

[← Guide](README.md)

## Where your photos go

```
<photo folder>/
  Curiosity/
    3786/
      MAST/
        0.jpg
        1.jpg
        ...
      NAVCAM/
        0.jpg
        ...
  Perseverance/
    ...
```

The app never overwrites, renames or deletes files in your photo folder. It only adds new ones.

## What each number means

- **Library Status:** for each rover, what's in your folder (sols, photos, size) and what's available online (the
  latest sol, and the sols and photos you don't have yet). For Spirit and Opportunity the number of photos isn't known
  until each sol is looked at, so only sols are shown. Not every sol has photos (for example during solar conjunction,
  when the Sun blocks communication with Earth), so *To Download* can be fewer than the latest sol. If you've
  downloaded since the last scan, a note says the numbers are out of date until you scan again.
- **Photos Downloaded** and **Data Downloaded:** in this run.
- **Already Had:** photos that were already in your folder (in sols that were already complete, or found while filling
  in a sol).
- **Unavailable at NASA:** photos NASA's image servers won't send (HTTP 403 or 404), usually older images NASA no
  longer serves. They can't be downloaded, so the app remembers them and skips them on later runs instead of counting
  them as missing.
- **Speed**, **Photo Rate** and **Average Speed**, **Errors**, **Elapsed**, and **Time Left:** an estimate for the
  rover being downloaded, based on how fast sols went by over the last two minutes. With *Limit Downloads* on, it also
  allows for the limit: it uses how many photos the recent sols needed, at the pace the limit allows. While the
  download waits for a limit, Time Left counts down instead of being measured. It can change noticeably when the run
  moves from sols you already have (fast) to new ones (slower, since they're downloaded).
- **Mars Vista API Usage:** requests used this hour and today, counted by the app. *NASA Archive* counts requests for
  Spirit and Opportunity, which have no limit.

## How it decides what to download

- The layout is `<photo folder>/<Rover>/<sol>/<CAMERA>/<n>.<type>`. Within each camera folder, photos are numbered
  0, 1, 2… in the order the source lists them.
- The extension (almost always `.jpg`) comes from the file's own contents, never guessed from its name or web address,
  so your file manager can show previews. Only real photos (JPEG, PNG, GIF or TIFF) are saved: if a server sends
  something else in place of a photo, such as a "502 Bad Gateway" error page, it's tried again a few times and then
  counted as an error and listed under *Show Problems*. It's not saved, so the next run sees the photo as missing and
  downloads it.
- Files named just `<n>`, as older versions saved them, count toward a folder's total too, and the app never renames
  them.
- For each sol it compares the number of photos on disk with the number the source lists, camera by camera. Sols that
  match are skipped quickly. A camera folder with too few photos gets only the ones it's missing, numbered after the
  highest existing file.
- A run that's stopped keeps every finished photo and leaves no half-written files. Start again to continue.
- Mars Vista requests are counted so the app slows down before a limit and waits if the server asks it to. Photo
  downloads and everything for Spirit and Opportunity don't count toward Mars Vista's limits.
- For Spirit and Opportunity, each sol's photos are read from NASA's archive folders: the full-frame, downsampled and
  sub-frame images (thumbnails and calibration images are left out). Sols without photos are answered in a fraction of
  a second.
- Photos NASA won't serve are remembered in the app data folder (`unavailable.json`), so they aren't counted as
  missing on every run.

### Good to know

- **Spirit and Opportunity folders that came from somewhere else are left as they are.** If a Spirit or Opportunity
  camera folder holds photos that weren't downloaded from NASA's archive (for example copies from NASA's public image
  gallery, which are brightened and a slightly different size), the app can't tell which archive photos it already
  contains. Rather than add copies of photos you have, it leaves such folders alone (logged as `KEEP`). Sols and
  cameras missing entirely are still downloaded, and folders the app started itself are completed as usual.
- **Extra files in a folder count as photos.** The app counts every numbered file in a camera folder. If a folder
  contains extra numbered files from another tool (thumbnails, for example), it can look complete even though a photo
  is missing.

## Credits

Red Dawn is free software: you can redistribute it and/or modify it under the terms of the
[GNU General Public License version 3](../LICENSE) (GPL-3.0). If you distribute a modified version, it must also be
released under the GPL-3.0 with its source code.

It uses [PySide6 / Qt](https://www.qt.io/qt-for-python) (LGPL-3.0), [requests](https://requests.readthedocs.io)
(Apache-2.0) and [keyring](https://github.com/jaraco/keyring) (MIT). The photos themselves are NASA's (image credit:
NASA/JPL-Caltech).

Many of the *Dark Themes* and *Light Themes* are based on the colors of these open-source color schemes, by their
authors (adjusted slightly so every theme looks distinct): Nord, Dracula, Solarized, Gruvbox, One Dark / One Light,
Tokyo Night, Catppuccin, Rosé Pine, Everforest, Kanagawa, Ayu, Palenight, Night Owl, Cobalt2, Synthwave '84, Tomorrow,
Monokai and Zenburn.
