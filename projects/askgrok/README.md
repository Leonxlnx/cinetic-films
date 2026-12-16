# Grok Bot · The Guest List

Ask Grok Bot to invite the waitlist to Demo Day. Three bots get 1,200 invitations ready for your approval.

[Film](https://raw.githubusercontent.com/Leonxlnx/cinetic-films/main/Grok-Bot.mp4) · [Production](signal/export.py) · [Picture](signal/desktop.py) · [Sound](signal/sound.py) · [Timeline](../../catalog/cues/askgrok.json) · [Credits](credits.md) · [All films](../../README.md)

2,700 frames at 60 fps · 204 cues · Black Light · Nihilore

## Production notes

These notes describe the original workstation. Paths to raw media, proofs and generated outputs refer to local files. See [the build guide](../../BUILD.md) for what the source checkout includes.

Open [the finished film](https://raw.githubusercontent.com/Leonxlnx/cinetic-films/main/Grok-Bot.mp4) for a 45-second 1080p60 launch piece, or the viewer (`../../Vorschau/Grok-Bot.html`) to jump to a scene. The [credits](credits.md) cover the reconstructed app, artwork, recording licenses and third-party marks. The example is fictional. It does not send anything.

## Watch the handoffs

| Time | Picture | Sound |
| --- | --- | --- |
| 0:00 | The two apertures in the round Grok Bot mark come into focus. The colored team settles into two rows. | A short pull through the mark lands in the pulse of the track. |
| 0:07 | A single chat reply separates into 468 tiles. One bank aligns with Data Bot, the other with Media Bot. | The stereo positions follow the projected centers of those same tiles. |
| 0:11 | Two instances of Nora Kim merge. The remaining contacts settle into 1,200 seats. | A pair of hits resolves into a single high note. |
| 0:15 | The guest list lights the horizon on the invite. Its arc fits inside the word “Demo”. | The plucked phrase enters over the first burst of light. |
| 0:20 | Personalized greetings pass faster and faster. One finished invitation returns to the chat. | Each name has a pitched hit. The series accelerates with the names. |
| 0:28 | “Make the button blue.” Sixty-one strips turn into the revised button. | A glide crosses with the slats. A click stops it. |
| 0:33 | The user approves. The reply supplies the word “Thursday” for the countdown. | The next downbeat follows the click. |
| 0:37 | The horizon folds into an envelope. Twelve hundred letters fan out and land on the count. | A single close pass breaks into a flutter, followed by the digits. |
| 0:40 | The three bots return for one line. The official mark rests at the center. | The rhythm steps out and lets the last note ring. |

## Work from the master

The current film lives in [signal](signal/). The older experiments elsewhere in this project stay separate. See the production log (`signal/WORK.md`) and [input manifest](signal/master-inputs.json). The playback proof at `preview.mp4` predates the final message split, contact merge, interface crops, edge finish and mix. `final.mp4` is the approved export.

The project uses the existing workspace environment, desktop OpenGL 3.3, the local Cinetic Studio scripts, FFmpeg and ffprobe. Use PowerShell from the workspace root. The first command checks source hashes without rendering. The next two calls make new files using the same single-job queue and memory guards as the approved film.

```powershell
.venv/Scripts/python.exe -B projects/askgrok/signal/locked.py check
.venv/Scripts/python.exe -B projects/queue_run.py bot-preview-test -- .venv/Scripts/python.exe -B projects/askgrok/signal/export.py poses inspection fine 164,477,729,954,1733,2284,2580 1920
.venv/Scripts/python.exe -B projects/queue_run.py bot-master-copy -- .venv/Scripts/python.exe -B projects/askgrok/signal/export.py fine master-copy 14.5 1.3333333333
```

The exposure study writes PNGs into `signal/design/inspection/`. The second render writes `projects/askgrok/master-copy.mp4`. The 2,700 output frames use 17,129 scene samples at 2560 × 1440. Each of the four hard cuts has a separate exposure. The final logo frame is held. A different OpenGL driver or encoder can change the encoded bytes.

## Editing

The [frame map](edit.json) uses zero-based frame numbers at 60 fps. `signal/machine.py` assembles the passes and `signal/export.py` sets the exposure windows. The `.tex` and `.flt` files in `signal/source` keep the approved type, interface, path and layout data. No network connection or sign-in is required to render the existing composition.

- `docket.py`, `courtesy.py`, `native.glsl`, `court.glsl` and `deskfocus.glsl` draw the app and its changes.
- `relay.py` lays out the message split. `press_pan.py` samples the projected geometry for the stereo positions.
- `audience.py`, `lattice.vert` and `tally.glsl` merge the duplicate entries and arrange the contacts.
- `sun.glsl`, `press.glsl`, `stamp.py`, `invite.py` and `copies.vert` build the artwork and the individual invitations.
- `coating.glsl` and `aperture.glsl` join the button to the approval. `alarm.glsl`, `dispatch.py` and `send.vert` handle the timed send.
- `finish.py` writes a new named take under `signal/design`. The approved take is `mix-e`. The 48 kHz stereo masters are `music.wav`, `effects.wav` and `master.wav`. The final edit carries the unaltered AAC packets from `proof.m4a`.

Review the encoded picture and sound (`../../delivery/Review/askgrok/index.html`) · [See the measured contacts](matches.json) · Read the production notes (`signal/WORK.md`)
