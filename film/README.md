# Give It Time

A 40-second Codex concept. The scene starts with an incorrectly lit globe. One request sends daylight across the Earth, then the compositor returns to the fixed version of the same view.

[Watch the film](../Codex-Persistent-1080p.mp4) · [Read the brief](BRIEF.md) · [Follow the beats](BEATS.md) · [Credits](credits.md)

## Follow a frame

1. [render.py](render.py) sets the exposure and evaluates the camera.
2. [scene.glsl](scene.glsl) draws the globe. [lens.glsl](lens.glsl) and [print.glsl](print.glsl) finish the image.
3. [composer.py](composer.py) and [art.py](art.py) place the product interface and type.
4. [mix.py](mix.py) builds the stereo track from the original recordings. Compare [its cue sheet](cues.json) with [the timeline in frame order](../catalog/cues/codex.json).

## Try a short render

Work from the repository root in a disposable copy. The original build used Windows, Python 3.13, OpenGL 4.3 with support for 10,800-pixel textures, and FFmpeg with libx264 and ffprobe on PATH.

```powershell
python -m venv .venv
$py = ".\.venv\Scripts\python.exe"
& $py -m pip install -r film/requirements.txt
& $py film/prepare.py --picture-only
```

The check lists missing files. [materials.json](materials.json) specifies their names and checksums. The optional `--download` flag on the check retrieves the public Earth textures. Supply the Codex mark, appropriate OpenAI Sans files and Consolas locally. The original sound session requires the files in [recordings.json](recordings.json) as well.

After the picture check passes, use a fresh output name. The end frame is exclusive.

```powershell
& $py film/render.py --start 710 --end 898 -q 1 -w 1280 -o work/send.mp4
```

[build.py](build.py) also accepts a cleared 40-second, 48 kHz stereo score. Set `--score-credit` to the credit for your recording. The example uses a local file you provide.

```powershell
& $py film/build.py --draft --local-score work/my-score.wav --score-credit "Your audio credit" work/draft.mp4
```

The full production uses a separate picture pass and a mix pass. The original workstation had the approved master in `delivery/`. Supply a local score explicitly when working from this source checkout.
