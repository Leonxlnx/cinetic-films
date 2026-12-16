# Claude · How High?

How high did Kīlauea’s lava fly? Explore a year of fountain heights with Claude and measure one against the Eiffel Tower.

[Film](https://raw.githubusercontent.com/Leonxlnx/cinetic-films/main/Claude-How-High.mp4) · [Production](advance.py) · [Picture](render.py) · [Sound](mix.py) · [Timeline](../../catalog/cues/resolve.json) · [Credits](credits.md) · [All films](../../README.md)

2,700 frames at 60 fps · 30 cues · Trailer · Alexander Nakarada

## Production notes

These notes describe the original workstation. Paths to raw media, proofs and generated outputs refer to local files. See [the build guide](../../BUILD.md) for what the source checkout includes.

An independent launch study of Claude’s custom visuals in chat. One question links USGS footage of Kīlauea to a chart that can be explored, changed and understood on a common scale. This is a staged conversation with original editorial motion. No account, upload, API call or recorded model run was used.

## Watch and explore

| File | Purpose |
| --- | --- |
| final.mp4 | Local brand treatment, 1920 × 1080 at 60 fps. Keep the treatment with the official symbol private. |
| public-share.mp4 | Independent application study with our crater symbol and project title. Both treatments have the same sound and timing. |
| public-share.txt | Plain text to include in full with the independent cut. It contains the artist’s required attribution and an alterations notice. |
| public.txt | Matching text for the private brand treatment. |
| credits.md | Source links, licenses, measurements, reconstruction and authorship. |
| poster.jpg | Native frame 58 from final.mp4, counted from zero. The opening is identical in both treatments. |
| preview.mp4 | 960 × 540 scored editorial pass. Use the masters for the finished picture. |
| proof.mp4 | 1280 × 720 structural letter study. This covers frames 1434 through 1877 of the film. |
| review/public-close.mp4 | Short check of the independent closing treatment. |
| How-High.html | Standalone interactive illustration. Open locally in a modern browser. |
| Kilauea-2025.csv | The 36 USGS rows included in the chart, measurements in metres above the vent. |
| verification.json | Decoded picture and audio checks, hashes and poster index. |

In the companion, click or drag across the 36 bars. The arrow keys step between episodes. Home and End reach the limits. The comparison control puts the selected peak beside the 330 m tower. The source table and CSV download work offline. The font and its OFL license are embedded. The historical illustration and the film use the same height data and original tower geometry. The standalone version is an independently coded demonstration of the described interaction.

Only the chosen film, its credit text and the selected cover belong in a release handoff. Keep the independent study label and music line intact. Raw media, working previews and reference material stay in the local project. No posting or distribution is performed by these tools.

## Editorial map

All frame indices start at zero. A second contains 60 frames. There are exactly 2,700 frames in each master.

| Frames | Picture |
| --- | --- |
| 0–220 | A January 22 camera view separates into cold and warm inks. One fragment lifts out. |
| 221–476 | The fragment completes “How high?” and travels to the January observation. The point pulls a miniature of the 36 measured heights out of the dated rows. |
| 477–611 | The miniature folds into the point that completes a request to plot heights by episode. A mode selector, user message and reply field establish the desktop conversation. |
| 612–860 | All 36 actual measurements print in sequence and contract into the selector. |
| 861–966 | A digitally rendered particle, location colour and an engraved 41 m reading take the January peak out of the chart for a closer look. |
| 967–1444 | The viewer selects episodes 16 and 35 at 1074 and 1274. The same scale compares the January 41 m, spring 326 m and October 479 m peaks. |
| 1445–1713 | The viewer asks for a familiar reference. The point dots the i of Eiffel. Projected fragments of the words form the structure. |
| 1714–1910 | A negative print on the brass attack. The antenna carries the point. The height guide opens the shared scale. |
| 1911–2304 | The 479 m fountain rises against a 330 m reference including the antenna. The measured difference is about 149 m. |
| 2305–2591 | Opposing cuts release the same point into the final phrase. It joins the centered symbol at 2561. |
| 2592–2699 | Deliberate 1.8 s lock with musical decay. |

The preview and proof show the cut that informed the last revisions. The native treatments have the additional 36-bar transfer and the two earlier truss tips. The full treatments are mapped in edit.json and public-share-edit.json. The latter uses a neutral opening request, the returning “How high?” and the original project symbol. The illustrated fountain is a relative height comparison. Its detached spray, width, terrain and colour have no quantitative meaning. The photograph shows episode 5 in January. The highest value in the displayed 2025 set belongs to episode 35 in October. See credits.md for the measurements and their sources.

## Working files

- studio.py and paper.py establish Skia, HarfBuzz, the Figtree variable font, inks, data and symbols. Artwork is centered by measured outline bounds.
- vent.py reads the source. origin.py grades it, follows hotter and cooler zones into a print and projects the separate foreground embers. sheet.py handles the table, file punctuation and reconstructed request. handoff.py pulls the heights from the table and carries them into the request.
- elevation.py, shavings.py and fountain.py draw the interactive chart, hand, graphite contacts, measured continuous jet and free particles. ignition.py traces the rotating incandescent macro illustration.
- iron.py defines the individual members. ironwork.py isolates the dot of the i and maps the remaining letterpress to projected members. tips.py lifts two of these members from opposite letter edges just before the rest. cyanotype.py processes the exposed picture at the colour change. finish.py unites the scales, calculates the witness line and draws the title and mark.
- score.py edits the recording. mix.py creates the stereo mix and direct cue tests. The music sections are crossfaded just before their downbeats. The location audio, separate licensed accents and designed tones have independent edits.
- render.py owns deterministic frame sampling, exposure, shared H.264 ranges and muxing. verify.py performs the independent decoded checks. advance.py runs the requested sequence from a single shared ticket.
- reader.py bundles reading.html, reading.js, the CSV, embedded font and vector paths. reader-test.js exercises the controls and measurements at five viewport sizes.
- WORK.md contains UTC development notes. The older project name on the directory is historical. Earlier exploratory software-interface assets and unrelated audio auditions are unused.

## Rebuild here

Run from the workspace root with the existing environment. Use the shared job queue for each operation. Finish one command before starting the next. The default advance.py command builds the scored insert, preview, closing check and their reports. Its second invocation builds and verifies the two masters. The reader command is only needed after changes to the standalone artwork.

    .venv/Scripts/python.exe projects/queue_run.py resolve -- .venv/Scripts/python.exe -X utf8 projects/resolve/advance.py
    .venv/Scripts/python.exe projects/queue_run.py resolve -- .venv/Scripts/python.exe -X utf8 projects/resolve/advance.py --master
    .venv/Scripts/python.exe projects/queue_run.py resolve -- .venv/Scripts/python.exe -X utf8 projects/resolve/reader.py

Use the same queue prefix for any targeted run of the following scripts.

| Command after the queue prefix and Python | Purpose |
| --- | --- |
| projects/resolve/advance.py --sources | Check local inputs and embedded data and record hashes. |
| projects/resolve/advance.py --without-proof | Rebuild a revised preview while preserving the original scored proof. |
| projects/resolve/render.py remux | Reuse completed picture parts for a metadata or sound revision. This bypasses picture invalidation. |
| projects/resolve/verify.py master | Repeat both independent checks and re-extract the native poster without rendering. |
| projects/resolve/prep.py | Rebuild the 25 fps camera proxies from plates/ep05.mp4 if they are missing. |

The environment used Python 3.13, FFmpeg and ffprobe 8.0.1 with libx264 and native AAC, and Node 22 for the local interaction test. Exact package versions and the SHA-256 identifiers of required inputs are in data/build-check.json. The original assets are already local. The build runs offline. Keep the neighbouring guard.py and queue_run.py in place. Source gathering scripts are unnecessary for reproduction.

## Finishing and verification

The camera recording is 3840 × 2160 at 25 fps. Its opening retains the timing of the actual exposures, with added ash, lettering and surface treatment generated for the output position. Its matrix and range tags are absent. The UHD source is interpreted as limited-range Rec.709. The native opening reads the original. The highly defocused colour behind the rendered fragment uses the small proxies. The structural assembly receives seven evenly weighted shutter taps on its fastest portions. The data transfer receives five shutter taps. Other quick movements receive shorter exposures. Cuts and the end lock have no temporal blend.

Native picture ranges have independent keys at frames 0, 477, 855 and 2305. The first and third ranges are shared bitstreams. Prompt and closing ranges are independent. The encoder converts full-range BGRA to limited-range Rec.709 YUV before compressing progressive H.264 High with square pixels. Completed parts in data/ have source stamps and content hashes. A new picture or audio input hash invalidates the appropriate cache. The --force flag on advance.py rebuilds picture parts explicitly. Preserve the local sound and image sources alongside the code.

Both masters use one stereo AAC stream at 48 kHz. Verification checks the fast-start atom order, NCLX values, compressed parameter sets, time base, frame and packet counts, strict decode, seeking across joins, common-picture hashes, identical encoded audio, integrated loudness, true peak, closing center offsets and selected native details. Review sheets, trace measurements and compact reports are in review/. The intended 108-frame end lock is held from one source image. Minor codec quantization differences are measured in the decoded tail.

cues.json lists placements, and matches.json reports evidence from the decoded mix. Each musical event refers to a known score passage. Each physical event refers to its own edited take. For each placement the direct test compares a stereo reference up to 210 ms long against a ±79 ms window, using broadband and pre-emphasized correlations. The reported delay measures alignment of edited sounds. A natural recording may have a later loudest peak, and quiet contacts may be masked by the score. Weak and ambiguous results remain labelled. The 15 positions in details.json are native frame, horizontal and vertical coordinates for close review.



The inspection script also probes the raw H.264 stream after removing the container, so a valid MP4 colour declaration cannot hide a missing encoder declaration. AAC packet coverage is checked from the skipped priming samples through the shortened final packet. review/music-events.json compares seven picture accents against a separate 5 ms spectral-flux estimate from the licensed source recording. This is supplementary evidence of musical timing. The direct edited-reference matches live in matches.json.



The delivered pair measured −14.67 LUFS integrated and −2.23 dBTP each. The two decoded end symbols have zero visible-bound center offsets. Of the 30 edited-reference tests, 29 gave clear matches. The soft contact at 2561 has weak evidence under the gong. The separate musical attack estimates were all within 10.3 ms of the selected picture cues. See verification.json, matches.json and review/music-events.json.
