# Gemini · The Lineup

Three acts on a concert poster dance into showtime order and land in Google Sheets.

[Film](https://raw.githubusercontent.com/Leonxlnx/cinetic-films/main/Gemini-to-Sheets.mp4) · [Production](finish.py) · [Picture](acts.py) · [Sound](score.py) · [Timeline](../../catalog/cues/gemini.json) · [Credits](credits.md) · [All films](../../README.md)

2,712 frames at 60 fps · 185 cues · Origami · Scott Buckley

## Production notes

These notes describe the original workstation. Paths to raw media, proofs and generated outputs refer to local files. See [the build guide](../../BUILD.md) for what the source checkout includes.

Three fictional acts arrive in billing order. A short request sorts their times. Exporting the response puts the same nine values in a new Google Sheet. Selecting row 2 gives the first show, KICK SUN at 18:00 in the Yard.

The 45.2-second picture has 2,712 frames at 60 fps. One editable [lineup](lineup.csv) supplies the concert times, band names and stages throughout. The input reads the third, first and second rows in that order. The reply and destination use ascending time. The artwork is fitted to three two-word act names, their stages and 24-hour times. Changing a name or its length calls for another spacing pass. The final aperture is shaped to the O in FOX.

## On screen

| Time | Picture |
| --- | --- |
| 0–8.11 s | The counters in LOOP FOX open onto KICK SUN. Four lines under the time become an FM wave. |
| 8.11–15.68 s | Three bands carry their names into the Gemini text box. The cursor presses Send. |
| 15.68–19.93 s | The two earlier shows pass LOOP FOX in sequence. Each stage stays attached to its own time. |
| 19.93–26.59 s | The same names settle in the response. The cursor selects Export to Sheets and then Open Sheets. |
| 26.59–31.37 s | The crossbar of an e becomes four moving strings. Three groups weave through the columns and open into cells. |
| 31.37–35.95 s | A Sheets view shows all nine values. Selecting the second row locates the earliest act. |
| 35.95–45.2 s | That row unfolds, the other acts join it, and four divisions in each band turn to the closing thought. The last rules open around the Gemini spark. |

The concert, kinetic lettering and interwoven fields are original motion design. The interface scenes reconstruct a plausible desktop session with a fictional answer. The spreadsheet title uses the opening line of the prompt. The selected row is a separate user action after export. See [credits and reference details](credits.md) for the controls, product variants, brands, fonts and recordings.

## Picture and score

The renderer uses a 1,920 × 1,080 artwork coordinate system. HarfBuzz shapes the words. Skia draws the outlines, including the actual signed contours used as the print changes into the spreadsheet type. ModernGL draws the folded strips and the intersecting strands with depth testing. The native pass integrates multiple temporal exposures per frame with a 0.421-frame shutter. The fastest moves through the O and the FM wave receive 24 and 16 samples. Other intervals use three to eight.

The score uses a continuous excerpt of Scott Buckley’s *Origami*, starting at 137.884 seconds in the recording. The entrance takes 61 ms. The music tails off for 1.051 seconds, with a shorter master fade over the last 210 ms. [music.py](music.py) carries the level moves and opening rhythm. [coda.py](coda.py) takes over as the selected show returns. Each selected contact has a source file, trim, pitch, filter, pan and sync point. Every picture frame is exactly 800 stereo samples at 48 kHz. The [cue list](cues.json) uses absolute zero-based frames. Keep the track credit in [credits.md](credits.md) with the video description.

## Local build

Run from the root of the production workspace with the existing Python environment. The renderer uses Python, NumPy, SciPy, Pillow, OpenCV, skia-python, uharfbuzz, ModernGL with OpenGL 4.3, psutil, SoundFile, pyloudnorm, FFmpeg and ffprobe. The shared helpers are in the parent projects directory. Original brand assets, recordings and reference captures stay in the local production copy. The [source receipt](sources.json) lists the production filenames, origins and hashes.

```powershell
.\.venv\Scripts\python.exe -X utf8 projects/gemini/sources.py
.\.venv\Scripts\python.exe -X utf8 projects/gemini/reels.py --status
.\.venv\Scripts\python.exe projects/queue_run.py gemini -- .\.venv\Scripts\python.exe -X utf8 projects/gemini/reels.py --mix
.\.venv\Scripts\python.exe projects/queue_run.py gemini -- .\.venv\Scripts\python.exe -X utf8 projects/gemini/reels.py --all --budget 720
.\.venv\Scripts\python.exe projects/queue_run.py gemini -- .\.venv\Scripts\python.exe -X utf8 projects/gemini/finish.py --join --name alternate --checks
```

The budget ends a queue turn between completed chapters. The same all-chapters command resumes from the remaining work. Assembly checks every video packet and the current source receipts. A new output name preserves earlier exports. The mix contains 2,169,600 stereo samples. To use another cleared 48 kHz stereo WAV of that length, skip the mix step and pass its location to the assembly command with `--score`. The custom soundtrack omits production cue checks.

| Chapter | Inclusive frames | Main sources |
| --- | --- | --- |
| opening | 0–486 | acts.py, concert.glsl, joint.glsl |
| request | 487–940 | weave.py, weave.vert, weave.glsl, interface.py, gemini.py, gate.py |
| order | 941–1196 | weave.py, weave.vert, weave.glsl |
| reply | 1197–1595 | interface.py, gemini.py, gate.py, gate.glsl |
| weave | 1596–1797 | threads.py, cloth.vert, cloth.glsl |
| sheet | 1798–2156 | threads.py, sheet.py, lettering.py |
| return | 2157–2323 | reprise.py, farewell.py, turn.vert, turn.glsl |
| line | 2324–2711 | farewell.py, types.glsl |

To rebuild a selected group, use `--chapters` and the chapter names in place of `--all`. Common changes can affect several groups. The status command rechecks each group against its own source hashes. The native pictures and raw proof frames live in `out/reels`, the mix in `out` and the named assemblies in `out/masters`.

The cover (`poster.jpg`) uses the three actual concert treatments, the title and the official lockup. Run `covers.py --write` to replace it with a new print of the approved layout. For another 960 × 540 review, use `checkproof.py` with a new name. Adding `--dry-run` encodes one frame in the local cache.

## Editorial checks

- `blocking.py --duration` reads the real control targets, glyph outlines and camera transforms. It updates `cache/geometry.json`, which feeds `readout.py` and `glance.py`. The latter compares each field in a 320-pixel picture against the three candidate words in its column. This checks identity and registration. Inspect the miniature itself for readability.
- `aperture.py` measures FOX. `gaps.py` checks the optical gaps, `counters.py` the changing glyph contours and `inkcheck.py --envelope` the area each data value needs. `passagecheck.py` measures the entrance to the prompt and answer. `brushcheck.py --delivery` checks the pointer against the actual printed words.
- `clearance.py` measures the physical distance between the moving concert bands. `weft_check.py` checks the woven surfaces. `bladegap.py` inspects the twelve reversing strips and `printcheck.py` the negative space in the last two lines.
- `strike.py` calculates 38 contact times from the picture. `switches.py` checks the quiet travel inside both switch recordings and the time of deepest arrow compression. `balance.py` checks peak levels and stereo balance in the PCM mix.
- `finish.py` compares the joined picture with separate decodes of each chapter and the raw captures. `matches.py` compares the original edited effects with the decoded soundtrack. Weak and ambiguous matches stay separate. Add `--review` with the local path of Cinetic Studio’s review script for the detailed cadence, color and audio report.
- The `--checks` option adds the miniature, transitions, filtered stereo waveforms and the visual rhythm of the fastest moves. These boards live in `prev`, in the folder named for the assembly. For a fresh production tree without the geometry cache, first run `blocking.py --duration`.

## Versions

The 960 × 540 review is lineup-B (`prev/lineup-B.mp4`). Its original video, soundtrack, cue list and source hashes remain intact. Eleven earlier source files live under `revision/lineup-B`. The read-only `history.py` verifies all 95 original picture and sound inputs without replacing current work. Production notes (`worklog.md`) record the decisions, including the comparison of the two ways to put the shows in order.

## Release checks

The [finished film](https://raw.githubusercontent.com/Leonxlnx/cinetic-films/main/Gemini-to-Sheets.mp4) matches the hash in the assembly receipt (`out/masters/stage-a.json`). It runs 45.2 seconds at 1920 × 1080 and 60 progressive frames per second. It carries BT.709 H.264 video and 48 kHz stereo AAC. The file measures 39,263,062 bytes and its SHA-256 is `4f7d56d0400bd32db0f1eb298db74c104f265b91a8cbfb2f4833dc296202fc1c`.

- The decoded inspection (`prev/stage-a-review/decoded/report.json`) found regular timestamps and no doubled frames. Blue briefly fills the picture on frames 1631 and 1632 as the camera passes through the crossbar of the first e in Sheets.
- All 48 chapter boundary samples (`prev/stage-a-review/picture.json`) matched the separate chapter decodes. Against 40 original frames the minimum luma PSNR was 40.246 dB. The minimum luma SSIM at 384 pixels wide was 0.997361.
- The 320-pixel review (`prev/stage-a-review/glance-320.png`) follows all nine values through six pauses. The identity check (`prev/stage-a-review/glance-320.json`) confirmed the expected order at each pause.
- Audio starts with the picture and measures −14.3 LUFS integrated and −1.6 dBTP. The stereo check (`prev/stage-a-review/stereo.json`) covers the 2,169,600 samples per channel in the program, excluding decoder padding.
- Of 185 effects, 19 were too short for comparison, 49 gave weak matches and one gave an ambiguous match. The other 116 source matches (`prev/stage-a-review/source-matches.json`) had a median timing error of 0 ms and a maximum absolute error of 0.125 ms.
- The switch recordings include quiet mechanical travel before contact. Aligning each source to its main transient brought the eight press and release accents (`prev/stage-a-review/presses.png`) within 0.854 ms of their picture targets. The measured offsets (`prev/stage-a-review/presses.json`) use a 2 ms envelope in the filtered decoded mix.
