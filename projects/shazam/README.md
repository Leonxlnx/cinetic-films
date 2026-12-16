# Shazam · A Song Slips Away

A song drifts past. One tap turns a few seconds of music into a record to keep.

[Film](https://raw.githubusercontent.com/Leonxlnx/cinetic-films/main/Shazam-Cold-Funk.mp4) · [Production](master.py) · [Picture](sequence.py) · [Sound](score.py) · [Timeline](../../catalog/cues/shazam.json) · [Credits](credits.md) · [All films](../../README.md)

2,700 frames at 60 fps · 284 cues · Cold Funk · Kevin MacLeod

## Production notes

These notes describe the original workstation. Paths to raw media, proofs and generated outputs refer to local files. See [the build guide](../../BUILD.md) for what the source checkout includes.

A 45-second independent motion study of Shazam for iPhone. See [credits](credits.md) for product references, recording attribution and the artwork substitution.

The question mark releases the droplet that taps Shazam. Its two hooks become a waterway. Ice and warm lettering finally name the song, the artist line presses a record and the jacket reappears in Recently Found. The Library becomes the wave carrying the title home.

## What is real

Apple’s published workflow informed the illustrated controls, song result and Library. The track is Kevin MacLeod’s “Cold Funk”, a cataloged recording. The illustration uses a custom sleeve in place of the cover photo and substitutes Inter for the operating system type. The count is a production snapshot. Recognition timing, the camera and the transformation into a printed record are editorial. No app, user history or microphone was accessed.

## Files

- `final.mp4` is the H.264 and stereo AAC master at 1920 × 1080 and 60 fps. It runs from f0 through f2699. `poster.jpg` is its landscape cover.
- `sequence.py` chooses the stage by beat. `camera.py` fixes the sample pattern, shutter, cut boundaries and encoding. `source/` contains the GLSL shaders.
- `master.py` tracks inputs and verifies the generated pieces. `cache/master/` stores the picture receipts, continuous score, audio recipe and final assembly receipt. `finish.py` performs the full check of the native master.
- `cues.json` contains the recording edit, effect placements and principal visual moments. `contacts.json` extracts the visual moments for review tools. Times use zero-based video frames and 48 kHz samples.
- `materials.json` lists the local source files, exact shared effect inputs, checksums, first-party UI evidence and package versions. The local raw recordings and reference images stay outside the release.
- `cache/preview.mp4` is the original public review cut. The master has more time samples, cleaner moving drops and groove highlights, and less underlying foam noise behind the last guitar notes.

## Editing the sequence

| Local beats | Main modules | Event |
| --- | --- | --- |
| 0–13.84 | `premiere.py`, `concert.py`, `facets.py`, `liquid.py` | Coast footage, rotating type and the question mark |
| 13.84–24 | `phone.py`, `canal.py` | Touch, Listening and water passing through the mark |
| 24–39 | `journey.py`, `rhythm.py`, `forms.py` | Ice, letter contact, spray and the temperature change |
| 39–56 | `find.py`, `artist.py`, `pressing.py`, `jacket.py` | Result, artist, grooves and printed cover |
| 56–64.42 | `home.py` | Recently Found and Library |
| 64.42–84 | `wavefront.py`, `last.py` | Paper wave, sun, subject line and signature |

The score runs at 112 BPM. Beat zero lands 180 beats into the recording, following its 24 ms lead. The open guitar arrives at local beat 32. The edit crosses to a later passage 272 beats ahead during beats 71.09–71.49, preserving the final played chord. `score.py` synthesizes the surf and places stereo sound events. `record.py` shapes the musical perspective at the tap, through the ice and inside the curling page. The short lens and object cues use the same event positions as the graphics. A final −0.5 dB trim precedes AAC encoding.

## Rebuilding from the workspace

Use the project-root PowerShell shell with the existing Windows environment, local assets, FFmpeg and FFprobe on PATH and an OpenGL 4.3 context. The shared queue runs on one GPU at a time. Submit each command after the previous one completes. The paths in `materials.json` are relative to this project except the explicitly shared assets. No credentials or external service are needed.

If the cached plates, mist and jacket no longer exist, regenerate them in this order. The first command extracts only the Acadia sections used in the film. The last makes the square, moving-water cover.

```powershell
.venv/Scripts/python.exe projects/queue_run.py shazam -- .venv/Scripts/python.exe projects/shazam/plates.py spray treeline beam sun white
.venv/Scripts/python.exe projects/queue_run.py shazam -- .venv/Scripts/python.exe projects/shazam/mist.py
.venv/Scripts/python.exe projects/queue_run.py shazam -- .venv/Scripts/python.exe projects/shazam/sleeve.py -w 1536 -n 8
```

Generate or check the score and picture. These commands create an alternate `rebuild.mp4` so the approved version stays available for inspection.

```powershell
.venv/Scripts/python.exe projects/queue_run.py shazam -- .venv/Scripts/python.exe projects/shazam/master.py --audio
.venv/Scripts/python.exe projects/queue_run.py shazam -- .venv/Scripts/python.exe projects/shazam/master.py --part 1 2 3
.venv/Scripts/python.exe projects/queue_run.py shazam -- .venv/Scripts/python.exe projects/shazam/master.py --part 4 5 6 7 8 9 10 11
.venv/Scripts/python.exe projects/shazam/master.py --list
.venv/Scripts/python.exe projects/queue_run.py shazam -- .venv/Scripts/python.exe projects/shazam/master.py --assemble --output rebuild.mp4
.venv/Scripts/python.exe projects/queue_run.py shazam -- .venv/Scripts/python.exe projects/shazam/sync.py rebuild.mp4
```

When rendering an edited version, use a separate short identifier with `--version` on all master commands. For a picture-only rebuild, `--local-score` on assembly accepts an existing cleared, 48 kHz stereo WAV in lieu of the internal mix. Check its gain, timing, rights and credits separately. The source correlation check is specific to the original score.

### Recovery

A completed part has both a video and a matching JSON receipt. The source digest covers Python, shaders, plates, HDR, font files, cover, mist texture and sampling settings. An interrupted write leaves a pending file. Repeat the same part number to finish it. Existing valid pieces are skipped. A changed recipe or stale part is rejected. Use `--force` to replace only the requested numbered parts after inspecting the reason, or start a separate version when the inputs have changed. The assembly rejects mismatched signatures even when one changed shot appears visually identical.

Every cut falls on a whole-millisecond video frame. The camera reads absolute time for every exposure, including samples on either side of a cut. Assembly concatenates the picture without a second video encode, writes the complete audio once, and checks all 2,700 PTS values and the stream metadata.

The first three production receipts predate inclusion of `concert.py` in the picture list. The file sets the camera path for the opening panes. Its pre-render archive and the original have identical hashes. `cache/master/first-pass-archive.json` binds those three original receipts to that comparison and the complete recipe. The independent archival check is in `tests/archive.py`. Fresh renders include the file directly.

### Listening and phone checks

`tests/hinge.py` exercises short, independent half-size pieces and the final mux path. The higher ice position kept the base of the letter L visible. `tests/scan.py --path final.mp4 --tag native` decodes review boards. Run either through the queue.

`finish.py` compares the decoded frame checksums with all eleven original pieces, checks peak level and cadence and extracts the landscape cover at f658. It stores measurements in `cache/master/native-check.json`. To inspect compression using the original pilot frames, compare the left and right sides of `frames/native-edges-0.png` and `frames/native-edges-1.png`. These optional local comparisons use saved PNGs in `cache/native-test/` and `cache/native-b/`.

`sync.py` measures two things after decoding. The complete PCM mix is matched in quarter-second windows. For recorded effects, the dry source is rebuilt with the actual playback ratio, pan and reversal, and a short 315 Hz–11.8 kHz onset window is correlated against the decode. The search covers ±20 ms. Correlations below 0.23 are weak. Closely competing peaks or offsets beyond 2.35 ms are ambiguous. `cache/master/matches.json` and `cache/master/mix-correlation.json` keep the measured results. An inaudible or masked source cannot establish independent timing. Original synthesized sound layers are included only in the full mix comparison.

