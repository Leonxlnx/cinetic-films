# A second impression

Private treatment study for the Slack huddles cut. This proof compares the [earlier edition](https://raw.githubusercontent.com/Leonxlnx/cinetic-films/main/Slack-Huddles-Before-Noon.mp4) against the freehand treatment now selected for the [finished film](https://raw.githubusercontent.com/Leonxlnx/cinetic-films/main/Slack-Huddles-Before-Noon.mp4).

The spoken choice comes back after the notes screen has given way to the editorial split. The first pressure wave releases a drop of ink. It replays the hand’s uneven amber loop around the words “blue cover.” The second wave turns the choice blue. That color travels through the opening loop and lands on the i in “print.” The decision can be followed by eye from the choice to the task. The screen control is gone by this point. No pen cursor appears and the checkbox stays empty.

## Watch

- Scored excerpt (`return.mp4`) runs 352 frames, or 5.867 seconds at 60 fps, starting at frame 2048 of the film.
- Comparison (`paired.mp4`) puts the approved workprint on the left and the freehand treatment on the right, each at 320 × 180.
- First contact (`01-passing.png`), release (`02-release.png`) and printing (`03-print.png`) show paired frames from that comparison. The curl (`stroke-contact.png`) and the landing (`letter-contact.png`) are details from the scored excerpt at its own resolution.

| Full frame | Excerpt time | Contact |
| --- | ---: | --- |
| 2134 | 1.433 s | The warm drop leaves the passing voice |
| 2159 | 1.850 s | A turn around the final r |
| 2184 | 2.267 s | The loop is closed and the second voice is passing |
| 2209 | 2.683 s | The color change has settled |
| 2281 | 3.883 s | The loop lifts with the line of text |
| 2295 | 4.117 s | The blue point reaches the dot of the i |
| 2302 | 4.233 s | The color has spread through print |
| 2314 | 4.433 s | The treatments have converged |

## Why this version

In the two studies (`pass-options.png`) and the two releases (`pass-release.png`), the original is at left. The middle route keeps fragments of each voice hovering above and below the task. It gets busy at phone size and the lower contour briefly crosses the letters. The right route carries the earlier hand gesture directly into the sentence. It gives the phrase about five additional phone pixels of clearance on each side, then returns that space before the other words leave.

Ink timing (`transfer.png`) compares four ways of changing the stroke. The second keeps the amber tip out ahead of the blue. The handoff (`i-feed.png`) compares the original, a colored point and the chosen transfer through the actual letter contours. The last of these hands the word back to the existing typographic move without changing its path.

## Checks and rebuilding

The proof used the now-archived production scripts and workprint as read-only inputs. `receiver.py` draws the selected transfer. `echo.py`, `inscribe.py` and `contact.py` supply the original alternatives and their geometry.

The camera checks every raw picture against the corresponding 960 × 540 approved workprint checksum. The only differences run continuously from frames 2134 through 2313. The starting frame, resulting order, typography, empty checkbox and timing of the handoff to the press are preserved. [Clearance](clearance.json) uses the real letter contours at three times native resolution. [Coverage](coverage.csv) records the source comparison and temporal samples at every position. [Verification](proof.json) links the two exports and packet checks.

Each version carries the same 276 AAC access units, including one skipped pre-roll packet, with the same encoded payloads as the corresponding section of the approved master. Each plays 281,600 stereo samples per channel. The [production credits](../credits.md) and independence notice (`../public.txt`) apply to the study. Neither export is an authorization to publish or advertise.

Follow the archive instructions (`../earlier/RESTORE.md`) to stage the earlier project as a working copy. From the workspace root, rebuild this proof only in the restored copy with its original workprint.

```powershell
.venv/Scripts/python.exe -B projects/queue_run.py slack -- .venv/Scripts/python.exe -B -X utf8 projects/slack/restored/slack/experiment/render_private.py
```
