# AirPods Pro 3 · After Hours

A tap quiets the street. The music takes over.

[Film](https://raw.githubusercontent.com/Leonxlnx/cinetic-films/main/AirPods-Pro-3.mp4) · [Production](build.py) · [Picture](cut.py) · [Sound](mix.py) · [Timeline](../../catalog/cues/airpods.json) · [Credits](credits.md) · [All films](../../README.md)

2,646 frames at 60 fps · 24 cues · Autofahren · Mauro Urbina

## Production notes

These notes describe the original workstation. Paths to raw media, proofs and generated outputs refer to local files. See [the build guide](../../BUILD.md) for what the source checkout includes.

A 44.1-second independent product film built on 86 beats of Mauro Urbina’s **Autofahren**. A listener switches from Transparency to Noise Cancellation. The street vanishes. The camera travels through a single opening in the ear-tip weave, where the original road and buildings take on the rhythm of the score.

The program runs at **60 fps** from frame 0 through 2645. The program clock is 48 kHz stereo. A frame spans exactly 800 audio samples. The production canvas is 1920 × 1080 with square pixels, BT.709 and an H.264 picture. `credits.md` identifies the public product assets, listening-mode reference, score, sound effects and usage terms. `cues.json` contains the exact trims and sync points.

## Edit map

| Screen time | Beat range | Choreography | Entry points |
| --- | --- | --- | --- |
| 0.00–2.05 | 0–4 | A moving reflection of the traffic reveals the outer microphone | `cut.py`, `pod.frag`, `avenue.frag` |
| 2.05–7.18 | 4–14 | Rush hour. The stem aligns with the volume capsule | `city.py`, `boulevard.py`, `register.py` |
| 7.18–11.28 | 14–22 | Transparency to Noise Cancellation. Contact at frame 615 | `phone.py`, `phone.frag` |
| 11.28–16.41 | 22–32 | The listening-mode arc becomes the silicone rim. The city goes quiet | `cut.py`, `bokeh.frag` |
| 16.41–21.54 | 32–42 | A probe passes through the woven sound port. The city turns into the stereo mix | `weave.py`, `scorestage.py`, `spectrum.py` |
| 21.54–28.72 | 42–56 | A concentric pressure wave changes the street into a reflecting surface | `tide.glsl`, `wet.glsl`, `reservoir.py` |
| 28.72–36.92 | 56–72 | A refracting sheet parts into threads, then circles the charging case | `scoreglass.py`, `membrane.glsl`, `filament.vert` |
| 36.92–44.10 | 72–86 | One reflection finds the case. Two magnetic seats, a hinge closure and the end mark | `reflection.py`, `cut.py`, `contact.py`, `typeplate.py` |

Camera distances are in centimeters. `cut.py` uses musical beats and a 117 BPM clock. A screen time in seconds is `beat × 60 / 117`. The white silhouette on the right earbud matches the end of the white volume control by projection. The next match uses the center and radius of the listening-mode icon. The music controls the illumination and the geometry via `levels.npy` and `bands.npy`.

At frame 2216 a narrow caustic leaves the wire and catches the case bevel. The light is placed by reflecting the camera ray about the measured product normal at ten points on its path. This keeps the illuminated patch attached to the rotating shell. The film cuts instantly between the two views. The approved master is SHA-256 `a633f1a5de9d6c1212550d9b7ad7dc468d22a14479c3ed0495c5750446b97598`.

## Working layout

The approved files are `final.mp4`, `poster.jpg`, `After-Hours-Editable.zip`, `cues.json` and `credits.md`. The online sources remain private. The editable archive uses a local resolver and contains its own instructions. See `audit-final/release.json` for hashes and timing. Version B retains eleven of A’s verified shots. Its two new video intervals cover frames 1992–2370. For a full rebuild with no earlier checkpoints, omit the `--previous` and `--range` arguments below and choose a fresh name.

Run the following examples from the root of the local workspace. The shared helpers are `projects/guard.py`, `projects/queue_run.py`, `projects/limit.py` and `projects/ink.py`. The queue allows one production render at a time and monitors CPU and memory. The Python package versions used for the build are in `requirements.txt`. A standalone OpenGL 4.3 context and FFmpeg with libx264 and ffprobe must be available.

- The original shared art and fonts live under `projects/assets`. The four type and mark filenames are `Book.ttf`, `Text.ttf`, `Semibold.ttf` and `apple-white.svg`. Their SHA-256 values are in `artwork.json`.
- Private inputs for this film live under `projects/airpods/source`. The source finder supports both that folder and the shared asset library. Original local sound references can also be resolved in `film/sound`.
- `retrieve.py --offline` checks all 24 original files against `artwork.json` and `sources.json` without any network requests. The private stock files are separate from the editable code. Use only locally licensed recordings. See `credits.md` for the terms and limitations.
- The script sources and GLSL programs are the editable project. All materials, focus distances, light trajectories, transformations, timing, copy, typography, score and mixing decisions can be changed directly. `progress.md` records the comparative tests.

## Input preparation

Skip preparation on the original project drive while the local files and caches are present. When rebuilding from source, prepare the shared fonts and mark first. Keep the four local type and mark files together in one of the two asset folders.

```powershell
$python = ".venv/Scripts/python.exe"
$film = "projects/airpods"
$queue = "projects/queue_run.py"
& $python "$film/retrieve.py" --offline
& $python $queue airpods -- $python "$film/prepare.py"
& $python $queue airpods -- $python "$film/bake.py"
& $python $queue airpods -- $python "$film/presence.py" --out presence-b.npz --pitch .047 --rays 192 --res 1024
& $python $queue airpods -- $python "$film/mix.py"
```

`prepare.py` converts the USDZ into four groups of triangles, preserving material IDs, UVs and vertex normals. `split_edges.py` joins equivalent positions across hard shading boundaries as the model loads. `bake.py` produces the static directional visibility. `presence.py` creates the directional occlusion volumes that receive moving shadows. `mix.py` produces the 24-bit pre-encode mix, the 60 Hz music envelopes, the stereo spectrum, source receipts and a cue list. The visual drivers are measured from the isolated music. Running `spectrum.py` as a command produces a separate diagnostic for the entire soundtrack.

## Render and review

The approved motion proof is `projects/airpods/draft-d.mp4`. Its complete picture edit, sound and the revised charge light defined the first native version. The 1080p job is resumable. These commands continue in the same PowerShell session as the input examples.

```powershell
& $python $queue airpods -- $python "$film/render.py" --width 960 --samples 4 --board review.jpg
& $python $queue airpods -- $python "$film/build.py" --name revision --width 1280 --samples 4 --temporal 5 --crf 14 --seconds 1150
& $python $queue airpods -- $python "$film/master.py" --name master-b --previous master-a --range 2192 2237 --seconds 265 --reason "Follow the lower light through the case reveal"
& $python $queue airpods -- $python "$film/audit.py" "$film/master-b.mp4" --web --strict-cadence --size 1920x1080 --fps 60 --minimum 40 --max-peak -1 --auto --html --radius 5 --width 288 --cues "$film/cues.json" --out "$film/audit-master-b"
& $python $queue airpods -- $python "$film/joints.py" --name master-b --proof audit-master-b
& $python $queue airpods -- $python "$film/cover.py" --choose G --width 2560
```

The same review, the cover and any remaining production checkpoints can be grouped in bounded slots using `& $python $queue airpods -- $python "$film/screen.py" --name master-b --seconds 1280`. `screen.py` checks the movie and witness hashes before skipping a completed review step. It writes the timing log to `audit-master-b/screen.json`.

If `master.py` prints *Ready to resume*, submit the same command again. Each queue slot lasts up to 21 minutes in this example. The movie is assembled once every requested frame is accounted for. The camera always evaluates absolute time. `masterplan.py` sets the 13 production intervals, checks their hashes and verifies stream timing. The production version uses four spatial samples per pixel and adaptive shutter integration with a nominal limit of seven times per frame. The fast selector push receives up to 40 exposures. The light accumulates in linear HDR before the bloom and display transform. The hand-set copy follows at the central exposure.

Each completed checkpoint is video only. The mux copies the H.264 picture without recompression and encodes the 48 kHz stereo mix once. `parts/master-b/state.json` records source hashes, actual intervals, filenames, picture, audio and final file identity. `joints.py` compares the displayed master with new full-size renders of the same absolute frames on both sides of each join. It also checks the first and last six frames and selected product details.

### Rebuild one shot

After editing, choose a new version name. The following example rebuilds the magnetic capture interval after a local change. The start frame is included. The stop frame is excluded. Requests expand to the full shots they touch, and multiple `--range` arguments may be used. Specify all affected shots when editing shared code. If geometry, bakes, title assets, timing, music or the final mix change, start a fresh version without `--previous`.

```powershell
& $python $queue airpods -- $python "$film/master.py" --name pickup-example --previous master-b --range 2325 2344 --reason "Inspect the two case contacts" --seconds 1260
```

The example keeps the earlier movie and references its unaffected chunks by filename and hash. Its new receipt identifies the source version, requested interval, actual coverage and changed code. The optional `recovery.py` test uses short local proofs to rehearse joining uneven checkpoint lengths.

### Picture and sound evidence

```powershell
& $python $queue airpods -- $python "$film/soundmap.py" --name master-b --proof audit-master-b
& $python $queue airpods -- $python "$film/audit_mix.py" --name master-b --proof audit-master-b
& $python $queue airpods -- $python "$film/cue_controls.py" --name master-b --proof audit-master-b
```

`soundmap.py` compares the complete compressed and uncompressed mixes at 18 events. `audit_mix.py` recovers the 24 individual recorded edits, filters, pans, fades and common limiter gain in memory. A normalized two-channel correlation searches ±120 ms in the decoded mix. The strongest candidate must beat every peak more than 4 ms away. A strong match needs a correlation of at least 0.08, a margin of 0.025 and a peak five robust deviations above the median. A weak call needs 0.04, 0.01 and three deviations respectively. Ambiguous events have a null delay in `source-matches.json`. These are alignment checks. They do not predict how clearly a listener will hear a sound.

`cue_controls.py` tests the same estimator against an imposed 37.5 ms delay and a second passage where the recording is absent. `seat-test.json` compares the two case contacts to the rest of the mix at full bandwidth and in a simplified phone band. The 215 Hz–7.2 kHz filter is a playback check, without calibration to any particular speaker. The A/B recording lowers both versions by 16 dB.

`cover.py --batch 2` compares the cover options. G uses the actual scene at frame 1814 with a new off-axis lens projection and the existing Apple signature. `cover.py --choose G --width 2560` renders the landscape cover in 3D and saves it at 1920 × 1080 to `art/cover-G.jpg`. The unmodified film frame at 30.233 seconds also works as a playlist still.

For close review, `motion_sheet.py` makes consecutive frame strips, `bounds.py` checks projected clearances, `microscope.py` saves 1080p probes, and `shimmer.py` plots native temporal slices through the highest-contrast features. `cavity.py` checks the charging trajectory against the mesh, and `sightline.py` traces selected pixels of the closing seam. The `audit.py` wrapper uses the workspace Cinetic Studio review script.

The comparison scripts in the original working folder expect the earlier study files. The production renderer has no dependency on those studies. The snapshot in each `parts/<name>/source.zip` contains the local code, shaders, input receipts and cue list. Use it under the same `projects/airpods` folder structure with the shared helpers, originals and caches described above.
