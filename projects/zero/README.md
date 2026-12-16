# v0 · Can a Website Bloom?

A few words of code turn into veins on a lotus petal. Take the bud to full bloom on a site built in v0.

[Film](https://raw.githubusercontent.com/Leonxlnx/cinetic-films/main/v0-Anthesis.mp4) · [Production](campaign.py) · [Picture](render.py) · [Sound](soundtrack.py) · [Timeline](../../catalog/cues/zero.json) · [Credits](credits.md) · [All films](../../README.md)

2,700 frames at 60 fps · 25 cues · Horizons · Beat Mekanik

## Production notes

These notes describe the original workstation. Paths to raw media, proofs and generated outputs refer to local files. See [the build guide](../../BUILD.md) for what the source checkout includes.

The question changes into a prompt. The source of a Play button develops along a petal. In Design mode the author asks for a pink slider. The words “Bud to bloom” become that control. Once the project is published in the reconstruction, the visitor opens the flower beyond the width of the page and turns it over. The two edges of the opening return, this time aligned to the diagonal in v0.

## Watch and play

- [final.mp4](https://raw.githubusercontent.com/Leonxlnx/cinetic-films/main/v0-Anthesis.mp4) is the native master. It runs for 45 seconds at 1920 × 1080 and 60 progressive frames per second with stereo sound.
- `poster.jpg` comes from frame 2038 of that master, at 33.967 seconds. The hand has just left the 83% setting and the pond is still as narrow as the original page.
- `Anthesis.html` is the working local site. Open it directly in a modern browser. Drag the pink handle, use arrow keys when the slider has focus, or press either botanical endpoint. Drag across the flower to turn it, or focus the flower and use the arrow keys to change its angle. The rotation button starts and stops the turn. The page honors reduced motion, including a change made during the automatic turn. Open Field notes to see the plant and interaction notes.
- `review/preview.mp4` is the earlier half-size review copy, sampled every second position of the same 60 Hz simulation. It keeps the 45-second clock and serves as a timing reference. The shipped code also reflects the subsequent change in how the page handles reduced motion.
- [credits.md](credits.md) records the product sources, staged details, music, sound effects, type, changes and licenses. `public.txt` contains the compact attribution embedded in the movie.

The launch is an independent concept. All v0 controls and interactions are drawn reconstructions. The example uses an existing project with a staged domain and no GitHub connection. Publishing is simulated. The domain, build status and actions do not lead to an external project.

The site uses the same parametric plant as the film, with fewer subdivisions and light samples for real-time drawing. Its JavaScript, GLSL, type and artwork are embedded. It uses no external service. The normal renderer needs WebGL 2 and floating-point color buffers. It requests [asynchronous program readiness checks](https://developer.mozilla.org/en-US/docs/Web/API/KHR_parallel_shader_compile) when available to keep the controls responsive during shader compilation. When those graphics features are unavailable, the slider selects among 21 embedded views of the same model. The page hides the orbit controls in that case. Field notes includes a small engraved view from above. The crossed viewport edge, typing on a petal and the disassembly into a logo are film effects.

## Edit the source

| Frames at 60 Hz | Section | Main source |
| --- | --- | --- |
| 0–375 | Water lens, moving punctuation and prompt | `opening.py`, `water.py`, `ink_join.py`, `leading.py`, `interface.py` |
| 376–712 | Code, real petal and botanical print | `construction.py`, `code_ink.py`, `gl/exhibit.glsl` |
| 713–1191 | Preview, Play, Edit and Apply | `studio.py`, `controls.py`, `site_art.py` |
| 1192–1415 | The t and o become a working range | `transport.py` |
| 1416–1883 | Revised Preview, publication and Visit Site | `studio.py`, `controls.py` |
| 1884–2352 | Responsive page, live slider and orbit | `experience.py`, `site_art.py` |
| 2353–2586 | Pressed flower, ordered petals and opening seam | `gl/collect.glsl`, `experience.py` |
| 2587–2699 | 113 positions of fully locked v0 | `opening.py`, `assets/v0.svg` |

`motion.py` is the frame clock. `boards.py` dispatches the scene. The native camera in `exposure.py` samples the geometry, material and local vector layers at fractional times on fast edges. `stage.py` handles layout, optical composition and type. `garden.py` and the files under `gl/` implement the plant, incident light and camera in OpenGL. The interactive page uses the same geometry through `pack.py`, `site.html` and `site.js`. Its ink and navigation marks live in `botanical_icons.py`. The two hosts use a common set of model parameters.

`score.py` cuts the licensed recording on its 123 BPM grid. `foley.py` selects fragments of the six credited recordings. `soundtrack.py` aligns the cuts to integer samples, applies level rides and peak control, and checks for direct take matches. The 48 kHz timeline has 800 samples per picture position.

`milestones.py` writes [edit.json](edit.json), [details.json](details.json) and [cues.json](cues.json). All coordinates are native pixels from the top left. All frame numbers are zero-based. [matches.json](matches.json) carries measured delays and correlation evidence for the decoded master, including any weak or ambiguous results. Whole-program timing verification is a separate test. `worklog.md` records the actual work and review.

## Rebuild in this workstation

Use the existing project environment and run the following from the workspace root. Each heavy command goes through the shared queue. Finish one before starting the next. The cached sources under `music/` and `assets/` support an offline rebuild. The local browser tester also uses the workspace's existing headless browser tools. Source recordings, review crops, private studies, checkpoint video and intermediate audio belong in the working directory.

The first line builds and tests the self-contained page, including its alternate views. The next two lines prepare the scored comparison and the full timing preview.

```powershell
.venv/Scripts/python.exe -B projects/queue_run.py zero -- .venv/Scripts/python.exe -B -X utf8 projects/zero/webtest.py web-check --complete
.venv/Scripts/python.exe -B projects/queue_run.py zero -- .venv/Scripts/python.exe -B -X utf8 projects/zero/campaign.py pair
.venv/Scripts/python.exe -B projects/queue_run.py zero -- .venv/Scripts/python.exe -B -X utf8 projects/zero/campaign.py preview
```

The pair spans positions 1164–1457 and keeps the AAC stream identical. The closed video sections before 1316 and after 1357 are also identical. The two cuts differ for the 42 positions in between. In A the slider opens the page as an optical aperture. B holds the control on paper and cuts to the revision. The pair is under `review/A-pass.mp4` and `review/B-pass.mp4`.

To rebuild the delivery with the same cover, use its source frame.

```powershell
.venv/Scripts/python.exe -B projects/queue_run.py zero -- .venv/Scripts/python.exe -B -X utf8 projects/zero/campaign.py master --poster-at 2038
```

For a new edit, supply a frame between 0 and 2699 directly after `--poster-at`. The renderer checks the hashes of picture and music inputs before resuming checkpointed sections. Use `--fresh-picture` or `--fresh-audio` for a forced refresh. `master --review-only --poster-at 2038` runs the full audit on the current master and refreshes the cover. `poster --poster-at 2010` is an example of extracting a different cover without touching the film.

## Inspection

`render.py` passes full-resolution BGRA pixels to FFmpeg, converts RGB to limited-range Rec.709 Y′CbCr and writes progressive H.264. The final join checks time bases, codec parameter sets, frame count and chapter boundaries before encoding the soundtrack. `verification.py` checks the resulting files and runs the local Cinetic Studio reviewer. Look in `review/master-verification.json`, `review/master-report/report.json` and `review/master-build.json` for the movie-specific evidence. The review directory also includes the editorial timing sheets, onset crops and sound comparisons. The poster verification compares its source pixels to the same position in a full sequential decode before JPEG compression.

- `fidelity.py` compares lossless source patches to the corresponding Rec.709 decode. Each patch sheet shows the original, the decode and six times the absolute channel difference.
- `time_scan.py` stacks scanlines from the decoded range, thumbnail and logo sequences. Time runs downward in these private sheets. The gray and pink tracks at right show full-band and first-difference sound energy.
- `webtest.py` checks the standalone HTML without a network connection. Its full pass checks motion preferences and keyboard focus clearance. When supported, it simulates [WebGL context restoration](https://developer.mozilla.org/en-US/docs/Web/API/HTMLCanvasElement/webglcontextrestored_event) on its own canvas. `web_pair.py` compares browser screenshots with three matching camera poses in the film renderer. The comparisons use identical camera parameters, differing geometry density and the held lighting at the start of the site.
- `registration.py` checks the measured tip, ink and diagonal. `preflight.py` inspects bright lettering over the rendered pond. Both are diagnostic scripts for the shared queue.

The build uses CPython 3.13 on Windows, OpenGL 3.3 or better, ModernGL 5.13, glcontext 3.2, skia-python 144.1, uharfbuzz 0.57, FontTools 4.69, NumPy 2.5, OpenCV 5.1, Pillow 13, SciPy 1.18, SoundFile 0.14, pyloudnorm 0.2 and FFmpeg 8.0.1 with libx264. The custom render can vary slightly across GPU drivers. The delivered file digest identifies the checked encode.
