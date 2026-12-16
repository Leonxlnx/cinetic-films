# MacBook Air · Take Flight

One blue butterfly becomes a trio. Follow the clip from the first keystroke to the last edit in Final Cut Pro.

[Film](https://raw.githubusercontent.com/Leonxlnx/cinetic-films/main/MacBook-Air-M5.mp4) · [Production](src/master.py) · [Picture](src/film.py) · [Sound](src/audio.py) · [Timeline](../../catalog/cues/air.json) · [Credits](credits.md) · [All films](../../README.md)

2,700 frames at 60 fps · 93 cues · Too Fly · Ketsa

## Production notes

These notes describe the original workstation. Paths to raw media, proofs and generated outputs refer to local files. See [the build guide](../../BUILD.md) for what the source checkout includes.

An independent 45-second motion study of the sky blue 13-inch MacBook Air with M5. A creator trims a blue morpho shot, adds two butterflies in Final Cut Pro and plays the finished miniature film. The hinge, wings and individual key presses share one rhythm.

[Watch the local master](https://raw.githubusercontent.com/Leonxlnx/cinetic-films/main/MacBook-Air-M5.mp4) · Poster (`poster.jpg`) · [Music and source credits](credits.md) · Production log (`WORKLOG.md`)

Music by [Ketsa.uk](https://ketsa.uk/). [“Too Fly” by Ketsa](https://freemusicarchive.org/music/Ketsa/cc-by-free-to-use-for-anything/too-fly/) via Free Music Archive, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Edited, sped up, mixed and synchronized. The last chord has no added sound effects.

## The cut

All frame numbers start at zero. Time ranges include the first frame and stop before the second.

| Frames | Action |
| --- | --- |
| 0–150 | A moving reflection on the aluminum, the display opening in time with a pair of articulated wings, then the physical F4 key. |
| 150–454 | F4 becomes the Spotlight magnifier. The search for Morpho opens a Finder gallery. A short sequence of selections finds Azure.mov. |
| 454–908 | Space opens Quick Look. The editor takes one second from each end of the seven-second original, leaving five seconds. The acceptance and closing of Quick Look are compressed into a cut to the saved file. |
| 908–1200 | The editor holds the file, switches to Final Cut Pro with Command–Tab, drops Azure immediately after Detail and marks a source range for Amber. |
| 1200–1529 | Q connects Amber, then a drag from the browser connects Pearl. The viewer shows both of the new layers over Azure. A focus shift connects the Command and 6 keys. |
| 1529–1800 | The editor increases the global saturation of Amber in the Color inspector, moves to the start of the project and chooses full-screen playback. |
| 1800–2175 | The actual 375-frame project plays. Its last shots pull out through the same screen plane. |
| 2175–2368 | The camera crosses the headphone socket in profile and the polished lid mark. |
| 2368–2700 | The trio returns head-on. A final wingbeat frames the guitar phrase. The product name begins to appear at 2496 and reaches its final position at 2545. |

**How the five-second file makes a 6.25-second project**  
The already-open project has 75 frames of Detail and a music bed. The trimmed 300-frame Azure follows Detail in the primary storyline. They total 375 frames, or six seconds and 15 frames at 60 fps. Amber starts at project frame 125 and Pearl at 180. Both are transparent, already-positioned animations with their own entrance motion. Their selected source ranges end at project frame 375. They do not extend the edit. The neutral Color Wheels correction on Amber is already present. The music waveform is derived from these same 6.25 seconds of the score.

The source and project timeline (`proof/edit-continuity.json`) gives the in and out points of all four clips. `src/continuity.py` checks the pose of each butterfly on all 375 pictures against the corresponding source frame, including the trim and the final saturation setting.

The depicted Mac, keyboard, materials, glass, operating system, editor and media are original animated reconstructions based on public references. macOS Tahoe 26 and Final Cut Pro 12.4 are the visual targets. The machine is an interpretation, and the operations are shortened for the edit. No live desktop, account or private library was used. This is an independent editorial study without Apple sponsorship or a claim about processing speed. See [credits](credits.md) for sources, rights and attribution details.

## Rebuild here

Run from the root of the shared workspace in PowerShell. This invokes the workspace queue automatically and uses only one heavy job at a time.

```powershell
.venv/Scripts/python.exe projects/air/src/master.py --tag another-cut --prepare
```

The optional `--prepare` pass regenerates wing maps, thumbnails, the digital desktop, source strips and stereo mix. Omit it to use the current local assets. The three picture jobs cover frames 0–607, 608–1199 and 1200–2699. The join step copies the H.264 streams, encodes the stereo master to AAC and verifies the result. A repeated tag validates existing segment hashes before resuming. Unfinished attempts remain under `output`. A new verified file appears there under the chosen tag. This command leaves the current `final.mp4` intact.

For individual jobs, pass `--steps 1`, `--steps 2`, `--steps 3` or `--steps join` with the same tag. The original master was reviewed before `--seal` copied the verified files into this directory. The optional `--deliver` does that at the end of a new build. Both options preserve an existing delivery if its contents differ.

To verify the current master again without rebuilding its frames, run the following command.

```powershell
.venv/Scripts/python.exe projects/queue_run.py air -- .venv/Scripts/python.exe projects/air/src/quality.py
```

The build uses the local Python environment, FFmpeg and ffprobe, an OpenGL 3.3 context and the Cinetic Studio analysis scripts. The preinstalled environment includes ModernGL 5.13, Skia Python 144.1, uharfbuzz 0.57, NumPy 2.5, SciPy 1.18, Pillow 13 and OpenCV 5.1. The shared typefaces and mark come from `projects/assets`. The stage analyzer defaults to `cinetic-studio/scripts` and accepts a different directory in `CINETIC_SCRIPTS`. No desktop automation or network access occurs during the build.

## Editing map

| Files under `src` | Purpose |
| --- | --- |
| `deck.py`, `hardware.py`, `device.*`, `stage.frag`, `optics.frag` | Parametric enclosure in millimeters, key geometry and legends, pivot, lighting, glass and depth of field |
| `scales.py`, `rig.py`, `morpho.*`, `studio.frag` | Pigment, veins, articulated four-wing rig, body and optical response |
| `takes.py`, `film.py` | Source movie timing and the 375-frame edit |
| `glass.py`, `finder.py`, `quicklook.py` | Custom desktop, shaped type, controls, pointer, panels and player |
| `cut_tools.py`, `cut_tracks.py`, `workspace.py`, `wheels.py` | Final Cut Pro workspace, clips, waveform and Color inspector |
| `open_air.py`, `gallery_motion.py`, `trim.py`, `cut_motion.py`, `release.py` | Animation, camera framing, key travel, action and final composition |
| `score.py`, `audio.py` | Six source passages, speed change, Foley edits, placement, mixing and loudness |
| `notes.py`, `blocking.py`, `clearance.py`, `matches.py`, `quality.py` | Cue map, projected controls, wing contours, audio checks and decoded proofs |
| `render.py`, `master.py` | Frame sampling, encoding, serial build, digest checks and assembly |

`assets` holds generated artwork. `private` contains source recordings and working audio. `ref` contains visual research, public documents and source receipts. `proof` and `output` hold local studies and intermediate renders. Raw recordings, the artist's catalog and the research copies are excluded from viewer delivery.

## Checks

- [cues.json](cues.json) lists editorial actions and source timing in frame order. A subframe is a fraction of one frame, with 800 audio samples per picture at 48 kHz.
- [matches.json](matches.json) compares 46 edited, filtered and retimed dry recordings against the complete decoded AAC using the Cinetic Studio source correlation test. The music and synthesized air remain in the mix. A positive offset locates the strongest correlation after the picture target within an 85-millisecond window. Percussion under a quiet hit can produce a false maximum. Weak and ambiguous results are inconclusive.
- The separate `matches-with-music-removed.json` in the proof directory repeats the same search after subtracting the reconstructed music bed, including its gain automation. A control test repeats the search on the music alone. These model-assisted diagnostics do not alter any direct measurement. The test also compares the final five seconds of the stereo mix with the isolated music.
- [sources.json](sources.json) records source links, licenses and SHA-256 digests. [verification.json](verification.json) records the master hash, stream properties, packet checks, decoded picture review, loudness, poster frame and source-correlation summary.
- The director's map (`proof/director.json`) gives the shot starts, twelve precise crop centers and editorial changes. Projected contacts (`proof/blocking.json`) checks the position of each pointer press and the travel of the seven visible key presses. Wing clearance (`proof/wing-clearances.json`) estimates silhouette spacing in the artwork before the display is projected into the studio shot.
- The verification proof directory contains six decoded contact sheets, consecutive 320 × 180 native crops at fifteen interaction points, four groups of transition frames at phone width, full-frame change measurements and poster comparisons. All of these picture checks use decoded video.

