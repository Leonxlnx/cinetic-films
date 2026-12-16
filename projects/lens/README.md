# Google Lens · A Word in Tokyo

On a wet night in Tokyo, translating one word leads to a bowl of noodles.

[Film](https://raw.githubusercontent.com/Leonxlnx/cinetic-films/main/Google-Lens.mp4) · [Production](finish.py) · [Picture](reels.py) · [Sound](score.py) · [Timeline](../../catalog/cues/lens.json) · [Credits](credits.md) · [All films](../../README.md)

2,676 frames at 60 fps · 168 cues · Neon · Scott Buckley

## Production notes

These notes describe the original workstation. Paths to raw media, proofs and generated outputs refer to local files. See [the build guide](../../BUILD.md) for what the source checkout includes.

A visitor recognizes one word on a rainy evening. A wet reflection opens onto Asakusa. Paper lamps and a shop curtain lead to the Japanese word ラーメン. Google Lens reads it as Ramen. The translated letter becomes a glowing tube, then a noodle. The last drop of broth becomes a full stop.

The camera controls, picker and result form an illustrative reconstruction. The lettering outside the phone, moving light, droplets, steam, reflection and transition to the dish are visual effects. The [credits](credits.md) identify how each image and recording was used. Keep the listed attribution with any screening. The places are composited. The story is fictional.

## Timeline

The 44.6-second sequence contains 2,676 pictures at 60 fps. Frame numbering starts at zero.

| Named chapter | Inclusive frames | Main sources |
| --- | --- | --- |
| rain | 0–227 | streetstart.py, first.glsl, city.glsl, calligraphy.py |
| lanterns | 228–518 | lantern.py, market.glsl |
| door | 519–733 | shop.py, noren.py, dusk.glsl |
| device | 734–1199 | controls.py, device.py, device.glsl, exposure.glsl |
| wire | 1200–1515 | neon.py, drops.py, street.glsl, dining.py |
| bowl | 1516–1825 | dining.py, food.glsl, vapour.py |
| impact | 1826–1967 | broth.py, capillary.py, brothdrop.glsl |
| writing | 1968–2324 | swirl.py, pen.py, thread.py, table.glsl |
| clear | 2325–2675 | glass.py, mist.glsl |

Time is absolute across the chapter boundaries. The native renderer integrates a 0.49-frame exposure and assigns extra samples to the fastest camera moves. The handset receives an additional integration through its changing perspective. The Tokyo reflection inside the approaching drop turns upright as the camera passes the water.

## Sound

The 48 kHz stereo mix contains 800 samples per picture. [Cue records](cues.json) carry source trims, synchronization frames, offsets, filters, rates, pans and room sends. Three excerpts from Scott Buckley’s Neon overlap, with individual level changes. The first excerpt starts at 100.486 seconds in the recording. The following two begin at 175.766 and 235.892 seconds. They enter the film at 0, 19.280 and 35.406 seconds and run for 20.149, 16.741 and 9.194 seconds. The score receipt in out identifies the exact program, gain envelopes, source checksums and cue list.

## Local production

These commands use the original workspace from its root directory. Python, OpenGL 4.3, ModernGL, NumPy, OpenCV, SciPy, Pillow, skia-python, uharfbuzz, SoundFile, pyloudnorm, psutil, FFmpeg and ffprobe are required. Shared drawing and process controls live in the parent projects folder. The recordings, photographs and brand assets remain in the local working copy. See [source data](sources.json) for their original locations, rights and checksums.

```powershell
.\.venv\Scripts\python.exe -X utf8 projects/lens/sources.py
.\.venv\Scripts\python.exe projects/queue_run.py lens -- .\.venv\Scripts\python.exe -X utf8 projects/lens/vapour.py
.\.venv\Scripts\python.exe -X utf8 projects/lens/reels.py --status
.\.venv\Scripts\python.exe projects/queue_run.py lens -- .\.venv\Scripts\python.exe -X utf8 projects/lens/reels.py --mix
.\.venv\Scripts\python.exe projects/queue_run.py lens -- .\.venv\Scripts\python.exe -X utf8 projects/lens/reels.py --all --budget 720
.\.venv\Scripts\python.exe projects/queue_run.py lens -- .\.venv\Scripts\python.exe -X utf8 projects/lens/finish.py --join --name alternate
```

The steam volume is computed once. Skip its build if the current version is already present. The all-chapters command can be repeated until all nine are complete. To rebuild only the liquid crown or the written closing line, use `--chapters impact writing` in place of `--all`. Omit `--mix` and pass `--score` with an existing cleared stereo WAV to assemble a different soundtrack. The supplied track is 48 kHz PCM and contains 2,140,800 stereo samples. A new assembly name preserves each earlier edit.

The native video and frame receipts are kept in `out/reels`. The assembled picture and its index are in `out/masters`. The final command runs `evidence.py` on that movie and writes the picture comparison and contact checks in `prev`. Pass `--review` with the local path of Cinetic Studio’s review script for the decoded waveform, enlarged details and cadence checks. The poster uses the untouched neon sign from frame 1463 with the Google Lens app icon and product name on the darker pavement. After that chapter is complete, `cover.py` rebuilds the poster.

## Release checks

[Final film](https://raw.githubusercontent.com/Leonxlnx/cinetic-films/main/Google-Lens.mp4) · 1,920 × 1,080 · 60 fps · 2,676 frames · 44.6 seconds · 68,083,211 bytes. SHA-256 `8d13dfc464b47493328799f1b456e9d9dcbde969b8b14eb5a6de946b4c3f2d7d`.

The master receipt (`out/masters/night-a.json`) records the source chapters and tool versions. The decoded inspection (`prev/night-a-review/decoded/report.json`) found regular timestamps throughout and no suspected doubled frames. It measured stereo AAC at 48 kHz, −14.2 LUFS integrated, −1.6 dBTP and 0 ms offset. The mono audition check (`prev/night-a-review/stereo.json`) measured a 0.59 dB drop.

All 54 boundary pictures (`prev/night-a-review/picture.json`) matched their separate chapters after decoding. The 21 comparisons with original renders had a minimum luma PSNR of 41.16 dB and a minimum luma SSIM of 0.9967 at 384 pixels wide. The quick changes at frames 208–214, 532–540 and 1350 correspond to the push into *Tokyo*, the shop curtain and the splash. The final quiet interval is the product signature.

The effect comparisons (`prev/night-a-review/source-matches.json`) recovered 121 distinct contacts from the complete soundtrack. They gave a median delay of 0 ms and a largest absolute delay of 0.042 ms. The 35 weak, one ambiguous and 11 too-short sounds are excluded from that measurement. The illustrated comparison (`prev/night-a-review/compression.png`) shows detail before and after the encode. See production notes (`waves.md`) for the creative revisions.

