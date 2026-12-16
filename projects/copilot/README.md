# GitHub Copilot · Two Sides

Change six folds to twelve. Copilot suggests a matching edit in a working drawing program.

[Film](https://raw.githubusercontent.com/Leonxlnx/cinetic-films/main/GitHub-Copilot.mp4) · [Production](master.py) · [Picture](film.py) · [Sound](score.py) · [Timeline](../../catalog/cues/copilot.json) · [Credits](credits.md) · [All films](../../README.md)

2,616 frames at 60 fps · 167 cues · Wallpaper · Kevin MacLeod

## Production notes

These notes describe the original workstation. Paths to raw media, proofs and generated outputs refer to local files. See [the build guide](../../BUILD.md) for what the source checkout includes.

A 43.6-second motion study of **GitHub Copilot next edit suggestions in Visual Studio Code**.

Change the six in `top = fan(6)` to twelve and only the green half of the print changes. In this example Copilot suggests the same edit to the violet half on line 23. The first Tab takes the editor to the suggested change. The second accepts it. The two numbers in the accepted edit fold into the print.

## The working program

[The drawing kit](extras/README.md) contains the actual Python source and three self-contained animated SVGs. Open before (`extras/before.svg`), between (`extras/between.svg`) or after (`extras/after.svg`) in a browser. The source runs with the standard library alone.

The workbench is an animated reconstruction using the selected VS Code Codicons, a proportional Mona Sans editor face and an original file. The menu and Tab actions illustrate one possible live suggestion. Enlarged keycaps, raised swatches, rolling letters and the three-dimensional paper are the film’s illustration. The script itself makes a flat animated SVG.

| Frames, inclusive | Action | Drawing and motion |
| --- | --- | --- |
| 0–248 | Follow the embossed Tab, then open a line of Python | `overture.py`, `scoreline.vert` |
| 249–438 | Select the 6 on line 7 and type 1, then 2 | `entry.py`, `editor.py` |
| 439–770 | Split the green strips and fold the print into the gutter arrow | `divide.py`, `direction.glsl` |
| 771–1006 | Hover, read the suggestion, press Tab | `hint.py`, `key.frag` |
| 1007–1317 | Travel down the file through eight hexadecimal colors | `traverse.py`, `traverse.vert` |
| 1318–1548 | Inspect the proposal and press Tab again | `register.py`, `stage.py` |
| 1549–1636 | See the actual accepted 12 turn into the first crease | `transfer.py`, `diecut.py`, `cast.vert` |
| 1637–1973 | Open twelve violet folds under twelve green ones | `register.py`, `press.vert` |
| 1974–2615 | Show the SVG, turn the paper over and let the creases relax | `signet.py`, `endfold.glsl`, `hold.glsl` |

Frame 2047 matches the open pose four seconds into after.svg (`extras/after.svg`). The SVG outlines are rounded to three decimal places and carry a 0.58-unit stroke to reduce browser hairlines. The camera draws faces with antialiasing and uses those same cubic controls and gradients. The poster uses the artwork from frame 2047 on graphite.

## Picture and sound

`final.mp4` is the local presentation master. It contains 2,616 progressive 1920 × 1080 frames at 60/1, square pixels, limited Rec.709 H.264 in 4:2:0 and stereo AAC at 48 kHz. There are 2,092,800 presentation samples per channel. Frames are zero-based, with 800 audio samples per frame.

[Credits and sources](credits.md) identify all recordings, lettering, icons and product references. Include the attribution with any screening. The score starts 165.16 seconds into Kevin MacLeod’s “Wallpaper” and continues at the original rate. The [cue sheet](cues.json) records the music and 166 effects. The effects include keyboard recordings, pages, a folded map and interface sounds. `needle.py` and `pin.py` place their attacks against the camera. `score.py` applies source edits, bandwidth and speed changes, stereo placement, levels and a shared limiter.

`film.py` keeps every shot on a single clock. At native quality the camera integrates a 3840 × 2160 linear-light image. It samples faster intervals more densely without moving any contact. The most rapid opening uses 88 temporal samples per picture. The compact screening and final print share their program, timing and monitor. Finishing corrected the hover and Tab alignment, held line 23 in frame, carried both digits into the first rib and kept the paper tips in frame on the turns.

## Editable copy

Use the directory above `projects/` in an extracted copy. The archive contains the Python and shader source, original drawing kit, manifests, attribution and numerical verification. The movie, raw recordings, fonts and product assets stay separate. [Source receipts](source-inputs.json) name the 55 original files, with exact locations relative to `projects/`, lengths and SHA-256 digests. Restore those files locally. The film tools make no network calls. The drawing kit can be used without restoring media.

Production used Windows x64, Python 3.13, the [listed packages](requirements.txt), OpenGL 4.3, FFmpeg and ffprobe 8.0.1 with libx264. To run the kit, verify the media, prepare the score and inspect one native frame, use the commands below.

```powershell
python verify_delivery.py
python projects/copilot/extras/pleat.py
python -m pip install -r projects/copilot/requirements.txt
python projects/copilot/prepare.py --check
python projects/copilot/prepare.py
python projects/copilot/still.py 2047 --width 1920
```

Preparation checks source hashes, builds seven local font instances and regenerates `monitor.wav`. If an intentional audio edit changes `monitor-cues.json`, compare it with `cues.json` before updating the approved cue list. The still is written to `projects/copilot/frames/`.

```powershell
python projects/copilot/master.py --name print-a --seconds 725
python projects/copilot/audit_picture.py --film print-a --version print-a --out audit-print --check sound picture
python projects/copilot/covers.py --folder audit-print --select b
```

A time-limited render can stop at a verified checkpoint. Repeat the same master command until assembly finishes. Every run checks the code, source files, generated audio, font instances, settings, cue list and schedule against `parts/print-a/state.json`. Use a new name after an edit. A code-only pickup with unchanged inputs, settings and timeline can reuse unaffected chapters from a complete version. For example, to replace the chapter containing the second Tab, use the half-open interval below.

```powershell
python projects/copilot/master.py --name print-b --previous print-a --range 1318 1549 --reason "Adjust review framing" --seconds 725
```

The optional studio review adds `review` to `--check` and takes `--script PATH_TO_REVIEW_PY`. The external review tool and the earlier internal screening used by the optional `continuity` check stay in the production workspace. On the shared production computer, substantial jobs use the studio’s serial queue. Exact raster hashes can vary across graphics drivers and library versions. Rebuild and compare within the same environment.

## Checks

The release report (`audit-b/release.json`) records the master and poster hashes, container layout and measurements. The movie runs 43.600 seconds from zero. The decoded stereo mix measures −14.5 LUFS integrated and −2.0 dBTP. The video and audio presentation clocks agree to the sample. All 224 stored camera frames matched independent renders, including both sides of 16 joins.

The small-player check (`audit-b/view/measurements.json`) tracks lettering, control spacing and the moving print. The count was clear at each of the 24 main row and viewport combinations tested at 320 and 390 px. Three of the twelve additional readings on angled turns merged adjacent slats. Frame 2047, the open pose, has 99.01 percent silhouette overlap with the actual SVG.

- Camera verification (`audit-b/camera-checks.json`) compares new renders at the original times with raw hashes saved during exposure. It checks the first and last picture, both sides of each join, every half second and selected motion and type details. Native samples (`audit-b/native/edges.json`) describe compression at the fastest edges. Shutter samples (`audit-b/native/sample.json`) compare four 408 × 243 pixel crops against dense reference exposures at exactly the same times.
- Small-player lettering (`audit-b/readback/reading.json`) compares decoded samples against the actual projected outlines at 320, 360 and 390 pixels. Palette (`audit-b/readback/palette.json`) follows the raised lines through their curved mesh. Sections (`audit-b/readback/sections.json`) count visible paper strips at several brightness thresholds. Foreshortening during movement can narrow a gap below a pixel.
- Physical contacts (`audit-b/contacts.json`) compare 28 actions with their authored sound pins. The editor responds one frame after full travel on each key. The center crease is listed separately. Its timing target is frame 2477.4 and the sound lands 11.67 ms earlier. Both round to frame 2477.
- Source matches (`audit-b/source-matches.json`) and full timing details (`audit-b/source-correlation.json`) compare the processed recordings with the decoded stereo track. Each comparison searches up to 120 ms before and after the planned position. Weak matches require caution. Ambiguous cues carry a null delay. Mono checks (`audit-b/phone-contact.json`) measure the complete mix at 17 contacts separately.
- The direct search gives 82 matches, 47 weak results and 38 ambiguous results. Repeated clicks can match a nearby hit. All 21 offsets greater than 4 ms were present before AAC within 0.25 ms. A separate comparison (`audit-b/isolated-cues.json`) uses the known edits to subtract the other 166 sources. It finds 152 clear matches within 1 ms, 7 weak results and 8 ambiguous results. This second test depends on the original mix. The direct observations stay unchanged. Both main keypress recordings have a direct delay of 0 ms.
- `edition.py` runs all three exact versions of the working program and checks the resulting SVGs. `print_geometry.py` tests the rounded cubic controls throughout the animation. `print_match.py` compares the open pose to the camera.
