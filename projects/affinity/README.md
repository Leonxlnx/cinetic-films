# Affinity · More River, Please

One last change before the magazine goes to print. How much of the page can you redraw with one point on a riverbank?

[Film](https://raw.githubusercontent.com/Leonxlnx/cinetic-films/main/Affinity-Meander.mp4) · [Production](delivery.py) · [Picture](film.py) · [Sound](mastering.py) · [Timeline](../../catalog/cues/affinity.json) · [Credits](credits.md) · [All films](../../README.md)

2,700 frames at 60 fps · 30 cues · Between Moments · HoliznaCC0

## Production notes

These notes describe the original workstation. Paths to raw media, proofs and generated outputs refer to local files. See [the build guide](../../BUILD.md) for what the source checkout includes.

A 45-second independent concept film about keeping a design editable. One bend in a river is the edge of a photograph, the measure of a paragraph and the subject of a last-minute request.

- [The finished film](https://raw.githubusercontent.com/Leonxlnx/cinetic-films/main/Affinity-Meander.mp4) plays at 1920 × 1080 and 60 progressive frames per second.
- The poster (`poster.jpg`) comes from the curved baseline in the finished film.
- Meander (`Meander.pdf`) is the printable spread with the revised bank. Its title and all 32 lines of the article are searchable. The PDF has a 288 × 162 mm trim and 3 mm bleed.
- [Credits and sources](credits.md) cover the picture, type, recording, additional sounds and product references. The short credit (`public.txt`) is also in the movie’s comment field.

The controls are illustrated views of Affinity for desktop. The edit uses the actual Studio names, the Layers drop zone, a cyan HSL adjustment, Square and Tight wrapping and the PDF print preset. The page composition, line breaks, layer movement and export were built for this independent study. The companion sheet is an RGB print proof. The project includes the editable animation and artwork source. There is no native Affinity document.

## Delivered files

| File | Bytes | SHA-256 |
| --- | ---: | --- |
| [One file in Affinity](https://raw.githubusercontent.com/Leonxlnx/cinetic-films/main/Affinity-Meander.mp4) | 38,682,367 | `d578bad8bfb408d47afd15de3a8104df9a9e6d50683ae06e26100d09344070af` |
| Frame 1125 (`poster.jpg`) | 698,469 | `509aed2b04efab3681b9566c5f45e529920286cc7a46145873e27086ce53c148` |
| Meander (`Meander.pdf`) | 4,692,694 | `062cdaa63f7a5473931469c78de2556806ef2ab71048346f9dd5410d6af62c5e` |

The master contains 2,700 frames in 45.000 seconds, starting at zero. The decoder verified the 13 picture chapters in order and returned the same pixels on 21 independent seeks. The final 108 pictures agree byte for byte. The visible bounds are centered within half a pixel. Both the AVC and MP4 specify limited-range Rec.709. The file is faststart H.264 High 4.2 with square pixels.

The stereo AAC track plays 2,160,000 samples per channel at 48 kHz, starting at zero. The file trims 1,024 samples of encoder delay and 640 samples of tail padding. The decoded master measures −14.6 LUFS integrated, 5.6 LU range and approximately −1.75 dBTP. The direct audio test found a zero-sample offset for 28 cues. The remaining two have weak direct evidence. Their delays are left blank in [matches.json](matches.json).

## Supplementary timing check

The [independent omission test](residual.py) rebuilds the original music, all 30 edited sounds and the original gain envelope. The full rebuild matched the 24-bit score and the decoded master sample for sample. The test removes each of two sounds separately, retaining the score’s dips, master trim and complete limiter envelope. It encodes each resulting mix with the original AAC settings, then subtracts that decode from the actual delivered audio.

| Frame | Direct correlation | Residual near the contact | Residual across the take | Observed residual lag |
| ---: | ---: | ---: | ---: | ---: |
| 939 | 0.0921 | 0.5009 | 0.5009 | 0 samples |
| 1678 | 0.0800 | 0.3362 | 0.9443 | 0 samples |

Both searches covered ±85 ms. As controls, each sound was also mixed with a shift of −641 samples and then +1,223 samples. Each shifted mix was encoded before testing. Both measurements recovered all four offsets to the sample. The omission mixes alone produced weak responses. AAC encoding introduces differences into the surrounding music, especially at frame 939. These readings in the separate report (`tests/residual.json`) support the timing only. The original direct results remain unchanged.

To repeat this check on the supplied mix and finished film, run the following from the workspace root.

```powershell
.venv/Scripts/python.exe -B projects/queue_run.py affinity -- .venv/Scripts/python.exe -B -X utf8 projects/affinity/residual.py
```

## Read the cut

The clock is zero based. Every interval below is half open. The 18 lines, reading intervals and action beats are in [edit.json](edit.json). [details.json](details.json) identifies 15 close inspections by frame, x and y in master coordinates.

| Frames | Action | Picture source |
| --- | --- | --- |
| 0–256 | Two pages open around the verb. A pencil traces the margin beneath the promise. | [inlet.py](inlet.py) |
| 256–539 | The river splits its own name. Vector enters the Studio selector and the photo drops on the parent name. | [inlet.py](inlet.py), [system_frame.py](system_frame.py) |
| 539–747 | One actual box average of the water expands. The cyan channel follows a measured bend. | [selective.py](selective.py), [retouch.py](retouch.py), [water.py](water.py) |
| 747–915 | Color separates from the land. The photograph seats in its row and the adjustment opens beneath it. | [binding.py](binding.py) |
| 915–1269 | Layout takes the page. The baseline uses the bank’s arc length, then rotates into a text wrap. | [wind.py](wind.py), [composition.py](composition.py), [measure.py](measure.py) |
| 1269–1498 | The camera enters an ink stroke in Meander. An adjective opens space inside a sentence. | [request.py](request.py) |
| 1498–1968 | Moving the middle point reveals one more channel. Fifteen real words travel to their new line breaks. | [edits.py](edits.py), [tangent.py](tangent.py), [exchange.py](exchange.py) |
| 1968–2218 | The word blue leaves the first column and calls back the original adjustment. | [last.py](last.py) |
| 2218–2511 | The revised sheet goes to PDF. The photograph, vector, ink and text stay separate in the source. | [coda.py](coda.py), [leaves.py](leaves.py), [pressflow.py](pressflow.py) |
| 2511–2700 | The folio closes and opens into the title. All 108 positions from 2592 are locked. | [coda.py](coda.py) |

[banks.py](banks.py) defines the four cubic segments. In page coordinates the middle knot moves from (1040, 604) to (610, 604) with both opposing handles. [journal.py](journal.py) measures the ink at each line. [proofpress.py](proofpress.py) uses the same final coordinates, shaping settings, color choice and source placement in a separate print file. [audit_page.py](audit_page.py) reads the actual exported objects and compares the embedded curve against the onscreen one.

[cut.py](cut.py) contains the shutter schedule. Every shutter position calls the scene at a fractional frame. The closest view uses a separate high-resolution crop of the original USGS image. Small scale reductions use mipmaps. [impression.py](impression.py) works out the contact between every falling letter and the moving surface. The two sides of the same outline take different inks. The outgoing paper also gets a short horizontal exposure from its velocity. Caches contain static plates and independent H.264 chapters.

## Rebuild on the shared machine

Work from the workspace root in PowerShell. Use the existing environment. [bench.py](bench.py) sets the low-priority process policy before numerical imports. Run one heavy job at a time through the shared queue. No desktop application, account or network is needed with the supplied local media.

The prepared material and mix make the ordinary master rebuild a single command.

```powershell
.venv/Scripts/python.exe -B projects/queue_run.py affinity -- .venv/Scripts/python.exe -B -X utf8 projects/affinity/delivery.py native --poster 1125
```

This command checks the silent picture chapters, assembles the movie with the mixed stereo score and credit, performs a strict decode and checks random access. It then extracts the poster from the master. Rerunning the command reuses verified unchanged chapters. An interrupted chapter is made again. The partial output is kept separate until a complete mux has passed the stream checks.

To review a change before mastering, run either of these stages through the same queue. The two scored proofs span absolute frames 1497–1976. A carries every word to its new line. B changes the lines directly between frames 1825 and 1826. The picture, music and timing outside that experiment are the same.

```powershell
.venv/Scripts/python.exe -B projects/queue_run.py affinity -- .venv/Scripts/python.exe -B -X utf8 projects/affinity/delivery.py proof
.venv/Scripts/python.exe -B projects/queue_run.py affinity -- .venv/Scripts/python.exe -B -X utf8 projects/affinity/delivery.py preview
```

The two 1280 × 720 studies are A (`proof/pull-a.mp4`) and B (`proof/pull-b.mp4`). The complete preview (`preview.mp4`) uses its own 960 × 540 sample grid. The master always starts from the original geometry and media. These are working cuts. The stored studies precede the separation of the two lines at 1947. The preview incorporates that refinement. A further exposure study (`tests/inktravel.json`) after the preview led to a longer shutter during the fastest push into the title, frames 1277–1294. Rebuilding a study uses the current choreography and exposure.

For a new score or a corrected credit only, add `--mux` to the native command. For a strict recheck of the existing movie and chapters without encoding, use `--verify`. A changed motion module, source plate, font or encoder can invalidate picture checkpoints. Both modes keep the original frame clock. The default master quality is x264 CRF 18.3. An optional `chapter_quality.json` maps individual starting frame numbers to CRF values for a local quality adjustment. Each chapter’s actual setting is recorded in its manifest.

## Recreate material if needed

The project contains the working sources. Run only the stages needed for a changed input, in the order shown. Scripts which fetch or audition candidates are research utilities and are unnecessary for a rebuild.

```powershell
.venv/Scripts/python.exe -B projects/queue_run.py affinity -- .venv/Scripts/python.exe -B -X utf8 projects/affinity/plate.py
.venv/Scripts/python.exe -B projects/queue_run.py affinity -- .venv/Scripts/python.exe -B -X utf8 projects/affinity/water.py
.venv/Scripts/python.exe -B projects/queue_run.py affinity -- .venv/Scripts/python.exe -B -X utf8 projects/affinity/dotgain.py
.venv/Scripts/python.exe -B projects/queue_run.py affinity -- .venv/Scripts/python.exe -B -X utf8 projects/affinity/turntable.py
.venv/Scripts/python.exe -B projects/queue_run.py affinity -- .venv/Scripts/python.exe -B -X utf8 projects/affinity/mastering.py
.venv/Scripts/python.exe -B projects/queue_run.py affinity -- .venv/Scripts/python.exe -B -X utf8 projects/affinity/sheet.py
```

The picture inputs are the Landsat sheet and the fonts under `assets`. [plate.py](plate.py) makes the registered channel stops, [water.py](water.py) prepares the cyan mask and [dotgain.py](dotgain.py) makes the native close crop. [sheet.py](sheet.py) also checks the proof with Poppler. Its `verify` argument only inspects the existing PDF.

[turntable.py](turntable.py) edits whole bars from the locally held recording to a 142-frame bar. [parts.py](parts.py) scores the physical gestures, [conduction.py](conduction.py) builds the sounds and [mastering.py](mastering.py) balances them and checks decoded audio. Sound is stereo at 48 kHz, exactly 800 sample positions per video frame. [cues.json](cues.json) lists the intended picture contacts. [matches.json](matches.json) reports observed direct matches from the decoded master. A missing delay means the evidence is too weak or ambiguous to quote one.

The local toolchain uses Python 3.13.17, FFmpeg and ffprobe 8.0.1, Poppler’s pdfinfo and pdftoppm, plus the shared Cinetic scripts for shape, movement and measurement. The installed packages used for picture and sound include Skia Python 144.1, uharfbuzz 0.57.0, fonttools 4.69.1, Pillow 13.0.0, OpenCV headless 5.1.0.95, NumPy 2.5.5, SciPy 1.18.1, SoundFile 0.14.0 and pyloudnorm 0.2.0.

## Inspect

```powershell
.venv/Scripts/python.exe -B cinetic-studio/scripts/review.py --plan projects/affinity/edit.json --fps 60 --seconds 45
.venv/Scripts/python.exe -B -X utf8 projects/affinity/audit_page.py
.venv/Scripts/python.exe -B -X utf8 projects/affinity/board.py cut study 960 1 1125
```

The last command makes one still. For multiple stills, use the queue. The critical cut is the crop and type movement from 1648 through 1968. Also inspect the Studio name at 389–398, the 90-degree transition at 1163–1186 and the final registration at 2477–2592.

- Master checks (`tests/native-verified.json`) include the picture and sound clocks, SHA-256, AVC and container color tags, packet joins, stream loudness, held bounds and seek comparisons.
- Master motion (`tests/native-changes.json`) is measured on the decoded luminance, with separate hold readings (`tests/native-hold.json`). The review sheets come directly from the strict decode. The [local reversal test](stability.py) flags passing highlights as well as unintended changes. Review its candidates against the two adjacent poses.
- The phone study (`proof/native/phone.jpg`) puts the 18 phrases in order at 320 pixels each. The page study (`proof/native/geography.jpg`) compares where the document lands after both changes and before and after the layers separate.
- Compression checks (`tests/native-detail.json`) compare 20 native details from the decoded film against independently calculated source samples. Inspect the first five (`proof/native/inspection-1.png`), ink and type (`proof/native/inspection-2.png`), the revision (`proof/native/inspection-3.png`) and the final five (`proof/native/inspection-4.png`) at actual size. The right column amplifies absolute luma error by six. [The test](presscheck.py) also compares edge strength with the source in each window.
- The score strip (`proof/native-strip.png`) aligns the full reading intervals with the music, effects and motion measured in the finished film. The orange signal is the mixed track. Blue is the edited effects stem. Gold marks the designed contacts for which the direct test could not establish a reliable delay.
- Contact timing (`tests/contact-clock.json`) checks twelve landmarks at the source. It measures the actual shape or register rather than estimating from a movie thumbnail. [The test](contact_clock.py) is distinct from the direct decoded evidence in [matches.json](matches.json).
- Print check (`tests/page-audit.json`) lists the inspected publication fields and the maximum deviation of the embedded curve. The opening sheets (`proof/registration.jpg`) and native trim study (`proof/trim.png`) isolate the transfers between a printed copy and the source. This comparison (`proof/native/paper.png`) and the alignment readings (`tests/native-print.json`) use a Poppler rendering of the PDF and the exact decoded sample at frame 2509.
- The first wrap (`proof/typeset.jpg`) compares an earlier construction with the continuous strip and the direct cut. This closer study (`proof/continuous.jpg`) shows why the final setting passes the ink as whole words at the changing margin. Registration checks (`tests/measure.json`) include the initial and final positions of every word in the opening paragraph of the affected column.
- The two line breaks (`proof/carry.png`) show the decoded positions of the three highlighted words across both alternatives. Packet comparisons (`tests/proof-pair.json`) check the identical score and common rolls. The [source](follow.py) measures dark strokes in the luma plane.
- Contact proof (`proof/reversal.png`) shows the sharp pose, the exposure used by the film and a two-color view of the masks. The measurements (`tests/contact.json`) distinguish an overlap at a fractional pixel from ink on the wrong side of the edge.
- Bearing checks (`tests/bearings.json`) cover the changing measure and its speed. The mobile sheets (`proof/mobile-2.png`) show the lettering in its intended surroundings at a width of 320 pixels.
- `WORK.md` records the development work. Intermediate boards document trials and may show earlier designs.

The source sounds, study material and working caches are local production files. Keep them out of any public bundle. The finished film, poster, optional RGB proof and credits are self-contained.
