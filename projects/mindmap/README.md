# NotebookLM · Where’s the Yellow?

Three notes and a mind map explain how a screen makes yellow from red and green light.

[Film](https://raw.githubusercontent.com/Leonxlnx/cinetic-films/main/NotebookLM-Mind-Maps.mp4) · [Production](master.py) · [Picture](film.py) · [Sound](reedy.py) · [Timeline](../../catalog/cues/mindmap.json) · [Credits](credits.md) · [All films](../../README.md)

2,730 frames at 60 fps · 83 cues · Modern Jazz Samba · Kevin MacLeod

## Production notes

These notes describe the original workstation. Paths to raw media, proofs and generated outputs refer to local files. See [the build guide](../../BUILD.md) for what the source checkout includes.

An independent motion study of **NotebookLM Mind Maps** at its April 2025 launch. The film runs 45.5 seconds at 60 fps. See the three notes and product evidence (`NOTES.md`) and [full credits](credits.md). The brand name and interface are from that release. Google renamed the product Gemini Notebook in 2026.

The camera dives through the left stroke of the **o** in *yellow*. Under magnification, the red and green subpixels are lit. Where did the yellow go? A learner turns three short sources into a Mind Map, expands **Mixing light** and selects **Yellow**. The resulting chat explains why the light blends at a distance. The red and green words become the same subpixels we saw at the start.

The notebook, topic names and answer were written for this demonstration. Panel geometry, controls, the saved item, branch chevron, topic selection and automatic prompt follow Google’s launch video. The animated folds, illuminated branches, color keys and transformations of type illustrate the idea. All type is shaped directly from Google Sans and Google Sans Flex. The original launch artwork supplies the NotebookLM symbol and wordmark.

## Files

| File | Purpose |
| --- | --- |
| [final.mp4](https://raw.githubusercontent.com/Leonxlnx/cinetic-films/main/NotebookLM-Mind-Maps.mp4) | Native 1920 × 1080 progressive 60 fps H.264, limited Rec. 709, stereo 48 kHz AAC and fast start |
| `poster.jpg` | A decoded frame from that master |
| [contacts.json](contacts.json) | Flat list of picture events with zero-based frame numbers and seconds |
| [cues.json](cues.json) | Musical cuts, accents in samples and frames, eight recorded pointer events, six notes for the three color pairs and all 62 shutter contacts |
| [materials.json](materials.json) | Input locations, public source records, attribution, rights and SHA-256 hashes |
| notebook | Three editable text notes used to write the illustrative notebook |
| [requirements.txt](requirements.txt) | Python versions used by the local renderer |

## Edit the picture

[space.py](space.py) defines the clock. [camera.py](camera.py) contains the absolute exposure windows and native time sample counts. The pixel centers and shutter times continue across file boundaries. All seven pieces share the same composition and timeline.

| Piece | Inclusive frames | Main action | Starting points |
| --- | --- | --- | --- |
| 1 | 0–404 | Yellow, magnifier and question | [intro.py](intro.py), [scan.frag](source/scan.frag), [inquiry.glsl](source/inquiry.glsl) |
| 2 | 405–932 | Select Mind Map and open the saved item | [notebook.py](notebook.py), [launch.py](launch.py), [transition.frag](source/transition.frag), [blackfold.glsl](source/blackfold.glsl) |
| 3 | 933–1433 | Expand Mixing light and select Yellow | [triad.py](triad.py), [mapB.frag](source/mapB.frag), [triad.glsl](source/triad.glsl) |
| 4 | 1434–1844 | Read the automatically composed prompt and answer | [reply.py](reply.py), [response.frag](source/response.frag), [duet.glsl](source/duet.glsl) |
| 5 | 1845–1976 | Two rows of 31 shutters weave into one | [wind.frag](source/wind.frag), [fill.glsl](source/fill.glsl) |
| 6 | 1977–2297 | Pull back through the same letter, lock both colors | [union.frag](source/union.frag), [face.glsl](source/face.glsl) |
| 7 | 2298–2729 | Carry both upright strokes into the feature mark | [film.py](film.py), [close.frag](source/close.frag) |

[director.py](director.py) binds the UI atlases. [glyph.py](glyph.py) shapes every original text path. [screen.py](screen.py) sets up the GL passes and video encoder. For each native piece the build records every imported local picture module, both font files, the official logo source and only the shaders sampled by its exposure interval. A half-frame overlap protects changes near a handoff. File boundaries are storage positions, so they can be a frame or two away from a graphic transition.

## Edit the sound

[reedy.py](reedy.py) and [duo.py](duo.py) synthesize the pitched effects, folds and shutters from oscillators, envelopes and seeded filtered noise at 48 kHz. Red and green have two different pitches. Their first notes move one upright stroke each. The same pair identifies the lit subpixels, the words in the answer and the two uprights on the way out. Each branch plays its two primaries. Six short notes land on three ends 98 ms apart. They have a tighter attack in the master than in the first public preview.

[recorded.py](recorded.py) layers two clips from [Interface Sounds 1.0 by Kenney](https://opengameart.org/content/interface-sounds) under the original synthesized press and release of each pointer action. The pointer generates the Mind Map, opens the saved map, expands Mixing light and selects Yellow. Tick 002 lands on the press and Click 001 on its rebound 42 milliseconds later. Each clip follows the pitch and position of the original tap. The first public preview used synthesis alone for those actions. The master has all eight [CC0](https://creativecommons.org/publicdomain/zero/1.0/) layers in `cues.json` under `recorded_effects`.

The music is Kevin MacLeod’s “Modern Jazz Samba,” used under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The arrangement is 85 bpm with the first downbeat at 0.041 seconds. At local beat 48, edit D cuts into beat 320 of the recording. Local beat 56 reaches source beat 332 for the final phrase. The motif transposes by one semitone with the flute. The source credit and edit are also in the delivered MP4.

## Rebuild on the workstation

The verified environment uses Python 3.13 on Windows, OpenGL 4.3, FFmpeg and ffprobe on PATH. The encoder needs libx264 and AAC. Preserve the folder structure under `projects`, including [ink.py](../ink.py), [guard.py](../guard.py) and [queue_run.py](../queue_run.py). The shared queue runs one heavy process at a time and monitors machine headroom. It expects a writable local work directory. Raw music, font files, Google artwork and reference files stay in the local asset folders. Retain the shared files `tick_002.ogg`, `click_001.ogg` and `License.txt` in `projects/assets/kenney-interface`. The input hashes are in [materials.json](materials.json).

Run the following PowerShell in the workspace root. The helper submits a single job and waits for it to finish. A fresh version keeps the delivered master and its receipts untouched.

```powershell
$python = ".venv/Scripts/python.exe"
function Invoke-NotebookFilm {
    param([string]$Script, [string[]]$Options)
    & $python projects/queue_run.py mindmap -- $python "projects/mindmap/$Script" @Options
    if ($LASTEXITCODE -ne 0) { throw "NotebookLM build failed" }
}
& $python projects/mindmap/tests/materials.py
Invoke-NotebookFilm "master.py" @("--version", "repeat", "--audio")
Invoke-NotebookFilm "master.py" @("--version", "repeat", "--part", "1")
Invoke-NotebookFilm "master.py" @("--version", "repeat", "--part", "2")
Invoke-NotebookFilm "master.py" @("--version", "repeat", "--part", "3", "4")
Invoke-NotebookFilm "master.py" @("--version", "repeat", "--part", "5", "6", "7")
Invoke-NotebookFilm "master.py" @("--version", "repeat", "--assemble", "--output", "repeat.mp4")
```

For a separate review, run `Invoke-NotebookFilm "preview.py" @("--tag", "review2", "--output", "review2")`. This creates `cache/review2.mp4` at 960 × 540 and its own receipt. Every review uses the current sound and writes fresh editorial markers. A fresh review uses the tighter branch attacks.

### Recover and revise

Run `& $python projects/mindmap/master.py --version repeat --list` to see which pieces match the source. Rerunning the same piece command skips verified files. If a render stopped before its receipt was written, rerun that piece. An old receipt with changed inputs is refused. Rebuild only the affected files with an explicit range such as `Invoke-NotebookFilm "master.py" @("--version", "repeat", "--part", "3", "--force")`. The output name for assembly must be unused.

For a different cleared soundtrack, skip the original music check and mix step, retain the two typefaces and logo input, and add `"--local-score", "replacement.wav"` to the assembly arguments. Supply a stereo 48 kHz WAV at least 45.5 seconds long next to this README. The replacement path takes the complete new mix. Update credits and timing notes for that recording. The native verification and synthesized event reports below apply to the authored mix.

## Reading the master

The first viewing copy and the master have the same edit. In the master, the outer diagonals of *yellow* move apart briefly to keep the red and green copies from touching the neighboring letter. The microscope uses a wider shutter as the stripes first resolve. The three letters RGB turn to ink in reading order. The prompt waits until the moving *Yellow* clears its comma. The two colored words extinguish a narrow strip of cells as they lift off the page. The final fold starts with the exact height of the luminous strokes.

The seven pieces contain 31,539 exposure samples. [camera.py](camera.py) distributes each exposure across time and accumulates light in full floating-point precision. For long exposures, neighboring taps sample opposite sides of the pixel to keep detail balanced while it moves.

## Inspect the result

- [sync.py](sync.py) derives exact shutter contacts, measures the decoded soundtrack against its signed PCM in quarter-second windows, and checks dry effects against the complete mix. It preserves weak and ambiguous evidence separately. A tone can have several plausible alignments in music.
- [finish.py](finish.py) checks stream metadata, frame cadence, fast start, decoded levels, every frame checksum across all seven native pieces, and a 384-pixel-wide viewing copy. It stores the local report in `cache/master/native-check.json`, with full measurements in `matches.json`, `mix-correlation.json` and the `native` subfolder beside it.
- [tests/type_manifest.py](tests/type_manifest.py) records the typeface, weight, tracking and actual glyph spacing. [tests/anchors.py](tests/anchors.py), [tests/routes.py](tests/routes.py) and [tests/gate.py](tests/gate.py) check the letter, branch and subpixel handoffs.
- [tests/sampling_plan.py](tests/sampling_plan.py) estimates contour movement through each exposure. [tests/exposure.py](tests/exposure.py) compares selected native frames against a denser floating-point reference. [tests/retina.py](tests/retina.py) tracks apparent movement through the microscope on a small display. Run `node projects/mindmap/tests/contours.mjs` after the type manifest to project the moving outlines of the root label, fold, shutters and layers of yellow. That optional check includes hidden edges.
- [tests/pitch.py](tests/pitch.py) follows the two upright strokes at both ends of the film. [tests/title_gate.py](tests/title_gate.py) measures the RGB letters as they turn to ink. [tests/arrivals.py](tests/arrivals.py) follows each moving branch tip and checks each pluck in the decoded mix. Subframe times are estimates interpolated between exposures.
- [tests/physical.py](tests/physical.py) compares the new pointer sound against the original signed mix. It checks the complete sample sum, the chosen listening excerpt and the eight short contacts in the AAC decode.
- [tests/bars.py](tests/bars.py) compares each beat against a continuous decode of the song. Held flute tones can match several positions, so uncertain windows remain labeled. [tests/motion.py](tests/motion.py) flags large reversals in moving color for editorial inspection.
- [tests/density.py](tests/density.py) and [tests/dive.py](tests/dive.py) compare exposure patterns and shutter widths. [tests/diagonal.py](tests/diagonal.py) checks the last two letters on a narrow phone. [tests/handoff.py](tests/handoff.py) checks the last illuminated edges as the two stems join the fold.
- [tests/recovery.py](tests/recovery.py) reads the piece boundaries and tests changed inputs and mismatched receipts in memory. If the archived review is present, it checks that the original inputs, picture and mix are recoverable.
- Development studies in `tests` may reference locally retained earlier cuts. They are optional. The rendering and assembly commands above require only the production source, tools and inputs.

