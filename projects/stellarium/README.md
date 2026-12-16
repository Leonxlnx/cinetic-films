# Stellarium · The Sky, on Your Time

Return to Dallas on April 8, 2024. The moon is about to cover the sun.

[Film](https://raw.githubusercontent.com/Leonxlnx/cinetic-films/main/Stellarium-Time.mp4) · [Production](master.py) · [Picture](projector.py) · [Sound](mix.py) · [Timeline](../../catalog/cues/stellarium.json) · [Credits](credits.md) · [All films](../../README.md)

2,640 frames at 60 fps · 124 cues · The Climb · Scott Buckley

## Production notes

These notes describe the original workstation. Paths to raw media, proofs and generated outputs refer to local files. See [the build guide](../../BUILD.md) for what the source checkout includes.

**44 seconds · 2,640 original frames · 60 fps**

The question is whether you can still see the eclipse you missed. The answer starts on the Stellarium desktop. Set the date to April 8, 2024, follow the Sun from Dallas and advance the clock to totality. One crescent moves through a city, a glass year, a projection plate, three words and a shutter that runs backward.

The film, poster, cue sheet and credits are `final.mp4`, `poster.jpg`, `cues.json` and [credits.md](credits.md). This is an independent motion study. The creative notes and changes are in `passes.md`. The release keeps the original materials local.

## What happens on the screen

The English desktop is reconstructed from Stellarium 26.3. We use its icon artwork and toolbar controls. The view begins centered on the Sun. Dallas and the viewing angle have already been selected. In the reconstructed dialog the year changes from 2026 to 2025 to 2024. The control overlooking the bottom bar receives two clicks. With time running at 100×, the apparent motion comes from the Sun and Moon samples for that location and date. The timeline returns to normal speed with K. Five clicks on the decrease-speed control pause and reverse the clock.

The opening celestial position is imaginary. The desktop clock, the pointer, the changing year, the relative angular positions and the sound edit all share events in `state.py`. The rising skyline, kinetic signs, glass dates, beams and corona lettering are the film’s original visual interpretation. The diamond ring uses a reversed, retimed passage recorded at the end of totality in Dallas and an additional procedural corona. The crescent silhouettes in the pinhole lettering are broadened for readability. See the [credited photography, data and software](credits.md).

| Frame | Time in film | Event |
| --- | --- | --- |
| 534 | 8.900 s | Date and Time window |
| 622, 660 | 10.367, 11.000 s | Two year changes |
| 679 | 11.317 s | Window closes |
| 930, 960 | 15.500, 16.000 s | Increase time rate to 10× and 100× |
| 1798 | 29.967 s | Second contact, 13:40:43 CDT |
| 1865 | 31.083 s | Normal time via K |
| 1980 | 33.000 s | Return to desktop during totality |
| 2068, 2083, 2098, 2113, 2128 | 34.467–35.467 s | Pause, then −1×, −10×, −100×, −1000× |
| 2548 | 42.467 s | The last glint and the glass note |

13:17:27 to 13:40:43 spans 23 minutes and 16 seconds. With 100× playback, the closest cut at 60 fps gives 838 elapsed frames or 13.967 seconds. “23 minutes” and “14 seconds” round that relationship for the artwork.

## Local production

Run the following PowerShell commands from the workspace root on the original machine. They use the project environment, desktop OpenGL 4.3, FFmpeg and ffprobe. The shared queue limits simultaneous graphics and CPU work. Each render task releases its ticket before the next task. Allow the command to return. Inputs live in this directory and the adjacent `projects/assets/kenney-interface` directory. The shared drawing and budget utilities are `projects/ink.py` and `projects/guard.py`.

```powershell
$python = ".venv/Scripts/python.exe"
$film = "projects/stellarium"
& $python "$film/state.py"
& $python projects/queue_run.py stellarium -- $python -u "$film/master.py" --key b --shots 0 1 2
& $python projects/queue_run.py stellarium -- $python -u "$film/master.py" --key b --shots 3 4 5 6 --join
& $python projects/queue_run.py stellarium -- $python -u "$film/verify.py" --key b
& $python projects/queue_run.py stellarium -- $python -u "$film/cover.py" --final 4 --key cover-b
```

These commands create a separate b candidate under `review/master-b.mp4` with checkpoints in `cache/native-b`. The original a edition remains available. Each stage is reusable when every source hash, range and codec setting matches. Use a fresh key after editing an input. Run only the numbered shot while refining it, then render the remaining shots with the same key before joining.

| Shot | Frames, inclusive | Source of motion |
| --- | --- | --- |
| 0 | 0–446 | `mechanism.py`, `flaps.glsl`, `signature.py` |
| 1 | 447–967 | `desktop.py`, `state.py`, `screen.glsl`, `prism.glsl` |
| 2 | 968–1284 | `pages.py`, `seconds.glsl` |
| 3 | 1285–1499 | `projector.py`, `projector.glsl` |
| 4 | 1500–1979 | `project.glsl`, `city.glsl`, `totality.glsl` |
| 5 | 1980–2156 | `state.py`, `screen.glsl` |
| 6 | 2157–2639 | `after.py`, `after.glsl` |

`show.py` links the camera passes. `movie.py` selects shutter samples for every frame. Projection operates in linear high dynamic range with custom optics, flare and film response. The final encode in `proof.py` converts RGB to limited-range Rec.709. The checks verify 60/1 timing, progressive square pixels, H.264 yuv420p and stereo AAC at 48 kHz. A sample opening comparison uses the lower-resolution `review/whole1.mp4` and `review/whole2.mp4`. The latter contains the new crescent opening.

### Plate and score recovery

```powershell
& $python projects/queue_run.py stellarium -- $python -u "$film/recover.py" --key a --take fresh
```

This builds the title atlases, lighting plates, astronomical crops, tracking fits and mastered stereo score in `cache/recovery-fresh` from retained inputs with network access disabled in the recovery process. A receipt compares each regenerated file with the production hashes. Use a different take name for another clean test or add `--resume` after an interrupted pass. Adding `--restore` places verified missing plate files back in the cache. To change the original source images or lettering, use a separate working copy. Rebuild the relevant cache assets with the recipes in `recover.py` before rendering the new revision. The archived plates in this edition are linked to its receipts.

`score.py` opens Scott Buckley’s “The Climb” at source time 194.008 s. The second passage begins at source time 281.741 s, entering at 13.733 s in the film. The cue sheet records trims, source offsets, placement, speed changes, reversal, envelopes and gain. Each picture frame starts at a multiple of 800 samples. `mix.py` writes the full 48 kHz PCM score before assembly. `cuecheck.py` then compares known edited recordings with the actual AAC. A positive measured offset means the decoded recording arrived late. Weak and ambiguous matches remain labelled.

## Release evidence

- `review/master-a.json` contains source and score hashes, chapter ranges, stream metadata and uncompressed boundary hashes.
- `review/master-a-verification.json` compares the coded slices in all seven shots with the joined film. The boundary replay compares freshly rendered raw frames to the staging record and to the final decoded picture.
- `review/master-a-joins.png` pairs the original and decoded boundaries. `review/master-a-proof/report.json` and `delta.csv` cover cadence, picture and sound.
- `review/master-a-cue-matches.json` is the short source timing list. `review/master-a-cue-detail.json` includes the reliability criteria and measurements.
- `review/master-a-release.json` identifies the checked film, poster and cue sheet with SHA-256.

The decoded review comes from the same cut under its release name, `Stellarium-Time.mp4`. Its complete review, detail scans and interactive player are in `work/conform/stellarium/a04dba68d558-2669388ab8/Review/stellarium/` from the workspace root. `promote.py` accepts this independent proof only after matching the two files, the frame count and exact audio measurements. The candidate measures −14.2 LUFS integrated and −1.9 dBTP after AAC. The poster uses setup 4, with the planetarium’s wordmark centered in the shadow of the Moon. Frame 1835 is the suggested gallery still.

