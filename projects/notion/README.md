# Notion Calendar · Windy!

An illustrator has a cover to draw and a kite to fly. Both at four.

[Film](https://raw.githubusercontent.com/Leonxlnx/cinetic-films/main/Notion-Calendar.mp4) · [Production](master.py) · [Picture](cut.py) · [Sound](score.py) · [Timeline](../../catalog/cues/notion.json) · [Credits](credits.md) · [All films](../../README.md)

2,850 frames at 60 fps · 82 cues · Coffee or Tea · Michael Ramir C.

## Production notes

These notes describe the original workstation. Paths to raw media, proofs and generated outputs refer to local files. See [the build guide](../../BUILD.md) for what the source checkout includes.

The illustrator on this project has two four o’clock plans. Dragging the blue database task gives the job an earlier hour. Its page holds the rough for a picture book. The rough becomes a physical book, then a miniature landscape, then a windy afternoon.

## Open the cut

The delivery uses a 1920 × 1080 gate and 2,850 pictures at 60 fps. Runtime is 47.5 seconds. The MP4 combines H.264 video in limited-range Rec. 709 with 48 kHz stereo AAC. `poster.jpg` shows the open pop-up at frame 1,701, 28.35 seconds into the decoded film. `credits.md` lists the recordings, lettering, first-party interface references and usage terms. The dates and event names in the interface are fictional.

| Chapter | Frames, inclusive | Action | Main source |
| --- | --- | --- | --- |
| `plans` | 0–556 | A pencil, a kite and a pair of clashing time tickets | `desk.py`, `plates.py` |
| `day` | 557–882 | The two slips register with Day view | `calendar_ui.py` |
| `drag` | 883–1311 | The task moves to two. Manage in Notion opens its page and shows the updated date | `calendar_ui.py`, `cut.py` |
| `time` | 1312–1585 | The attached sketch becomes a physical jacket. The time stamp turns | `desk.py`, `theatre.py` |
| `book` | 1586–1791 | The spine opens and the illustrated layers stand up | `theatre.py` |
| `run` | 1792–2065 | Taro runs across the same hills. The kite winks | `taro.py`, `meadow.py`, `kite.py` |
| `kite` | 2066–2374 | Three red pencil marks return on the leap. The scarf pulls in a blank page | `finale.py` |
| `stub` | 2375–2849 | The miniature dog brings back the ticket. Its illustrated stub flips over | `signoff.py` |

## Rebuild from the workspace

Use PowerShell at the workspace root. Python 3.13, the libraries in `film/requirements.txt`, FFmpeg, ffprobe and a working OpenGL 4.3 driver were used here. Creating the two static Fraunces faces also uses `fonttools==4.69.1`. The workspace supplies `projects/guard.py`, `projects/ink.py`, `projects/queue_run.py`, `projects/limit.py` and the four local Inter instances in `projects/assets`. Their names and weights are Text 420, Book 550, Strong 720 and Heavy 860.

`prepare.py` checks SHA-256 receipts and creates the local scratch directories. `--restore` retrieves missing artwork and type references and creates the two static Fraunces instances. Audio stays offline. The editable project accepts an existing cleared local score. The source package omits the stock recordings. A source change causes a checksum error. Existing input files remain untouched. `--art-references` includes the additional official design stills in the check. `--recordings` verifies all 23 original audio files against the offline receipts.

```powershell
.venv/Scripts/python.exe projects/notion/prepare.py --restore
.venv/Scripts/python.exe projects/notion/master.py --score ".\my-score.wav"
```

Use your own cleared stereo PCM WAV in place of `my-score.wav`. The source timing is exactly 47.5 seconds, or 2,280,000 samples per channel at 48 kHz. The local file stays untouched. The second command schedules eight picture chapters through the workspace queue. Start `master.py` directly. Each queue turn handles up to three chapters. It can release the queue sooner if the machine slows down. Use `--per-turn 1` for the shortest turns. Its default output is `projects/notion/final.mp4`. Rerunning the same command reuses complete batches matching the visual source revision. After any change to the art or camera code, run the full build to keep all eight clips consistent. Use the commands below to repeat selected batches of the same version or replace the soundtrack. To keep the current export, use the same `--variant` name on each command for the new version. Named exports are saved under `projects/notion/prev`.

```powershell
.venv/Scripts/python.exe projects/notion/master.py --only book run --fresh
.venv/Scripts/python.exe projects/notion/master.py --join --score ".\my-score.wav"
```

The assembler validates every clip, concatenates the encoded picture without another generation of compression and encodes the stereo master once. It checks all presentation times, the four color fields, audio format and duration. The chapter receipts in `out/batches` include file hashes and exact ranges. The visual key covers the camera, shader and illustration code, each typeface, the source manifest and the render settings. An external score is identified by its hash. For the original mix `out/score.json` ties the arrangement to its master WAV and cue sheet. `result.json` inside the revision folder includes both sets of hashes and the exact poster frame.

## Inspect or revise a shot

The timeline in `cut.py` uses beats at 105 BPM. Beat zero falls at 0.14 seconds. A beat value `b` maps to the nearest video frame with `round((0.14 + b × 60 / 105) × 60)`. The first frame at or after a cut starts the new shot. All shutter samples from the same frame stay on its side of a cut.

```powershell
.venv/Scripts/python.exe projects/notion/render.py --width 800 --still 4.1 14 28.5 38 49.3 64.35 75.1
.venv/Scripts/python.exe projects/notion/master.py --variant preview --draft --width 832 --samples 2 --two-reels --score ".\my-score.wav"
.venv/Scripts/python.exe projects/queue_run.py notion -- .venv/Scripts/python.exe projects/notion/board.py prev/preview.mp4 --out prev/board.jpg
```

The first command writes selected poses under `projects/notion/prev`. The last two build and inspect a complete moving proxy. `render.py` also accepts a range in seconds with `--start` and `--end`. The default for individual proofs is one sample. For the final exposure settings use `--high --samples 0`. Use the queue wrapper for moving tests and full-resolution proofs.

```powershell
.venv/Scripts/python.exe projects/queue_run.py notion -- .venv/Scripts/python.exe projects/notion/render.py --high --samples 0 --width 1920 --start 29.5 --end 32.5 --out prev/stride.mp4 --score (Resolve-Path -LiteralPath ".\my-score.wav").Path
.venv/Scripts/python.exe projects/queue_run.py notion -- .venv/Scripts/python.exe projects/notion/checks.py
.venv/Scripts/python.exe projects/queue_run.py notion -- .venv/Scripts/python.exe cinetic-studio/scripts/review.py projects/notion/final.mp4 --out projects/notion/prev/review --minimum 40 --seconds 47.5 --size 1920x1080 --fps 60 --web --strict-cadence --max-peak -1.2 --auto --html --cues projects/notion/cues.json
.venv/Scripts/python.exe projects/queue_run.py notion -- .venv/Scripts/python.exe projects/notion/conform.py
```

## Edit the materials and sound

`press.py` draws the paper meshes, premultiplied print textures, cotton fibers, variable shadows and optical blur. The art coordinates run right, down and toward the viewer. `brush.py` gives the cuts and ink lines their irregular edges. `book.py` builds the pencil and physical lettering. `taro.py` generates the outline of each leg at every exposure. `stride_check.py` tests the four planted toes against a level, constant-speed ground.

`checks.py` writes `out/checks.json`. It projects the actual lettering and pointer into the camera, measures where each paw lands during the changing-speed run, and checks whether the cord stays attached when the paper bends. The film review checks the decoded picture and sound. `conform.py` rerenders the handoffs and compares their luma with the delivered film at the same time and on neighboring frames. See `prev/review/continuity/continuity.json` and the matching native detail sheets.

`score.py` contains the music edits and the individual sound cues. The optional `master.py --mix` path is for the original local production with all recording receipts verified. Use `--score` for other local soundtracks. Each recorded action has a source sync point, trim, playback rate, level and stereo position. The sync point lands on the named frame even when its playback speed changes. `out/mix.wav` is the 24-bit pre-encode mix. Raw stock stays local. See the licensing notes in `credits.md` before using the film elsewhere.

## Check the original production cues

The cue sheet documents the supplied film. For a different soundtrack, replace the cue sheet used in review or omit the review command’s `--cues` option. Audio source matching requires the original cleared local recordings. It is separate from picture verification.

`matches.py` compares the original recordings, using the trims, filters and playback rates in `cues.json`, with the decoded stereo track. It never uses the master WAV as a reference. `prev/review/source-matches.json` lists the observed peaks. The detailed file alongside it records the runner-up values, sample counts and tested film hash. A positive offset places the strongest match after its target frame.

The test searches 115 ms either side of the cue with a fixed 380 Hz to 10.8 kHz bandpass and a treble emphasis applied equally to both signals. It uses normalized stereo correlation. A peak below 0.14 or less than five robust standard deviations above the neighborhood median is weak. A competing peak within 0.047 outside an 11 ms window makes the result ambiguous. Peaks near the search limit also receive that label. A strong match measures placement in the delivered audio. The visible event and the source sync point still need to be judged together.

