# Strava · Stelvio

Flyover follows the switchbacks of a ride up the Stelvio Pass.

[Film](https://raw.githubusercontent.com/Leonxlnx/cinetic-films/main/Strava-Flyover.mp4) · [Production](master.py) · [Picture](cut.py) · [Sound](score.py) · [Timeline](../../catalog/cues/strava.json) · [Credits](credits.md) · [All films](../../README.md)

2,673 frames at 60 fps · 56 cues · B.O.R.N · Eugenio Mininni

## Production notes

These notes describe the original workstation. Paths to raw media, proofs and generated outputs refer to local files. See [the build guide](../../BUILD.md) for what the source checkout includes.

One climb, ridden twice. The orange bicycle sets up an effort on the Stelvio Pass. A rider opens the saved activity, taps the map and starts Flyover. The same road carries the blue marker from a small phone display into a full-width sweep of the Alps. The wheel returns for one breath before the last switchbacks. The blue marker reaches the pass as sunrise fills the valley.

This is a private, independently produced product concept. The interface reconstructs Strava’s published Ride, map and Flyover views. It uses a public mountain road and illustrative ride statistics. No customer account or personal recording was used. The flight compresses time and focuses on the upper part of the climb. See [credits.md](credits.md) for product references, attribution and publication limits.

## Film and working files

The cut runs 44.55 seconds at a constant 60 fps. It contains 2,673 frames and 2,138,400 samples per stereo channel at 48 kHz. The master uses a 1920 × 1080 gate and H.264 High Profile with limited-range BT.709 video. Its AAC stereo mix is encoded at 256 kb/s.

| File | Purpose |
| --- | --- |
| `final.mp4` | Full-size picture and stereo mix |
| `poster.jpg` | A landscape cover rendered from the summit set |
| `credits.md` | Sources, modifications and licences |
| `sources.json` | Links, SHA-256 checksums, local dependencies and first-party reference details |
| `cues.json` | Score, field takes and effects with zero-based contact frames and source offsets |
| `review/` | Contact boards, encoded tests and frame-level QC |
| `cache/` | Local intermediate assets, mix and individually resumable picture sections |

## Read the edit

The timing grid uses 132 beats per minute. A beat lasts 5/11 second. Each hard cut lands on the closest integer picture frame, and the fractional remainder is distributed through the shot. Frame numbers are zero-based. Both ends of each listed range are included.

| Frames | Beats | Action |
| --- | --- | --- |
| 0–435 | 0–16 | Freehub, tyre, first ridge, chainring and the 48 hairpins |
| 436–981 | 16–36 | Distance, elevation, saved activity, unfolding map and Play |
| 982–1363 | 36–50 | Play opens Flyover. The camera moves through the phone |
| 1364–1799 | 50–66 | The route follows the actual bends in the mountain road |
| 1800–2235 | 66–82 | The wheel under load, the last breath and the lift over the pass |
| 2236–2672 | 82–98 | Finish, “Ride it again.” and Strava |

## Edit the picture

- `sequence.py` defines the shot poses, interfaces and beat grid. `cut.py` supplies shared editorial functions. `fast.py` assembles the current cut in OpenGL. The opening title uses a solid type mesh in `ridge.py` and `ridge.glsl`. Other moving lettering in `titles.py` and `titles.glsl` uses cached vector outlines at double resolution.
- `flight.py` eases the playhead through measured bends. `matchcuts.py` keeps the rider in place across two changes of lens. `arrival.py` and `crest.py` compare the competing camera movements at the summit. The chosen final lens is `GLIDE` in `crest.py`. It looks across the pass toward the sunrise before lifting back to reveal the road.
- `mechanics.py` builds the rear cassette, links, rollers, crank, rim, spokes, tyres and frame at millimetre scale. `shoe.py` connects the pedal to the cleat, foot and lower leg. `ride.py` and `ride.glsl` handle camera focus, the moving chain and wheel, road contact, self-shadow, reflections and material finish. The rolling shots sample narrow wheel parts separately during the shutter interval.
- `art.py` shapes Barlow Condensed and Inter type and draws phone controls and cartography. The activity crop and a chosen point on the public road drive the moving tap and expanded view. `device.py` and `device.glsl` build and shade a curved metal rail, glass display and animated map surface. A higher-resolution vector layer preserves the activity figures during the close pass. `bridge.py` aligns the active 3D marker with Play. It projects the visible opening onto a narrower region of the landscape until the full display is visible.
- `source.py`, `prep.py` and `alignment.py` assemble public survey heights, road geometry, watercourses and imagery. The mountain set uses metre coordinates relative to 612000 E, 5154000 N in EPSG 25832. The road’s geometric centre is fitted to the asphalt between both shoulders in the aerial imagery.
- `alps.py`, `alps.glsl` and `ribbon.glsl` build the nonuniform terrain mesh, cast long-range sunlight, add atmospheric depth and project the route against the terrain. The route and marker share one projection through the phone transition. `lodges.py` and `lodges.glsl` build and shade the lodges at the pass. Their positions follow the aerial photograph. The roofs, heights, windows and materials are estimates.
- `score.py` assembles recorded music and effects, including trim, speed, filtering, fades, stereo movement, sidechain envelopes and final gain. It also writes the cue sheet. `meter.py` reports individual take levels and onsets.
- `render.py` averages the shutter samples in a half-float framebuffer and sends one RGB picture per frame to FFmpeg. `master.py` validates every packet timestamp and joins the six closed sections without a second video encode.

## Rebuild in this workspace

Use PowerShell from the workspace root with the supplied Python environment, FFmpeg and ffprobe on PATH, and a working OpenGL 4.3 context. The shared type and queue helpers live under `projects/`. The GIS importer uses private copies of pyproj and Shapely under `projects/strava/vendor/`. See the exact Python package versions in `sources.json`. Every heavy job enters the shared render queue and releases its place when it finishes.

The picture rebuild uses the finished stereo score already in this private workspace. A replacement needs a cleared 48 kHz stereo WAV covering the 44.55-second edit. Set `$mix` to its path relative to the film directory. The supplied cue and recording checks describe the original soundtrack.

```powershell
$python = ".venv/Scripts/python.exe"
$queue = "projects/queue_run.py"
$film = "projects/strava"
$mix = "cache/v3e-mix.wav"
```

Use a fresh build name for each cut. The first job writes the opening, activity and Play sections. The second writes the chase, summit and wordmark, then joins all six sections and muxes the score. Both jobs use a 152° shutter, four geometry samples, six temporal samples for faster movement in the opening and summit, and four in the other sections. Slower movement halves the temporal sample count. Each section retains a separate file and source record in `cache/<key>/`.

```powershell
$key = "rebuild"
& $python $queue strava -- $python -u "$film/finish.py" first --key $key
if ($LASTEXITCODE -ne 0) { throw "First half failed" }
& $python $queue strava -- $python -u "$film/finish.py" second --key $key --join --mix $mix
if ($LASTEXITCODE -ne 0) { throw "Second half failed" }
& $python $queue strava -- $python -u "$film/release_checks.py" "review/strava-$key.mp4" --cover "review/cover-$key.jpg" --steps seams pilot_audit microcheck titleproof brandcheck review
```

The assembled result appears in `review/strava-rebuild.mp4`. Its cover is `review/cover-rebuild.jpg`. To render the cover by itself, use `cover_detail.py --offset 2 --file review/cover-rebuild.jpg` under the same queue. The offset is measured in frames from the cover camera at beat 81.78. It takes one distant bend cleanly behind the ridge.

Append `--resume` to skip complete sections whose records still match. To revise one section, run the matching half with `--parts` and its name. For example, `finish.py second --key rebuild --parts summit --join --mix cache/v3e-mix.wav` replaces only frames 1800–2235 and reassembles the candidate. A score-only change uses `finish.py join --key rebuild --mix cache/replacement.wav`. Check the recorded picture, baked geometry, type, app and audio hashes in `review/strava-rebuild-receipt.json`. Every section records the inputs that produced its frames.

Inspect a small proxy, native-speed test segments or individual compositions before re-rendering a full master. Beat values below refer to the musical grid.

```powershell
& $python $queue strava -- $python -u "$film/fast.py" --width 768 --beats 1.3 5.6 14.4 17.5 20.8 35.9 36.3 41.4 49.45 70.5 82.4 86.8
& $python $queue strava -- $python -u "$film/passages.py" wheel --key check --width 768 --samples 2 --proof
& $python $queue strava -- $python -u "$film/screening.py" --key check --mixkey v3e --width 768 --samples 2 --audit
```

## Restore derived inputs

The local production inputs are already present. The following commands rebuild geographic layers and the bicycle mesh. The source loader reuses saved data and requests only missing public layers. Providers can update their resources. Compare new checksums and map placement with the recorded version before treating a refetch as identical.

```powershell
foreach ($script in @("source", "prep", "alignment", "lodges", "mechanics")) {
    & $python $queue strava -- $python -u "$film/$script.py"
    if ($LASTEXITCODE -ne 0) { throw "Preparation failed $script" }
}
```

The finished mix is a local input to the picture edit. Keep the individual library recordings out of any export. Recording titles, credits, licence facts and checksums remain in `sources.json`. A separately cleared stereo WAV can replace the mix.

## Review

`release_checks.py` runs the shared cinetic-studio review tool for cadence, duration, level and contact checks. `trace.py` samples the camera path against the terrain. `pilot_audit.py` compares the decoded blue marker with the expected position through both projections. `seams.py` re-renders neighbors on both sides of the five joins. `microcheck.py` checks the opening type and wheel at a width of 360 pixels. `mapcheck.py` follows both endpoints of the route and fits the touch ring in the decoded map. `titleproof.py` checks the space between the title and phone. `brandcheck.py` compares the final white mark with the original vector silhouette.

`cuecheck.py` rebuilds individual takes from the source offsets in `cues.json` and compares them with the stereo AAC. Its reported lag is measured from the scheduled start of each edited take. An effect can start before its picture event. Weak and ambiguous matches remain labelled in the results. Listen in particular for the opening ratchet, the contact on Play, the change in wind, the return of the freewheel and the last sound of air.
