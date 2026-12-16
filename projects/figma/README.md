# Figma · Open Court

Smart animate sends a tennis ball through two posters and onto the court.

[Film](https://raw.githubusercontent.com/Leonxlnx/cinetic-films/main/Figma-Smart-Animate.mp4) · [Production](build.py) · [Picture](board.py) · [Sound](mix.py) · [Timeline](../../catalog/cues/figma.json) · [Credits](credits.md) · [All films](../../README.md)

2,700 frames at 60 fps · 74 cues · Minimal Emotion · Alejandro Magaña

## Production notes

These notes describe the original workstation. Paths to raw media, proofs and generated outputs refer to local files. See [the build guide](../../BUILD.md) for what the source checkout includes.

An independent 45-second concept film about the Smart animate transition in Figma Design.

## Watch the action

The selection holds on an image of a ball. A connection is dragged from its right edge to a second poster. The interaction navigates to Ace when the ball is clicked. The transition changes from Instant to Smart animate and the duration to 900 ms. In presentation view a click moves the ball between posters. The physical rally after the transition is a visual metaphor. Open Court, its tournament identity and both posters were drawn for this film.

## Edit

The master clock is in absolute beats at 128 BPM. Beat 0 is the first frame and beat 96 is the exclusive end. Use `round(beat * 60 / 128 * 60)` for a 60 fps delivery frame. All positions are in a 1920 × 1080 gate.

| File | What to edit |
| --- | --- |
| `common.py` | Clock, paper stock, type fitting, material maps and identity source |
| `poster.py` | Open Court badge, artboards, ball positions and print |
| `cover.py` | Landscape cover with its own lettering, ball pose and Figma wordmark |
| `posters`, `export_posters.py`, `check_posters.py` | Matched SVG artwork, optional export and offline import proof |
| `controls.py`, `workspace.py`, `prototype.py` | Reconstructed editor crops, cursor paths, timing and live preview |
| `court.py`, `court.frag` | Perspective camera, court lines, net, sunlight, impact and chalk |
| `ball.glsl`, `ball.frag`, `fiber.vert`, `fiber.frag` | Spherical seam, nap, directional bounce lighting and loose fibres |
| `rally.py`, `volley.py` | Three-tier print, cursor transformation, topspin return and closing type |
| `racquet.py`, `racquet.vert`, `racquet.frag` | Custom pointer-shaped racquet, grip, strings and deformation |
| `edit.py`, `render.py` | Edit points, exposure sampling, floating-point accumulation and encode |
| `mix.py`, `cues.json` | Music edit, clip ranges, recorded contacts, panning, dynamic gain and master |
| `recordings.json`, `restore.py` | Recording provenance, checksums and private inputs |
| `build.py`, `segments.py`, `board.py` | Local build, resumable batches, mux, stream checks and proof sheet |
| `match_audio.py` | Measure recorded contacts in the decoded stereo mix |
| `verify_frames.py` | Compare native pre-encode samples and chapter boundaries with the assembled frames |

## Rebuild locally

Use Python 3.11 or later, OpenGL 4.3, the packages pinned in `requirements.txt`, FFmpeg and ffprobe. The shared project supplies `ink.py`, `guard.py`, `limit.py`, `queue_run.py` and six Anton and Inter font files. Keep the existing identity archive at `projects/figma/private/brand.zip`. Stock recordings, reference captures and brand archives stay outside the source package.

Run the commands below from the workspace root on Windows in the project’s Python environment. The example uses the soundtrack already embedded in the finished film. Set `$score` to its actual local path or to a cleared replacement mix. Use 45 seconds of 48 kHz stereo AAC or a stereo PCM WAV at the same rate and duration.

```powershell
$score = "projects/figma/final.mp4"
python projects/figma/restore.py --score $score
python projects/figma/segments.py local-take-1 --score $score --chapters --vectors gl --quality 2 --part 900 --cap 1080
python projects/figma/build.py --check projects/figma/scratch/local-take-1.mp4
```

This creates `projects/figma/scratch/local-take-1.mp4`. Rerun the same `segments.py` command to resume interrupted work. Choose a new take name after changing the edit. The build reuses embedded AAC packets directly or encodes a PCM mix. The last command checks both streams and all 2,700 video presentation timestamps.

Each queued batch stops after 900 frames or about 18 minutes. The adjacent `local-take-1` folder holds the saved drawing code and shaders in `frozen-source`, original RGB samples in `witness`, the concatenation order in `sequence.txt` and checksums in `receipt.json`. The build checks the font files, identity artwork, drawing code and score across batches.

## Preview and revise

To inspect a few beats, run `python projects/figma/render.py -b 2.04 16.9 31.4 50.3 72.3 -w 640`. For a lower-resolution movie, replace `--quality 2` with `--quality 0 --width 640` and choose a fresh take. Quality 2 uses up to 8× multisampling on the vector surfaces and up to 16 shutter samples per frame. `--vectors raster` draws vector layers on the CPU if the graphics driver cannot wrap the Skia surfaces. The court, ball, fibre and racquet shaders still require OpenGL.

To change only sound, use `build.py --reuse` with the saved silent picture. To revise one shot, reuse complete verified chapters. The second command replaces frames 1478 through 1574. The end frame is exclusive. Expand the range across any affected cut. Rebuild the full picture after changing a shared input like a typeface.

```powershell
python projects/figma/build.py --reuse projects/figma/scratch/local-take-1/picture.mp4 --score $score projects/figma/scratch/new-mix.mp4
python projects/figma/segments.py local-take-2 --score $score --chapters --vectors gl --quality 2 --part 900 --cap 1080 --retain local-take-1 --rebuild 1478 1575
```

## Check the edit

The first command draws a 24-frame proof sheet. The second extracts the 3-second selection still. The last compares each saved RGB witness with the corresponding decoded frame and checks file hashes. Each `pair` image shows the original detail on the left and the decode on the right. The `cuts` sheets show the last two and first two frames at every join. `boundaries.json` reports luma errors and identifies slow changes where adjacent frames are too alike to test order.

```powershell
$movie = "projects/figma/scratch/local-take-1.mp4"
python projects/queue_run.py figma -- python projects/figma/board.py $movie projects/figma/scratch/proof.jpg
python projects/queue_run.py figma -- python projects/figma/board.py $movie projects/figma/scratch/selection.jpg --hero 6.39
python projects/queue_run.py figma -- python projects/figma/verify_frames.py projects/figma/scratch/local-take-1 $movie projects/figma/scratch/local-take-1/comparison
```

The music edit and effect timings are readable without the recordings. The private mixer and source-matching test require the original local files. When present, `python projects/figma/restore.py --mix` checks their hashes. To compare the decoded mix against the original attacks, run `python projects/queue_run.py figma -- python projects/figma/match_audio.py $movie projects/figma/scratch/local-take-1/audio`. The `matches.json` file reports the best waveform matches within 50 ms of each placed attack. `audio-measurements.json` includes the offset relative to the nearest video frame and any competing peaks. Weak and ambiguous peaks need a listening check.

## Cover and poster files

The film cover `poster.jpg` uses the same drawing and lighting code as the animated artwork. To rebuild it, run `python projects/figma/cover.py projects/figma/scratch/cover.jpg`. For an actual frame from the movie, the selection at frame 180 appears 3 seconds in.

The [poster notes](posters/README.md) include the prototype settings. To regenerate the SVGs, use `python projects/queue_run.py figma -- python projects/figma/export_posters.py --out projects/figma/scratch/new-posters`. To repeat the independent import verification, install the optional `resvg-py==0.5.0` package locally and run `python projects/queue_run.py figma -- python projects/figma/check_posters.py`. The latter reads the included posters by default. Supply another directory as its first argument to verify a new pair.

The score and sounds are licensed separately. Do not copy the recordings into templates or source bundles.
