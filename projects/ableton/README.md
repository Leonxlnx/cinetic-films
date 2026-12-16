# Ableton Live 13 · One Hit

A seven-step rhythm meets a sixteen-step loop in a preview of Live 13’s Step Sequencer.

[Film](https://raw.githubusercontent.com/Leonxlnx/cinetic-films/main/Ableton-Live-13.mp4) · [Production](master.py) · [Picture](cinema.py) · [Sound](mix.py) · [Timeline](../../catalog/cues/ableton.json) · [Credits](credits.md) · [All films](../../README.md)

2,927 frames at 60 fps · 373 cues · Dub Techno Groove · Alejandro Magaña

## Production notes

These notes describe the original workstation. Paths to raw media, proofs and generated outputs refer to local files. See [the build guide](../../BUILD.md) for what the source checkout includes.

A 123 BPM concept film for the Step Sequencer previewed in Ableton Live 13. One kick grows into a pattern. Shorten the side stick to seven steps, soften a snare, then divide the second snare into a four-stroke roll. Mechanical keys play the pattern before the vibrating grains settle into the Ableton mark.

The 100-beat timeline occupies 2,927 frames at 60 fps, or 48.783 seconds. The film interprets the beta interface. The drum machine, animation and programmed pattern are original. See the [credits](credits.md) for recording, interface and license details.

## Requirements

Run these commands from the workspace root in PowerShell. Use Python with an OpenGL 4.3 driver, FFmpeg and ffprobe on PATH. The shared projects directory supplies guard.py, queue_run.py, limit.py, ink.py and the Inter instances Text.ttf and Semibold.ttf in assets. Python needs NumPy, OpenCV, SciPy, SoundFile, Skia, ModernGL, uharfbuzz, fontTools, Beautiful Soup, requests, Pillow and psutil.

## Rebuild the picture

All paths in these commands start at the workspace root. Material paths in the source files start at projects/ableton. The film needs the Jost instances, two shared Inter files and the original SVG mark. The optional official editor stills in refs are visual references. The picture code builds the interface from measured shapes and text.

~~~powershell
.venv/Scripts/python.exe projects/ableton/acquire.py --picture-only
.venv/Scripts/python.exe projects/ableton/pattern.py
.venv/Scripts/python.exe projects/ableton/master.py --list
~~~

For a quick frame proof, give quarter-note positions after `-b`. This writes PNGs to frames.

~~~powershell
.venv/Scripts/python.exe projects/queue_run.py ableton -- .venv/Scripts/python.exe projects/ableton/render.py -w 960 -n 1 -b 3.2 17.39 34.18 77.3 91.8
~~~

The master uses ten silent picture pieces followed by one continuous audio encode. The [picture map](PRODUCTION.md) identifies the changed ranges and how to rebuild them.

~~~powershell
foreach ($piece in 1..10) {
    .venv/Scripts/python.exe projects/queue_run.py ableton -- .venv/Scripts/python.exe projects/ableton/master.py --part $piece
    if ($LASTEXITCODE -ne 0) { throw "Failed on picture piece $piece" }
}
~~~

### Use an existing local score

Use a cleared 48 kHz stereo WAV with at least 2,341,600 sample frames. In this example the file is projects/ableton/cache/local.wav. The mux uses the first 48.783 seconds and leaves the input intact. This path works with no separate sound assets. Choose a new output name to preserve an earlier export.

~~~powershell
.venv/Scripts/python.exe projects/queue_run.py ableton -- .venv/Scripts/python.exe projects/ableton/master.py --assemble --local-score cache/local.wav --output cache/local-cut.mp4
.venv/Scripts/python.exe projects/queue_run.py ableton -- .venv/Scripts/python.exe projects/ableton/poster.py --movie cache/local-cut.mp4 --out cache/local-cover.jpg
~~~

The separate receipt is cache/master/local-cut.mux.json. It binds the picture and WAV checksums without assigning the original cues to the new audio.

### Recreate this workstation's mix

The original recording and effects stay local. This option requires the exact cleared working inputs. The preparation step checks their SHA-256 values against materials.json. A changed recording requires review before its receipt is updated. The remaining steps recreate the 24-bit mix, timed cues and the scored film. The mix reads the original rehearsal events from clockwork.py.

~~~powershell
.venv/Scripts/python.exe projects/ableton/acquire.py
.venv/Scripts/python.exe projects/queue_run.py ableton -- .venv/Scripts/python.exe projects/ableton/mix.py
.venv/Scripts/python.exe projects/ableton/timings.py
.venv/Scripts/python.exe projects/queue_run.py ableton -- .venv/Scripts/python.exe projects/ableton/master.py --assemble --output cache/review.mp4
~~~

On a shared workstation, short pieces can share one queue ticket. This example takes pieces 1, 4 and 7 in order, and stops at a boundary if the next piece is likely to exceed a 22-minute active budget. Repeat the command to continue.

~~~powershell
.venv/Scripts/python.exe projects/queue_run.py ableton -- .venv/Scripts/python.exe projects/ableton/batch.py 1 4 7
~~~

### Recovery

Run `master.py --list` again after an interruption. Repeating the loop reuses verified pieces. A pending file without a receipt is rendered again. After changing picture code, use a fresh `--version` name on every call or pass `--force` when rendering each stale piece. A different shader leaves the four editor-only pieces reusable. After editing the pattern or music, repeat pattern.py, mix.py and timings.py. Assembly checks the score and clock hashes.

With the local working inputs present, the recovery test makes a temporary project under cache. It rebuilds the score, MIDI, fonts and cues, simulates interrupted and damaged media, compares decoded frames across a seven-piece miniature mux and exercises the separate-score route.

~~~powershell
.venv/Scripts/python.exe projects/queue_run.py ableton -- .venv/Scripts/python.exe projects/ableton/tests/rebuild.py
~~~

## Verify

The mux checks progressive H.264, 1920 × 1080 square pixels, 60/1 cadence, limited-range 4:2:0 Rec. 709, stereo 48 kHz AAC, zero stream start times and the timestamp of every video sample. It writes receipts under cache/master. The commands below check the released film in the local workstation folder. The audio checks require the matching cue sheet and local input sounds. The audit uses the shared cinetic-studio review tool at the workspace root.

~~~powershell
.venv/Scripts/python.exe projects/queue_run.py ableton -- .venv/Scripts/python.exe projects/ableton/tests/audit.py final.mp4 final
.venv/Scripts/python.exe projects/queue_run.py ableton -- .venv/Scripts/python.exe projects/ableton/tests/reader.py --tag final
.venv/Scripts/python.exe projects/queue_run.py ableton -- .venv/Scripts/python.exe projects/ableton/tests/scrub.py
.venv/Scripts/python.exe projects/queue_run.py ableton -- .venv/Scripts/python.exe projects/ableton/tests/dynamics.py
.venv/Scripts/python.exe projects/queue_run.py ableton -- .venv/Scripts/python.exe projects/ableton/tests/cycle.py --movie final.mp4 --tag final
.venv/Scripts/python.exe projects/ableton/tests/letterpress.py
.venv/Scripts/python.exe projects/ableton/tests/registration.py
.venv/Scripts/python.exe projects/queue_run.py ableton -- .venv/Scripts/python.exe projects/ableton/tests/seams.py
~~~

The most sensitive wipe is at frames 1388–1393. Repeat stays still while amber passes underneath. The renderer exposes the moving key first, reads a vertical scan at the centre, then draws the word once in two inks divided at the measured brightness change. This preserves edge contrast through the shutter. The reader checks the compressed result and writes crops under frames. The letterpress study compares the technique with a uniform exposure, a shorter exposure and a fixed mask. Its native comparison is frames/meter-focus.png.

The decoded audio test locates each source attack within a 14 ms search on both sides of its written sample. Positive delay means the attack arrived late. For uncertain or competing matches it leaves the player delay empty. The raw correlation peaks, sample offsets and competitor margins remain in cache/decoded-final.json. The smaller player list is cache/matches-final.json.

## Edit

| Source | What it controls |
| --- | --- |
| clockwork.py, sync.py | Tempo, per-row note data, velocities, repeats, action timing and measured backing accents |
| pattern.py, One-hit.mid | Four-bar Standard MIDI file of the programmed rhythm |
| sequencer.py, editor.py, rhythms.py, repetitions.py | Vector interface, type choreography, camera paths and pointer targets |
| geometry.py, instrument.py, switches.py, take.py | Solid models and press mechanics for the linear grid |
| iron.py, resonator.py | Four sprung keys and the concentric seven- and sixteen-step lanes |
| cinema.py, source/ | OpenGL studio, shadow maps, skin displacement, grain trajectories and lens |
| finale.py, carrier.py, identity.py, resolve.py, typekit.py | Cymatics, lens tracking, opening title, brand registration and lockup |
| cut.py, render.py, master.py | Shot boundaries, shutter samples, encoding, checks and assembly |
| mix.py, chorus.py, cues.json | Per-hit gain, sources, pan, trim, room and event schedule |
| timings.py, contacts.json | Musical and editorial markers with zero-based frame numbers |
| materials.json, reference.json | Local recording metadata, type and interface references, verified input hashes |
| poster.py, proof.py | A decoded full-size poster and contact sheets |

The MIDI file maps closed hat to 42, side stick to 37, snare to 38 and kick to 36. Load it in a Drum Rack at 123 BPM. The 16-beat loop resets the shorter seven-step row. Each event converts directly from its beat into audio sample and visual frame positions, independently of previous rounded events.

