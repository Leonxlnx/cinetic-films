# Picture map

All frame numbers are zero-based, inclusive at both ends. The master has 2,927 frames at 60 fps. The click, the position shown in the editor and each corresponding physical action share the beat schedule in clockwork.py.

| Piece | Frames | Material | Finishing pass |
| --- | --- | --- | --- |
| 1 | 0–119 | Mallet and opening identity | The felt compresses against the moving head. A shorter shutter keeps the first lift of grains readable. |
| 2 | 120–419 | Step Sequencer, Kick, Stick and Hat | The clip chooser flips both inks on its actual click frame. The first active row stays attached to the pointer while the lens moves. |
| 3 | 420–701 | Hat, Steps and 7 against 16 | Three whole row names hold while the value falls. The 7 leaves the teal field at its own coordinates. |
| 4 | 702–1055 | The grid, now a physical instrument | The editor supplies the projected silhouette and color for each key. The short row has just seven keys. |
| 5 | 1056–1259 | Snare and Velocity | The top of the selected fill follows the pointer down. The softer recorded stroke plays back after release. |
| 6 | 1260–1520 | Repeat and subdivisions | Fast pans use samples based on projected travel. The stationary word changes ink at the exposed amber edge. |
| 7 | 1521–1991 | Four sprung keys and the two rings | The first frame of the keys inherits the four rectangles. Four 30.49 ms subdivisions trigger four separate returns. |
| 8 | 1992–2282 | 7, 16, return to the drum | Two simultaneous cycles lead back to the drum. The beater follows the recorded groove, including anticipated hits. |
| 9 | 2283–2576 | Powder, lobes and ridges | A short exposure and a focus pull distinguish close grains from the wider cymatic field. |
| 10 | 2577–2926 | Last flight and mark | The lens follows a pair of grain positions before lifting to reveal the symbol. One gate aligns the drum and the printed mark. |

## The four-bar performance

The editor begins with four empty rows. The side stick shortens from 16 to 7, and the first snare drops from velocity 111 to 46. Repeat divides the second snare into four equal attacks. The following table describes the finished example in One-hit.mid. Steps start at one.

| Voice | Length | Steps | MIDI note | Velocity | Attacks in four bars |
| --- | --- | --- | --- | --- | --- |
| Closed hat | 16 | 3, 7, 11, 15 | 42 | 99 | 16 |
| Side stick | 7 | 1, 4 | 37 | 103 | 19 |
| Snare | 16 | 5, 13 | 38 | 46, 111 | 20 |
| Kick | 16 | 1, 5, 9, 12 | 36 | 112 | 16 |

At 123 BPM, one sixteenth lasts 121.951 ms. The repeated snare has four attacks 30.488 ms apart at step 13 of every bar. The shorter stick row runs across the bar lines until the four-bar clip resets. Its first step sounds ten times, its fourth step nine times.

The opening sound comes from a recorded kick, low tom and loose hat. The kit enters one voice at a time. As the backing recording comes forward, the kick gives way at beat 24 and the hat at beat 36. The programmed snare then takes the foreground. All four voices return together at beats 56–72. The two mechanical rings and the 7 and 16 graphics show the side stick and kick. The soft felt on the central drum follows the backing groove, including the early second kick in alternate bars.

Three listening tests covered frames 1521–2222. The first kept the original balance. The second restored the full kit under a small dip in backing level. The third, marked C in chorus.py, brings the kit closer and makes more room for the four rolls. Matched integrated levels after AAC were −14.49, −14.50 and −14.51 LUFS. The third treatment preserved the melody while making the taught pattern easier to follow in quiet mono. The surrounding transition occupies frames 1623–2107. The source recording runs continuously under the fader changes.

The four-bar MIDI occupies 15,360 ticks at 960 ticks per quarter. tests/cycle.py independently reads those starts and compares them with the origin and speed of each recorded attack. The decoded AAC check records how many of those placements remain individually identifiable. A quiet note masked by a louder one can be present without producing a conclusive measurement.

## Rebuild a range

From the workspace root, choose the smallest set of pieces that spans your change. For example, to replace the snare treatment across pieces 5 and 6, run the following in PowerShell.

~~~powershell
foreach ($piece in 5,6) {
    .venv/Scripts/python.exe projects/queue_run.py ableton -- .venv/Scripts/python.exe projects/ableton/master.py --part $piece --force
    if ($LASTEXITCODE -ne 0) { throw "Failed on picture piece $piece" }
}
.venv/Scripts/python.exe projects/ableton/master.py --list
~~~

Each receipt in cache/master records the frame range, render settings, source signature, elapsed seconds and picture checksum. A shared change can invalidate additional pieces. The list identifies those for a new render. The shader files enter every 3D piece signature. Pieces 2, 3, 5 and 6 use the same CPU drawing surface without allocating the physical stage. The verification test in tests/equivalence.py checks those pixels against the full compositor.

If a change affects the event list or the audio, regenerate the MIDI file, mix and contacts as described in [README.md](README.md). The last macro sound is 25 very short metal contacts between beats 89.012 and 90.605. All of them finish before the final horn at beat 92.

## Review a candidate

To keep an earlier master intact while editing, choose a fresh local name at assembly. The commands below assume complete verified picture pieces.

~~~powershell
.venv/Scripts/python.exe projects/queue_run.py ableton -- .venv/Scripts/python.exe projects/ableton/master.py --assemble --output cache/candidate.mp4
.venv/Scripts/python.exe projects/queue_run.py ableton -- .venv/Scripts/python.exe projects/ableton/tests/audit.py cache/candidate.mp4 candidate
.venv/Scripts/python.exe projects/queue_run.py ableton -- .venv/Scripts/python.exe projects/ableton/tests/seams.py cache/candidate.mp4 --tag candidate
~~~

The seam test checks five decoded frames around every piece boundary against the original renderer at the same absolute times. It adds full-size crops of the contact frame, moving labels, springs, grains and end title. Its before-and-after values compare luma on the original and the Rec. 709 decode. The geometric test checks cap corners, logo registration and felt contact independently of antialiasing and compression.

