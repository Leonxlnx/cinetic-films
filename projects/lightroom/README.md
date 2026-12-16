# Lightroom · A Second of Light

Two exposures of the Matterhorn. One question about what to change in the sky.

[Film](https://raw.githubusercontent.com/Leonxlnx/cinetic-films/main/Lightroom-Masking.mp4) · [Production](master.py) · [Picture](film.py) · [Sound](score.py) · [Timeline](../../catalog/cues/lightroom.json) · [Credits](credits.md) · [All films](../../README.md)

2,640 frames at 60 fps · 162 cues · Escape Velocity · Scott Buckley

## Production notes

These notes describe the original workstation. Paths to raw media, proofs and generated outputs refer to local files. See [the build guide](../../BUILD.md) for what the source checkout includes.

A 44-second independent motion study of **Adobe Lightroom for desktop**. Two photographs by Michael Kuhn show the same peak. The first is a 1/2000-second exposure. The lake photograph is a separate ten-second exposure taken three years later. The filmstrip switches originals before Lightroom selects the water.

## Watch and inspect

- `final.mp4` is the local presentation master. The frame rate is 60/1, the picture is 1920 × 1080 progressive H.264 with square pixels and limited-range Rec.709 color, and sound is stereo AAC at 48 kHz. There are 2,640 pictures and 2,112,000 presentation samples per channel.
- `poster.jpg` adds the app mark and name to frame 1081, where the peak cuts through the Y in SKY.
- [Credits and usage details](credits.md) identify both photos, the music, effects, elevation data, sky, Adobe artwork and type. Include the attribution with any screening or post.
- [Cue sheet](cues.json) keeps the source, contact time and mix decisions. Frames are zero-based. The 48 kHz and 60 Hz clocks meet every 800 samples.
- Source matches (`audit-a/source-matches.json`) compare each recording with the decoded stereo AAC. Detailed measurements (`audit-a/source-correlation.json`) retain the competitor, search interval and underlying sample times. Of 162 cues, 72 had a clear match, 53 had weak evidence and 37 were ambiguous. An ambiguous cue has a null delay. A weak peak does not establish a timing error.
- Camera measurements (`audit-a/camera-checks.json`) cover the first and last pictures and three frames on either side of all 12 production joins. All 74 uncompressed frames matched the original camera hashes. The highest mean absolute luma difference in the decoded pictures was 2.044 on an eight-bit scale. The full studio screening report stays in the production workspace.

The final audio measured −14.4 LUFS integrated and −4.0 dBTP. Both the Select Sky press at frame 478 and Select Landscape press at frame 1610 had peak correlation at the intended sample. The search compared up to 120 ms on either side. Of the 72 clear matches, 65 fell within 0.1 ms and all within 3 ms.

## What Lightroom does

The desktop control views are animated reconstructions based on [Adobe’s masking reference](https://helpx.adobe.com/lightroom/desktop/edit-photos/masking.html). In the first photograph the photographer opens Masking, selects Sky and lowers Exposure to −1.03. In the second the photographer selects Landscape, chooses Water and creates the mask. The camera, printed negative, three-dimensional relief, moving reflection and trails of light are cinematic effects. The histogram uses actual RGB sample counts from the developed plate, smoothed for display. It illustrates the distribution of color and approximates the application’s rendering.

| Frames, inclusive | Action | Main source |
| --- | --- | --- |
| 0–235 | A fraction separates into shutter leaves | `first.py`, `fraction.py` |
| 236–381 | The question mark becomes the Masking control | `question.py`, `arrival.py` |
| 382–876 | Select Sky, adjust the light | `bench.py`, `masks.py`, `detail.py` |
| 877–1160 | Peel apart the photographic negative and print SKY | `lift.py`, `mountain.py`, `headline.py` |
| 1161–1469 | Separate 442,368 color samples, resolve the measured graph | `register.py`, `emulsion.py` |
| 1470–1799 | Advance the filmstrip, select the lake and create a Water mask | `strip.py`, `duskui.py` |
| 1800–1973 | The ten-second exposure opens out | `lake.py`, `wetpress.py` |
| 1974–2399 | Follow 11,726 trajectories from the duration to the reflected type | `trails.py`, `longlight.py` |
| 2400–2639 | Close the shutter on the horizon | `lock.py` |

`film.py` owns the timing and accepted variations. `projection.py` resolves a linear-light 3840 × 2160 camera, with extra temporal exposures where the image moves fastest. The close insert drawings in `detail.py` use eight source pixels per interface unit.

## Restore an editable copy

Work from the directory above `projects/` in an extracted copy. The archive contains the drawing, camera, shaders, production code, a calibrated telephoto camera fit and the decisions behind the edit. The original media, fonts, application mark, reference images and generated textures are kept outside the archive. A rebuild requires the listed originals. [Source receipts](source-inputs.json) name all 41 inputs with relative paths, lengths and SHA-256 values. Place those files relative to `projects/`. Kenney effects can also live in `projects/lightroom/source/`. No account or network call is made by the rendering code.

The production setup used 64-bit Python 3.13, the local packages in [requirements.txt](requirements.txt), OpenGL 4.3, and FFmpeg with libx264 and ffprobe on PATH. The included camera fit in `projects/lightroom/cache/camera.json` avoids a second terrain solve. The optional `--solve` switch recalibrates it. The editing copy skips opening a reference screenshot whose pixels were never drawn. All displayed photographs and thumbnail masks use the authored plates.

```powershell
python -m pip install -r projects/lightroom/requirements.txt
python projects/lightroom/prepare.py --check
python projects/lightroom/prepare.py
python projects/lightroom/film.py --name preview --width 960 --samples 3
python projects/lightroom/master.py --name print-a --seconds 720
```

Preparation runs relief, typography, the daylight masking sequence, water and sound in that order. Use `--stages water sound` on a prepared copy to regenerate just those steps. The score starts at 186 seconds in Scott Buckley’s “Escape Velocity” and continues at the original rate for 44 seconds. `score.py` handles resampling, cue alignment, panning, local gain and output level. `leadscore.py`, `through.py` and `underwater.py` place the sounds.

A master ticket can stop at a verified checkpoint. Repeat the same command until it reports the assembled movie. Each run compares the frozen production code, media, textures, cue sheet, settings and schedule with the version in `parts/print-a/state.json`. Use a new version for an edit. With unchanged media and settings, a code-only pickup can reuse all unaffected chapters. The last frame in `--range` is exclusive.

```powershell
python projects/lightroom/master.py --name print-b --previous print-a --range 1011 1161 --reason "Adjust SKY tracking" --seconds 720
python projects/lightroom/audit_picture.py --film print-b --version print-b --out audit-b --check sound picture
python projects/lightroom/covers.py --folder audit-b --select b
```

The optional studio review uses `--check sound picture review --script PATH_TO_REVIEW_PY`. The external studio reviewer is separate from the film. Exact pixel hashes can depend on graphics drivers and library versions. Rebuild and compare within the same environment.

In the shared production workspace, run substantial jobs through its serial queue. The desktop resource guard lowers rendering priority, checks available memory between frames and stops before the disk fills.

## Finishing choices

The early review cut and the print have the same editorial timing. The final refinements keep the question mark attached to Masking near frame 356, separate the S, K and Y as the plate tips through frames 1097–1137, filter the reflected ridges and their sidewalls, and lift both lines of the lake caption through frames 2170–2320. The comparison movie in the production workspace is `research/exam-b.mp4`. Its right side is the chosen version.
