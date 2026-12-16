# Linear · Three Reports

Three blank PDFs point to the same bug. Follow one fix all the way back to three customers.

[Film](https://raw.githubusercontent.com/Leonxlnx/cinetic-films/main/Linear-Three-Reports.mp4) · [Production](src/release.py) · [Picture](src/render.py) · [Sound](src/score.py) · [Timeline](../../catalog/cues/cycles.json) · [Credits](credits.md) · [All films](../../README.md)

2,700 frames at 60 fps · 23 cues · Ae/Synch.v6 · techtheist

## Production notes

These notes describe the original workstation. Paths to raw media, proofs and generated outputs refer to local files. See [the build guide](../../BUILD.md) for what the source checkout includes.

An independent 45-second concept ad. Three customers report a blank PDF export. One issue carries their requests through the engineering work. When that issue is resolved, support can find the conversations again and answer all three people.

The team, examples, activity and screens are fictional. [Credits](credits.md) documents the product behavior, required account settings and source licenses. The public attribution is in `public.txt` and the film's MP4 comment.

## Picture and score

The editorial line in [edit.json](edit.json) is the copy the viewer reads. Frame counts start at zero. Each reading interval begins at `readable` and ends before `read_until`. Customer reports, identifiers and interface text stay separate from the ad copy.

| Time | Picture | Music |
| --- | --- | --- |
| 0–4.30 s | Three reports align on the word blank. Same shares its final e with once. | Each customer has a tuned glass attack. |
| 4.30–10.88 s | Two issue titles fold into the shared words *are blank*. The y in *likely* becomes the Y in *You choose*. The team confirms both suggested duplicates. | The bright pulse yields to a driving phrase. |
| 10.88–15.78 s | The selected original turns into One issue. Three requests settle into their original rows. | The turn has a longer page sound. The melody opens out at 12.90 s. |
| 15.78–22.08 s | The active cycle chart lifts the line of type. Its three terminals become an open pull request, then the L of Link. | One held tone resolves as the new letter seats. The phrase changes at 21.50 s. |
| 22.08–30.10 s | A valid closing phrase, a real Links row and a configurable merge rule lead to Done. | New layers enter at 25.80 s. Open and merged colors cross inside the type. |
| 30.10–36.08 s | Completion leads to an enabled conversation preference. The three customers appear inside reopen. | The brief musical break ends at 32.25 s. The three tuned marks return on a new chord. |
| 36.08–42.52 s | The reports return, one becomes everyone and support gives the good news. | Warm keys at 38.70 s. The answer lands with a mechanical accent. |
| 42.52–45 s | The official Linear wordmark settles as a single unit. | The last sound decays over the static signature. |

The score is an arrangement of “Ae/Synch.v6” by techtheist. Source tempo is 110 BPM. Constant 480/473 playback speed gives exactly 129 frames per bar. The stereo edit is cut to 2,160,000 samples per channel. All cue attacks are measured after the individual sound treatments.

## Local reconstruction

Run from the root of this workspace. The checked-in project structure includes the shared Cinetic lettering and review scripts. It uses the existing Windows Python 3.13 environment and FFmpeg 8 with libx264 and FFprobe on PATH. The visual dependencies are Skia Python, HarfBuzz, fontTools, NumPy, Pillow and OpenCV. The stereo program also uses SciPy. Resource monitoring uses psutil.

Retain the local source files, adjacent provenance records, downloaded official archive and font licenses. A normal rebuild needs no network. Unused music auditions and reference studies are unnecessary. `inspect` verifies the sources in use and rehearses the edit plan.

```powershell
.venv/Scripts/python.exe -B projects/cycles/src/release.py inspect
.venv/Scripts/python.exe -B projects/queue_run.py cycles -- .venv/Scripts/python.exe -B projects/cycles/src/release.py sound
.venv/Scripts/python.exe -B projects/queue_run.py cycles -- .venv/Scripts/python.exe -B projects/cycles/src/release.py review
.venv/Scripts/python.exe -B projects/queue_run.py cycles -- .venv/Scripts/python.exe -B projects/cycles/src/release.py master
```

The audio pass also prepares the one required relief texture. The 960 × 540 scored proof covers frames 1518–2450. It deliberately tests the automation, merge, quiet break, coordinated reopening and support answer together. The complete preview and native export both evaluate all 2700 frame times at 60 Hz. The preview and proof can reuse identical 960 px chapters. The native export uses separate 1920 × 1080 chapters, rendered directly from the geometry.

To audit an existing master and extract the poster again, use the same gated command with `verify`. An optional final integer overrides the poster frame. The final decode must succeed and every chapter's AVC configuration must agree before the final file is replaced.

## Editing the film

| Source | Responsibility |
| --- | --- |
| `src/ink.py`, `plates.py`, `product.py` | Font shaping, ink bounds, palettes, diagonal cuts, customer art and native controls |
| `src/opening.py`, `triage.py`, `merge.py` | Three reports, two decisions and the retained issue |
| `src/duet.py`, `choice.py` | Common wording in two reports, the return to Duplicate of and the y-to-Y transformation |
| `src/material.py`, `foil.py`, `illumination.py` | Surface normals from the real glyph path, relief and lighting |
| `src/chart.py`, `cycle.py`, `branch.py` | Fictional cycle data, graph mechanics and pull request |
| `src/link.py`, `rules.py`, `shards.py`, `commit.py` | Pull request description, status rule, letter surface and completion |
| `src/intercom.py`, `hinge.py`, `news.py`, `reply.py` | Reopened conversations, customer response and intact signature |
| `src/measure_motion.py`, `exposure.py` | Optical spacing, gesture speed and selected subframe integration |
| `src/music.py`, `foley.py`, `score.py` | Musical edit, recorded effects, mastering and direct timing measurements |
| `src/render.py`, `checkfilm.py`, `release.py` | Ordered render, color conversion, mux, review, evidence and rebuilding |

Edit picture geometry in native design pixels. The selected shutter windows integrate three nearby poses with more weight on the exact frame. The two abrupt ink changes and held states stay unblurred. Frame 2586 is the first settled signature frame.

Re-running an interrupted picture pass resumes from checksummed chapters with the current source fingerprint. Changes to `duet.py` and `choice.py` affect only the chapter spanning frames 261–650. Other visual sources affect the whole film. Changing the score or written attribution requires a new mux and audit. CPU drawing is bounded to two workers within one project ticket and no raw frame sequence is written.

## Editions

The selected cut includes the revision shown in [the private study](experiment/README.md). Only frames 342–495 change in the drawn artwork. The opening, selected issue, cycle, pull request, automation, support and closing artwork keep their first-edition timing. All 23 recorded cues retain their start frames. The first team confirmation occurs at frame 569 and the next at 650.

The complete first edition (`earlier/RESTORE.md`) includes its own master, source, written plan, proofs and hashes. The study and archived edition are private. The selected cut builds from `src` alone with the local production assets. Neither archive nor study is a runtime dependency.

## Local evidence

- `proof/contacts.mp4` is the scored proof. `proof/preview.mp4` is the full review cut.
- `output/master-verified.json` reports presentation and decode timing, color metadata, frame counts, settled bounds, audio and final file identity.
- `cues.json` records designed sound attacks. `matches.json` gives direct correlations against the final decoded stereo mix with the original 85 ms search. A match measures the designed sound, independent of the strongest music event nearby.
- `details.json` contains fifteen native gesture coordinates. The decoded art, reading and contact checks are in `proof/master-*.jpg` and `proof/master-detail.png`.
- `proof/master-move-duet-1.png` and `proof/master-move-decision-1.png` follow the new passage. `output/comparison.json` records art samples, compressed audio packet equality and chapter hashes for both editions.
- `output/sources.json` connects the locally used materials to the exact source records and checksums. `WORK.md` records the design process and time exclusions.

Keep `private`, `assets`, `frames`, `output`, `ref`, `proof`, `earlier` and `experiment` local. The public-facing assets are the finished film, its frame poster and the written credits. The music and sound sources must remain with their attribution and editing information.
