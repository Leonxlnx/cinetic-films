# Descript · Word by Word

Turn a count-in into a countdown. Each word you move in the transcript takes its sound and its shot with it.

[Film](https://raw.githubusercontent.com/Leonxlnx/cinetic-films/main/Descript-Word-by-Word.mp4) · [Production](render.py) · [Picture](film.py) · [Sound](mix.py) · [Timeline](../../catalog/cues/descript.json) · [Credits](credits.md) · [All films](../../README.md)

2,700 frames at 60 fps · 49 cues · Funk Trunk · Ketsa (Ketsa.uk)

## Production notes

These notes describe the original workstation. Paths to raw media, proofs and generated outputs refer to local files. See [the build guide](../../BUILD.md) for what the source checkout includes.

An independent 45-second motion-design study. A retained count-in becomes a countdown by changing its transcript. The recording is real. The light rehearsal, script, stage, timed captions and editing close-ups were made for this film. Descript is identified by its name in editorial type.

## Delivery

The intended screening file is `final.mp4`. The image `poster.jpg` comes from a decoded frame of that file. Keep `credits.md` with the piece. The short credit in `public.txt` is embedded in the movie and includes **Ketsa.uk**, which the artist requests in the video description.

`preview.mp4` and `proof/paste.mp4` are internal scored review pieces. Do not distribute raw recordings, stems, reference studies, fonts, local files or alternate trials as public releases.

## Rebuild on the shared workstation

Use PowerShell from the workspace root with its existing environment. The build is local and CPU-only. No application session or network access is required. The art and music inputs in `fonts` and `sources` are checked against the local acquisition record. `proof/inputs.json` records their hashes and the Python package versions. The common type renderer is `cinetic-studio/scripts/lettering.py`. The environment also supplies FFmpeg and ffprobe with libx264 and AAC.

Run these in order, one heavy job at a time. The shared queue controls priority and CPU limits. Intermediate checks are captured in `proof`.

```powershell
.venv/Scripts/python.exe -B -X utf8 projects/descript/plan.py
.venv/Scripts/python.exe -B cinetic-studio/scripts/review.py --plan projects/descript/edit.json --fps 60 --seconds 45
.venv/Scripts/python.exe -B projects/queue_run.py descript -- .venv/Scripts/python.exe -B -X utf8 projects/descript/scorecheck.py
.venv/Scripts/python.exe -B -X utf8 projects/descript/register_picture.py
.venv/Scripts/python.exe -B projects/queue_run.py descript -- .venv/Scripts/python.exe -B -X utf8 projects/descript/render.py test
.venv/Scripts/python.exe -B projects/queue_run.py descript -- .venv/Scripts/python.exe -B -X utf8 projects/descript/render.py native
.venv/Scripts/python.exe -B projects/queue_run.py descript -- .venv/Scripts/python.exe -B -X utf8 projects/descript/review_copy.py
```

`render.py test` takes frames 1140 through 1559 with the exact seven seconds of stereo audio belonging to the transfer. The full exports run from zero through 2699 at 60 progressive positions per second. The master encoder streams BGRA frames into limited-range Rec.709 AVC. The audio print is 48 kHz stereo. No sequence of raw frames is written to disk.

`review_copy.py` reduces the verified master to 960 × 540 and checks the entire review movie, including the identical audio payload, before delivering `preview.mp4`. During art development, `render.py preview` can also produce a direct animation render at 960 × 540 before the master exists. That route uses the same timing and overwrites `preview.mp4` with an independently rasterized image.

The initial production gate reads the active design log in `WORK.md`. A verified cached chapter will be reused when its source, encoder settings and content hash are unchanged. Add `--fresh` to rebuild every chapter. The queue retains its usual rules for a failed or interrupted job. To repeat only the technical review of an existing native export, use the following command.

```powershell
.venv/Scripts/python.exe -B projects/queue_run.py descript -- .venv/Scripts/python.exe -B -X utf8 projects/descript/verify.py native
```

## Editorial structure

- `cut.py` gives every piece of speech its exact source coordinates. Each shot position occupies 800 stereo sample frames. The original source plays from frame 438. The three retained words play in their first order at 1913 and in the revised order at 2057. Both passes last 56 frames.
- `score.py` edits Ketsa’s recording at measured attacks and phrase changes. `texture.py` and `mix.py` control recorded contacts, filtering, resonance, room and voice balance. `evidence.py` compares decoded audio with isolated inputs, including a separate lag check on the repeated words.
- `press.py` and `words.py` shape, place and expose actual glyphs. `signal_type.py` divides the measured signal into corresponding runs of ink. In `exchange.py`, the selected “ow” from “Now” and “in” from “count-in” curl past each other around “count”. The same letter pairs become the middle of “down” and the start of “into”. The whole suffix lands at frame 981. The original resting type comes from `demo.py` and `roller.py`. The last line uses `fold.py`.
- `lamps.py` projects each bank of stage lights. `intro.py`, `demo.py`, `script_ui.py`, `splice.py`, `cards.py`, `audition.py` and `ending.py` share a single frame clock in `film.py`.
- `plan.py` records editorial phrasing and clear reading windows. `register_picture.py` verifies geometry and writes `details.json`. `reading.py` checks subtitle emphasis, visible beam count, stage color and script state in downsampled decoded pictures. Letter-edge correlations guide visual inspection of individual reading intervals.
- `verify.py` checks packet clocks, MP4 tags, codec parameters, random access, full decoded frame count, title stability and poster extraction. `proof/native-verified.json` records delivery results. `proof/native-reading.jpg` samples the start, middle and end of each reading interval. `cues.json` and `matches.json` give individual sound contacts and their supporting measurements.

The `proof/*-motion-*.jpg` sheets show selected moments from the compressed cut. Each little meter indicates the mean absolute change since the preceding frame on a logarithmic scale. The crops in `proof/native-joints.png` follow `details.json` in reading order. `proof/native-touch.png` checks the first contact of the waveform with “The shot goes with it.” at frames 1457, 1458 and 1459. These aids use the same strict decode as the technical review.

## Earlier version and cut boundary

`earlier` preserves the previously approved native master, original source, music, voice, fonts, reports and intermediate files. The 255 entries in `earlier/ARCHIVE.json` identify that snapshot. `experiment/turn.mp4` is the private scored sample used to choose the new motion. Only the retitle in frames 918 through 1000 has a new source image. H.264 prediction changes decoded pixels within the same passage from frames 899 through 1045. The 48 kHz AAC stream is identical between native masters.

Run the first command below to check the archive, installed encoder and source hashes. The second runs a complete comparison of the two exports and prepares the native detail sheet. The last command is optional. It rebuilds the earlier native from scratch into `rebuilt` using the archived code and verifies its SHA-256. It leaves both the active film and the snapshot intact.

```powershell
.venv/Scripts/python.exe -B -X utf8 projects/descript/replay.py
.venv/Scripts/python.exe -B projects/queue_run.py descript -- .venv/Scripts/python.exe -B -X utf8 projects/descript/change_check.py
.venv/Scripts/python.exe -B projects/queue_run.py descript -- .venv/Scripts/python.exe -B -X utf8 projects/descript/replay.py native
```

The comparison writes `proof/change-check.json` and `proof/native-exchange.png`. Use `proof/native-motion-exchange.jpg` for the whole turn at phone size. `earlier/preview.mp4` retains the first camera opening from early review. The moving scanner in both native masters stays inside the aperture, with extra room under “Take this count-in.”

All frame numbers are zero-based. The end of each interval in `edit.json` is exclusive.
