# Huekin · Save the Date

A date disappears into a beautiful pink. Keep it legible across a ticket, a sign and a site as the colour changes.

[Film](https://raw.githubusercontent.com/Leonxlnx/cinetic-films/main/Huekin-Save-the-Date.mp4) · [Production](build.py) · [Picture](picture.py) · [Sound](audio.py) · [Timeline](../../catalog/cues/huekin.json) · [Credits](credits.md) · [All films](../../README.md)

2,700 frames at 60 fps · 32 cues · Roller Fever · Loyalty Freak Music

## Production notes

These notes describe the original workstation. Paths to raw media, proofs and generated outputs refer to local files. See [the build guide](../../BUILD.md) for what the source checkout includes.

A designer changes the color of an arch on an invitation to Open Studios. The date nearly disappears into the pink. The choice of which color to keep determines how Huekin brings it back. The date ends up on the site, ticket and sign, then becomes the invitation itself.

This is an independent concept film about a fictional color editor. All controls, documents and event designs were created for the film. The simulated controls use the color engine in [palette.py](palette.py).

## Local build

Use PowerShell from the workspace root. The existing project environment includes Python, NumPy, OpenCV, Skia, Pillow, FontTools, uharfbuzz, SciPy, SoundFile, pyloudnorm, psutil and the shared type and sound helpers in cinetic-studio. FFmpeg and ffprobe must be on the path. All long jobs run one at a time through the shared queue.

~~~powershell
$py = '.venv/Scripts/python.exe'
$here = 'projects/huekin'
& $py -B "$here/calibration.py"
& $py -B "$here/study.py"
& $py -B cinetic-studio/scripts/review.py --plan "$here/edit.json" --fps 60 --seconds 45
~~~

Rebuild the soundtrack only to change the score or recover a missing mix. The source recordings and their public provenance are retained in the private source folder. The chosen track is option-1. The four recorded accents are paper, paint, switch and water. Other auditions and font trials are unused.

~~~powershell
& $py -B projects/queue_run.py huekin -- $py -B "$here/premix.py" mix E
~~~

The three picture stages are independent. The scored proof covers the turn from pink to ink, the moving contrast gauge, the printed date and the five incisions in the word white. The preview is the whole film at half the master dimensions. Each stage can be launched directly.

~~~powershell
& $py -B projects/queue_run.py huekin -- $py -B "$here/build.py" proof --verify --inspect
& $py -B projects/queue_run.py huekin -- $py -B "$here/build.py" preview --verify --inspect
& $py -B projects/queue_run.py huekin -- $py -B "$here/build.py" final --verify --inspect --poster=1095 --review
~~~

The native export draws the animated paths, text and control state anew at each 60 Hz position. Fast movements receive additional samples of their true source trajectories. A source fingerprint covers the animated geometry, type, renderer, encoder settings and font. Unchanged chapters with matching file hashes can be reused. A mix-only change requires rejoining and verifying the film. The build always does both when called with --verify. The input ledger (`evidence/production-inputs.json`) records file hashes and production versions.

## Make an edit

- [picture.py](picture.py) dispatches the complete shot sequence. [sensor.py](sensor.py) defines how moving contours are exposed. A still can be sampled with the command below.
- [typecase.py](typecase.py) places the shaped words by their visible bounds. [identity.py](identity.py) supplies the two opposing shoulders of the H and [join.py](join.py) carries the eye of the e across two sentences.
- [inspector.py](inspector.py), [bond.py](bond.py), [collapse.py](collapse.py) and [hold.py](hold.py) draw the real components of the concept editor. The scales measure the logarithm of relative luminance with the 0.05 offset used in the contrast formula.
- [printshop.py](printshop.py), [cuts.py](cuts.py) and [inverse.py](inverse.py) control the projected relief and type cutouts and the second solution for white lettering.
- [uses.py](uses.py), [transfers.py](transfers.py), [single.py](single.py), [delivery.py](delivery.py) and [seal.py](seal.py) keep the date in register as the three pieces change, carry their printed arrow into the hue control and finish the signature.
- [audio.py](audio.py), [chime.py](chime.py), [storysound.py](storysound.py) and [premix.py](premix.py) contain the music edit, recording treatments, timing, dynamics and stereo mix. The picture clock is 800 stereo sample frames per picture at 48 kHz. The arrangement uses a 130 BPM pulse and the recording's own closing chord.

~~~powershell
& $py -B "$here/sensor.py" 1095
~~~

The numbered source still lands in boards. For a small proof sheet, use [proofboard.py](proofboard.py) with picture.frame and a short list of positions. [edit.json](edit.json) records the first full reading position and exclusive end of every line. The final brand frame recorded as readable is the first position of the locked signature. Timing is always zero-based.

The approved preview preserves the first complete version of the ad. The master has small refinements to the control release, clearance around the date and arrest of the signature. The signature test (`evidence/signature-test.json`) compared five encoding choices on the actual native mark. A final constant-quantizer chapter makes the last 97 decoded pictures identical while keeping the same parameter sets and time base.

## Evidence

- Color study (`evidence/measurement.jpg`), measured values (`evidence/values.csv`) and independent checks (`evidence/color-proof.json`) cover both contrast solutions, every moving sample of the linked edit and the control geometry. The figures refer to opaque source sRGB solids. Individual video pixels can change under chroma subsampling and compression. A whole design still needs its own accessibility review.
- [build.py](build.py) checks the chapter parameters, individual timestamps and source fingerprints. [verify.py](verify.py) strictly decodes the finished video, checks chapter seeks, verifies the bitstream and container color tags, measures the decoded mix, checks the closing signature and takes the poster from the joined movie.
- [examine.py](examine.py) makes visual inspection sheets, records motion changes and estimates registration of the white lettering across 535 consecutive positions. Its reduced-resolution phase estimates are supplementary to the source geometry and the native crops.
- [credits.md](credits.md) and `public.txt` contain the full and compact credits. The source files, experiments, reference studies, proof cuts, shot sheets and caches are for private production review.
