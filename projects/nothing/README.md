# Kiprill · A Print That Moves

Catch twelve instants of a kingfisher’s flight in one print. Tilt the paper to play them back.

[Film](https://raw.githubusercontent.com/Leonxlnx/cinetic-films/main/Kiprill.mp4) · [Production](delivery_video.py) · [Picture](bird.py) · [Sound](mix.py) · [Timeline](../../catalog/cues/nothing.json) · [Credits](credits.md) · [All films](../../README.md)

2,700 frames at 60 fps · 34 cues · Baryon · Grumplefunk

## Production notes

These notes describe the original workstation. Paths to raw media, proofs and generated outputs refer to local files. See [the build guide](../../BUILD.md) for what the source checkout includes.

An original 45-second launch film for a fictional instant motion camera. The kingfisher is modeled in three dimensions. Twelve views of one wing stroke share the same printed surface. Tilting the card changes the viewing angle and plays the stroke in either direction.

## Handoff

| File | Role |
| --- | --- |
| `final.mp4` | Native master, 1920 × 1080 at 60 fps with stereo AAC |
| `preview.mp4` | Complete 1280 × 720 review cut, before the final sound and optical adjustments |
| `poster.jpg` | Frame 2286 decoded from the native master |
| `credits.md` and `public.txt` | Public credits and the compact metadata credit |
| `edit.json` | Picture beats and first clear reads, with absolute frame indices |
| `details.json` | Native inspection coordinates in frame, x, y order |
| `cues.json` and `matches.json` | Scored contacts and evidence measured against decoded AAC |
| `proof/final-check.json` | Independent stream, seek, level, image and cadence measurements |
| `proof/final-playback.json` | Comparison of rectified printed images with the twelve original poses |
| `proof/final-read-390.png` | Four 390-pixel views decoded from the finished movie |
| `proof/final-carries.jpg` | Paired native details on either side of seven edits |
| `REPORT.md` | Delivered file hashes and results of the final checks |
| `print/` | Original stills, printable border and angular response for the companion gallery |
| `assets/Kiprill.svg` | Editable identity with outlined lettering |
| `inputs.json` | Expected hashes and source links for the ten external production files |

The review boards, alternate music cut, raw sources, working files and research material are production-only. For film handoff use the master, poster and credits. The print folder consists of original companion imagery.

## Rebuild

Run from the root of the existing workspace in PowerShell. Use the existing environment with OpenGL 3.3 or later, FFmpeg and FFprobe. Python and library versions appear in `inputs.json`. All source media needed for the master is local. The alternate recording in the private optical comparison is only used by the challenge command.

```powershell
.venv/Scripts/python.exe projects/nothing/provenance.py
.venv/Scripts/python.exe projects/nothing/diagnostics.py
```

The first command checks source hashes and available edit records. The second checks projection, control positions and the angle sequence without opening a graphics context. Use the shared queue for graphics, sound processing, rendering and full decode. Run one command at a time.

```powershell
.venv/Scripts/python.exe projects/queue_run.py nothing -- .venv/Scripts/python.exe projects/nothing/delivery_video.py challenge
.venv/Scripts/python.exe projects/queue_run.py nothing -- .venv/Scripts/python.exe projects/nothing/delivery_video.py draft
.venv/Scripts/python.exe projects/queue_run.py nothing -- .venv/Scripts/python.exe projects/nothing/delivery_video.py native 2286
```

The challenge writes the twelve static views and a private scored comparison in `proof/`. The comparison spans output frames 875 through 1429. The final two commands rebuild the complete stereo mix, video, metadata and checks from the current source. This includes the post-review changes to the sound. The native command also produces the poster and direct cue measurements. For the gallery views alone, replace `challenge` with `postcard`.

The renderer pipes samples to FFmpeg without an image sequence on disk. Three closed-GOP chapters live in `proof/cuts/`. The code checks the render settings, a source fingerprint, a file digest, the PTS clock and the video headers before reuse. An interrupted chapter can be rebuilt with the same command. A change to the score rebuilds the audio while valid picture checkpoints remain available. Chapter boundaries occur at frames 900 and 1800.

For an independent second decode, including join seeks, stream headers, timing, color, loudness, native crops, poster and direct source correlation, run the following command.

```powershell
.venv/Scripts/python.exe projects/queue_run.py nothing -- .venv/Scripts/python.exe projects/nothing/verify.py native
```

## Edit and construction

| Output frames | Principal controls and materials |
| --- | --- |
| 0–388 | `bird.py`, `plume.vert`, `plume.frag`, `opening.py`. Body profile, individual coverts and primaries, shoulder, elbow and wrist, depth pass from the key light, iris alignment and release |
| 389–899 | `views.py`, `words.py`, `slats.*`, `machine.py`, `bench.py`, `press.*`. Twelve temporal slices, shaped letter outlines, the rear review scale, an indexed wheel and a physical key |
| 900–1517 | `binding.py`, `paper.frag`, `plate.*`, `emulsion.glsl`. Impression, capillary front, inverse projection, continuous physical ridges and registered ink |
| 1518–2362 | `delivery.py`, `stock.frag`, `motion_rig.py`. One moving card, roller travel, angular sampling, reverse print and two-sided turn |
| 2363–2699 | `seal.py`, `seal.frag`, `typework.py`. The eye carries the bird out of the print. Three wing cuts collect into the centered identity |
| All | `shape.py`, `workshop.py`, `exposure.py`. Millimetre geometry, GPU materials, cut-aware subframe sampling and light accumulation |
| Sound | `rhythm.py`, `soundstage.py`, `mix.py`. Licensed music edit at 128 BPM, source excerpts, filtered impacts, optical harmonics and final mix at 48 kHz |

All picture cues use a zero-based 60 Hz clock. There are exactly 800 stereo samples per video frame. The first completely static frame of the closing mark is 2588. Its last position is 2699.

The `optics_watch.py` tests compare the old and revised cases for the impression and the optical pullback. The selected B treatment moves the initial P and the four letters after it to their own measured baselines. On the macro ridge shot, the modified shader integrates narrow box reflections and neighboring interlaced columns. In the master, just the outer parts of frames 1295 to 1331 receive up to six extra temporal samples. The original eight-sample shutter remains intact at the center.

The print uses a 74.00 × 49.36 mm body, a 69.60 × 42.96 mm image and a pitch of 0.29 mm. The small set of constants in `machine.py` and `binding.py` is shared by the optical close-up and control shots. The camera, display, print and optics are fictional designs. The surface reconstruction is for visualization.

## Reading the checks

The direct matching routine compares each edited source event with the actual decoded mix. A weak or ambiguous row stays labeled as such. A printed angle is counted as stable only when the center ray is comfortably inside one angular interval. The review script rectifies the four physical corners in decoded frames and independently identifies the closest original photograph from its color pattern. It also checks two light areas of the stock for visible periodic modulation.

`proof/final-overview.jpg`, `proof/final-detail.jpg` and `proof/final-moves-*.jpg` are decoded-picture inspections. The low-resolution change scan flags possible holds. Small movements within the dial, lettering and logo can fall below its full-picture change threshold. The composed type rests and the closing mark are intentional. The timing chart in `proof/final-timing.png` places the decoded picture and sound measurements on the 60 Hz clock. The support log is in `work-log.md`. The time accounting for the original design session is in `design-time.md`.
