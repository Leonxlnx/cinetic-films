# Firefox · Name This Jelly

A camera at 3,700 metres spots a glowing jellyfish. Keep it in view while you look for a name.

[Film](https://raw.githubusercontent.com/Leonxlnx/cinetic-films/main/Firefox.mp4) · [Production](build.py) · [Picture](paint.py) · [Sound](mix.py) · [Timeline](../../catalog/cues/firefox.json) · [Credits](credits.md) · [All films](../../README.md)

2,700 frames at 60 fps · 46 cues · Garage Baker · 1000 Handz

## Production notes

These notes describe the original workstation. Paths to raw media, proofs and generated outputs refer to local files. See [the build guide](../../BUILD.md) for what the source checkout includes.

[Watch the film](https://raw.githubusercontent.com/Leonxlnx/cinetic-films/main/Firefox.mp4) · Poster (`poster.jpg`) · [Credits and source links](credits.md) · [Direction](direction.md)

An independent desktop Firefox study. A NOAA remotely operated vehicle records an animal 3,700 metres below the surface. A visitor keeps the film playing above several pages, works through a French field guide and uses Firefox to bring the animal and the illustration together. One square capture completes a personal dive log.

The recording, still photographs, recorded dive track and seabed elevations come from NOAA. The web publications, field illustration and notebook are original demonstration material on reserved example addresses. The identification appears in the translated guide. The map shows the dive as a whole, without assigning a precise sighting location to the animal.

## Inside the cut

The full edit runs for exactly 2,700 frames at 60 fps. All frame numbers start at zero. The visible controls follow Firefox 161.0 on Windows, with an English interface and the Nova appearance. The example setup has a custom New Tab wallpaper and shortcuts, the Screenshots button on the toolbar and a sidebar that can expand on hover. The guide tabs and notebook are already open when the film begins.

The animated camera, focus and movement between layouts were directed for this film. Both languages of the guide were written for the demo. No personal browser profile or screen recording was used.

| Frame | Action |
| ---: | --- |
| 83 | Open the dive from a New Tab shortcut |
| 380 | Pop the playing film out into Picture-in-Picture |
| 567 | Turn on vertical tabs |
| 675 | Expand the Field guides tab group |
| 1128 | Open Firefox Translations and translate the French guide |
| 1620 | Add a split view to put the moving specimen and the guide side by side |
| 2152 | Use Firefox Screenshots to copy a selected area into the log |

The signature lands on the last chord at frame 2616. The poster uses frame 2050 from the paired view.

## Rebuild on the production workstation

From the workspace root in PowerShell, run

```powershell
.\.venv\Scripts\python.exe projects\firefox\build.py
```

The dispatcher queues each production stage in sequence. It rebuilds the illustration, relief, water, deinterlaced source fields and audio from the local sources. It samples all ten reels at native size, assembles their lossless video in order, encodes the master once, then checks the result. It replaces the generated files in this project. The build uses the workspace’s Python environment, FFmpeg and FFprobe, Windows’ installed Segoe UI faces, the shared job gate and the local Cinetic Studio review scripts. It makes no network requests.

| Option | Purpose |
| --- | --- |
| `--check` | Record local source hashes and installed tool versions |
| `--cached` | Keep prepared illustrations, relief, wallpaper and source fields while remaking audio, reels and master |
| `--proof` | Render a smaller full-length 60p proof from the prepared artwork and fields |
| `--review` | Inspect an existing native master and refresh its reports |

For a single reel after a local change, use the shared gate from the workspace root. This example replaces the name-reveal reel and reassembles the master using the other existing reels and locked mix.

```powershell
.\.venv\Scripts\python.exe projects\queue_run.py firefox -- .\.venv\Scripts\python.exe projects\firefox\master.py reel reveal --force
.\.venv\Scripts\python.exe projects\queue_run.py firefox -- .\.venv\Scripts\python.exe projects\firefox\production.py finish
```

## Editing guide

| Area | Files |
| --- | --- |
| Complete timeline, frame and feature labels | `film.py`, `edition.py`, [edit.json](edit.json) |
| Opening, floating film and sidebar | `opening.py`, `lift.py` |
| Page changes, French and English typesetting | `lookup.py`, `life.py` |
| Split view, registration, pause and result | `pair.py`, `lower.py` |
| Firefox Screenshots, clipboard and sidebar | `buttons.py`, `capture.py`, `rail.py` |
| Chart, notebook and paste | `enigma.py`, `record.py`, `entry.py` |
| Browser appearance, video controls and menus | `browser.py`, `player.py`, `controls.py`, `nova.py` |
| Source fields, original ink drawing and water | `footage.py`, `specimen.py`, `water.py` |
| Camera, type outlines and motion sampling | `paint.py`, `camera.py`, `render.py`, `probe.py` |
| Music edit, recorded effects and source tests | `score.py`, `mix.py`, `verify_audio.py` |
| Reels, production and inspection | `master.py`, `production.py`, `screening.py`, `registration.py`, `optics.py` |

The NOAA recording contains two interleaved exposures per 29.97 fps frame. `footage.py` restores the upper field first using BWDIF. The player runs the resulting 59.94 fields per second at 60, in a 645-frame two-angle loop. The live picture reaches source field 1530 when the visitor pauses. The tab strip and the player use separate camera paths, so the same film continues through changes of page and layout.

The last clipboard image is rendered from the actual selected 576 × 576 CSS-pixel rectangle at double density. The log animates it on the same curve as the drag. The trace uses the chart’s local projection and the length of the simplified path.

## Checking the master

[Verification](verification.json) records the decoded frame count, neighboring-frame check, loudness, peak, source timing and hashes. [Native review positions](details.json) are zero-based `[frame, x, y]` triples at 1920 × 1080. The review report (`review/report.json`) records the decoded checks and the sample sheet index.

[Authored cues](cues.json) include both mechanical and underwater events. [Direct source matches](matches.json) use excerpts decoded from the mouse and keyboard recordings at 48 kHz mono. Each excerpt goes to Cinetic Studio’s matching tool before effects, retiming or gain. It searches within 85 ms of the picture contact on the actual AAC decode. The separate `cuts/final-shaped.json` uses edited hydrophone sounds. Those secondary comparisons are excluded from the direct-source tally.

The delivery pass checks cadence, decoded frame count, stream tags, picture and audio lengths, timing, loudness and peak. A full rebuild can also produce optional 360 px comparisons, native crop sheets, mono and registration studies using `optics.py` and `screening.py`.

The production target is progressive H.264, 1920 × 1080, 60 fps, square pixels, limited-range Rec. 709, stereo 48 kHz AAC and front-loaded MP4 metadata. `work/reels` contains the exact encoder arguments, sample counts and hashes. The preparation record is in `work/inputs.json`.

## Attribution

Use [the full credits](credits.md) with the film. For its description, include **Garage Baker by 1000 Handz · [1000Handz.com](https://1000handz.com/) · [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) · Edited, mixed and synchronized to picture.** Keep working audio, reference files and internal test cuts in the local project.

