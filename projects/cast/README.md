# Raycast · Three Letters

Two gigs, two venues. How much of the second invitation can you write with three keystrokes on a Mac?

[Film](https://raw.githubusercontent.com/Leonxlnx/cinetic-films/main/Raycast-Three-Letters.mp4) · [Production](build.py) · [Picture](assembly.py) · [Sound](score.py) · [Timeline](../../catalog/cues/cast.json) · [Credits](credits.md) · [All films](../../README.md)

2,700 frames at 60 fps · 41 cues · Master Key · 1000 Handz (1000Handz.com)

## Production notes

These notes describe the original workstation. Paths to raw media, proofs and generated outputs refer to local files. See [the build guide](../../BUILD.md) for what the source checkout includes.

An independent 45-second concept film about the Mac launcher. The ad asks how short a gig invitation can get. The answer starts as three press marks on a piece of paper and ends as three actual keystrokes.

## What to watch

In the first two seconds, two spaces in the question open up. The cuts physically divide the one sheet into the three pieces that release the letters. The brand completes a sentence about what the product does. Follow “Mail” as it enters Root Search and watch the two parts of “Give it half the screen.” exchange places with the windows they describe. The left edge of the gig listing is the edge created by Left Half.

A strike rings through an illustration in the listing. Copying two details sends them back, in reverse order, into Clipboard History. Two adjacent letters from “invite” supply the word “it” in “Save it”. The keyword field gives way to Save Snippet. A curved sheet brings the two clipboard values into matching openings in the invite. The fi at the front of “fill” rides the turning line of type into “Most recent first.” The venue arrives above the time because this Snippet uses the newest entry first. The upright of the h in “three” comes to rest as the insertion point. Each of three moving g shapes provides a letter inside the final invitation.

On the return, look for a change in direction. The insertion point draws the new divide. This time the schedule comes in from the left. The upright comes to rest in the exact space before “time” in the next instruction. The e in “new” is carried into “Same”. Both copies change. The three letters stay the same.

## Interaction

The product shots are programmed reconstructions. Read [credits.md](credits.md) for precise behavior, sources, rights and qualifications. The synthesized desktop starts with a draft open behind the active app. Root Search brings Mail forward. Left Half acts on that focused draft. Clipboard History is enabled. Filtering its view to Fri does not commit another copy. The Snippet named Gig invite is saved to Personal with the explicitly chosen keyword `ggg` and immediate expansion enabled.

```text
Join us at {clipboard}
this {clipboard offset=1}.
```

| Draft | First copy | Next copy | Text that appears after ggg |
| --- | --- | --- | --- |
| First | Friday at 6 | East Hall | Join us at East Hall<br>this Friday at 6. |
| Second | Sunday at 3 | Lake House | Join us at Lake House<br>this Sunday at 3. |

The count describes typing the configured keyword in a draft. The setup, searches and fresh copies are shown separately. No message is sent. The illustration, the contents of the event listing, the identities implied by the copy and the drafts are fictional.

## Rebuild on the studio workstation

Run each command from the workspace root with the existing studio environment. Wait for the queue ticket to finish. All required inputs are local.

```powershell
.venv/Scripts/python.exe -B cinetic-studio/scripts/review.py --plan projects/cast/edit.json --fps 60 --seconds 45
.venv/Scripts/python.exe -B projects/queue_run.py cast -- .venv/Scripts/python.exe -B -X utf8 projects/cast/edition.py
```

This reproduces the selected edition. earlier contains the sealed first native and the byte-verified input files. Keep this archive intact. Its replay note (`earlier/REPLAY.md`) explains how to restore a separate working copy at the original directory depth. The first 60 Hz preview remains in `review/preview.mp4`. It predates the last Create Snippet hinge, placeholder aperture, light on the second listing and the new ordering sentence. The private order study (`experiment/quick-private.mp4`) isolates the added turn with its actual score.

The fixed-edition job checks the exact source hashes. If no conform receipt exists, `conform.py` prepares the two groups of pictures beginning at 1618 and 1727. The earlier picture samples outside them are copied without recompression. The sound check isolates one more music attack from the pre-mix music while retaining the original program WAV. The full edition job compares all presentation times, the bytes of every protected AVC packet, every decoded YUV picture hash outside those groups, the compressed AAC stream and the complete uncompressed sound. The cover is checked against frame 976 before local delivery.

For new creative changes, use the general renderer in a separate working copy. These commands recreate the picture from its inputs without the constraint to match the first native outside a specific section. The sound command rebuilds the final arrangement and its private contact references in `build/score-H`.

```powershell
.venv/Scripts/python.exe -B projects/queue_run.py cast -- .venv/Scripts/python.exe -B -X utf8 projects/cast/assembly.py H
.venv/Scripts/python.exe -B -X utf8 projects/cast/preflight.py
.venv/Scripts/python.exe -B projects/queue_run.py cast -- .venv/Scripts/python.exe -B -X utf8 projects/cast/build.py master --poster 976
```

The general renderer also takes `proof` or `preview`. Two scored excerpts cover positions 1718–2077 and 0–237 at 1920 × 1080. Short ramps soften their excerpt boundaries. A full preview uses 960 × 540 and the complete untrimmed 45-second arrangement. All three builds share the same 60 Hz simulation. Native geometry is computed at the delivery size.

The canonical inputs in `assets` are the original SVGs, the variable Inter face, its license and the source manifest. The three audio inputs in `audio` are `master-key.mp3`, `page.mp3` and `sticks.mp3`. Preserve the exact artist credit in `public.txt` with any permitted showing. The file is embedded in the movie comment. Keep audition files, working assets and research material private.

The workstation uses Windows, Python 3.13, FFmpeg and ffprobe 8.0.1 with libx264 and zscale. Python dependencies include skia-python 144.1, uharfbuzz 0.57, fontTools 4.69, NumPy 2.5, OpenCV 5.1, Pillow 13, SciPy 1.18, SoundFile 0.14, pyloudnorm 0.2 and psutil 7.2. The review and sound measurement code references `cinetic-studio/scripts`. Use the original local environment to preserve shaping, rasterization, filter and codec behavior.

## Picture and sound

* [edit.json](edit.json) records the first visual movement of each beat, clean reading intervals and representative frames. `read_until` is exclusive. Editorial copy appears in `line`. App controls and the resulting invitation are the product proof.
* `last.signature_film` with `mode="leaflet"` is the main scene entry. It delegates back through `again`, `invite`, `plates`, `editor`, `memory`, `commands` and `cuts`. Each drawing is a function of its fractional position on the native clock. The camera stays fixed.
* `ink` shapes variable Inter with HarfBuzz and draws the outlines. `ray`, `glass` and `desk` construct windows and controls at their actual visible positions. [MEASURE.md](MEASURE.md) records the UI observations. The dark signature is taken directly from the official SVG. Its visible bounds determine alignment.
* `leaf`, `press`, `envelope`, `bookmark`, `keymotion`, `curve_lens` and `inkbeats` provide the print geometry, transfers and lighting. `counter`, `letterpress`, `sensors` and `spool` carry the original g outlines through the first and second expansions.
* `recent.py` prints the ordering sentence. A short shutter on the fast fi and the twisting line lets the slower sheet underneath keep its original exposure. `separation.py` checks the clearance of the moving contours at eighth-frame intervals. Twenty decoded positions (`review/order-master.png`) and the whole passage at reading size (`review/master-clock/order.png`) show the result.
* `exposure` uses speed-dependent shutter integration in linear light. Explicit single-sample positions protect typing onsets. Stopped artwork can reuse its last image. No frame interpolation is used.
* `assembly`, `balance`, `score` and `positions` place and mix the stereo music, page sounds, wood contacts, resonances and silences at 48 kHz. Each picture spans 800 audio samples. `wirelight`, `pressure` and `stringvoice` tie the concert illustration to recorded stick attacks.

## Checkpoints and review

`encode.py` pipes BGRA directly to FFmpeg. It converts the authored RGB values to limited-range Rec.709 in zscale. The master uses libx264 at CRF 10. The last lock uses a fixed first picture and a zone for its exact repeats. Closed H.264 chapters are indexed by their source hashes and configuration. Completed chapters are validated before reuse. Repeating the same build command resumes an interrupted build. The muxer verifies parameter sets, durations, timestamps and credit text. It writes one continuous AAC stream. A local staging file is promoted only after verification.

For targeted inspection with the general renderer, add one of `--step picture`, `--step checks`, `--step studio`, `--step transfer` or `--step projection` to a build command. These run just the named step. Follow that order when continuing from an earlier step. The transfer step copies verified material within this directory. The poster alone can be remade using `build.py poster --poster 976` inside the same queue invocation. It verifies the selected native frame against the sequential decode before writing a 4∶4∶4 JPEG.

* `qc.py` reads packet timing, container and H.264 color data, checks every decoded position against the 60 Hz clock, verifies random seeks and measures the locked signature. Source frame checksums distinguish a designed hold from encoder quantization.
* `soundcheck.py` decodes the final AAC signal. It measures loudness and peaks and compares isolated takes against their actual positions. The supplemental mono test and track-wide sync checks are independent of [matches.json](matches.json). Temporary stereo, mono and quiet listening excerpts share a fixed gain reference.
* `review/master-report` contains the separate studio review. `review/master-clock` holds reduced reading-size positions decoded from the movie. Each row on a holds sheet shows the first clear position, the nominated sample and the last intended readable position. The red line under each picture marks its time in 200 ms of decoded audio. Blue tabs mark planned contacts. White shows stereo RMS and brown shows high-frequency energy. Use the isolated comparisons for direct timing evidence.
* `brandcheck.py` reads the press artwork in a second SVG parser and independently checks the colors and visible silhouette against the actual frame at 2590. Both crops are in `review/signature-actual.png`.
* Compare `review/loupe-drawing.png` and `review/loupe-master.png` for the fifteen exact native gestures in [details.json](details.json). They use the same crop in the original drawing and in the encoded film.

The selected local edition consists of [final.mp4](https://raw.githubusercontent.com/Leonxlnx/cinetic-films/main/Raycast-Three-Letters.mp4), `poster.jpg`, [verification.json](verification.json) and the [comparison with the earlier native](comparison.json). The scored studies are `review/answer-proof.mp4` and `review/open-proof.mp4`.

## Delivered edition

The verified [movie](https://raw.githubusercontent.com/Leonxlnx/cinetic-films/main/Raycast-Three-Letters.mp4) runs 45.000 seconds at 1920 × 1080 and 60 Hz. Both tracks begin at zero. The studio report (`review/master-report/report.json`) records no errors. The last 110 positions, beginning at 2590, are identical on all three decoded picture planes. The continuous AAC track measures −14.62 LUFS and −2.03 dBTP. The [contact list](cues.json) and [measured matches](matches.json) agree on 41 events. The 40 previously measured contacts remain unchanged. The new contact at 1670 marks where the fi lands. The largest measured difference from a visual contact is 15 ms.

The clipboard-order passage begins at 25.3 s. “Most recent first.” reads from 27.867 s to 29.117 s. Start at 30.5 s to hear the first three-note answer. Both examples are unsent drafts, with Clipboard History and immediate keyword expansion enabled. The compact interface captions are supporting details. The larger words carry the instructions.

| Item | Bytes | SHA-256 |
| --- | ---: | --- |
| [Master](https://raw.githubusercontent.com/Leonxlnx/cinetic-films/main/Raycast-Three-Letters.mp4) | 15702777 | `a0c05782b2142c5875677d36b6f91743ed35bcb97a1d6fd77de8b97a06a49228` |
| Poster, frame 976 (`poster.jpg`) | 165849 | `3f55d1e0411d8cb7cbeb5cd043718b003369d57af6b6e98e3d0fe979da609dbb` |
| Screening preview (`review/preview.mp4`) | 6096816 | `59f1c93a2677a1858f79a92f602a929d340109940c892b2a317a8fc92668b972` |

The [poster receipt](poster.json), signature comparison (`build/master-30a96a5ab715/checks/signature.json`) and decoded audio measurements (`build/master-30a96a5ab715/checks/sound.json`) are tied to the delivered movie by its digest.
