# Codex · Point to It

Watch a comment in the Codex app turn into a live hover effect. One more prompt makes it work on touchscreens.

[Film](https://raw.githubusercontent.com/Leonxlnx/cinetic-films/main/Codex-Point-to-It.mp4) · [Production](build.py) · [Picture](film.py) · [Sound](score.py) · [Timeline](../../catalog/cues/codexapp.json) · [Credits](credits.md) · [All films](../../README.md)

2,700 frames at 60 fps · 38 cues · Semantic Satiation · Nihilore

## Production notes

These notes describe the original workstation. Paths to raw media, proofs and generated outputs refer to local files. See [the build guide](../../BUILD.md) for what the source checkout includes.

An independent 45-second launch film about the Codex desktop app. Aster is a small example identity site. Its drawing function already knows how to open the six parts of the mark. The first request connects that motion to the pointer and keyboard focus. A second request adds a tap to open and a tap to close.

The film reconstructs the desktop and in-app browser from public references available for the April 2026 release. The simulated session, prompts, tool timings and responsive site are illustrative. The touch test shows the site itself. The presentation of the source as bent glass is art direction. See [credits](credits.md) for product sources, music, field recordings, type and licenses.

## Watch and inspect

- `preview.mp4` is the scored 960 × 540 review. `final.mp4` is the 1920 × 1080 master. Both clocks are 60/1 frames per second for 2,700 frames. Count from zero.
- `poster.jpg` is decoded from frame 45 of the master. `edit.json` supplies the picture plan, including reading windows, and `details.json` lists 15 native inspection centers as frame, x and y.
- `review/final-contact.jpg` is the story at a glance. `review/final-read.jpg` shows the opening, middle and last frame of each principal line at a 390 px review width. The other boards cover gestures and hard detail crops. Their source is the exported movie.
- Open `example/index.html` in a WebGL 2 browser for a local working illustration. `example/original.html` and `example/hover.html` show the preceding states. The three self-contained pages make no external requests. The [hover media query](https://developer.mozilla.org/en-US/docs/Web/CSS/Reference/At-rules/@media/hover) chooses the handler for the primary input at load. A [button click](https://developer.mozilla.org/en-US/docs/Web/API/Element/click_event) can come from a tap. The touch version updates `aria-pressed` on each activation. Reduced motion uses an instantaneous change. Browsers without WebGL 2 display the six static paths.
- `example/changes.json` and the three source folders provide exact diffs. The first revision adds ten JavaScript lines and six CSS lines. The second adds eight and five. The totals on the desktop are drawn from these changes.

## Direction

| Frame | Detail to follow | Sources |
| --- | --- | --- |
| 17 | The tip enters the button. A dry catch gives way to the opening note. The moving highlight meets the arrow. | `entry.py`, `facet.vert`, `facet.glsl`, `needle.glsl` |
| 178 | The word Codex stays at the same origin as the actual sidebar takes its place. | `entry.py`, `drawer.py`, `desktop.py` |
| 326 | The three corners around the annotation icon expand around the selected element. | `select_ui.py` |
| 529 | The numeral follows its comment into the composer. The submitted arrow settles to the exact stems of the added-line plus sign. | `comments.py`, `delta.py` |
| 707 | The sum opens at its file seam. The source moves around the centered sentence. | `revision.py`, `files.vert` |
| 964 | The source attaches to the six real surfaces of the mark and turns with them. | `paper.py`, `printed.glsl`, `crease.glsl` |
| 1184 | The restored browser responds to pointer coordinates and the hover state. | `live.py` |
| 1543 | The second request cuts from typed words to the same words in the sent bubble. | `ask.py`, `desktop.py` |
| 1663 | The track strips back as the divider narrows the site to a width of 390 layout pixels. | `mobile.py` |
| 1937 | The release of the first tap unlocks the original musical phrase. Field recordings and the local deformation follow the contact. | `touch.py`, `gestures.py` |
| 2075 | The click handler appears in the curved glass. The camera follows the projected face, then hands back to the site for the second tap. | `path.py`, `transport.py`, `sapphire.glsl`, `aperture.glsl` |
| 2458 | The insertion point turns into the app icon's underscore. The official mark resolves in place. | `again.py`, `signature.py`, `iris.glsl`, `stroke.glsl` |
| 2598 | The complete centered signature holds through frame 2699. | `film.py`, `build.py` |

### Following an edit through the picture

Use the blue comment as a guide to movement. Its single marker comes back as the count in the composer. The submit arrow ends where the new lines of code are counted. The split between the two files opens up enough space to read the sentence between them. The dark edge in `files.glsl` samples the source texture itself. The writing refracts as the cut turns.

At frame 964, look for the code *on* the mark. Follow a row to see it bend around a face as that face becomes glass. The second reveal at frame 2075 puts the click handler *inside* the mark as a reflection. For this shot `sapphire.glsl` combines the incident angle and local normal with a projection biased toward the focused face to keep the handler legible. `path.py` and `transport.py` control that camera. The two reveals serve different requests.

For contact timing, `review/contacts.jpg` pairs ten still exposures with their music and effects. Each of the two traces spans twenty frames, centered on its amber gesture line. Both use the same scale of −53 to −7 dBFS RMS. To check a change to the pointer path, `pinpoint.py` measures its entry and exit against the dimensions of the actual example button, including the space between the six shapes. `review/pinpoint.json` reports the offsets in frames and milliseconds, and the space from the contact lens to the nearest button edge in master pixels. The two press-and-release pairs each stay within the same 390 px layout.

## Reproduce the cut

Run the following PowerShell commands from the workspace root with the supplied Python environment. Keep the project directory, the sibling `projects/assets` fonts, resource guard and queue together. No account, source download or GUI is required. The commands rebuild selected local files in place. Retain the supplied copy if you intend to change the edit.

The environment used here contains Python 3.13, ModernGL 5.13, glcontext 3.2, NumPy 2.5, SciPy 1.18, Pillow 13, skia-python 144.1, uharfbuzz 0.57, psutil 7.2, SoundFile 0.14 and pyloudnorm 0.2. The command line requires FFmpeg and ffprobe 8.0.1 with libx264 and AAC. A desktop OpenGL 4.3 context is required. The companion page's diagnostic uses Node 22 and desktop GL with ES 3 compatibility. The graphics card used for review was an AMD Radeon 780M. Floating point and encoder results can vary across drivers and builds.

The physical renderer evaluates the original geometry, glyph atlas, surface normals and lens for each subframe. The camera schedule in `gate.py` increases temporal density on fast moves, then `finish.py` resolves a linear-light exposure. `film.py` owns the timing of the final result and caret. `local_frame` includes the measured 17-frame pause on the desktop result. Positions in audio, edit and QC files always use the outer clock.

With the supplied cached assets and mix, these commands rebuild and inspect the two videos one at a time. Review the first render before producing the second.

~~~powershell
.venv/Scripts/python.exe -B projects/queue_run.py cx-check -- .venv/Scripts/python.exe -B projects/codexapp/recipe.py check
.venv/Scripts/python.exe -B cinetic-studio/scripts/review.py --plan projects/codexapp/edit.json --fps 60 --seconds 45
.venv/Scripts/python.exe -B projects/queue_run.py cx-proof -- .venv/Scripts/python.exe -B projects/codexapp/build.py preview
.venv/Scripts/python.exe -B projects/queue_run.py cx-master -- .venv/Scripts/python.exe -B projects/codexapp/build.py final
~~~

To rebuild the plates, working example and music from their local sources, use these commands **before** the movie commands above. Keep the complete `raw`, `audio` and `study` inputs. The first step also exercises pointer, focus and touch events against a mock DOM, checks the generated JavaScript syntax, compiles the shaders and replays the sample's actual draw parameters on the GPU. This checks the mechanism without testing a physical phone.

~~~powershell
.venv/Scripts/python.exe -B projects/queue_run.py cx-site -- .venv/Scripts/python.exe -B projects/codexapp/recipe.py site
.venv/Scripts/python.exe -B projects/queue_run.py cx-art -- .venv/Scripts/python.exe -B projects/codexapp/recipe.py art
.venv/Scripts/python.exe -B projects/queue_run.py cx-mix -- .venv/Scripts/python.exe -B projects/codexapp/recipe.py mix
~~~

Use `example_page.py` for the actual JavaScript and CSS revisions. The shared `mount.js`, `page.css` and the same surface shaders supply the base site. `tiles.py` isolates press-art mattes and rasterizes source icons and type for the desktop. `recipe.py check` verifies the local primary asset hashes against their receipts and writes current dependency information to `study/offline-state.json`.

## Sound and checks

*Semantic Satiation* by Nihilore provides the pulse. Arrangement A in `score.py` uses the original tempo of 105 BPM. Its first downbeat arrives half a beat into the film. The edit moves from the original bar 24 to bar 102 and then bar 130, counting from zero. The return goes through the recording's own ending. `gestures.py` and `sonics.py` cut and spatialize Joseph SARDIN's field recordings, adding original synthesized tone and movement. Preset C in `mixdesk.py` clears space around the second request and the sound of the divider.

The private working stems `music.wav` and `effects.wav` share the final gain envelope. Each WAV contains 2,160,000 stereo PCM frames at 48 kHz and 24 bits. The effects are rounded at their final level. The remaining rounding error stays with the music so their integer sum equals `mix.wav` exactly. `sound.json` records the measured residual. Do not distribute raw recordings or the stems.

The video encoder explicitly converts RGB to limited-range BT.709 before tagging H.264 High progressive 4:2:0 and multiplexing stereo AAC. `build.py` signs the starting material and checks it after encoding. `media.py` checks clocks, metadata, color, packet counts and MP4 atom order. `screen.py` decodes all presentation positions, checks signal changes and compares sampled colors with the camera. `review/final-receipt.json` and `review/final-inspection.json` retain those results. To repeat the decoded inspection without rendering, append `--check-only` to the appropriate movie command. With the full private project available, append `--audit` to check the source, sign the movie against the received files and write a separate delivery manifest.

`cues.json` gives the timing and action for each designed contact. `levels.json` records placement and gain. `cuecheck.py` measures the decoded stereo program against the individual edited cues. It searches within 80 ms of each nominal placement, with no music subtraction. `matches.json` records the final evidence. `decoded-final.json` retains the detailed analysis and the actual movie hash. The encoded program target is −15 to −14 LUFS and no higher than −1.2 dBTP.
