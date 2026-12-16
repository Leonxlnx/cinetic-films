# Wefto · Sunday Fetch

Miso chases a full stop across an illustration. Pin the paws and repeat the knit as the canvas changes shape.

[Film](https://raw.githubusercontent.com/Leonxlnx/cinetic-films/main/Wefto-Sunday-Fetch.mp4) · [Production](build.py) · [Picture](film.py) · [Sound](mix.py) · [Timeline](../../catalog/cues/raycast.json) · [Credits](credits.md) · [All films](../../README.md)

2,700 frames at 60 fps · 37 cues · Make Funk · HoliznaCC0

## Production notes

These notes describe the original workstation. Paths to raw media, proofs and generated outputs refer to local files. See [the build guide](../../BUILD.md) for what the source checkout includes.

An original 45-second launch film for a fictional responsive illustration studio. The story follows Miso and a red ball through a single event identity.

## Files

| File | Purpose |
| --- | --- |
| [final.mp4](https://raw.githubusercontent.com/Leonxlnx/cinetic-films/main/Wefto-Sunday-Fetch.mp4) | Native delivery, 1920 × 1080 at 60 fps, 2700 pictures |
| `poster.jpg` | Frame 2218 decoded from that master |
| `preview.mp4` | Complete 1280 × 720 editorial preview at 60 fps |
| `media/relay.mp4` | The scored type exchange, vault, three returns and color change, frames 1134–1673 |
| `collateral/index.html` | Local responsive invitation viewer with four original SVG exports |
| `collateral/Miso.html` | Offline vector studio for a new width, stripe spacing and linked paint |
| [credits.md](credits.md) | Sources, permissions and changes |
| `public.txt` | Short credit text embedded in the movie |
| [edit.json](edit.json) | Story, exchange points, sample frames and readable holds |
| [details.json](details.json) | Native inspection coordinates |
| [cues.json](cues.json) | Sound landmarks against picture |
| [matches.json](matches.json) | Direct source evidence from decoded AAC |
| `WORK.md` | Design and production journal |

Use **final.mp4** for presentation. The supplied preview and scored relay are the editorial cuts from before the last refinements. The native version gives the type and returning ball more space, strengthens the flying shadow, balances the three musical replies and adds a separate catch to the return of Poppy and the export. Rebuilding the previews uses the current artwork and sound.

Times in the editable project are absolute **zero-based** frame positions. Subframes are evaluated on that same clock. A helper file with its own local timebase uses an explicit offset. Every 60 Hz frame corresponds to 800 samples of the 48 kHz score.

## Delivery checks

The verification record (`proof/final/verification.json`) covers the entire 45.000 s master. A strict decode returned 2,700 pictures without errors. Both streams start at zero. The audio track presents 2,160,000 samples per channel.

| Check | Result |
| --- | --- |
| Picture | H.264 High, 1920 × 1080 progressive, exactly 60 fps, square pixels, limited-range Rec.709 in the bitstream and container |
| Audio | AAC-LC stereo, 48 kHz, −14.5 LUFS integrated, −2.1 dBTP, 0.921 left/right correlation |
| Sound timing | 30 of 37 recorded landmarks matched uniquely within 0.021 ms. Five weak and two ambiguous results remain [flagged](matches.json). |
| Product line | Both words remain readable for 147 frames, or 2.45 s. The moving type retained at least 99.976% of the sampled letter interiors with no dark intrusions. |
| Final mark | The drawing holds for 116 frames from 2584 through 2699. Three thresholds agreed on a 582 × 142 px ink box centered at (960, 540) at both ends. |

The delivered file has 26,817,898 bytes. Its SHA-256 digest is `c00a44d3ada332d6559f7f0748446f9fb046312f33c049e76082cdeeed4ee2be`.

## Try the drawing

Open Miso.html (`collateral/Miso.html`) in a browser. Drag a blue grip or adjust **Width**. The two ends keep their proportions as the middle gains or loses stripes. Use **Spacing** to change the interval, choose one of the five linked colors and select **Save SVG** for your own transparent vector. **Reset** returns to the 840 px Poppy drawing with 48 px spacing.

The file is self-contained and works offline. It includes the original standing pose, a small controller and an unmodified copy of Plus Jakarta Sans with its open font license. It demonstrates the repeat and linked color rules on a single drawing. The separate invitation (`collateral/index.html`) is the art-directed responsive output from the film.

## Review points

| Frames | What to look for |
| --- | --- |
| 30–232 | Follow the ball as it becomes the full stop after *fetch* and then the right width grip. |
| 325–503 | The middle repeats around fixed cuffs. In the knit, the two tiny rings measure the changing interval. |
| 791–1110 | The event title moves apart for the jump. The nose and ball meet the incoming circular crop. |
| 1134–1380 | One letter counter receives the face and the other opens onto a new profile. The words are in place from 1183 up to 1330, including the moving baseline. |
| 1380–1673 | Follow the relay in stereo. When the returns reach the palette, the sweater bands and ball seams take the same angle and spacing. |
| 1800–1976 | Follow a fold back along the ribs of each sweater. The four drawings separate and snap into register on the export press. |
| 1974–2280 | The four static invitations open onto one running course. Watch the front feet at 2100 and 2266. |
| 2400–2584 | The last toss leaves the nose. Three red intervals take the shape of the sign, the short stroke rebounds the ball and the full mark settles. |

The short proof begins at film frame 1134. Subtract 1134 to find its local position. The edit notes use an inclusive `readable` and an exclusive `read_until` when a line is legible across multiple beats.

## Rebuild

Run from the shared workspace root. All heavy commands below use the same workstation queue. Run one command at a time. The supplied source media and font are present locally, so delivery requires no network access, account or browser. The process uses the CPU and opens no windows.

The shortest path to rebuild the native film and the verification sheets, reusing the three cached knit buffers, is

```powershell
.venv/Scripts/python.exe projects/queue_run.py raycast -- .venv/Scripts/python.exe -X utf8 projects/raycast/build.py master --audio --poster 2218
```

The optional preparation steps recreate the stationary knit geometry, four SVGs and the audio mix. The knit bake is needed once if its buffers are missing.

```powershell
.venv/Scripts/python.exe projects/queue_run.py raycast -- .venv/Scripts/python.exe -X utf8 projects/raycast/wool_atlas.py build
.venv/Scripts/python.exe projects/queue_run.py raycast -- .venv/Scripts/python.exe -X utf8 projects/raycast/preflight.py
```

The companion drawing has an independent build. Its optional verification script uses Node.js to compare the exported geometry with the film's vector rig.

```powershell
.venv/Scripts/python.exe -X utf8 projects/raycast/workshop.py --build
.venv/Scripts/python.exe -X utf8 projects/raycast/atelier_check.py 1024 48 3
```

To rebuild the scored sequence and the full preview with the geometry tests, refreshed invitation SVGs and the audio mix, run

```powershell
.venv/Scripts/python.exe projects/queue_run.py raycast -- .venv/Scripts/python.exe -X utf8 projects/raycast/build.py proof preview --prepare
```

To inspect the already encoded master again, including its poster, run

```powershell
.venv/Scripts/python.exe projects/queue_run.py raycast -- .venv/Scripts/python.exe -X utf8 projects/raycast/inspect_film.py master --poster 2218
```

The native checks are written to `proof/final/verification.json`. That folder contains the overview pages, adjacent-frame joins, exact native detail crops, change measurements and per-take evidence. `proof/final-encode.json` records the encode, timing and hash. A working MP4 replaces the target only after passing the stream and duration checks.

The visual audit ranks immediate reversals separately from fast motion. It checks the ink of the moving product line against a new, isolated mask of the letterforms, excluding the ball. The preparation step writes geometry checks (`proof/registration.json`) and handoff comparisons (`proof/changes.json`). Each handoff compares the two drawings at the same instant, so movement between output frames cannot hide a change at the join.

## Editing the film

| Source | Responsibility |
| --- | --- |
| `film.py` | Scene boundaries, subframe positions, shutter and locked ending |
| `brand.py`, `headline.py`, `typeplay.py` | Original vector identity, HarfBuzz letter positions and real glyph counters |
| `puppetry.py`, `character.py`, `flag.py` | Stance, trot, gallop, ballistic motion, limb solver, facial performance, tail and cast shadows |
| `sweater.py`, `wool_atlas.py`, `stitch_motion.py`, `material.py` | Cuff paths, repeat units, 3D knit, fiber lighting and spacing control |
| `tennis.py`, `opening.py`, `pinning.py` | Rotating seam, word aperture, grip and repeat logic |
| `invites.py`, `breakpoints.py`, `controls.py` | Authoring rules, layouts, preview and editor drawing |
| `jump.py`, `relay.py`, `linked.py`, `pull_study.py` | Counter exchange, vault, three-way catch, linked paint, export and panel clearances |
| `course.py`, `ribbon_run.py`, `garden.py`, `fieldday.py` | Connected park, strides, contacts and recovery |
| `signature.py`, `lens.py` | Actual sweater interval intersections, matching aperture, closing arc and final lettering |
| `collateral.py` | SVG output, vector reopen and responsive viewer |
| `workshop.py`, `specimen/`, `atelier_check.py` | Offline color, spacing and width controls and the customizable SVG |
| `music.py`, `score.py`, `mix.py` | Musical edit C, individual recordings, placement, room and stereo master |
| `registration.py`, `measure.py`, `handover.py`, `arc_notes.py`, `course_notes.py` | Numerical position, contact, continuity and clearance tests |
| `build.py`, `inspect_film.py`, `read_line.py`, `sync.py` | Encoding, strict picture review, moving letter ink and recorded-take comparison |

The example project authors four drawings at 240, 540, 960 and 1584 px. The viewer switches at the midpoints 390, 780 and 1260 px. Open the four SVGs directly to inspect the separate layouts. They are the still versions of the invitations shown at frame 1973.

## Technical environment

The source uses the existing workspace virtual environment and FFmpeg on PATH. The original build used Python 3.13.17, FFmpeg 8.0.1 with libx264, NumPy 2.5.5, OpenCV headless 5.1.0.95, Pillow 13.0.0, skia-python 144.1, uharfbuzz 0.57.0, fonttools 4.69.1, SciPy 1.18.1, soundfile 0.14.0 and pyloudnorm 0.2.0. The optional source manifest reader uses requests 2.34.2. Keep the workspace guard, queue helpers and local Cinetic `stage.py` available when rebuilding.

The timed source search uses the edited recording against the *decoded* stereo signal. A narrow portion of the turf take isolates the first of two natural contacts. The whole recording, a 1.02–8.60 kHz comparison and a shared filter that reduces bass masking provide additional checks on those footsteps. Any conflicting strong reading makes the result ambiguous. The extra tests never replace a delay estimate or promote a weak reading. Weak or ambiguous events carry null measurement fields in the public list. Full numerical results and supplemental tests are retained separately in the proof folder.

The `scratch`, `ref`, `sounds`, `font`, `cache` and `proof` directories are production materials. Keep audio takes and working comparisons out of distribution. The movie, poster, public credit text, credit document, four invitation layouts and optional Miso specimen are the presentation pieces.
