# Codex · Next Stop, Harbor

A transit map is missing a stop. A single annotation leads to a code change, a route check and the first train into Harbor.

[Film](https://raw.githubusercontent.com/Leonxlnx/cinetic-films/main/Codex-Next-Stop-Harbor.mp4) · [Production](screening.py) · [Picture](edit.py) · [Sound](score.py) · [Timeline](../../catalog/cues/linear.json) · [Credits](credits.md) · [All films](../../README.md)

2,700 frames at 60 fps · 29 cues · Clockwork + The Shadow Weeps · Soularflair

## Production notes

These notes describe the original workstation. Paths to raw media, proofs and generated outputs refer to local files. See [the build guide](../../BUILD.md) for what the source checkout includes.

This is an independent 45-second motion study of Codex. The project directory keeps its earlier internal name. The film concerns OpenAI’s coding experience and an original fictional train replay. The editable project, raw recordings and reference material stay local.

## Deliverables

| File | Role |
| --- | --- |
| `final.mp4` | Native private master with the unmodified Codex app icon on white |
| `public-share.mp4` | Independent editorial alternate with the original Harbor transit emblem |
| `poster.jpg` | Frame 1994 decoded from the private master, shared by both cuts |
| `proof/preview.mp4` | First full review cut at 960 × 540 and 60 fps, before the final test and type revisions |
| `proof/scored-change.mp4` | Initial scored sequence from frames 558 through 1061 |
| `credits.md` | Public-facing reconstruction notes, recordists, source links and licensing |
| `public.txt`, `public-share.txt` | Plain-text credits corresponding to the two closing cards |
| `edit.json` | Story beats with first readable frames and the object carried forward |
| `details.json` | Fifteen exacting gestures as zero-based frame and native x, y triples |
| `cues.json`, `matches.json` | Intended gesture frames and waveform matches against the private master |
| `WORKLOG.md` | UTC work record with the earlier, superseded brief identified separately |

The two editions share the same soundtrack and first 2,520 encoded pictures. Their closing paths diverge after the same transit sentence. Each mark is fully still from frame 2592 to 2699, a 1.8-second hold. No material has been published. The editorial alternate removes the standalone official closing mark while keeping the selector within the staged product UI. See the brand note in `credits.md`.

| Delivered file | Bytes | SHA-256 |
| --- | ---: | --- |
| `final.mp4` | 49,204,703 | `4609d4445050b9dae6db6bf2617254efdcce9951e4a4dbed6264bb389ac2be97` |
| `public-share.mp4` | 49,208,492 | `e2946eb28c14356ffdb5b3df364468baa5571876b3fcab4e0c885a6904520b4f` |
| `poster.jpg` | 1,037,228 | `c65372190fca72d6a0d84d15c37f07ad8c2dc259295de1df9b78d53eeed4dd78` |

## Rebuild on the shared workstation

Run these commands from the workspace root in PowerShell. Use the existing virtual environment, shared queue launcher, FFmpeg and ffprobe on PATH, the local Cinetic Studio helper scripts and the installed graphics driver. Run each job to completion before starting the next.

```powershell
.venv/Scripts/python.exe projects/queue_run.py linear -- .venv/Scripts/python.exe projects/linear/score.py second
.venv/Scripts/python.exe projects/queue_run.py linear -- .venv/Scripts/python.exe projects/linear/edit.py
.venv/Scripts/python.exe projects/queue_run.py linear -- .venv/Scripts/python.exe projects/linear/screening.py review
.venv/Scripts/python.exe projects/queue_run.py linear -- .venv/Scripts/python.exe projects/linear/screening.py native
```

The first command rebuilds the edited stereo master and isolated cue extracts. To audition the earlier arrangement as well, run the score command with `first` in place of `second` once before the second pass. This adds an optional comparison of the two mixes.

The review stage makes the scored sequence, an alternate private music comparison, the full draft and their inspection sheets. The native stage uses the same scene functions at 1920 × 1080 with a more finely sampled shutter. It renders four shared H.264 chapters and two three-second closing sections. Identical encoded packets are reused before the divergence, then the score is encoded to stereo AAC. New output is validated before replacing an earlier file. The native job also decodes both editions, compares packets, inspects the final centers, generates the poster and writes technical reports.

Intact checksummed chapters survive an interruption. Reissue the relevant command to continue. Append `--fresh` after the stage name to skip checkpoint reuse. A failed gate job can also use its original ID with the queue launcher's retry option. To recheck the finished files without rendering them again, use the following command.

```powershell
.venv/Scripts/python.exe projects/queue_run.py linear -- .venv/Scripts/python.exe projects/linear/audit.py native
```

The scripts use Python, Skia, HarfBuzz, NumPy, OpenCV, Pillow, ModernGL with OpenGL 3.3, SciPy, SoundFile and psutil. The shell commands assume FFmpeg with libx264 and native AAC. `align.py` imports the local Cinetic Studio `stage.py` waveform matcher. On a different workstation, set `CINETIC_SCRIPTS` to the directory containing it. The original verified icon is supplied locally at `film/assets/codex.png` under the workspace root. Its SHA-256 is checked in `signature.py`. The two OFL font files and selector reference stay in the local `private` folder. No font installation or network request is needed to render.

## Change the picture

Every scene accepts continuous frame positions at 60 fps. Edit the frame keys, projected landmarks and type in the source files, then regenerate the review before the full-size master.

| Source | Editable material |
| --- | --- |
| `projection.py`, `blocking.py`, `inkline.py` | Edit dispatch, temporal exposure, paths, glyph outlines and drawing helpers |
| `opener.py`, `express.py` | First departure, illustrated carriage construction, reflected city and missing word |
| `desktop.py`, `revision.py`, `siding.py`, `trial.py` | Browser and project UI, annotation trajectory, literal-to-test transfer and review |
| `bay.py`, `voyage.py` | Vector street plan, moving route, wakes and the transition from the chart into relief |
| `harbor_mesh.py`, `harbor.py` | Original geometry, railway, rigid car couplers, instanced traffic, shadow, reflection and lens shaders |
| `dusk.py`, `terminus.py`, `signature.py` | Matched print, fast foreground mattes, passenger doors and the two closing marks |
| `score.py`, `foley.py`, `lab.py` | Licensed score arrangement, field edits, rooms, gain, peak guard and source analysis |
| `master.py`, `screening.py`, `audit.py`, `signaling.py`, `align.py` | Checkpoints, conform, listening test, codec and container color checks, encoded waveform verification and picture review |
| `edit.py`, `registration.py`, `spacing.py`, `switches.py` | Authored edit map, gesture coordinates, ink masks and numerical checks of matched movement |

The first review showed that the code waited too long for the next thought. In the revised edit the station literals build a railway, then split into the two lines needed for the test. Its middle station becomes the period in `assert.equal`. The two closing words rise into their final positions through separate masks. Rebuilding the review recreates the current edit.

The miniature uses a hidden graphics context and continuous projective poses. The exposure sampler keeps the same train axis across the flat and raised rails. The two sails start at a moving mast. The opening and closing trains reuse the same original elevation, with the destination, station diagram and doors changed on return.

## Local example

The actual route module and test are the files presented in the film. To check the repaired behavior directly, use the existing Node runtime.

```powershell
node --test projects/linear/demo/route.test.js
```

The self-contained browser example lives in `demo`. It loads local ES modules, images and a locally generated distance table. It needs a loopback HTTP server because module and fetch permissions differ under file URLs. The gallery can serve the complete directory unchanged. The two-stop and three-stop map versions share one replay function. `proof/before.tap`, `proof/after.tap` and `proof/repair.diff` preserve the failure, passing test and exact two-file edit.

## Inspection

`proof/final-verification.json` and `proof/public-share-verification.json` contain the picture and sound measurements, packet digests, seek comparisons, loudness, native mark bounds and file checksums. `proof/registration.json` records the numerical alignment of the tracked points. `proof/final-picture.csv` gives the frame-by-frame luma differences. `proof/final-beats.jpg`, the numbered `final-pass` sheets with matching audio windows and the `final-windows` crops let an editor inspect timing without relying on a browser’s approximate frame seeking.

The reference release passed strict decode on all 2,700 frames in each edition and thirteen direct seeks per file, including the gallery handoff at frame 1530. `proof/final-lift.jpg`, `proof/final-landing.jpg` and `proof/final-lettering.jpg` show the revised gestures from the encoded master. `proof/spacing.json` records the separate native ink checks. The stereo AAC mix measures −14.51 LUFS integrated and −1.79 dBTP.

Each source gesture is cut at 48 kHz, with 800 samples per picture. `matches.json` reports cross-correlation with the filtered and re-timed source inside an 85 ms search window in the decoded program. Positive delay means the strongest candidate comes later. Periodic bells or competing music can make the detector return weak or ambiguous evidence. Those labels are retained. The highest point in the full mix is not used as a substitute for a direct match.

Keep the private references, sound library, alternative score trial, source-mark assets, development files and technical sheets out of public packages.

