# Photos

[← Guide](README.md)

![The Photos page: sols of Perseverance with their photo counts on the left, the photos of one camera as thumbnails in the middle, and the chosen photo's preview and details on the right: when it was taken, the Mars local time, the site and drive, its position, where the camera pointed, and a link to NASA's page](../.github/readme/photos.png)

The **Photos** tab (or <kbd>Ctrl</kbd>+<kbd>2</kbd>) browses the photo folder without a file manager.

- **Browse:** choose a rover, then a sol (with its number of photos), then a camera, or type a sol into *Go To Sol*
  (it opens that sol, or the nearest one). While a download runs, *Newest Downloads* lists the photos as they arrive.
  Click *Sol* or *Photos* above the list to sort by it; click again to reverse. The *Favorites* and *Flipbooks* tabs
  above the list have [their own lists](favorites-and-flipbooks.md).
- **Thumbnails:** *Thumbnail Size* makes them bigger or smaller. Arrow keys move between photos.
- **Details:** the chosen photo's preview, rover, sol, camera, size and file, and the details looked up online (see
  [below](#when-and-where-each-photo-was-taken)). *Show in Folder* opens it in your file manager.
- **Panel widths:** drag the edge beside *Browse* or *Details* to make it wider or narrower (the preview grows with
  Details); double-click the edge for the usual width. The widths are kept.
- **The bottom bar** on this page has **Play** for the [flipbook](favorites-and-flipbooks.md#flipbooks) instead of the
  download's *Preview* and *Start*. While a download or look-up runs, its *Pause Download* and *Stop* buttons stay
  there too, next to what it's doing.

## Choosing several photos

As in File Explorer: <kbd>Ctrl</kbd>+click adds or removes one, <kbd>Shift</kbd>+click chooses a run, dragging draws a
rectangle around photos, <kbd>Ctrl</kbd>+<kbd>A</kbd> chooses all. Right-click a photo (or the chosen photos) to add
them to Favorites or to a flipbook, copy them (to paste into a flipbook), *View Full Size* or *Show in Folder*.

<img src="../.github/readme/photos_select.png" width="520" alt="Seven photos chosen with Shift+click, and the right-click menu: Add 7 Photos to Favorites, Add 7 Photos to Flipbook (open, with New Flipbook… and a saved flipbook), Copy, View Full Size and Show in Folder">

## Full size

*View Full Size*, a click on the preview, or a double-click on a thumbnail. The mouse wheel zooms, dragging moves the
photo, and a double-click switches between *Fit* and *Actual Size*. *Previous* and *Next* (or the arrow keys) step
through the camera's photos; <kbd>Esc</kbd> goes back.

In a small window the photo gets the room: *Details* steps aside, and in a very small one so does *Browse*. Both are back
in the thumbnails, or in a larger window.

![A photo at full size, with Previous, Next, Fit, Actual Size and Favorite above it, and the flipbook bar below it: Play, Speed, Loop, Skip Odd Sizes, Reverse, Export and Save Flipbook](../.github/readme/photo_full.png)

## When and where each photo was taken

This is looked up online the first time you open a sol, for all its photos at once, and kept in the app data folder,
so it shows instantly after that (also offline). It shows the time taken (UTC) and on Mars, the site and drive (the
rover's place along its route), the position from the site's starting point, where the camera pointed, the filter, and
a link to the photo's NASA page. Curiosity and Perseverance use a few Mars Vista requests per sol (an API key is
needed); Spirit and Opportunity use NASA's archive.

*Download > Get Details for Downloaded Photos…* looks up every sol in the folder ahead of time. It can be stopped at
any point; the next run carries on from there.

When a photo has no details of its own, a button under the details offers what can be done: **Look Up Again** (the sol
is looked up once more, which catches photos added since and look-ups that went wrong), **Try Again** after a look-up
failed, or **Add API Key…** when the key is missing. Some files, such as old thumbnails, match no photo NASA still
lists; those keep the details of their sol as a whole.

### How photos are matched to their details

- Photos downloaded by this version are recorded as they're saved, so their details need no matching.
- Photos already in the folder are matched to NASA's list by their exact file size, never by their order. Photos that
  match no single NASA photo (for example old thumbnails, or copies from NASA's former image gallery) show details for
  the sol as a whole, and say so.
- Downloading more photos into a sol looks it up again the next time it's opened.
- The details belong to the photo folder: after moving the folder, sols are looked up again.

## Keyboard shortcuts

| Key | In the thumbnails | At full size |
|---|---|---|
| Arrow keys | Move between photos | Previous or next photo (also *Page Up*, *Page Down* and *Space*) |
| *Home*, *End* | First or last photo | First or last photo |
| *Enter*, or a double-click | View full size | A double-click switches between *Fit* and *Actual Size* |
| *Esc* | | Back to the thumbnails |
| **F** | Add to Favorites, or remove | Add to Favorites, or remove |
| **P** | Play as a flipbook, or pause | Play, or pause |
| *Ctrl+A* | Choose all photos | |
| *Ctrl+C* | Copy the chosen photos or frames | |
| *Ctrl+V* | Paste after the chosen frame (in a flipbook) | |
| *Delete* | Take the chosen frames out of a flipbook (never deletes photos) | |
| *Ctrl+1*, *Ctrl+2* | The Download or Photos page | The Download or Photos page |
