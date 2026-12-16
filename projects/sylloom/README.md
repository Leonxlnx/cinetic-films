# Sylloom · Play It Again

A lyric finds its beat, syllable by syllable. Watch the words keep the rhythm even with the sound off.

[Film](https://raw.githubusercontent.com/Leonxlnx/cinetic-films/main/Sylloom-Play-It-Again.mp4) · [Production](build_silk.py) · [Picture](film.py) · [Sound](scoreproof.py) · [Timeline](../../catalog/cues/sylloom.json) · [Credits](credits.md) · [All films](../../README.md)

2,700 frames at 60 fps · 58 cues · Designed · KV

## Production notes

These notes describe the original workstation. Paths to raw media, proofs and generated outputs refer to local files. See [the build guide](../../BUILD.md) for what the source checkout includes.

An independent launch film for a fictional type instrument. Cue one word on the kick and the next on the clap. Trade their assignments, move just one syllable by half a beat and reuse the rhythm for another line. The proof is one measure played silently and again with the recording.

The editor, identity, words and examples are original. The three views are simulated in the animation. See [credits.md](credits.md) for recording and type sources, licenses and modifications. `public.txt` is the plain text credit supplied to the movie encoder.

## Viewing

- `final.mp4` is the 45-second 1920 × 1080 master at 60 progressive frames per second. `poster.jpg` is a clean image from that file at frame 887.
- `preview.mp4` is the full 960 × 540 rehearsal with the same timing and silk transfer as the master. `challenge.mp4` is an earlier 1280 × 720 scored study of frames 1632 through 2027, lasting 6.6 seconds. The finished film draws both shrinking words intact as “louder” rises.
- Start at 33.20 s, frame 1992, to see the setup for the silent performance and its reprise. The sound drops out at 36.6467 s. It returns at 38.5667 s.
- `art/mark.svg`, `art/lockup-on-plum.svg` and `art/lockup-on-paper.svg` contain the actual vector artwork. Each view box registers to the visible bounds. The backdrops in the film are plum #261931 and paper #F7F5F2. The SVGs are transparent.
- Keep the work folders `assets`, `cache`, `study` and `proof` local. They include production material, private references, auditions and intermediate sources. The public movie carries the mixed soundtrack. Do not distribute standalone audio from those folders.

## Cut notes

At 320 pixels the earlier silent bar left most of the movement inside a few strokes. We wanted the viewer to anticipate the clap before the sound came back. A kick now presses down on “it”. The foot of its t releases a single violet thread under the y and into the l of “Play”. The thread takes exactly the interval between kick and clap to reach its destination. On contact, the two halves of “Play” close. The handoff makes the exchange of instrument cues from earlier in the film visible again. On the reprise, the ear gets to check what the eye predicted.

The t carries the thread because a descending stroke on the i turned it into a j. The dot has its own short rebound. Both versions use the same timed stresses. For a close look at the thread, use frames 2222, 2228 and 2242 in silence or 2337, 2343 and 2357 with sound. The second pass under the y is especially clear at 2393. The second clap lands at 2400.

At native size the selected proof showed a sliver of paper where the angled l met the level end of the thread. The final pass extends the right half of that join just under the letter. `proof/silk-selection.json` measures every changed pixel against the scored selection. It also checks all 115 uncompressed poses before the seam finish.

The first version, its inputs, original sources, verification and design studies live in earlier. Its master begins with SHA-256 `626daa2956f9`. The current cut replaces exactly frames 2199–2428 in both full-length files. The complete soundtrack, all other compressed video samples, poster, cues and end lock are preserved. [Private A/B](experiment/README.md) includes the scored comparisons.

## Reproduce the selected cut

Run this one queue ticket from the workspace root with the archived take and current production sources present. The approved bar fingerprints in `cache/silk.choice.json` identify the selected images. The program rebuilds both inserts, checks the codec parameters and packet timing, copies the two outer ranges and original AAC track, and verifies both finished movies.

```powershell
.venv/Scripts/python.exe -B projects/queue_run.py sylloom -- .venv/Scripts/python.exe -B projects/sylloom/build_silk.py
```

Add `--check` to recheck the finished cuts and the full comparison against A without encoding. Archive instructions (`earlier/ARCHIVE.md`) explain how to recreate A separately. Never launch the archived Python files directly inside the live project. Keeping each production in its own directory isolates the original module imports.

## Full frame-source rebuild

Use the workspace root in PowerShell, its existing Python environment and FFmpeg on PATH. The build was designed for the shared low-priority queue. Run one command at a time and allow each ticket to finish. A rebuild with the same output name replaces the previous file after validation.

```powershell
.venv/Scripts/python.exe -B projects/sylloom/materials.py
.venv/Scripts/python.exe -B projects/queue_run.py sylloom -- .venv/Scripts/python.exe -B projects/sylloom/scoreproof.py
.venv/Scripts/python.exe -B projects/queue_run.py sylloom -- .venv/Scripts/python.exe -B projects/sylloom/vectors.py
.venv/Scripts/python.exe -B projects/queue_run.py sylloom -- .venv/Scripts/python.exe -B projects/sylloom/edges.py inspect
.venv/Scripts/python.exe -B projects/sylloom/contacts.py
.venv/Scripts/python.exe -B cinetic-studio/scripts/review.py --plan projects/sylloom/edit.json --fps 60 --seconds 45 | Set-Content -LiteralPath projects/sylloom/proof/script.json -Encoding utf8
.venv/Scripts/python.exe -B projects/queue_run.py sylloom -- .venv/Scripts/python.exe -B projects/sylloom/build.py challenge --check
.venv/Scripts/python.exe -B projects/queue_run.py sylloom -- .venv/Scripts/python.exe -B projects/sylloom/build.py preview --check
.venv/Scripts/python.exe -B projects/queue_run.py sylloom -- .venv/Scripts/python.exe -B projects/sylloom/build.py final --check
```

For an independent full-length encode from the editable sources, the combined ticket runs the geometry checks, revised preview, native master and both verification passes. A fresh encoder run can change compressed samples outside the revised bars. Use the selected-cut command above for the conform that preserves the surrounding material exactly.

```powershell
.venv/Scripts/python.exe -B projects/queue_run.py sylloom -- .venv/Scripts/python.exe -B projects/sylloom/build.py final --inspect --check --refresh
```

The local asset check is offline. It verifies all source hashes in [assets/sources.json](assets/sources.json), prepares the output folders and records the environment in `proof/materials.json`. The original workspace uses Python 3.13.17, FFmpeg and ffprobe 8.0.1, skia-python 144.1, uharfbuzz 0.57.0, NumPy 2.5.5, SciPy 1.18.1, opencv-python-headless 5.1.0.95, Pillow 13.0.0, pyloudnorm 0.2.0, SoundFile 0.14.0 and psutil 7.2.2. No browser, account or display server is used.

The retained asset names are `Onest.ttf` and its `OFL.txt`, `designed.mp3`, `clap.mp3`, `kick.mp3` and `cloth.mp3`. The manifest identifies the exact public recording pages and encodings. For the music, the standard MP3 from the listed download page provides the measured lead-in. Another encoding may change that timing. Independent studies such as `auditions.py`, `font_trial.py` and `read_windows.py` are excluded from the build. They are unnecessary for playback or reconstruction.

To repeat checks on the existing master without encoding it again, run this single ticket.

```powershell
.venv/Scripts/python.exe -B projects/queue_run.py sylloom -- .venv/Scripts/python.exe -B projects/sylloom/delivery.py final
```

## Editing the performance

`film.py` selects the stage at an absolute, zero-based frame. `stage.py` contains the design palette and geometry. `lettering.py` shapes the full line before any word is separately addressed. `signature.py` constructs the sign and paired ascender cuts. `vectors.py` exports and independently reimports the paths for comparison.

| Start frame | Action | Main controls |
| --- | --- | --- |
| 0 | The hooks introduce Sylloom as the first word. “Your” crosses the opening sheet. | `firstline.py`, `opening.py`, `sentence.py` |
| 232 | “Play it again” takes the kick on Play and the clap on it. | `song.py`, `link.py`, `editor.py` |
| 805 | The two assignments cross. Play now claps and it takes the kick. | `exchange.py` |
| 1019 | The three parts of “syllables” separate. Move a ahead of gain, then hold gain for two beats. | `stress.py`, `sustain.py`, `voice.py`, `weave.py` |
| 1493 | Change Pl to S under four stationary timing anchors. | `rewrite.py` |
| 1716 | The new line sounds. Nine visible sections of “again” become the nine in “louder”. | `take.py`, `splice.py` |
| 1941 | The r, e and d of “louder” move into “read”. The surface loses color with the recording. | `readout.py`, `pressure.py` |
| 2199 | The t lets out the thread on the kick and Play takes it on the clap. The same 115 pictures return at 2314 with sound. | `reprise.py`, `strand.py`, `fold.py` |
| 2429 | Play it again. The l and i stems bend into the mark. The complete signature holds still from 2602. | `finishline.py` |

The film uses frame units for poses and a 48 kHz sample clock for musical joints. At 125 BPM one beat is 23,040 samples or 28.8 frames. `timing.py` records the source downbeat at sample 2496 and places beat zero at film sample 8000, frame 10. `sm` converts a fractional beat to an audio sample. `f` chooses the nearest presentation frame. `grid` interpolates the on-screen head between the actual latched positions.

The chosen edit is F2. `music.py` cuts KV’s recording on real phrase boundaries, places each recorded effect and prepares the stereo mix. `pressure.py` measures the loss of four frequency bands and the response of the audible bar. `scoreproof.py` refreshes all of that, then makes a private AAC audition and band-limited mono listening test. Refresh the audio before checking graphics if a source, level or musical edit changes.

`camera.py` integrates subframe poses at fast edges. The replay uses the same anti-aliased artwork for each pair of corresponding positions. `build.py` sends full-rate BGRA to H.264 High. It converts once to limited-range Rec.709, tags both layers, and muxes the stereo AAC-LC track. The output has a front-loaded movie index. `build_silk.py` conforms the selection on the existing independent frames at 2199 and 2429. The original AAC track runs continuously across both joins.

## Evidence

- `proof/final-strand.png` shows the silent and sounded positions at 320 pixels. `proof/final-conform.json` and `proof/preview-conform.json` record the codec settings, keyframes and sample identity tests. `proof/performance.json` measures letter spacing, exact onsets and both thread junctions.

- [edit.json](edit.json) identifies 37 developments and the complete editorial script. `read_until` is exclusive. The label describes an action and is separate from the words in the ad. [details.json](details.json) gives fifteen native coordinates. [cues.json](cues.json) lists specific sound contacts.
- `proof/final-verification.json` records strict decode, packet timing, color metadata, flat color samples, random access, the ending, the replay, soundtrack levels, file sizes and hashes. `proof/final-cadence.csv` contains a luma measurement for every decoded frame.
- `proof/final-read-edges.png`, `proof/final-details.png` and the numbered `final-sheet` boards use the decoded export. `proof/geometry.json` checks the actual contour contacts, the held e and the common letters on either side of the edit. `proof/performance.json` measures the silent and sounded forces against the matching physical poses. `proof/type-measurements.json` records size, margins and contrast in the stable reads. The last 98 positions have a fixed source image. Minor coded pixel differences can remain between identical source poses.
- `proof/final-mobile.png` samples the first two phrases every tenth of a second at 384 pixels. Read each column from the top down. `proof/final-mobile.json` measures those two exposures at 60 Hz. `timing.py` is the single source for the four musical positions. Their assignments after both edits are in `proof/type-measurements.json`.
- `proof/tag-clearance.json` measures both assignment labels through their entrance, the line change and the exit to the crossing. `proof/cue-revisions.png` shows the corrected 384-pixel presentation. For a three-frame look at the change of lyric, see 1767, 1821 and 1882. To see the transition entirely on plum, use 1795, 1821 and 1849.
- `matches.json` compares each marked event directly to its source. For music the test searches nearby audio for a 94 ms stereo excerpt of the original recording. For the last fabric contact it uses the isolated source recipe. A positive delay means the marked audio point is later than the picture. Weak or ambiguous events have no claimed delay.
- `proof/source-alignment.json` also lists every individual sound layer. A soft sound under louder music may have weak evidence on its own. `proof/final-attacks.json` is a second, independent search for local level increases. It helps distinguish the timing of a perceptual attack from the placement of a source sample.
- The private production log in `WORK.md` separates active creative time from waiting, rendering and review.
