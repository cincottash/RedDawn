# Favorites and flipbooks

[← Guide](README.md)

## Favorites

![The Favorites tab: All Favorite Photos and two favorite folders in the list, and five starred photos with their notes as captions](../.github/readme/favorites.png)

- **A photo, or several:** *Add to Favorites* in the details or when you right-click, *Favorite* at full size, or the
  <kbd>F</kbd> key. With several photos chosen, these add all of them (or take them all out). Favorites get a star on
  their thumbnail and a *Note* box in the details; the note becomes the thumbnail's caption in *All Favorite Photos*.
- **A sol or camera folder:** right-click it in the *Sols* list. Favorite folders are listed in the *Favorites* tab;
  choosing one goes there. Right-click one to edit its note or remove it.
- The **Favorites** tab's *All Favorite Photos* shows the favorite photos of every rover.
- *File > Import Favorites…* adds favorites from a text list with one `Rover/sol/CAMERA/number` per line (the number,
  or the camera and number, can be left out for a whole folder), then an optional note. It shows what it will add, and
  which lines it didn't understand, before adding anything.

Favorites are kept in the app data folder by rover, sol, camera and number, so they still apply after the photo folder
moves.

## Flipbooks

Photos taken a moment apart play like a film: a landing, the arm moving, the sky changing.

1. **Choose what to play:** select several photos in the grid (<kbd>Shift</kbd>+click a run), or just one photo to
   play its whole camera folder. Open them at full size.
2. Click **Play** under the photo or at the bottom right (or press <kbd>P</kbd>). A selection plays from its first
   photo, a camera folder from the photo shown.
   - **Speed** is 1–30 photos a second; **Loop** starts again after the last photo; **Reverse** plays backwards.
   - **Skip Odd Sizes** skips photos that aren't the size of the first one: NASA's folders often mix small thumbnails
     and cut-out parts in with the full photos, which makes the film jump.
   - Photos play in the order they were taken when that's known, otherwise in their numbers' order.
3. **Save Flipbook…** keeps exactly those photos, in that order, with the speed and options, in the *Flipbooks* tab.
   You can also right-click selected photos and pick *Add to Flipbook > New Flipbook…*, or a saved flipbook to add
   them to its end.

Frames are read a little ahead of the one shown; on a slow disk the flipbook pauses rather than skipping photos.

### Export as GIF or WebP

<img align="right" width="380" src="../.github/readme/flipbook_export.png" alt="The Export Flipbook window for the flipbook Mastcam-Z rocks: Format GIF, Size 720 px, Speed 6 photos/s with Loop on, 15 frames, 720 × 524 pixels, and Export… and Close">

**Export…** saves what Play plays, with its order, speed, loop and *Skip Odd Sizes*, at 480, 720 or 1080 pixels or the
photos' own size:

- **Animated GIF:** plays almost everywhere, 256 colors per frame.
- **Animated WebP:** full color, smaller, plays in web browsers.

*Cancel* leaves no half-written file.

<br clear="right">

### Editing a saved flipbook

![A saved flipbook's frames in the Flipbooks tab, three of them chosen, and the right-click menu for frames: Remove 3 Frames from Flipbook, Duplicate, Copy, Paste After, Move Earlier, Move Later, Reverse All Frames and Play From Here](../.github/readme/flipbook_edit.png)

Choose it in the *Flipbooks* tab (it plays), then click **Edit Frames** to see its frames as thumbnails, in order.

- **Delete** takes frames out (the photos themselves are never deleted).
- **Ctrl+C** and **Ctrl+V** copy frames (or photos from any sol) and paste them after the chosen frame.
- Right-clicking a frame offers *Duplicate*, *Move Earlier*, *Move Later*, *Reverse All Frames* and *Play From Here*.

Changes to a saved flipbook, its speed and options included, are saved as you make them; *Save as New…* keeps a copy.
Right-click a flipbook in the list to rename or delete it.
