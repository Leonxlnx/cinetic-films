# Slack huddles · Before Noon

The magazine needs a cover by noon. A pencil stroke settles the choice on the call. How will the editor who missed it know?

[Film](https://raw.githubusercontent.com/Leonxlnx/cinetic-films/main/Slack-Huddles-Before-Noon.mp4) · [Production](build.py) · [Picture](gesture.py) · [Sound](mastermix.py) · [Timeline](../../catalog/cues/slack.json) · [Credits](credits.md) · [All films](../../README.md)

2,700 frames at 60 fps · 45 cues · Boulevard · JMHBM (Beat Mekanik)

## Production notes

These notes describe the original workstation. Paths to raw media, proofs and generated outputs refer to local files. See [the build guide](../../BUILD.md) for what the source checkout includes.

An independent 45-second educational motion study of a two-person call, a shared screen and the decision that reaches a third channel member. All three people, the studio, the channel, the artwork and the resulting notes are made up. The controls are reconstructed. See [the treatment](treatment.md), [credits and product references](credits.md) and the work log (`WORK.md`).

## Watch and inspect

The [verification record](VERIFY.md) includes file hashes, the decoded frame and audio results, annotated contacts, a link to the local player and the differences between the earlier and selected films.

- `final.mp4` is the finished 1920 × 1080 film. `preview.mp4` is a separately rasterized 960 × 540 workprint of the same cut. Both have 2,700 progressive frames at 60 fps, 45 seconds and the same stereo 48 kHz audio.
- The [earlier edition](https://raw.githubusercontent.com/Leonxlnx/cinetic-films/main/Slack-Huddles-Before-Noon.mp4) remains intact with its original source, artwork, research, reports and dependencies. See the archival restore guide (`earlier/RESTORE.md`). The selected loop (`proof/selection-2.png`) calls attention to “blue cover” once the action has left the canvas. Its ink lands on the i in “print.” This editorial stroke leaves the task open.
- `poster.jpg` comes from master frame 1148, when both editions are on the shared screen. `public.txt` provides the plain-text attribution embedded in the movie. Keep the credits with the film. This is a private independent study. Any use as advertising would require separate authorization.
- `proof/blue.mp4` is the first 5.7-second scored test. Its first frame corresponds to full-film frame 1020. Its contact board is `proof/blue-A.png`.
- `edit.json` lists the editorial copy, read intervals and product actions. `cues.json` is the authored contact map. `matches.json` reports the location of each edited effect in the actual stereo master. `details.json` records 15 native coordinates for close inspection. Frame indices start at zero. End positions are exclusive.
- `reports/master/index.html` opens the local review alongside its data. `reports/master/report.json` and `reports/master/delta.csv` cover decoded cadence, visual checks and the independent mix measurement. `reports/master-receipt.json`, `reports/technical.json` and `reports/sound.json` contain checksums, program timing, poster provenance, visible title bounds and individual cue evidence. Keep these records private along with the source files.

## Selected edition

[The private study](experiment/README.md) compares two approaches to the second impression. The freehand version was chosen. The edition record (`reports/edition.json`) checks its source positions, unchanged chapters, original audio packets and poster. The approved earlier camera and the selected camera have identical source CRCs outside 2134–2313. The 540p workprint also includes the paper contact already corrected in the original master. The comparison strips (`reports/selection.json`) use exact presentation timestamps in all three files.

## Rebuild on this workstation

The commands below run in PowerShell at the workspace root. The environment used Python 3.13.17, FFmpeg and ffprobe 8.0.1 with libx264 and native AAC, Skia Python 144.1, uharfbuzz 0.57.0, NumPy 2.5.5, opencv-python-headless 5.1.0.95, Pillow 13.0.0, SciPy 1.18.1, SoundFile 0.14.0, pyloudnorm 0.2.0 and psutil 7.2.2. Source fonts and their licenses are local. The shared workspace provides `projects/guard.py`, `projects/queue_run.py`, `projects/limit.py` and `projects/assets/kenney-interface`.

The rasterizer uses CPU Skia. Every frame is evaluated at its native time with additional subframe exposures during selected moves. The title is stationary from frame 2583. The video builder validates each chapter before joining it, then checks every presentation timestamp and performs a strict decode. Repeating the same command can reuse intact chapters with matching rendering inputs. A modified drawing module causes new chapter hashes.

```powershell
$python = ".venv/Scripts/python.exe"
$project = "projects/slack"
$studio = Join-Path $env:CODEX_HOME "skills/cinetic-studio/scripts"

& $python -B -X utf8 "$project/argument.py"
& $python -B -X utf8 "$project/gesture.py"
& $python -B -X utf8 "$project/geometry.py"
& $python -B -X utf8 "$studio/review.py" --plan "$project/edit.json" --fps 60 --seconds 45
```

The existing mixed score is sufficient to rebuild the pictures. Keep `cache/score.wav`, `cache/score-ledger.json`, `cache/score.m4a` and `cache/score-hearing.json` together. If the score changes, remake these four files from the local sound sources first.

```powershell
& $python -B -X utf8 projects/queue_run.py slack -- $python -B -X utf8 "$project/mastermix.py" --tools $studio
```

Each command below starts a separate queue ticket. Finish one before starting another. The first two are optional. The last ticket builds the film in chapters and runs the complete verification pass. Set `$studio` to the local cinetic-studio scripts directory if installed elsewhere.

```powershell
& $python -B -X utf8 projects/queue_run.py slack -- $python -B -X utf8 "$project/build.py" blue
& $python -B -X utf8 projects/queue_run.py slack -- $python -B -X utf8 "$project/build.py" preview
$env:CINETIC_SCRIPTS = $studio
& $python -B -X utf8 projects/queue_run.py slack -- $python -B -X utf8 "$project/deliver.py"
```

The fixed selection has a separate `edition.py` queue driver. It fingerprints all picture sources and accepts only the selected freehand changes against the archived baseline. It reuses the unchanged encoded chapters, compares source positions and encoded audio, builds both sizes and runs the full review. Its receipt points to the earlier source tokens for the five inherited native chapters. Use the commands above for future edits and a full redraw. To repeat only this fixed selection while the earlier chapter receipts are intact, use the following ticket instead.

```powershell
& $python -B -X utf8 projects/queue_run.py slack -- $python -B -X utf8 "$project/edition.py"
```

The two phases of `deliver.py` are `build.py master` and `check.py`. The latter measures the delivered audio, performs a second file review and extracts the poster. To repeat only verification on an existing master, use this shorter queue ticket.

```powershell
& $python -B -X utf8 projects/queue_run.py slack -- $python -B -X utf8 "$project/check.py" --tools $studio
```

To see the two endpoints of every editorial read and all 15 native contacts, run `readings.py` after verification. It uses the decoded strips from the review. The examples below also generate an integrated still and a small contact sheet of exact decoded positions using the original presentation timestamps.

```powershell
& $python -B -X utf8 "$project/readings.py"
& $python -B -X utf8 projects/queue_run.py slack -- $python -B -X utf8 "$project/stock.py" 1148
& $python -B -X utf8 "$project/sheets.py" blue pencil 1020 1086 1148 1196 1236 1356 --width 390 --cols 3
```

## Source map

| Area | Modules | What to edit |
| --- | --- | --- |
| Typography | `letters.py`, `studio.py`, `voice.py`, `pressure.py` | HarfBuzz shaping, vector glyphs, ink bounds, stroke and voice profiles |
| Opening and controls | `reflow.py`, `blade.py`, `counterlift.py`, `callturn.py`, `channel.py`, `room.py`, `controls.py`, `team.py` | The caret, release of the two speakers, call controls and portrait drawings |
| Editions | `journal.py`, `duet.py`, `choice.py`, `inkturn.py` | Cover art and the transfer from two voices onto paper |
| Pencil and answer | `sharedview.py`, `sharing.py`, `nib.py`, `etch.py`, `membrane.py` | Shared-screen framing, sampled pen path, drawing masks and raised blue type |
| Notes | `callend.py`, `proofword.py`, `continuation.py`, `nextsteps.py`, `letterpress.py`, `threadview.py`, `notespage.py` | Call closure, surviving word, counter transfer and notes canvas |
| Press and title | `handoff.py`, `recall.py`, `whatprint.py`, `registration_type.py`, `screenprint.py`, `pressroom.py`, `signature.py` | The absent colleague, task, freehand loop, ink transfer, process inks and final title |
| Camera and encoder | `pointershutter.py`, `shutter.py`, `exposure.py`, `area.py`, `stock.py`, `build.py` | Temporal samples, raster stages, local filtering, chapter receipts and mux |
| Sound | `tune.py`, `foley.py`, `voicing.py`, `impression.py`, `chordtail.py`, `score.py` | Music edit, recorded sources, two voices, pencil, press and ending |
| Verification | `geometry.py`, `gesture.py`, `listen.py`, `sheets.py`, `check.py` | Ink clearance, pointer contact, AAC timing, decoded images and poster |

Each gesture is a parameterized path. A single time parameter drives the tip and the end of the gold line. The amber mark splits into two voices. The cover geometry feeds a signed distance field inside the answer. The o of “notes” is cut at three o’clock and matched to the e of “next” by quadratic subdivision. The editorial loop follows an arc-length path with a pressure curve. Its blue front reaches the original i in “print” and spreads over the glyphs as the same word changes typefaces. The final h in “huddles” lands on the masthead’s h.

The music returns from its percussion break on the brass note at frame 1500. One frame contains 800 soundtrack samples. Recorded effects are filtered and retimed before their attacks are located. A match in the final stereo program is the evidence for each cue. The mono check and stem-assisted comparison are recorded separately. `reports/cue-timings.csv` compares the leading silence in each original recording, the placement of the edited cue in samples and the measured stereo and mono delays. For instance, the page movement at frame 1851 starts 2592 samples earlier so its attack lands on that frame. The vocal responses are musical sound design. There is no recorded spoken dialogue.

The rebuild works offline from the current assets. Audition sources, third-party reference captures, private production studies and original sound files remain local. The separate licenses and product assumptions are in [credits.md](credits.md).
