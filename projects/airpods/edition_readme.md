## Editing project

The source archive contains Python, GLSL, the edit and cue list, an offline input checker, the shared typography and resource helpers, and the Cinetic Studio review script. It omits original brand art, fonts, stock recordings, private audio and render caches. The existing project workstation has the art, prepared geometry, bakes, music envelopes and integrated film mix. This edition reads them in place. It writes revisions and new review material into its own folder.

`projects/airpods/reference.json` lists the production assets, SHA-256 values, source revision, shot boundaries and output settings. `manifest.json` lists the archive members and their hashes. The local resolver, offline checks and working paths were adapted for this edition. The camera, materials, animation, lighting, editorial timebase and score edit remain as authored.

### Original project workstation

Start PowerShell at the original workspace root. The following commands enter the local editable copy. For a separate copy of the archive, enter its extracted folder instead, keeping the same workspace setting. The existing production queue and environment can be reused.

```powershell
$env:AFTER_HOURS_WORKSPACE = (Get-Location).Path
$python = Join-Path $env:AFTER_HOURS_WORKSPACE ".venv/Scripts/python.exe"
$queue = Join-Path $env:AFTER_HOURS_WORKSPACE "projects/queue_run.py"
Set-Location "projects/airpods/edition"
$film = "projects/airpods"
& $python "$film/retrieve.py" --offline
& $python $queue airpods -- $python "$film/render.py" --width 960 --samples 4 --board review.jpg
```

The check compares 14 production inputs. If an input was deliberately replaced, the reference comparison will flag that change. To make a new picture edit, choose a new version name so previous shots stay intact.

### Other local workspace

The requirements are Python 3.13, an OpenGL 4.3 context, FFmpeg with libx264, ffprobe and the packages in `projects/airpods/requirements.txt`. The paths below are relative to the extracted folder.

- The original display art is `airpods-pro.usdz`, `ios-panel.png`, `apple-white.svg` and `music.svg`. The three Inter instances are `Book.ttf`, `Text.ttf` and `Semibold.ttf`. Put your authorized copies in `projects/airpods/source`. The three fonts and the Apple mark belong together. `artwork.json` lists the original art references and digests.
- The prepared files are `airpods.npz`, `visibility.npz`, `presence-b.npz`, `levels.npy`, `bands.npy` and `monitor.wav`. These local files can live under `projects/airpods` or `projects/airpods/source`. A render using the existing integrated soundtrack does not require the individual library recordings.
- The geometry and visibility bakes can be regenerated from the original model. `prepare.py` subdivides the four independent parts, `bake.py` estimates diffuse visibility and `presence.py` computes the moving contact volumes. The production lighting uses both visibility caches.

```powershell
$python = ".venv/Scripts/python.exe"
$queue = "projects/queue_run.py"
$film = "projects/airpods"
& $python $queue airpods -- $python "$film/prepare.py"
& $python $queue airpods -- $python "$film/bake.py"
& $python $queue airpods -- $python "$film/presence.py" --out presence-b.npz --pitch .047 --rays 192 --res 1024
```

`mix.py` documents the source edits. It can build a new integrated soundtrack and animation envelopes from separately licensed local recordings. `sources.json` preserves the titles, artist and digests of the production recordings. `cues.json` lists the source IDs, trim windows, levels and sync frames. The approved soundtrack is stereo 48 kHz PCM at 2,116,800 samples per channel. The opening is a filtered excerpt under the city. At frame 615 the contact cuts the street, then the score returns with full bandwidth at frame 985. Two magnetic contacts at frames 2326 and 2342 precede the final closure.

## Rendering

In the same PowerShell session, render a 720p motion proof, the native program or the selected cover. The cover uses the production pair and sheet of refracting glass at frame 1814 with a new off-axis composition and the same signature as the film.

```powershell
& $python $queue airpods -- $python "$film/build.py" --name proof --width 1280 --samples 4 --temporal 5 --crf 14 --seconds 1150
& $python $queue airpods -- $python "$film/master.py" --name edit-a --seconds 1260 --reason "First local revision"
& $python $queue airpods -- $python "$film/cover.py" --choose G --width 2560
```

Repeat the same command after *Ready to resume*. The native version uses four spatial samples per pixel and adaptive shutter integration in linear HDR, with up to 40 exposures in the fast move through the selector. The scene and product are evaluated at absolute film time. The 13 production intervals are in `masterplan.py`. Each checkpoint is silent H.264. The final assembly copies the picture and encodes a single continuous AAC track. `parts/edit-a/state.json` records the sources, hashes, encoded chunks and exact stream timing.

To rebuild the case approach after a local change, name a completed version and specify the affected frames. The first frame is included. The stop frame is excluded. The renderer expands the range to cover each affected shot. Multiple ranges can be specified. Include every shot affected by a shared lighting or layout edit. If any geometry, soundtrack, bakes, driver data or typography assets change, start a new version without `--previous`.

```powershell
& $python $queue airpods -- $python "$film/master.py" --name edit-b --previous edit-a --range 2325 2344 --reason "Case contact revision" --seconds 1260
```

## Verification

```powershell
& $python $queue airpods -- $python "$film/screen.py" --name edit-a --seconds 1280
```

Repeat the command if it reports an unfinished step. Its evidence is under `projects/airpods/audit-edit-a`. The decoded audit checks 1920 × 1080, 60/1, square pixels, limited Rec.709 progressive H.264 4:2:0 and stereo AAC. It also checks frame timing, cadence, peak levels and cue neighborhoods. `joints.py` compares the frames on both sides of each join to independent 1080p renders at the same absolute times. `soundmap.py` tests the delivered audio against the local integrated mix. `readability.py` checks the background touching each title. The contact sheets and native crop pairs are for visual review.
