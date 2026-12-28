# Downloading

[← Guide](README.md)

## Rovers and cameras

<img align="right" width="300" src="../.github/readme/rovers.png" alt="The Rovers card: a sol range for each rover, and Perseverance's cameras open with three of them unticked">

Tick a rover to include it. *Cameras* opens its list of cameras, so you can leave out the ones you don't want.
Unticking a rover unticks its cameras; ticking it again brings back the cameras you had.

*Sols* takes a range of its own for each rover: *From*, *To* or both. Leave them blank for all sols. A line under the
rover says so when its range has nothing to download, such as a *From* after its latest sol.

<br clear="right">

## Options

<img align="right" width="300" src="../.github/readme/options.png" alt="The Options card: Check Existing Sols for Missing Photos, Limit Downloads to 500 photos per hour, and Parallel Downloads">

- **Check Existing Sols for Missing Photos:** also fill in gaps in sols you already have (slower). Untick it to
  download only sols newer than your newest.
- **Limit Downloads:** at most this many photos per minute, hour or day. When the limit is reached, the download
  waits and carries on by itself. With 500 per hour, no 60-minute stretch has more than 500 photo downloads. Typing a
  number or choosing a period turns the limit on; untick the box to turn it off.
- **Advanced > Parallel Downloads:** photos downloaded at once (1–16, default 6).

<br clear="right">

## Library Status

![The Library Status card: sols, photos and size on disk for all four rovers, and the latest sol, what's left to download and gaps found online](../.github/readme/library.png)

What's in your folder and what's online, for every rover, ticked or not. *Quick Scan* counts both for the ticked
rovers; the others keep the numbers from their last scan. *Full Check* also finds gaps inside the sols you have; it
uses about one Mars Vista request per sol, so it asks first.

## Preview

<img align="right" width="380" src="../.github/readme/preview.png" alt="The Preview window: new sols, new photos, gap fills and size for each rover, and the Mars Vista requests needed">

**Preview** estimates what a download would add, where it goes, the free space there, and how many Mars Vista
requests it needs, without downloading anything. *Start Now* starts it.

<br clear="right">

## Progress and API usage

![The Progress card after a finished download](../.github/readme/progress.png)

![The Mars Vista API Usage card: requests this hour and today, and NASA archive requests](../.github/readme/usage.png)

*Latest Photo* shows the newest photo saved; *Show on Photos Page* opens it there.

*Unavailable at NASA* counts photos NASA's servers won't send; they're remembered and skipped on later runs. Mars
Vista allows 10,000 requests an hour and 100,000 a day. Near a limit, a banner in the theme's warning color shows when
the run resumes, and it carries on by itself.

Every other number is explained in the [Reference](reference.md#what-each-number-means).

## Pause, Stop and changing settings

- **Pause** finishes the photos in progress and remembers where it was. **Resume** carries on from that sol.
- **Stop** (or closing the app) ends the run. Finished photos are always kept.
- **During a download**, *Parallel Downloads* and *Limit Downloads* can change and apply at once. Rovers, cameras and
  the sol ranges are locked until the run ends.
- **Paused, then changed:** if you change rovers, cameras or the sol ranges while paused, Resume asks whether to carry
  on with the original choices or start a new download with the new ones.
