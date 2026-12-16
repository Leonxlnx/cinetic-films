# Rive · Press Play

A play button learns how to react to your hand and to the music it starts.

[Film](https://raw.githubusercontent.com/Leonxlnx/cinetic-films/main/Rive-Press-Play.mp4) · [Production](produce.py) · [Picture](film.py) · [Sound](mix.py) · [Timeline](../../catalog/cues/rive.json) · [Credits](credits.md) · [All films](../../README.md)

2,700 frames at 60 fps · 19 cues · Coming Home · Nihilore

## Production notes

These notes describe the original workstation. Paths to raw media, proofs and generated outputs refer to local files. See [the build guide](../../BUILD.md) for what the source checkout includes.

A 45-second independent design study for Cinetic Volume VI. A listener presses a button to play a song, and the song starts playing the button. The same split in the play sign opens a letter, separates a hover from a press, connects two states and makes both halves respond to sound.

Everything on screen is original vector artwork. The close-ups simulate Rive Editor interactions and the audio response illustrates one possible host app. This project makes a linear film. It contains no executable Rive file or working music player. The closing title is editorial Inter. There is no official logo or endorsement. See [the full credits](credits.md) for product evidence, licenses and modifications and the metadata credit (`public.txt`) for the shorter version.

## Watch the design

| Time | What to look for |
| --- | --- |
| 0.00–3.72 | The sign descends into the p of play. Its new counter opens the title. |
| 3.72–6.45 | The pointer changes the type and opens a seam between inter and active. |
| 6.45–10.37 | One real vertex pair adjusts the tip. Two paths open on slightly different beats as the playhead moves. |
| 10.37–14.40 | Press turns the two pieces into pause bars. Their separation reveals the words that become a state transition. |
| 14.40–17.27 | The Hover and Press labels leave the graph and trigger two different poses. |
| 17.27–19.90 | The surfaces become the field behind the promise, then the two stems in button. |
| 19.90–23.18 | The stems open onto a binding for the selected half. The app supplies the levels. |
| 23.18–28.63 | The shape responds to the actual bass and hats. At the close-ups the type changes contrast along the moving edge. |
| 28.63–34.55 | A click suspends the song at frame 1911. The letter h grows into H and a second contact restarts the music at frame 1998. |
| 34.55–39.40 | One half supplies the drawing and one edge supplies the logic. Both are folded into the .riv extension. |
| 39.40–41.52 | The file listens back. The two pause surfaces return in the r and i. Bass opens the letter stems and treble pulls them inward. |
| 41.52–45.00 | The last chord opens .riv. The i and v keep their registration as Rive arrives. The centered title holds from frame 2603. |

The film has 2,700 frame positions, numbered 0 through 2699. Intervals use exclusive upper bounds. At 48 kHz each frame begins on an 800-sample boundary. The first downbeat arrives 50 ms into the film. The score is a new arrangement of Coming Home by Nihilore. It has a tempo of 166 BPM. See the phrase map (`notes/arrangement-A.json`) and [the editor plan](edit.json).

## Rebuild on the shared workstation

Use PowerShell at the workspace root with the supplied environment. The build uses the pinned local font files and the existing audio assets in this folder. It needs no network access. The Python libraries are NumPy, SciPy, pyloudnorm, soundfile, skia-python, OpenCV, uharfbuzz, fontTools and Pillow. FFmpeg and ffprobe need to be on PATH. The launch tools and the workstation guard are part of the shared workspace. The scripts call the low-priority guard before importing numerical libraries and cap worker threads.

The cut notes (`notes/listening-cut.md`) describe the selected ending. The earlier cut (`earlier/ARCHIVE.md`) retains the previous master, its exact source, references, reports and a separate rebuild command. Both versions use the same audio master and measurements in audio/feeds-A.npy. The A in that filename names the chosen score arrangement.

To reproduce the selected release, use the following command. It rebuilds the two changed groups of pictures from the current source, retains every other compressed video packet from the earlier cut, copies the full original audio and compares the assembled film to the approved scored test. The complete native audit follows in the same queue ticket.

~~~powershell
.venv/Scripts/python.exe -B projects/queue_run.py rive -- .venv/Scripts/python.exe -B projects/rive/listening_cut.py --new-answer
~~~

For the regular production workflow, the native picture checkpoint already includes the selected ending.

~~~powershell
.venv/Scripts/python.exe -B projects/rive/script.py
.venv/Scripts/python.exe -B cinetic-studio/scripts/review.py --plan projects/rive/edit.json --fps 60 --seconds 45
.venv/Scripts/python.exe -B projects/queue_run.py rive -- .venv/Scripts/python.exe -B projects/rive/produce.py
~~~

For a full recreation including the private listening tests, run these steps in order, waiting for each to finish. Use the same single queue for graphics, mixing and audits. Stop if a step returns an error.

~~~powershell
.venv/Scripts/python.exe -B projects/queue_run.py rive -- .venv/Scripts/python.exe -B projects/rive/music.py A
.venv/Scripts/python.exe -B projects/queue_run.py rive -- .venv/Scripts/python.exe -B projects/rive/bus.py
.venv/Scripts/python.exe -B projects/queue_run.py rive -- .venv/Scripts/python.exe -B projects/rive/auditions.py
.venv/Scripts/python.exe -B projects/rive/script.py
.venv/Scripts/python.exe -B projects/queue_run.py rive -- .venv/Scripts/python.exe -B projects/rive/build.py trial
.venv/Scripts/python.exe -B projects/queue_run.py rive -- .venv/Scripts/python.exe -B projects/rive/build.py preview
.venv/Scripts/python.exe -B projects/queue_run.py rive -- .venv/Scripts/python.exe -B projects/rive/produce.py
~~~

The trial covers frames [620, 1218) at 960 × 540 and pairs identical picture with a choice of two scores. The preview is 1280 × 720. The master renders directly at 1920 × 1080. Each stage has its own H.264 checkpoint in proof. A digest covers the visual code, typefaces, dimensions, sampling mode and input measurements. The optional --new-picture flag on produce.py bypasses a matching checkpoint and re-encodes all 2,700 frames. To preserve the exact packets outside the revised ending, use listening_cut.py. A native audit can be repeated through the queue with projects/rive/witness.py final followed by projects/rive/launch.py.

The saved trial and preview document intermediate cuts. The final source corrects a one-frame polarity error at frame 356, preserves the opening letter proportions, clears the edge of the bass control as copy enters and holds the last words through a later emphasis on the extension. The last name first becomes complete around frame 2579. Rebuilding the shorter tests from the final source includes these improvements.

## Source and measurement

- vector.py shapes each line with HarfBuzz, resolves real font contours and caches raster ramps. reed.py defines the homologous Bézier profiles. motion.py supplies drawing and mapping helpers. film.py controls exposure and frame dispatch.
- The six visual chapters are opening.py, craft.py, connection.py, duet.py, performance.py and finale.py. The interface drawing lives in ui.py. The last chapter uses listening.py to connect the two pause contours directly to the letter outlines. edit.json contains the complete sequence of prominent lines, with the intended reading intervals independent of where any adjacent movement begins.
- music.py measures low and high frequency power over 96-sample windows. The bands cover 39–115 Hz and 5,120–13,600 Hz. Independent envelopes, gain maps and smoothing produce controls at 500 Hz. The demonstration uses the edited music before any added effects. A check on the actual decoded mix repeats the measurement where the music is heard on its own.
- effects.py constructs the additional accents and records their measured onset offsets. mix.py positions their attacks and checks the decoded stereo and mono waveforms against those references. bus.py compensates for AAC overshoot.
- build.py pipes the actual exposures to libx264 at 60 fps, converts full-range RGB to limited Rec.709 and copies the audited stereo AAC into the full films. witness.py performs strict decode, packet, seek, track, SPS, container and end-frame checks. truth.py compares the encoded color and title placement with the design. stones.py inspects the 15 native points in details.json.
- recognize.py inspects each stable control in the response close-ups and transport. It compares the separated pause components and the taper of the joined play silhouette at three sizes. The intervals in which the user sees the two signs morph are recorded separately. These tests complement visual inspection.
- response.py recovers both music controls from four crossings of the displayed silhouette and compares them with the decoded soundtrack. audible.py puts the actual frame positions above the waveform. The picture review guide (`notes/inspection.md`) explains the independent measurements and the 15 contact points.
- cues.json identifies intended contacts. matches.json records the stereo evidence. Additional mono results, picture cadence, shape classification and audio measurements are in notes. Proof sheets and listening excerpts stay local.

## Distribution

Share the finished film, its poster and the public credits only. The research, original recordings, private examples, proof renders, source typefaces and alternate listening comparisons stay in this workspace.
