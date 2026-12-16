# Read the beat · private motion test

Open `A-then-B.mp4` at 60 fps for two 8.25-second passes. The second begins at 8.250 seconds. Each includes the line about switching off the sound, a silent bar, its exact visual replay with music and the first notes of the closing line. Only the two bars under study differ. The image cuts on frames 2199, 2314 and 2429 of the film remain fixed.

| Test piece | Left or first | Right or second |
| --- | --- | --- |
| A-then-B.mp4 | Approved motion | Pressure and a single passing thread |
| phones-A-left-B-right.mp4 | Approved motion | Pressure and a single passing thread |
| phones-pressure-left-silk-right.mp4 | Pressure alone | Pressure and a single passing thread |

The phone files are 640 × 180 so each image occupies exactly 320 × 180 when viewed at native size. These panels play in sync. The two 1080p passes play in sequence. There are no added labels on screen.

| 1080p pass | First silent picture | Return | Cut to “Play it again” |
| --- | --- | --- | --- |
| Approved | 3.450 s | 5.3667 s | 7.2833 s |
| Proposed | 11.700 s | 13.6167 s | 15.5333 s |

The samples reach silence 3.33 ms before the first silent picture. Audio comes directly from the approved 48 kHz stereo program, with a six-millisecond fade only at both outer edges of each excerpt. The recording is “Designed” by KV, under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Full credits and sound sources (`../public.txt`) accompany each MP4 in the comment metadata.

## What to watch

1. On the first kick, the word “it” compresses. Its dot rebounds separately while the t lets out one violet thread. The thread passes under the y and tugs on the stem of the l in “Play” as both halves of that word close together on the clap.
2. The first part of “louder” takes the half beat. Its second syllable takes the next kick and holds it through the following clap. There is only one thread at a time, and only on a transfer from “it” into “Play”.
3. The second bar is a frame-for-frame replay of the silent one. All 115 photographed positions, including their original shutter sampling times, are reused from lossless memory before encoding. The 48 kHz sample clock and the positions of all five events are unchanged.

| Hit | In bar | Silent | Sounding |
| --- | --- | --- | --- |
| Kick | 0 | 2199 | 2314 |
| Clap | 29 | 2228 | 2343 |
| Pickup | 43 | 2242 | 2357 |
| Kick and hold | 58 | 2257 | 2372 |
| Clap | 86 | 2285 | 2400 |

## Recommendation

Choose the heel version, called `silk` in the source. It gives the eye a continuous route from kick to clap in the silent bar. The shape of the t remains legible while the thread changes hands. Pressure alone is the quietest alternative if attention should stay entirely on the letter shapes.

In the 1080p comparison reduced to phone size, the moving area averaged 2.29% for the approved motion and 10.10% for silk. In the native phone panels the three readings were 2.28% for the approved motion, 9.40% for pressure and 10.06% for silk. All three files passed full decode, duration, frame count, silent interior and return checks. The lossless replay is exact before video compression. The two compressed 1080p performances of B differ by an average of 0.0018 gray levels when reduced to 320 pixels.

## Design studies

The paired numbered PNGs contain phone-scale stills. The headings refer to these steps.

- `routes` compares the original, a moving ligature between every syllable and a stronger deformation of the letters. At the sixteenth position the ligature makes “i” look like “j”.
- `refine` calms the deformation while retaining its timing. The i dot stays round through the compression.
- `ties` compares plain pressure to a passing thread in two lengths. The long version travels from the heel of t. The short version detaches before “Play” responds.
- `tips` compares two starting points for the thread. Extending the tip of t nearly closes the word space before “louder”. The middle column keeps it open.
- `decoded` contains 12 pairs taken from the encoded phone file. The sampled positions are 0, 5, 12, 23, 29, 43, 58, 66, 79, 86, 98 and 111.

The `mean_area` value in the JSON reports is a deliberately coarse measure of movement. Each frame is reduced to 320 × 180 in grayscale, then softened with a Gaussian of three pixels standard deviation. For each of the 115 phases, count the percentage of pixels changing more than 13 levels between the images two frames before and two frames after. The reported figure averages these percentages. This is an image difference test. It cannot measure audience response.

## Rebuild privately

These comparisons refer to the unmodified A sources. After selection the production directory contains B. First stage an independent copy of A as described in the archive notes (`../earlier/ARCHIVE.md`). Run each of these separately from the workspace root. Each call waits its turn in the shared queue.

```powershell
.venv/Scripts/python.exe -B projects/queue_run.py sylloom -- .venv/Scripts/python.exe -B projects/sylloom/experiment/rebuild/sylloom/experiment/poses.py
.venv/Scripts/python.exe -B projects/queue_run.py sylloom -- .venv/Scripts/python.exe -B projects/sylloom/experiment/rebuild/sylloom/experiment/poses.py refine
.venv/Scripts/python.exe -B projects/queue_run.py sylloom -- .venv/Scripts/python.exe -B projects/sylloom/experiment/rebuild/sylloom/experiment/poses.py ties
.venv/Scripts/python.exe -B projects/queue_run.py sylloom -- .venv/Scripts/python.exe -B projects/sylloom/experiment/rebuild/sylloom/experiment/poses.py tips
.venv/Scripts/python.exe -B projects/queue_run.py sylloom -- .venv/Scripts/python.exe -B projects/sylloom/experiment/rebuild/sylloom/experiment/comparison.py silk
```

The original source manifest and `frozen.json` guard version A in the staged project. The scored study itself preceded the selection. `chosen.py` recorded the 115 hashes of the selected native poses before revision. Production checks the reduced motion code against those uncompressed photographs at every sampled position.
