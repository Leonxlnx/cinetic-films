# Apple Intelligence · Right to the Point

An invitation gets tangled in the details. Writing Tools pulls out the day, time and room.

[Film](https://raw.githubusercontent.com/Leonxlnx/cinetic-films/main/Apple-Writing-Tools.mp4) · [Production](master.py) · [Picture](opening.py) · [Sound](score.py) · [Timeline](../../catalog/cues/writing.json) · [Credits](credits.md) · [All films](../../README.md)

2,610 frames at 60 fps · 76 cues · Waiting TTTT · Loyalty Freak Music

## Production notes

These notes describe the original workstation. Paths to raw media, proofs and generated outputs refer to local files. See [the build guide](../../BUILD.md) for what the source checkout includes.

Writing Tools in Apple Intelligence on Mac turns a selected passage into a short list with **Key Points**. This 43.5-second motion study follows three full stops in a note about a first screening. We see them as an ellipsis, punctuation, bullets and finally the dots on three letters.

The note is original. The set of three bullets is one illustrative result. The animation uses the macOS Tahoe 26 version of Notes and Writing Tools. We reconstructed the panels from Apple’s Mac User Guide, enlarged the controls, and used the button and toolbar symbols from that guide. The action follows selection in Notes, the Writing Tools button and a click on Key Points. We return to Notes after Replace has been chosen off screen. The moving ink, embossed letters, traveling dots and tonal cues express the edit. The [credits](credits.md) identify all outside material and explain the rights limitations.

## Measured release

[Watch the local film](https://raw.githubusercontent.com/Leonxlnx/cinetic-films/main/Apple-Writing-Tools.mp4) · Poster (`poster.jpg`) · [Cue sheet](cues.json) · [Production notes](production.md)

Edition A runs for 43.500 seconds, with 2,610 progressive 1920 × 1080 frames at 60 fps, square pixels, limited Rec.709 H.264 and 48 kHz stereo AAC. The encoded file is 29,238,773 bytes. Its SHA-256 is `6e68d914ec65f03c0ae85e827a2ce355cc9c3bbb95c7781544d41d5419814c1d`.

The decoded track measures −14.3 LUFS and −1.8 dBTP. Both streams start at zero and end together. Of the 76 scheduled sounds, 64 produced distinct matches in the AAC mix. Their largest absolute delay was two samples, or 0.0417 ms. The two mouse releases, the pitched Key Points gesture, all three period notes and all three bullet notes match at zero offset. Twelve other sounds have competing peaks. We leave those delays unconfirmed. One is the faint paper texture beneath the much louder third bullet.

| Inspect | Local evidence |
| --- | --- |
| The four principal visual decisions | Two studies beside each decoded frame (`review/master-a-choices.png`) |
| The button and the music | Click in motion (`review/master-a-triptych.png`), 18 punctuation contacts (`review/master-a-punctuation.png`), individual source matches (`review/master-a-cue-matches.json`) |
| Every cut and the final lockup | Original and decoded pairs (`review/master-a-joins.png`), phone lettering (`review/master-a-phone.png`) |
| Integrity | Release receipt (`review/master-a-release.json`), decoded review (`review/master-a-proof/report.json`), boundary and timing checks (`review/master-a-verification.json`), offline recovery (`review/master-a-recovery-one.json`) |
| Sources | Local asset ledger (`review/master-a-sources.json`) and [public credits](credits.md) |

## The note

The original paragraph sits under the heading **First screening**.

> Okay, so after a fair bit of back and forth, our first screening is this Friday. To give everyone time to settle in, we’ll start the film at 5 PM. And in case anyone missed the room change, it’s in Studio B.

Its three final details are **Friday**, **5 PM** and **Studio B**. The first is a little further along the line than the last. Their different starting positions give the camera its direction.

## The cut

Frames are zero-based, inclusive, at 60 fps. All lettering runs use Inter sans-serif outlines from the local font files. `forms.py` draws the actual application controls, checks the run inventory including the cover and looks for missing glyphs before release. `review/forms.json` records each family, weight, font checksum, glyph ID and string.

| Shot | Frames | What happens | Primary controls |
| --- | --- | --- | --- |
| 0 | 0–318 | “Okay, so…” drops a line. “back” and “forth” send the page in opposite directions. | `opening.py`, `turn.py`, `press.vert` |
| 1 | 319–632 | The camera recovers the whole note. The cursor selects it and the blue button appears. | `mac.py`, `notes.py`, `notes.glsl` |
| 2 | 633–899 | The menu opens. The pointer travels to Key Points. | `notes.py`, `notes.glsl` |
| 3 | 900–1034 | The click gives the three dots their colors. The bars in the symbol open into the original lines. | `handoff.glsl`, `mac.py` |
| 4 | 1035–1574 | Friday, 5 PM and Studio B rise from their own lines. The force passes through the surrounding text. | `pick.py`, `read.vert`, `press.glsl` |
| 5 | 1575–1829 | Each period takes up the surrounding prose, passes through a letter counter and settles in the margin. | `points.py`, `graph.vert`, `graph.glsl` |
| 6 | 1830–2030 | The concise note appears in its original window. | `returning.py`, `notes.glsl` |
| 7 | 2031–2114 | The bullets gather into the ellipsis from the first line. | `returning.py` |
| 8 | 2115–2609 | “Right.” becomes “Right to the point.” Three dots make the final signature. | `signature.py`, `graph.glsl` |

`text.py` holds the script, selected phrases and optical spacing. HarfBuzz shapes each run. Skia draws the front masks and supplies the same contours to `press.py` for the sidewalls. Every straight edge keeps its own normal, and adjacent curves share tangents. The surface reflects a spectrum in linear light. A screen-space excursion limit keeps the stops round as the letters change direction.

The note has seven lines. Its width, the active words and three counter positions are part of the composition. After a copy change, check the exact line breaks in `paragraph.py`, the entry positions in `handoff.glsl` and the counter coordinates in `points.py`. Use a new artboard cache name in `mac.py`, `master.py` and `recover.py` if changing either the controls or the original note. Keep the approved `cache/notes-4.npz` available for an exact comparison.

## From the phone review to the master

The first phone export and its receipt are in `review/mobile1.mp4` and `review/mobile1-receipt.json`. Its scripts are in `snapshots/mobile1b`. The two editions have the same frame numbers and running time. `review/lock-a.json` records the approved master inputs, shutter counts, poster, PCM and cue hashes.

| Frames | Shots | Finishing change |
| --- | --- | --- |
| 0–2609 | All | Render at native size, integrate more shutter samples where movement is fastest and keep white paper steady with 32-bit floating-point accumulation. |
| 319–352 | 1 | Carry the large “forth,” mask over the start of the pullback into the note. |
| 630–931 | 1, 2, 3 | Set the panel’s left edge 1.3 units farther out. Let each Key Points dot bloom in turn. The sound now has three pitches at samples 729100, 733600 and 738100. |
| 1035–1588 | 4, 5 | Share the ink color during the two transfers between raised type and print. Fade the supporting text to its final gray. |
| 2160–2194 | 8 | Raise “to” from the place where the period paused after “Right.” |
| 2327–2609 | 8 | Open the spacing at the adjacent o’s in Tools and the outer letters of Apple Intelligence. |

## Run locally

The production environment is at the workspace root on the original machine. It uses Python, NumPy, SciPy, Pillow, skia-python, uharfbuzz, fontTools, soundfile, OpenCV, psutil, requests, Beautiful Soup, ModernGL with OpenGL 4.3, FFmpeg and ffprobe. The shared type and drawing helpers are in `projects/ink.py`. The workspace scripts `guard.py`, `queue_run.py` and `limit.py` under `projects` bound the cost of each render and serialize heavy work.

In PowerShell at the workspace root, choose a fresh key for a new edition. These commands use the key `next` and leave the master intact.

```powershell
$python = ".venv/Scripts/python.exe"
$film = "projects/writing"
& $python "$film/forms.py"
& $python "$film/bridges.py"
& $python "$film/pages.py"
& $python "$film/strip.py" readiness 912 917 923 1084 1260 1392 1755 1784 2202 2532 --width 384 --cols 2
& $python projects/queue_run.py writing -- $python -u "$film/movie.py" --key rehearsal-next --width 960 --samples .48
& $python projects/queue_run.py writing -- $python -u "$film/ticket.py" --key next
```

The half-resolution review renders frames at their original timestamps with fewer shutter samples. The native pass renders all 2,610 frames at 1920 × 1080 into the numbered shots under `cache/native-next`. Repeat the last command after each successful checkpoint until it reports the joined master. The scheduler uses local timings in `review/mobile1-planning.json` and the speed of the most recent shots. It returns the GPU to the queue between batches.

To omit the scheduler, use the following two commands in place of the ticket. One or more shot numbers may follow `--shots`. The second command assembles the nine finished shots.

```powershell
& $python projects/queue_run.py writing -- $python -u "$film/master.py" --key next --shots 0 1 2 3
& $python projects/queue_run.py writing -- $python -u "$film/master.py" --key next --shots 4 5 6 7 8 --join
```

The shutter integrates time samples in linear light over 160 degrees. The fastest moves receive denser sampling. `encode.py` performs the limited-range Rec.709 conversion before H.264 compression. The original coded picture samples are joined to one continuous 48 kHz stereo AAC track. The candidate, cues, poster and receipts appear in `review`.

```powershell
& $python projects/queue_run.py writing -- $python -u "$film/verify.py" --key next
& $python projects/queue_run.py writing -- $python -u "$film/cover.py" --width 1920 --take 19 --master --key cover-next
& $python "$film/contacts.py" --key master-next
& $python "$film/actioncheck.py" --cues master-next
& $python "$film/smalltype.py" --movie master-next
& $python "$film/punctuation.py" --key master-next --movie
& $python "$film/triptych.py" --key master-next
& $python "$film/counterhold.py"
& $python "$film/choices.py" --movie master-next
& $python "$film/ledger.py" --key master-next
```

For one pass through verification, independent recovery and all the decoded stills, the production shorthand is `& $python projects/queue_run.py writing -- $python -u "$film/checkrun.py" --key next --take take-one --sheets`. It can defer recovery or the stills to a separate ticket under heavy load. The individual commands remain available above and below. `--sheets-only` skips verification and recovery.

A local test can render any numbered shot by itself. Each shot receipt includes source hashes, frame range, uncompressed boundary hashes, timing and codec settings. Repeating the command reuses a complete shot only when its receipt and input hashes still match. If an input changes, use a fresh key. To inspect the fastest travel without exporting a movie, `blurstudy.py` isolates a small region of the full sensor.

## Score and source recovery

“Waiting TTTT” by Loyalty Freak Music has an 80 BPM pulse. The music begins at source time 0 s, then changes to source times 12.0044, 102.0044 and 168.0044 s at timeline seconds 6, 24 and 36. `orchestra.py` sets the edit, `score.py` sets the three lifted words and `voice.py` synthesizes the pitches and moving resonance. The first stops play E-flat, B-flat and D-flat. The third bullet resolves to E-flat an octave above the first. Recordings of a pen, pencil, paper, mouse and clapperboard connect the sound to the edit.

The original album and dedication are in `audio/candidate.zip`. Individual source recordings and their receipts are under `audio`. The local references `assets/guide261.png`, `guide262.png` and `guide263.png` document the panel and include both Writing Tools symbols. `cache/brand.html` retains Apple’s original inline symbol path. It is rendered with its supplied aspect ratio. The Inter font files are in `projects/assets`. Asset URLs, rights and authors are in [credits.md](credits.md). The source downloads remain local.

```powershell
& $python projects/queue_run.py writing -- $python -u "$film/recover.py" --key master-next --take example-one
```

The independent recovery process denies network requests. It uses a fresh directory, checks the license in the album archive, extracts the source music, verifies all active recordings, rebuilds every UI texture, regenerates the tones and scores the film. It compares SHA-256 values for the artboards, sound files, PCM mix and cues with the production receipts. Use a new take name for another clean comparison. An optional `--restore` places verified missing derived inputs back into their local production folders.

The review checks frame and sample timing, every timestamp, H.264 picture hashes, the decoded AAC mix and the code paths at both sides of each shot boundary. `cuecheck.py` compares the actual sounds with the decoded soundtrack and distinguishes unique matches from weak or ambiguous evidence. Repeated notes can give multiple nearby matches. Release decisions use the measurements and a listening pass together.

For the cover, proof 19 combines the angle from 14 and the quiet signature from 13. It uses the movie’s original note, type geometry, pressure and color response. The playlist still is from the Friday hold.

## Inspect the transitions

`choices.py` puts two early studies beside the approved frame for each of four lettering decisions. The camera moves continuously through several changes of lettering technique. The small local checks below separate movement from the change of technique.

| Frames | Detail | Local check |
| --- | --- | --- |
| 144–278 | A dark page enters with “back” and a light one returns with “forth”. | `pages.py` projects each word’s front and rim to measure the gap to the incoming page. |
| 318–352 | Keep the exact contour of “forth,” as it becomes part of the note. Switch to the application texture when the magnification comes down. | `registration.py` compares the two renditions at native sensor size. |
| 450–900 | Follow all seven selection lines, the two releases and the room between the arrow and Key Points. | `actioncheck.py` exports the projected button positions and timing to `review/actions.json`. |
| 911–923 | The three colors appear in the same rhythm as the initial hesitation, at twice the speed. | `contacts.py` gives the subframe positions and samples. `punctuation.py` shows the nearest picture with ten frames of sound under it. `triptych.py` follows the encoded color at each dot for seven frames. |
| 1035–1588 | Friday, 5 PM and Studio B pass between the printed page and the raised letters. Both surfaces carry the same selection color during the exchange. | `same_time.py` compares both versions with the camera held at the exact moment of transfer. |
| 1721–1800 | The three periods pass through the d, P and B before becoming bullets. | `apertures.py` renders the counters at native scale. `counterhold.py` measures the time each mark remains clear of the ink. |
| 2149–2609 | One period pauses after “Right.” and rises into the i in “point.” Three dots finish the product name. | `smalltype.py` reduces two decoded frames to 390, 360 and 320 px for inspection. |

Two things were especially easy to lose at small sizes. In Key Points, three colors arrive in quick succession as we push into the tiny list icon. The three notes are 4,500 samples apart at 48 kHz. The decoded contact sheet tracks the center of the mark in the moving frame. Its little color strips show the actual color of that spot after compression. The number under each crop is the width between the brightest and darkest RGB channels on an 8-bit scale.

The other risk is the little arc each period follows on its way into the margin. To check a slow display, we measure the consecutive exposures with five or more pixels of paper around the entire dot. We measure the projected contours first, then inspect the encoded movie on a 320 px canvas. The three longest holds are 16, 16 and 9 frames, so even the B shows at least four distinct frames at a steady 30 Hz.

`promote.py --key next --art cover-next` is the local release step after screening. It checks the source, encoded film, audio and artwork receipts and the decoded report before replacing `final.mp4`, `poster.jpg` and `cues.json`. A changed previous export is kept in `review`. No release step publishes anything externally.

