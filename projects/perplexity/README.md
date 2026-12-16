# Perplexity · Before It Pops

A patch of colour disappears from a soap bubble. Follow the evidence to two paths of light, a film of water and one last pop.

[Film](https://raw.githubusercontent.com/Leonxlnx/cinetic-films/main/Perplexity-Before-It-Pops.mp4) · [Production](build.py) · [Picture](film.py) · [Sound](soundtrack.py) · [Timeline](../../catalog/cues/perplexity.json) · [Credits](credits.md) · [All films](../../README.md)

2,700 frames at 60 fps · 25 cues · Future Bass - Stellar Echo · AurosonMusic

## Production notes

These notes describe the original workstation. Paths to raw media, proofs and generated outputs refer to local files. See [the build guide](../../BUILD.md) for what the source checkout includes.

A 45-second independent launch concept for Perplexity. A dark patch appears on a soap bubble. A photograph becomes a question, a cited line turns into a wet film and Perplexity Computer opens the bubble so the viewer can follow the light. The closing rupture answers the opening image a second time.

## Files

| File | Purpose |
| --- | --- |
| `final.mp4` | Native deliverable. 1920 × 1080 at 60 progressive frames per second with stereo AAC. |
| `poster.jpg` | Frame 92 decoded from that MP4. See `verification.json` for its position and SHA-256. |
| `preview/preview.mp4` | 960 × 540 scored timing proof of the complete story. It uses a lighter exposure model. |
| `preview/sequence.mp4` | 1152 × 648 scored development proof covering 468–878, from the source check through the emergence of the next question. |
| `credits.md` | Public-safe source links, licenses, modifications and reconstruction details. |
| `public.txt` | Compact plain-text credits embedded in the MP4 comment. |
| `edit.json` | 26 story beats. `readable` denotes the first clear read, or the first fully stationary frame for the ending. When a reading continues into the next beat, `read_until` gives the first excluded frame. |
| `details.json` | 15 inspection positions in the form [frame, x, y] at native scale. |
| `cues.json`, `matches.json` | Ordered synchronization marks and the corresponding decoded audio correlations. |
| `verification.json` | Master timing, color, strict decode, sound level, picture, seek and poster checks. |

Frames start at zero. The first is 0 and the last is 2699. One picture interval is 800 stereo sample periods at 48 kHz. Crop coordinates start at the upper left.

## Local build

Use the existing project workstation. The folder belongs at `projects/perplexity` under the workspace root with the shared `projects/guard.py` and `projects/queue_run.py`. The Python environment is `.venv/Scripts/python.exe`. ModernGL requires a headless OpenGL 3.3 context. FFmpeg and ffprobe must be on PATH. The verification stage reads the installed `cinetic-studio/scripts/stage.py` from the local Codex skills directory. The complete input checksums and package versions are in `inputs.json`.

Run these from the workspace root in PowerShell. The first command is a local dependency check. Each remaining command requests the shared rendering resource. Finish one ticket before starting the next.

```powershell
.venv/Scripts/python.exe projects/perplexity/dry_verify.py
.venv/Scripts/python.exe projects/queue_run.py perplexity -- .venv/Scripts/python.exe projects/perplexity/build.py sequence
.venv/Scripts/python.exe projects/queue_run.py perplexity -- .venv/Scripts/python.exe projects/perplexity/build.py preview
.venv/Scripts/python.exe projects/queue_run.py perplexity -- .venv/Scripts/python.exe projects/perplexity/build.py master
```

The master can be built directly. The two preview commands are optional. All three builds create the required audio, encode, assemble the package and perform their own verification. If the last packet check succeeded and only an inspection needs to be repeated, use the verification command below.

```powershell
.venv/Scripts/python.exe projects/queue_run.py perplexity -- .venv/Scripts/python.exe projects/perplexity/verify.py master
```

A normal rerun validates fingerprints, file checksums and timing before reusing completed chapters from `exports/<stage>`. Supply `--fresh` after the stage name to rebuild every chapter and the mix. Authoring is deterministic. A different GPU driver or codec build may change individual pixels or the byte stream.

## Editing the film

| Frames | Source | Design |
| --- | --- | --- |
| 0–253 | `opening.py`, `rim.py`, `orb.glsl` | Registered word aperture, inline question, attachment and composer |
| 254–607 | `answer.py`, `ui.py` | Search, claim, selection and supporting passage |
| 608–799 | `wetprint.py`, `membrane.glsl` | The two quoted words printed in the draining film |
| 800–1185 | `computer.py`, `study.glsl` | Follow-up, Computer, inline control and moving cut plane |
| 1186–1861 | `study.py`, `study.glsl` | Paired returns, magnified liquid and moving thickness |
| 1862–2325 | `return_to_subject.py` | Read through the dark spot in the original image |
| 2326–2699 | `finale.py`, `orb.glsl`, `spray.py`, `spray.vert`, `spray.frag` | Rupture, thread breakup, drops and the official signature |

`film.py` controls cuts, temporal sampling, held positions and separate exposures for foreground type. `frame.py` and `paper.py` hold the world coordinates, vectors and shaped letter outlines. `studio.py` manages color lookup textures and the GPU stage. `lens.py` and `optics.glsl` define the spectrum and flow field. `arrange.py` selects the recording cuts and `soundtrack.py` places the edited stereo takes. Use the arrangement named `A` and the mix named `facet`. `guide.py` owns frame and crop annotations. Update it along with the picture and sound if timing changes.

Small diagnostic scripts include `trajectory.py` for optical contact registration, `register_words.py` and `release_register.py` for moving type, `extinction.py` for reflected power and `last_bead.py` for the end of the spray. The early design sheets and temporary one-use editing scripts are development history. The build entry points above read the current source directly.

## Inputs and privacy

No account, network call or public upload is used to build the film. The approved music recording is cached as `sounds/stellar.mp3`. The five individual Mixkit WAVs are stored privately in `ref/cache`. The music link, recorded titles, effects IDs and terms are in `credits.md`. `inputs.json` links the original downloads to the local filenames and checksums. `ref/attacks.txt` contains the measured musical accents used in the verification report.

Keep the reference image cache, audition takes, individual sound recordings, intermediate WAVs, third-party brand files and all project working folders private. The Mixkit license permits the water sounds inside the finished production and excludes standalone redistribution, including bundling them with source files. Share the finished movie, poster and public credits as appropriate. The reconstructed interface and the specific generated example are staged. This independent concept has no official affiliation or endorsement.

## Reading the checks

`media.py` verifies the video and audio clocks, the MP4 index, the nclx color atom, AVC headers, closed chapter starts and strict decoding. It checks every packet hash and timestamp against the encoded chapters. `monitor.py` reads the finished video sequentially and compares selected native frames against separate random access decodes. Internal boards are under `exports/master/review`.

`listen_back.py` measures the decoded stereo program. Its direct comparison uses 15 edited water gestures and 10 isolated excerpts from the music edit. The measured location and correlation answer a specific question about how accurately that recording survived assembly. The visible event and the creative relationship of picture to sound still require listening. The raw comparison details are in `exports/master/acoustic-checks.json`. `verification.json` consolidates results for the native master.

