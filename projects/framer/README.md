# Framer · RIFT

A journal goes live. Follow a single letter from the editor into a sandstone canyon.

[Film](https://raw.githubusercontent.com/Leonxlnx/cinetic-films/main/Framer-RIFT.mp4) · [Production](master.py) · [Picture](film.py) · [Sound](score.py) · [Timeline](../../catalog/cues/framer.json) · [Credits](credits.md) · [All films](../../README.md)

2,592 frames at 60 fps · 100 cues · Resonance · Scott Buckley

## Production notes

These notes describe the original workstation. Paths to raw media, proofs and generated outputs refer to local files. See [the build guide](../../BUILD.md) for what the source checkout includes.

An independent 43.20-second motion study of editing and publishing in Framer. A writer changes the type in a web journal, presses Publish and updates the site. The first-person I becomes part of a landscape cut by water.

> I came here to write. A river wrote this. Long before I did.

## What appears in the film

The example journal, author Ren and address `quiet-gorge-042613.framer.app` are invented. The editor is a vector reconstruction based on Framer's public materials. It follows text entry, selection, the font chooser, Publish, Update, confirmation and the resulting link. The film abbreviates the time between actions. No account was used and no site was published.

The metal type, specimen wheel, folded pages, landscape, relief printing, moving water and responsive composition are original cinematic interpretations. The guide to screen references, rights and music credits is in [credits.md](credits.md). The [local source list](sources.json) identifies the files and their SHA-256 digests.

## Edit by scene

All frame numbers start at zero. Time is absolute in seconds at 60 fps. The table gives inclusive ranges and the primary source files. Each vertex or fragment program lives beside its caller.

| Frames | Scene | Edit here |
| --- | --- | --- |
| 0–127 | Three impressions on paper | `press.py`, `metal.frag`, `copper.glsl`, `paper.frag` |
| 128–433 | Enter and select the line, inspect the type | `publication.py`, `workspace.py`, `editor.py` |
| 434–539 | Change to Instrument Serif | `specimen.py`, `galley.vert`, `galley.frag` |
| 540–940 | Publish, update, inspect confirmation | `workspace.py`, `publish.py`, `crease.vert`, `crease.frag` |
| 941–1007 | Follow the address into a folded cover | `accordion.py`, `fold.vert`, `fold.frag` |
| 1008–1452 | Cover, passage through the A and printed sentence | `art.py`, `journal.py`, `director.py`, `quarry.py`, `badlands.py`, `glyph.frag`, `wall.frag`, `expose.frag` |
| 1453–1779 | Fore-edge painting and terrain | `strata.py`, `stack.frag`, `contour.py`, `mesa.frag` |
| 1780–1919 | Flood, refraction and reflected copper | `water.py`, `bore.glsl`, `current.py`, `water.frag` |
| 1920–2087 | Last impressions on wet paper | `stamp.py`, `actuator.glsl`, `spray.py`, `damp.frag` |
| 2088–2453 | Article, reflow and peel | `afterword.py`, `wrap.py`, `reel.vert`, `reel.frag` |
| 2454–2591 | Held identity | `wrap.py`, `blanket.frag` |

`timing.py` holds the shared action marks. `film.py` chooses the active scene, `shutter.py` controls exposure samples and `vector.py` renders type in the same graphics context as the geometry. The animated camera uses a 176.4-degree shutter. The image is sampled at subframe times. The editor is drawn afresh when its content changes. The final clean signature is a deliberate hold. A chapter boundary can fall a frame either side of a visual transition because an exposure covers a time interval.

## Music and effects

'Resonance' by Scott Buckley - released under CC-BY 4.0. www.scottbuckley.com.au

The score starts at 145.230 seconds of the original recording. At 39.867 seconds in the movie, a 246 ms squared-sine crossfade moves to the ending of the same recording, 73.2 seconds farther along. The last snare is around 40.87 seconds in the film. The ending keeps the recorded decay. `score.py` shapes the music under the effects and sets the bus level. The 100 entries of `cues.json` specify the original recording, excerpt, timing, filtering, speed, direction, pan and attack in samples. `attack_sample` is the intended alignment. `start_sample` may be negative for a lead-in already in progress when the camera opens.

## Make another edition

Use the existing project environment on Windows with Python 3.13, the libraries in `requirements.txt`, FFmpeg, ffprobe and an OpenGL 4.3 driver. Run the commands from the workspace root. Shared tools live in `projects/ink.py`, `projects/guard.py`, `projects/queue_run.py` and `projects/limit.py`. The two photographs, two Instrument Serif files and identity archive remain in `projects/framer/private`. The editor reads Inter in `projects/assets`. See `sources.json` for the exact filenames.

The following example uses the local music and effects recordings. A run saves complete encoded chapters in `projects/framer/scratch/local-1`. Run the same command again when it reports a checkpoint. Continuing never requires the previous process to remain open.

```powershell
$python = ".venv/Scripts/python.exe"
& $python projects/queue_run.py framer -- $python projects/framer/master.py local-1 -w 1920 -q 2 --crf 16.7 --cap 660
& $python projects/framer/master.py local-1 --check
```

For a smaller proof, choose another name and use `-w 960 -q 1`. The first run saves the settings in `plan.json` and copies the drawing code, shaders, mixer and assembly code into `sealed`. It checks input fingerprints before each run. After assembly the movie lives beside the edition directory as `local-1.mp4`. Its `receipt.json` records each clip, exposure count, retained version and original RGB sample. Assembly uses packet copies, so resuming does not add another video generation.

An existing programme can supply the score. The source must have a 43.20-second, 48 kHz stereo AAC or PCM track. For a replacement, set the credit and supply the matching cue file if available. The following example retains the approved audio and avoids access to the individual audio recordings.

```powershell
$credit = "'Resonance' by Scott Buckley - released under CC-BY 4.0. www.scottbuckley.com.au"
& $python projects/queue_run.py framer -- $python projects/framer/master.py local-2 -w 1920 -q 2 --crf 16.7 --score projects/framer/final.mp4 --credit $credit --cues projects/framer/cues.json
```

To revise one section after an edit, choose the original edition and a half-open frame range. The example rebuilds the exposure containing the final turn in the water. Use a range covering every affected picture. The assembler carries over verified unaffected sections and their original source identities. For changes to shared materials, rebuild every affected scene. For a score-only revision keep the approved video track unchanged and replace the audio separately.

```powershell
& $python projects/queue_run.py framer -- $python projects/framer/master.py local-3 -w 1920 -q 2 --crf 16.7 --retain local-1 --rebuild 1844 1920
```

## Cover

The jacket follows the cover of the fictional journal. Its upright I and the narrow strip of sandstone share a centre. Rebuild the 1920 × 1080 JPEG with the original Framer wordmark and source photograph.

```powershell
& $python projects/queue_run.py framer -- $python projects/framer/poster.py
```

For a still taken from the film itself, use frame 1215, at 20.25 seconds.

## Verification

Run the following checks on a freshly assembled edition made from the original recordings. Choose a new `--out` folder for a second measurement. For an existing replacement score omit `--audio`.

```powershell
& $python projects/queue_run.py framer -- $python projects/framer/verify.py local-1 --audio
& $python projects/queue_run.py framer -- $python projects/framer/verify.py local-1 --control
```

`picture/decoded.json` checks all packet times and every decoded picture. It includes measurements against pre-encode samples. The picture folder contains phone-size sequences, chapter strips and native crops. `controls/absolute.json` compares the original RGB boundary witnesses with independent time samples of the same frozen source. Already retained scenes keep their previous evidence. `audio/matches.json` reports measured delay, correlation and confidence for the placed recordings. `audio/audio-measurements.json` includes the search method, music anchors, clock, mono and stereo levels and weaker measurements for masked or low-frequency sounds.

Field notes (`NOTES.md`) cover the reference analysis and editorial changes. Original recordings, brand archives, source photographs, sample files and private reference images remain in the local workspace.

For the delivered `final.mp4`, [verification.json](verification.json) identifies the source assembly, video and audio measurements and report hashes. The corresponding report directory is `projects/framer/scratch/rift-master-proof`. The [short cue report](matches.json) records the confidence and delay of each effect. The original source edition was preserved when its decode lead was regularised. To check the delivered copy against those original sections again, pass `rift-master --movie projects/framer/final.mp4 --audio --out projects/framer/scratch/check-release` to `verify.py`.
