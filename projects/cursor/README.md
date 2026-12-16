# Cursor · Make It Jump

A line of plain English starts a jump. Change its height in code and paint the landing in the June 2026 editor.

[Film](https://raw.githubusercontent.com/Leonxlnx/cinetic-films/main/Cursor-Make-It-Jump.mp4) · [Production](build.py) · [Picture](picture.py) · [Sound](mix.py) · [Timeline](../../catalog/cues/cursor.json) · [Credits](credits.md) · [All films](../../README.md)

2,700 frames at 60 fps · 35 cues · All Out · Grumplefunk

## Production notes

These notes describe the original workstation. Paths to raw media, proofs and generated outputs refer to local files. See [the build guide](../../BUILD.md) for what the source checkout includes.

A 45-second independent concept film about the June 2026 Cursor editor. The team [announced the desktop app’s rename to Grok Build on November 30, 2026](https://forum.cursor.com/t/cursor-is-now-grok-build/179623). The UI is reconstructed, time is compressed and all code and example content were written for this film. There is no affiliation or endorsement.

## The idea

Make the words jump over the cursor. A plain sentence goes into Agent and the verb comes out of the source as working type. A higher jump needs two matching edits. An editorial cutaway carries −184 between the two JavaScript calls. It covers the deletion of the previous digits. Back in the editor a gray Tab suggestion fills the second value, then turns gold when accepted. In Design Mode a visual reference points to a single word, which lands in a splash of color. Its impression compresses into the precise line of code the user can keep.

The work is built for silent reading. The returning arrow, the text and a real source change tell the story together. The score connects a spare introduction, a bouncing high phrase, a breakdown during visual selection and a low return on impact.

## Delivery and private material

- The finished film is `final.mp4`. The poster in `poster.jpg` is a full-size image from decoded frame 2056. Frame numbers are zero-based throughout.
- `credits.md` supplies the public attribution, source links, license terms, reconstruction notes and historical date. `public.txt` is the short attribution stored in the movie comment.
- `edit.json` describes the choreography, copy and reading windows. `read_until` is exclusive, including on phrases that cross beat boundaries. `details.json` lists native inspection coordinates. `cues.json` describes pictured actions and `matches.json` preserves direct audio evidence from the finished movie.
- Keep this project directory private. The source recordings, test mixes, reference images, typography trials and caches are production material. Only use the final mixed production, its poster and its public credits for the collection.

## Reproduce the edit

Use the shared Windows workspace root as the starting location. The existing environment has Python 3.13.17, Node 22.22.2 and FFmpeg 8.0.1 with libx264 and ffprobe. The main Python packages are skia-python 144.1, uharfbuzz 0.57.0, fonttools 4.69.1, numpy 2.5.5, opencv-python-headless 5.1.0.95, scipy 1.18.1, soundfile 0.14.0, Pillow 13.0.0 and psutil 7.2.2. The renderer is CPU-only. No application login, web server, remote render service or network access is needed for a rebuild from these local sources.

Start with these small checks. The JavaScript programs test the animation promises, DOM event handling and pressure coordinates without drawing a browser window. The input command checks the project and prints the recipes.

```powershell
node.exe projects/cursor/trace.js
node.exe projects/cursor/exercise.js
.venv/Scripts/python.exe -B projects/cursor/plan.py
.venv/Scripts/python.exe -B cinetic-studio/scripts/review.py --plan projects/cursor/edit.json --fps 60 --seconds 45
.venv/Scripts/python.exe -B projects/cursor/build.py inputs
```

Run each heavy job through the shared queue. Wait for one job to finish before starting the next. The existing assets and score are ready, so a direct master rebuild needs only the third command below. The first is a seven-second scored proof from frames 1800–2219. The optional `--contacts` flag runs the numerical coverage and pointer tests, replays the measured entries through the HTML handlers, and creates two small inspection boards. The second is a timing preview at half linear resolution and 60 Hz with lighter shutter sampling. For the master, `--contacts` adds numerical checks of all native exposure counts, each word entry and the pointer during the roll. The fourth rechecks an existing master and rebuilds the review boards.

```powershell
.venv/Scripts/python.exe -B projects/queue_run.py cursor -- .venv/Scripts/python.exe -B projects/cursor/build.py pressure --contacts
.venv/Scripts/python.exe -B projects/queue_run.py cursor -- .venv/Scripts/python.exe -B projects/cursor/build.py preview
.venv/Scripts/python.exe -B projects/queue_run.py cursor -- .venv/Scripts/python.exe -B projects/cursor/build.py master --contacts
.venv/Scripts/python.exe -B projects/queue_run.py cursor -- .venv/Scripts/python.exe -B projects/cursor/build.py master --verify-only
```

Preview files are `proofs/pressure.mp4` and `proofs/preview.mp4`. Their inspection boards are under `proofs/pressure` and `proofs/preview`. Native boards are in `proofs/master`. The first two iterations are rehearsal material. Changes following review belong to the native master.

Once a full version has passed verification, run `.venv/Scripts/python.exe -B projects/cursor/release.py master` from the workspace root to bind the credits, cue list, editorial chart, verified file, source hash and poster frame in `outputs/master/handoff.json`. After building a matching preview from the same source revision, replace `master` with `preview` to audit that cut. The preserved rehearsal preview predates the final revisions and retains its own reports and script snapshot under `outputs/preview`. The script runs only small file checks and reuses the full decode evidence.

An interrupted render can be resumed with the same command. Each chapter’s key includes the picture source files, exact inputs, dimensions, shutter recipe and encoder options. Existing parts are accepted only after checking their hashes, headers, duration and AVC configuration. Audio is encoded as one continuous program. The muxer verifies every picture and sound packet against the inputs.

## Selected revision

The 320-pixel comparison favored the version in which the height transfers between the two functions. The private scored test is `experiment/rise-and-fall.mp4`. Its frame zero is frame 924 in the finished film. The approved first edition, its original preview, score and working source are in `earlier`. Its guide includes corrected rebuild paths. The current master retains the original recording and the eight unaffected chapters.

A full rebuild using the current source works without the earlier version. To reproduce the selected edit directly from the preserved chapters, run the following command first in the delivered workspace.

```powershell
.venv/Scripts/python.exe -B projects/queue_run.py cursor -- .venv/Scripts/python.exe -B projects/cursor/build.py master --inherit --contacts
```

This optional route checks the two exact versions, the clip boundaries, shared input hashes, encoder settings, trial poses and segment headers. It renders frames 1020–1259 natively, then compares every preserved picture packet, every audio packet, their timing and the original poster against the approved earlier film. Keep `earlier` and `experiment` in place when using `--inherit` and when rechecking an inherited assembly. Its report is `outputs/master/inheritance.json`. Use a full rebuild after any other edits. The credits describe the editorial cutaway.

The moving heights are in `taller.py`. Their 16 rising and 19 falling frames come from the same JavaScript as the jumping word. The first value changes at 1097. The copy leaves at 1138 and lands in gray at 1173. The gray suggestion is in the real code at 1213 and turns gold at 1224. `height_audit.py` measures letter spacing through generated and decoded positions, then checks the color of the second number inside the native frames. See `outputs/master/height-audit.json`, `proofs/master/pair-1.jpg` through `pair-3.jpg` and `proofs/master/height-1.jpg`.

## Regenerate the ingredients

The original font files, the official flat horizontal logo, the music recording and the eleven licensed effects are the external source ingredients. Their references and recorded hashes are retained privately in `refs/downloads.jsonl`. The fonts include the respective OFL texts. The painting passes are generated from geometry and light by the project code. To regenerate them, first run `trace.js` and then use the following queue commands in order.

```powershell
.venv/Scripts/python.exe -B projects/queue_run.py cursor -- .venv/Scripts/python.exe -B projects/cursor/pigment.py lapis straw oxide
.venv/Scripts/python.exe -B projects/queue_run.py cursor -- .venv/Scripts/python.exe -B projects/cursor/firstpaint.py studies
.venv/Scripts/python.exe -B projects/queue_run.py cursor -- .venv/Scripts/python.exe -B projects/cursor/wet.py glaze
.venv/Scripts/python.exe -B projects/queue_run.py cursor -- .venv/Scripts/python.exe -B projects/cursor/mix.py
.venv/Scripts/python.exe -B projects/queue_run.py cursor -- .venv/Scripts/python.exe -B projects/cursor/audio_print.py
```

## What to edit

- `index.html`, `jump.js` and `surface.js` form the offline interactive specimen. Its two motion calls and conditional splash are the code in the picture. `trace.js` also runs the earlier, lower version and the version before the splash. `assets/choreography.json` contains the executed values and durations. `parity.py` checks the numerical agreement between JavaScript and Python pressure coordinates.
- `ink.py` uses HarfBuzz and measured outlines. `letters.py` and `morph.py` turn monospaced text into a reading face. `transfer.py` matches outlines into the real UI labels. `exchange.py` carries the word jump through its file name, function, result and review. `focus.py` bends the true contours of the sentence around the returning point of focus.
- `point.py` contains the movement of the desktop pointer and the numeric jump track. `intro.py`, `request.py`, `source.py`, `question.py`, `design.py`, `conditional.py`, `keep.py` and `sign.py` stage the successive passages. `movie.py` resolves native timestamps. `shutter.py` adds samples on the quickest edges and narrows the exposure while the cursor changes lines. `sweep.py` compares the moving edge against an integrated reference. Each exposure is independently drawn in vector and material coordinates. An exact row comparison only skips redundant integer additions within an exposure.
- `printhead.py` and `stroke.py` control the opening and closing brush. `wetland.py` transports the pigment field. `spatter.py` adds ballistic droplets. `pickup.py` applies the second pressure wave and the return to one review line. `invariants.py`, `clearance.py`, `lastproof.py` and `mechanics.py` check type, pointer, shutter and surface geometry numerically.
- `cut.py` edits Grumplefunk’s recording on measured musical joints. `foley.py` describes the layers and marks a measured attack inside each take. `mix.py` combines the music, effects and edited ending. `audio_print.py` checks the uninterrupted AAC program and includes the separate phase-only tests. The direct evidence preserves weak or ambiguous scores. For the f793 musical phrase, a separate `music-control.json` compares a short full-program excerpt with an otherwise identical one that omits a clean part of the music. This tests that segment of the recording. No instrument stems were available.
- `picture.py` streams native full-range BGRA into FFmpeg. It explicitly converts to limited Rec.709 YUV 4:2:0 and sets the color parameters after conversion. `decode.py` reads the final elementary and container descriptions, decodes all frames strictly, matches every chapter seek, measures the still mark and extracts the full-size poster with an explicit range expansion.
- `isobmff.py` independently parses the container tables. It follows the real chunk offsets to each listed sync picture, checks IDR units and parameter sets, verifies the composition timestamps, and reads the audio and video edit lists. The results are in `sample-tables.json` beside the assembly report.
- `sourcecheck.py` checks the hashes of the licensed recordings, associated documentation, fonts and the source of the official logo against the private local download log. `rhythm.py` draws the editorial rehearsal chart in `proofs/rhythm.svg`.
- `outputs/master/verified.json` is the compact verification report. The files `assembly.json`, `decoded.json`, `cadence.json` and `audio.json` in the same folder provide the separate technical records. `WORK.md` is the private design and production ledger.
