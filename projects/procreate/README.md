# Nibsail · Windward

A wind brush fills a tiny sail. Follow a puffin and a single stroke of ink out to sea.

[Film](https://raw.githubusercontent.com/Leonxlnx/cinetic-films/main/Nibsail-Windward.mp4) · [Production](export.py) · [Picture](press.py) · [Sound](mix.py) · [Timeline](../../catalog/cues/procreate.json) · [Credits](credits.md) · [All films](../../README.md)

2,700 frames at 60 fps · 36 cues · Last Energy For The Day · Loyalty Freak Music

## Production notes

These notes describe the original workstation. Paths to raw media, proofs and generated outputs refer to local files. See [the build guide](../../BUILD.md) for what the source checkout includes.

Nibsail is a fictional drawing and animation tool. Windward is the artwork and the film. The simulated controls run through a single illustrated scene. A wind stroke has an anchored end and a free edge. A Wave stroke bends the waterline. Float attaches a painted object to that surface. Loop replays four seconds of wind, waves, and boat motion. The editing controls, artwork, characters and identity were drawn for this piece.

## Opening the project

| File | Role |
| --- | --- |
| [final.mp4](https://raw.githubusercontent.com/Leonxlnx/cinetic-films/main/Nibsail-Windward.mp4) | Native 1920 × 1080 master with 2,700 progressive positions at 60 fps, 45 seconds, stereo AAC |
| `poster.jpg` | The actual master at frame 2008, or 33.4667 s |
| `review/preview.mp4` | Full 960 × 540 preview on the same timeline |
| `review/proof.mp4` | First scored sequence. The tern lifts from the cloth at the start of the sequence and the pen closes at the end. Project frame 2126 is its first position |
| [credits.md](credits.md) and `public.txt` | Provenance, sources, alterations and a shorter plain-text version embedded in the master |
| Nibsail signature (`identity/nibsail.svg`) and mark (`identity/mark.svg`) | Portable vector outlines from the closing design, with separate nib, wake and letter paths |
| [edit.json](edit.json) | Edit map, with the carry between beats, representative pictures and first reads |
| [cues.json](cues.json) and [matches.json](matches.json) | Audible events and their direct timing evidence on the decoded master |
| [details.json](details.json) | Fifteen exacting moments. Each row gives the zero-based frame and the native x and y coordinates, measured from the top left |
| `review/final-audit.json` | Checks of streams, chapter seams, strict decode, random seeks, audio and identity position |
| Native review (`review/final-audit/launch/index.html`) and report (`review/final-audit/launch/report.json`) | The edit at a glance and fifteen detail sequences, each covering fifteen consecutive master frames |
| `worklog.md` | Private production record in UTC |

The source folder retains the workstation's original directory name. Its internal design studies, alternate tracks, references, caches and raw sound sources are for local editing. The film and the credit files identify the work to an outside viewer.

## Verified delivery

| File | Bytes | SHA-256 |
| --- | ---: | --- |
| final.mp4 | 53,649,711 | `494c92f08b9aa62d2aa876daa93005d02fef8134b28bd4bf8395bf7ef184f4b9` |
| poster.jpg | 1,185,596 | `a95995134ff82ff1c81f6b7821248050a770fb717a5d2294065f496c895befeb` |
| review/preview.mp4 | 18,913,701 | `9aaa59a1337e811f7a25a24183bcaab2c75a504a58e3fec51cd8cad181c04d6b` |

The master contains 45.000 seconds of H.264 High 4.2 and stereo AAC at 48 kHz. The MP4 and H.264 headers both specify limited-range Rec.709. The two tracks start together at zero. The movie metadata precedes the media for progressive playback.

All 2,700 frames decoded in order. A seek to every chapter boundary and nine frames past it gave the exact pixels of an uninterrupted decode. The closing design holds for 91 positions from f2609. Its visible bounds at the lock are centered at (960, 540). The decoded mix measured −14.63 LUFS integrated and −2.45 dBTP. Each of the 36 isolated sound landmarks matched the master at its intended position. These checks and the hashes refer to the delivered files. A fresh export can differ in compressed bytes.

## Timing

| Project frame | What to look or listen for |
| ---: | --- |
| 0–170 | The raised edge of a dry vermilion brush reads as a wake under a nib. Its hole travels to the top of the spar. The scratch of graphite begins before the line turns dark. |
| 171–513 | The cutter is built up in paint. A pressure-sensitive cursor runs along the sails while the Ink rail shows the active gouache and pigment. |
| 514–685 | “Draw the wind” rides a cloth seam. The small lettering leaves a wing-shaped track. A tern has been painted on the sail. |
| 686–1028 | The Wind stroke pulls from the mast to the free edge. A registration cut at f943 turns the striped pennant into the skipper’s scarf. |
| 1029–1315 | A dropped feather touches the bill. The skipper’s pupil reflects the horizon, then becomes a bead of blue ink. |
| 1316–1542 | A wet stroke runs out in both directions. Each letter of “Ride the line” finds the local tangent. The R strikes last and recalls the hull. |
| 1543–1885 | Wave draws the curve beneath the cutter. The Float latch catches at f1675. A breaker rises and carries the scene from paint into open water. |
| 1886–2125 | Four seconds of the finished illustration. The rail recedes and leaves a clear field. The next 240-frame cycle continues under the close view. |
| 2126–2488 | The emblem lifts off the cloth. The tern casts a small shadow and turns, drawing a dry streak over the sky with its outermost feather. |
| 2489–2699 | The paint concentrates into the mark. On the last guitar attack the pen opens and sends one dot to the first i. The final 91 positions hold the complete signature. |

## Local rebuild

Use PowerShell from the enclosing workstation root. The existing Python environment, FFmpeg and Visual Studio C++ toolchain are used offline. Run these commands separately and allow one ticket to finish before starting the next.

~~~powershell
.venv/Scripts/python.exe projects/queue_run.py procreate -- .venv/Scripts/python.exe projects/procreate/export.py --assets --force
.venv/Scripts/python.exe projects/queue_run.py procreate -- .venv/Scripts/python.exe projects/procreate/mix.py
.venv/Scripts/python.exe projects/queue_run.py procreate -- .venv/Scripts/python.exe projects/procreate/export.py --mode proof --check
.venv/Scripts/python.exe projects/queue_run.py procreate -- .venv/Scripts/python.exe projects/procreate/export.py --mode preview --check
.venv/Scripts/python.exe projects/queue_run.py procreate -- .venv/Scripts/python.exe projects/procreate/export.py --mode final --check
~~~

The first two commands prepare the picture and sound. A fresh build of the final film can then go directly to the final command. Use the proof and preview commands when studying revisions. The source may have been refined since the earlier proof was made. Rebuilding the proof now uses the current film.

An interrupted export resumes at the last verified chapter if both its input signature and file checksum still match. Add `--force` to an export to rebuild every chapter. Rebuild the plates with `--assets --force` after changing their source drawings. Rerun the mix after editing an audio cue. To inspect an existing master independently, run

~~~powershell
.venv/Scripts/python.exe projects/queue_run.py procreate -- .venv/Scripts/python.exe projects/procreate/inspect_master.py final
~~~

## Editing

* [design.py](design.py) dispatches the 60 Hz timeline. Each frame can be queried independently. [atelier.py](atelier.py), [pigment.py](pigment.py), [press.py](press.py) and [ink.cpp](ink.cpp) implement the drawing primitives, painted materials, premultiplied layers, mesh sampling and depth-tested flight.
* [nibsail.py](nibsail.py) holds the logo paths and type settings. [signature.py](signature.py) exports the portable outlines and compares them with the same geometry drawn directly at two scales. [editor.py](editor.py) draws the rail, anchored motion guides and the Loop channel traces. Their plotted values come from the same functions driving the cloth, support curve and pitch of the ship.
* [cutter.py](cutter.py), [horizon.py](horizon.py), [sea.py](sea.py) and [strokes.py](strokes.py) contain the original shapes and the pressure stroke logic. [opening.py](opening.py) directs the first phrase. [wind.py](wind.py) computes cloth pressure, ribbon length and twist.
* [skipper.py](skipper.py), [down.py](down.py) and [listening.py](listening.py) contain the puffin, feather support and eye transition. [current.py](current.py), [tide.py](tide.py) and [brine.py](brine.py) direct the waterline, rigid-body motion, spray and the breaker. [tern.py](tern.py) and [flight.py](flight.py) direct the bird and end mark. [tips.py](tips.py) follows three separate moving primary feathers to make the bristles of the last brush stroke.
* [score.py](score.py) stores three music arrangements relative to the 168 BPM recording. The film uses the arrangement named `turn`. [take.py](take.py) contains the foley source map, treatments and audible landmarks. [mix.py](mix.py) builds the 48 kHz stereo program, accounts for 800 samples per frame, and measures the finished AAC against the edited isolated takes. A timing match concerns the recorded transient. The aesthetic placement is still an editorial decision.
* [export.py](export.py) encodes closed, independently decodable chapters in a pipe. [inspect_master.py](inspect_master.py) validates packet timing, H.264 and MP4 color tags, seeks, hold, poster and mix. The numbered review sheets and changes.csv help locate small actions, large visual changes and deliberate pauses. Each row on a print sheet compares the source crop, the same decoded region and the absolute luma difference amplified sixfold.

The build uses the existing 64-bit Windows environment with Python 3.13, NumPy 2.5.5, skia-python 144.1, OpenCV headless 5.1.0, Pillow 13, SciPy 1.18.1, soundfile 0.14, pyloudnorm 0.2, fontTools 4.69.1, uharfbuzz 0.57 and FFmpeg 8.0.1. It also reads the shared `projects/guard.py`, queue launcher and Cinetic Studio lettering, stage and review scripts. Local assets used for the picture and sound are the Figtree variable font, its license, `src/last.mp3` and the sound sources mapped in [take.py](take.py).
