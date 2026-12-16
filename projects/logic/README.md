# Piplet · Bell Street

A bike bell rings twice. Sample one strike, play a chord and take the beat for a ride.

[Film](https://raw.githubusercontent.com/Leonxlnx/cinetic-films/main/Piplet-Bell-Street.mp4) · [Production](finish.py) · [Picture](sequence.py) · [Sound](score.py) · [Timeline](../../catalog/cues/logic.json) · [Credits](credits.md) · [All films](../../README.md)

2,700 frames at 60 fps · 47 cues · This Time is Precious · Nihilore

## Production notes

These notes describe the original workstation. Paths to raw media, proofs and generated outputs refer to local files. See [the build guide](../../BUILD.md) for what the source checkout includes.

Piplet is a fictional sampler. A recorded bicycle bell supplies one playable note. A three-note line becomes a chord, a two-bar phrase and a groove. Two held notes turn into bicycle wheels, and the ride becomes the moving cover for **Bell Street**.

The interface and performance are staged. [Credits and usage](credits.md) identify the original music, recordings, type and adaptations. The in-app title names the demonstration project. Nihilore’s existing music retains its credit as **This Time is Precious**.

## Delivery files

| File | Purpose |
| --- | --- |
| `final.mp4` | Native 1920 × 1080 master, 60 progressive frames per second, 45.000 seconds, stereo AAC |
| `poster.jpg` | Native decoded still from the master |
| `preview.mp4` | Complete 960 × 540 editorial review cut at 60 fps, before the final drawing and sound refinements |
| `proof/challenge.mp4` | Eight-second scored test of the assembly, pickup, release and night handoff |
| `proof/final-report.json` | Stream, timing, decoded level and image checks, poster frame, file size and SHA-256 |
| `edit.json` | Shot map and first readable frames |
| `details.json` | Fifteen exacting gestures as frame, x and y triples in native pixels |
| `cues.json`, `matches.json` | Picture contacts and direct reference measurements from the released audio |
| `credits.md`, `public.txt` | Full public credits and short metadata credit |
| `identity/` | Transparent SVGs of the hand-drawn horizontal signature, reverse and bell mark |

Only the master, poster and credits are intended for public presentation. Keep the raw recordings, development studies, references, private proof sheets and caches local.

## Musical edit

The first physical impact is frame 28. The second follows about 248 ms later. Both come from one recording. The Trim view displays the same PCM with 35 ms of preparation. The selected 155 ms starts 1.2 ms before the second impact. For a target frequency `f`, the rate is `f / 3256` and the preparation length is `0.0012 / rate` seconds. Each voice starts that much before its contact. The attack itself stays on time even at the lowest playback speed.

The sampler strikes F4, B♭4 and D5 at frames 217, 255 and 293. Frame 331 voices all three together. The chord line also uses A4–D5–F5 and G4–C5–E5. The kick, snare and hat are measured attacks from Nihilore’s recording. D5 and F5 use overlapping grains from the second bell strike. The blue and pink contours at Hold display the resulting audio. The stretch is audible before the drawing shows its exact length.

All times are in zero-based frames. One frame contains 800 stereo samples at 48 kHz. At 95 bpm, place beat `b` of one-based bar `m` at `28 + ((m - 1) * 4 + b) * 3600 / 95`. Keep that fractional coordinate until the audio or picture sample is chosen. The recording’s beat zero is at approximately 0.345 seconds.

| Frame | Action | Music beat |
| --- | --- | --- |
| 28 | First physical strike | Field recording |
| 180 | Isolated preview at 66 percent speed | Selected strike |
| 331 | First full chord | 8 |
| 634 | Rolled score becomes a bass drum | 16 |
| 937 | The hat joins the repeated pattern | 32 |
| 1241 | D5 holds through the vowel | 88 |
| 1544 | The bicycle assembles during a rest | 96 |
| 1598 | A rear-hub tooth catches under the handlebar fitting | Additional bicycle recording |
| 1657, 1669, 1678 | Sky, waterfront and road enter with the horn | Pickup beginning on 99 |
| 1695 | Rider in full daylight | 100 |
| 1999 | Three chord contours light the arcade | 108 |
| 2150 | The rider reaches the red bridge | 112 |
| 2302 | The cover settles | 388 |
| 2453 | The bridge takes the shape of the bell | 392 |
| 2512, 2527 | The two real strikes return | Field recording |
| 2598 | The complete signature locks for 102 frames | Ring decay |

## Source guide

The central dispatcher is `finish.film(canvas, frame)`. Fractional frame input is supported for exposure. All artwork is drawn into a 1920 × 1080 coordinate system. The native run draws directly at output size.

| Module | Edit here |
| --- | --- |
| `draw.py`, `brand.py`, `identity.py` | Vector drawing, HarfBuzz letter spacing, accidental, palette, fitted mark, monoline lettering and SVG export |
| `enamel.py`, `bell.py` | Ray intersections, reflective materials, grip, joint, spring and moving cap |
| `opening.py`, `instrument.py` | The clapper on the i, recording selection, voice spacing and Play controls |
| `pulse.py`, `kit.py`, `sequence.py` | Three-note turn, cylindrical score, played percussion and four-track view |
| `hold.py`, `geometry.py` | Vowel, sustained waveforms, wheel targets and physical motion |
| `sprocket.py`, `cycle.py`, `rider.py`, `portrait.py` | Mechanisms, laced spokes, inverse kinematics, expression, helmet and scarf |
| `city.py`, `ride.py`, `arcade.py`, `sleeve.py` | Horn masks, lamps, architecture, curved road, moon and moving cover |
| `finish.py`, `exposure.py` | Returning bell, final signature, shot dispatch and subframe integration |
| `alignment.py` | Private equal-level listening comparison, chain, gaze and wheel registration tests |
| `clockwork.py`, `sources.py`, `score.py`, `level.py` | Time base, source PCM, tuning, arrangement, chamber, levels and peak control |
| `export.py`, `verify.py`, `evidence.py` | Encoding, technical verification, contact evidence and acoustic checks |

For a still, draw `finish.film` directly or use `exposure.Lens(1920).draw(frame)` for the exposed BGRA pixels. A lens reuses its two CPU surfaces. Copy an array before asking that lens for another frame if both need to survive.

## Rebuild locally

Run from the root of this workspace in PowerShell. Use the existing virtual environment, shared CPU supervisor and FFmpeg. Commands below are sequential. The scripts need the local `projects/guard.py`, `projects/queue_run.py` and `cinetic-studio/scripts/stage.py`. The latter supplies the independent sound match. No browser, account or GPU is needed.

```powershell
$python = ".venv/Scripts/python.exe"
& $python projects/logic/fetch.py
& $python projects/queue_run.py logic -- $python projects/logic/type_prep.py
& $python projects/queue_run.py logic -- $python projects/logic/oneup.py plates
& $python projects/queue_run.py logic -- $python projects/logic/identity.py
& $python projects/queue_run.py logic -- $python projects/logic/export.py challenge
& $python projects/queue_run.py logic -- $python projects/logic/export.py preview
& $python projects/queue_run.py logic -- $python projects/logic/export.py final
```

`fetch.py` verifies local sources against `assets/sources.json`. It only requests missing files. If a source changes, confirm its license, measurement and cue offsets before accepting a new digest. The font license sits beside the source in `assets/OFL.txt`. Rerun the material step after changing `enamel.py`. Rerun the identity export after changing `brand.py`.

Each export uses one continuous video stream. The write journal and completed candidate remain in `cache/` until verification. Use `export.py final --resume` through the same supervisor to repeat a failed check on a fully written candidate. An interrupted write needs a fresh export. The soundtrack cache is keyed to the source receipt and music code. Add `--mix` to rebuild it.

Recorded tool versions were Python 3.13.17, FFmpeg and ffprobe 8.0.1, numpy 2.5.5, scipy 1.18.1, skia-python 144.1, Pillow 13.0.0, uharfbuzz 0.57.0, fonttools 4.69.1, opencv-python-headless 5.1.0.95, soundfile 0.14.0, pyloudnorm 0.2.0, psutil 7.2.2 and requests 2.34.2. Encoded bytes may differ across toolchains.

## Review and measurements

The report records packet order, exact frame positions, AAC skip and end trim, H.264 VUI, the MP4 color record, square pixels, start time and a strict decode. Seven random seeks must match the corresponding linearly decoded RGB frames byte for byte. The poster uses the decoded portrait at frame 1956. The review cut and scored test retain their original export details in their reports. Running any export again draws that cut with the current source.

`proof/final-check/` contains native stills, annotated cadence sheets, a frame-difference table and local listening files. Its mono and stereo WAVs are downsampled auditions. Level readings use the 48 kHz decoded stereo master. Quiet runs are candidates for inspection. Deliberate rests include the opening phrase, the sustained vowel, the assembled bike and the locked signature.

The cue test compares independent source extracts with the decoded soundtrack over ±85 ms. A positive delay means the best matching sound is later than the picture contact. Music tests use the original stereo recording at its stated beat. A strong match locates the passage in the edit. The search cannot isolate a single instrument within an existing stereo production. Repeated tones may return a weak or ambiguous time even with high correlation. Such rows retain their measured status. `matches-full.json` records the alternate peak and the reference used. `bell-audit.json` separately measures the strongest energy rise and ringing frequency around each exposed bell hit. Neither check substitutes for listening.

`chord-audit.json` holds a separate check on the three bell notes together at each of the first eight attacks. The test reads the marked recording again, uses linear interpolation for the three rates and compares a short dry chord with the decoded soundtrack. `matches.json` retains the separate comparison with the studio recording, including weak and ambiguous rows. `details.png` contains 15 unscaled master crops from `details.json` and the final lockup.

## Bicycle timing

At cruising speed, a crank revolution takes two beats. The wheel revolution rate is the crank rate times 36/21. The flat road runs through the tire plane. The central drive uses 94 links, each 12.7 mm long. Its two tangents and both arcs determine the bottom bracket position. On the curved bridge, wheel rotation in world space includes the angle of the bicycle on the incline. The center of each wheel therefore travels the longer arc above the bridge while the physical contact advances along the surface. `proof/alignment.json` records errors in that model. It also checks the fixed-length arms and legs, gear tooth phases, insert cadence and the direction of the eye during the shaded ride.

## Optional comparison

The following local command repeats the three-way audition and registration board independently of the film export.

```powershell
$python = ".venv/Scripts/python.exe"
& $python projects/queue_run.py logic -- $python projects/logic/alignment.py
```


The selected setting is the middle comparison in `proof/feltABC.wav`. The curve follows the bell’s secondary mode at 2.473 times the intended pitch. On the played notes it attenuates that mode by 6.1 dB. The exposed first eight chords use 4.4 dB. Chords in the full arrangement use 2.4 dB. The pair of field-recorded strikes stays at its original pitch and speed at both ends of the film, without that tuned cut. `TOUCH_DB` in `clockwork.py` drives both attack pressure and the visual response.

