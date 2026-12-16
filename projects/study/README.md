# ChatGPT · Why Five?

A student asks about a triangle. Four copies and a little rearranging reveal the answer.

[Film](https://raw.githubusercontent.com/Leonxlnx/cinetic-films/main/ChatGPT-Study-Mode.mp4) · [Production](master.py) · [Picture](film.py) · [Sound](score.py) · [Timeline](../../catalog/cues/study.json) · [Credits](credits.md) · [All films](../../README.md)

2,688 frames at 60 fps · 176 cues · Cipher · Kevin MacLeod

## Production notes

These notes describe the original workstation. Paths to raw media, proofs and generated outputs refer to local files. See [the build guide](../../BUILD.md) for what the source checkout includes.

An independent 44.80-second motion study of Study mode in ChatGPT. A student knows a right triangle has legs of lengths 3 and 4 and a hypotenuse of length 5. They want to understand why.

[Watch the master](https://raw.githubusercontent.com/Leonxlnx/cinetic-films/main/ChatGPT-Study-Mode.mp4) · Poster (`poster.jpg`) · [Credits](credits.md) · [Verification](verification.json)

## What is shown

The student types @study, chooses Study and enters a question. In this fictional exchange, ChatGPT asks the student to fit four copies of the triangle in a square and work out how much space is left. The student finds that two empty squares have areas 9 and 16. One more question asks whether they could make a single square instead.

The composer, suggestion and example conversation are redrawn. The film compresses the timing. The printed faces, moving paper and typography are a visual explanation outside the conversation. There was no live account or API request. [Credits](credits.md) and the [local source list](sources.json) identify the product evidence, assets, changes and licences.

## How to check the proof

Take a square of side 7. Coordinates start at the upper left and increase rightward and downward. One triangle has vertices (3,7), (0,7) and (3,3). Turning it halfway around (1.5,5) completes a 3 by 4 rectangle. A quarter turn of a copy of that entire rectangle around (5,5) completes the second pair. The two holes have areas 3² and 4².

Each triangle has area 6, so there are always 49 − 4 × 6 = 25 square units of unprinted paper. Slide the left triangle up 3, the lower one right 4, and the remaining movable face 3 left and 4 down. The open corners are now (3,0), (7,3), (4,7) and (0,4). The sides are consecutive quarter turns of one vector, so the opening is a square. Each side is a copy of the hypotenuse. Since 5 × 5 = 25, that length must be 5.

The check in `dissection.py` tests 6,001 poses and both landings. It also checks the entire continuous move. The displacement of each vertex is linear in the translation parameters, so projecting the triangles onto separating axes at the extremes suffices for every intervening position. The moving grid behind the pieces uses shears of determinant 1. Five marks on each of two edges turn the area into a length. The original custom 4 has an exact triangular opening measuring 360 by 480 drawing units.

## Edit by scene

The picture runs at 60 fps. Frame numbers start at zero. Each row gives the inclusive range of exposure centers.

| Frames | Action | Main files |
| --- | --- | --- |
| 0–203 | Find the question in 4. Follow its dot through the slope until it becomes the caret. | `proof.py`, `incipit.py` |
| 204–700 | Choose Study, type, send and read the first question. | `chat.py`, `conversation.py` |
| 701–820 | Carry the sevens out of the sentence. Split the multiplication sign into rulings. | `order.py` |
| 821–1044 | Lift and turn a single triangle and then a pair. | `mint.py`, `rig.py` |
| 1045–1149 | Turn the unprinted cells to reveal 9 and 16. | `squares.py` |
| 1150–1395 | Bring the printed numbers into the student's reply and ask one last question. | `harvest.py`, `recall.py` |
| 1396–1445 | Enter the board through a question mark. | `recall.py` |
| 1446–1828 | Rearrange the four triangles, keeping 25 units of white. | `crossing.py`, `ledger.py` |
| 1829–2184 | Show 5 × 5. Take one 5 along the shared edge and into the original four. | `measure.py` |
| 2185–2376 | Release the length from the slope and type the answer. | `edge.py` |
| 2377–2531 | Turn the blue Study book into the feature title. | `openbook.py` |
| 2532–2687 | Hold the title while the music decays. | `openbook.py` |

`film.py` chooses the shot and its number of temporal samples. `surface.py` draws every shape into a multisample Skia surface. `lens.py` integrates the exposure in OpenGL. The shutter is centered on the indicated time and covers 46.7% of one frame. A rapidly passing edge receives up to 124 time samples. The original drawings and typography remain vector paths until each sample is rendered.

## Sound

The wooden notes are three, four and five times 82.40689 Hz. A recording of a struck xylophone bar is retuned to each note by changing playback speed. Recorded chalk, wood and interface sounds give the motions different scales. The score starts at 116.026 seconds in the recording of Cipher. A 230 ms crossfade near movie time 38.400 moves ahead by 64 seconds of the same recording for the ending.

In `tones.py`, the attack of the retuned bar is shortened by about ten cycles between the two strongest lobes. The phase edit keeps the first grain, blends into the body and restores the original energy. `score.py` sets the phrasing. Both use the movement times in `clockwork.py`. Five chalk taps follow the measured centers of the five rows uncovered by the last triangle.

The opening question sounds just the first two pitches. Those two notes return an octave up as the numbers 9 and 16 appear. Listen for the third pitch when the pieces settle around the tilted white square. The same three notes accompany the final page. The first sounds as the last letter of “mode” clears the page, the second marks the white corner returning to the upper left and the third arrives as the last letter of “ChatGPT” is uncovered.

The [cue sheet](cues.json) lists 176 recording edits. Each gives the source, trim in seconds, alignment point in that source, speed, pan, filter, fades and any phase edit. In the 48 kHz programme, `start_sample` is the first sample of the shaped sound. A negative start means the sound is already in progress when the movie opens. `attack_sample` is the chosen cue point. A long sliding gesture can peak away from that point. Each picture spans 800 audio samples per channel.

## Render locally

Use the existing workspace environment on Windows with Python 3.13, the libraries in [requirements.txt](requirements.txt), FFmpeg with libx264 and AAC, ffprobe and an OpenGL 4.3 driver. Run commands from the workspace root. Shared code lives in `projects/ink.py`, `projects/guard.py`, `projects/queue_run.py` and `projects/limit.py`. Keep the Inter files and Kenney sounds in `projects/assets`. The identity archive, music and field recordings stay in `projects/study/private`. The source list has the exact filenames and checksums.

Choose a new edition name. The first run captures the drawings, shaders, score and assembly code in the edition’s `sealed` folder. If a ticket ends at a checkpoint, repeat the same command. The assembler validates the files and resumes with the next frame.

```powershell
$python = ".venv/Scripts/python.exe"
& $python projects/queue_run.py study -- $python projects/study/master.py local-1 -w 1920 -q 2 --crf 5 --cap 710
& $python projects/study/master.py local-1 --check
```

The resulting file is `projects/study/scratch/local-1.mp4`. Its working folder is `projects/study/scratch/local-1`. For a quicker proof use another name with `-w 960 -q 1 --crf 13`. The optional `--engine cpu` moves the drawing step to CPU Skia. Exposure still needs OpenGL.

For a sound revision, reuse the verified picture directly. The first example keeps every encoded picture and renders the current local recording edit. For a picture revision, select an inclusive start and exclusive stop covering every affected frame. The second example replaces the chapter containing the turn from 25 to 5 × 5. Use a fresh full render after a change shared by all shots.

```powershell
& $python projects/queue_run.py study -- $python projects/study/master.py local-2 -w 1920 -q 2 --crf 5 --retain local-1
& $python projects/queue_run.py study -- $python projects/study/master.py local-3 -w 1920 -q 2 --crf 5 --retain local-1 --rebuild 1829 1931
```

An edition can instead use an existing 44.80-second programme with a 48 kHz stereo AAC or PCM track. This example copies the finished AAC and its credits. The individual music and effects recordings are unnecessary on this path. Use the appropriate credits and cue data for any replacement.

```powershell
$credit = '"Cipher" Kevin MacLeod (incompetech.com). Licensed under Creative Commons Attribution 4.0.'
& $python projects/queue_run.py study -- $python projects/study/master.py local-4 -w 1920 -q 2 --crf 5 --score projects/study/final.mp4 --credit $credit --cues projects/study/cues.json
```

To edit the mix in an audio workstation, make separate stereo WAVs from an edition using the original recordings. Import all six at time zero with their faders at unity. The files include the shared level curve of the finished mix. The adjacent `Cue markers.txt` uses Audacity's tab-separated label format. The parts and cue markers stay in `projects/study/scratch/local-1-parts`.

```powershell
& $python projects/queue_run.py study -- $python projects/study/mix_parts.py local-1
```

## Check an edition

These commands compare the movie with the original drawings and recorded sounds. For a replacement score omit `--audio` and the contact test. The last two tests examine the continuous proof, the moving grid, text placement and spacing. Use a fresh `--out` folder when repeating a media test.

```powershell
& $python projects/queue_run.py study -- $python projects/study/verify.py local-1 --audio
& $python projects/queue_run.py study -- $python projects/study/verify.py local-1 --control
& $python projects/queue_run.py study -- $python projects/study/contacts.py local-1
& $python projects/queue_run.py study -- $python projects/study/dissection.py
& $python projects/queue_run.py study -- $python projects/study/layout_check.py
```

The report folder is `projects/study/scratch/local-1-proof`. The decoded picture report checks packet timing, chapter joins and all pictures. Independent controls draw both ends of each chapter again. `audio/matches.json` records a direct waveform search for every effect. The longer `audio/audio-measurements.json` includes the music and half-second clock checks.

`audio/contacts.json` measures transient onset, peak and energy in the isolated recordings after the exact approved edits. It compares specific contacts with times derived from the animation, and searches the complete AAC for each repeated run of clicks. It also checks each voice after subtracting the other voices at the common printed gain. That last check depends on the known mix and is reported separately. A short individual search can favor a neighboring tap in the same run.

The [source matches](matches.json) and [acoustic contacts](contacts.json) belong to the delivered master. `page_events` gives two visual times for each closing note. One is the instant the edge crosses the mark. The other is the first frame in which the mark is fully exposed for the entire shutter interval. `delay_ms` in the direct matches measures waveform alignment. It cannot tell you where a click peaks inside the recording. Use `dry.relative_ms.peak` in the contacts report to see that difference.

The direct search found 103 individual matches, 71 weak results and 2 ambiguous results. Three matches favored an adjacent tap in a repeated sequence. These were Ruling 2, Ruling 7 and Half-turn 3 row 2. All 11 complete sequences had their highest correlation at zero delay. The separate test using the known mix and each source's production filters also peaked at zero delay for all 176 cues. The 64 isolated interface sounds peaked between 0.875 ms before and 0.188 ms after their markers.

Field notes (`NOTES.md`) explain the editorial choices and time record. The original poster (`poster.jpg`) is a separate composition. `poster.py` generates it by drawing at double resolution and reducing once.
