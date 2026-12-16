# Blender · Aperture

The default cube becomes a pocket camera. Watch the blades of the aperture close for the first shot.

[Film](https://raw.githubusercontent.com/Leonxlnx/cinetic-films/main/Blender.mp4) · [Production](render.py) · [Picture](studio/model.py) · [Sound](mix.py) · [Timeline](../../catalog/cues/blender.json) · [Credits](credits.md) · [All films](../../README.md)

2,700 frames at 60 fps · 132 cues · Monolithic · Nihilore

## Production notes

These notes describe the original workstation. Paths to raw media, proofs and generated outputs refer to local files. See [the build guide](../../BUILD.md) for what the source checkout includes.

A selected cube turns into a working pocket camera. The artist machines the shell, adds the grip ribs, shapes the optical assembly, shades the surface, keys the nine-leaf shutter and sends the result to render.

- [Watch the 45-second film](https://raw.githubusercontent.com/Leonxlnx/cinetic-films/main/Blender.mp4) · Poster (`poster.jpg`)
- Open the P28 in Blender (`aperture.blend`) · [Scene controls and exact frame ranges](aperture-notes.md)
- [Credits](credits.md) · [Detailed production sources](sources.md) · UTC worklog (`worklog.md`)
- [Picture cues](cues.json) · [Recording checks](matches.json) · [Detail coordinates](strips.json)

## The edit

All film numbers below start at zero. The film has 2,700 native frames at 60 fps. The 5.2 interface was drawn and animated specifically for this project from factory measurements and source artwork. Blender supplied the evaluated geometry and keyframes. A custom 3D renderer brought that material into the editor shots and handled the photographed finish. There is no captured desktop.

| Film frames | Action | Editable source |
| --- | --- | --- |
| 0–206 | Layout opens, then scale, bevel and the first rib | `studio/opening.py` and `studio/modeling.py` |
| 207–492 | Array, Add Cylinder, inset, extrusion and telescoping sleeves | `studio/modeling.py` and `studio/sleeves.py` |
| 493–738 | Nine leaves, milled dial, hot shoe and Material Preview | `studio/material.py` |
| 739–1147 | Tangerine base, roughness, Bump and a match from ribs to metal | `studio/material.py` and `studio/lighting.py` |
| 1148–1311 | Aim the light, select Rendered and raise the power to 790 W | `studio/lighting.py` |
| 1312–1617 | Selector, focus, front cell and keyed diaphragm | `studio/animation.py` |
| 1618–1884 | Retime the return and play 96 native scene frames | `studio/curve_editor.py` and `studio/animation.py` |
| 1885–2620 | Render menu, light rail, real focus changes and the shutter | `studio/showcase.py`, `studio/thin_lens.py` and `studio/finish.py` |
| 2621–2699 | Flash, natural decay of the shutter and the closing credit | `studio/finish.py` and `studio/sound.py` |

The [native project guide](aperture-notes.md) maps the 96-frame Aperture action and the 655-frame Photography scene to the edit. The linked second scene contains the ten photographic camera angles and retimed mechanism as ordinary Blender keys. The movie’s software controls, soundtrack and final finishing passes live in the source files here. A Cycles still from the included scene has a different lighting and reflection treatment.

## Rebuild here

Run these commands from the **workspace root** in PowerShell. Choose a new reel name for each version, using letters, digits and underscores. Each command calls `projects/queue_run.py` internally for heavy work. A separate ticket covers each native picture run so other projects can use the machine in between.

```powershell
.venv/Scripts/python.exe projects/blender/rebuild.py local1
```

This creates a separate 1080p60 edit in `projects/blender/proofs/rev_local1/cut.mp4` with the poster, cues and checks alongside it. The original film stays in place. The command uses the existing 5.2 geometry and animation exports.

```powershell
.venv/Scripts/python.exe projects/blender/rebuild.py review1 --proof
.venv/Scripts/python.exe projects/blender/rebuild.py workshop1 --project-only
.venv/Scripts/python.exe projects/blender/rebuild.py local2 --project --show
```

- `--proof` makes a fast 896 × 504, 60 fps edit with the same mix clock.
- `--project-only` rebuilds the two-scene file with a clean startup and reopens it. This refreshes the generated engravings, modifier mesh and motion caches under `source`.
- `--project` refreshes those caches, rebuilds the project and then creates the movie. Use it after editing the native geometry or keys in `studio/model.py` or `studio/camera.py`.
- `--show` prints the stage commands without running them. Remove it for an actual rebuild.
- `--resume` keeps finished stages of an interrupted native rebuild when its source checksums and options still agree.

To inspect a change before a full rebuild, render a few original camera frames directly. This example creates `proofs/inspection1` with six full-resolution PNG files and a contact sheet. Use an unused folder name. The `-n 0` setting gives each shot its original exposure sample count.

```powershell
.venv/Scripts/python.exe projects/queue_run.py blender -- .venv/Scripts/python.exe projects/blender/proof.py inspection1 256 883 1577 1966 2399 2613 -w 1920 -n 0 -g 3
```

The supplied `.blend` also works independently. Changes made in the Blender UI stay inside the user's copy when saved. The film rebuild reads the editable scripts and exported cache, so it will not silently import changes from a separate file.

### Working environment

The local build uses Blender 5.2.3 LTS, the workspace Python 3.13 environment, a GL 4.3 context, FFmpeg and ffprobe 8.0.1 with libx264. The `BLENDER52` environment variable may point to a different Blender 5.2 executable. The installed distribution supplies the toolbar artwork, fonts and stock Essentials asset. `native.py` starts a separate background instance with factory preferences, offline mode, scripts disabled on file load and three render threads.

The working Python packages include NumPy 2.5.5, SciPy 1.18.1, ModernGL 5.13.0, Skia Python 144.1, uharfbuzz 0.57.0, Pillow 13.0.0, fontTools 4.69.1, Brotli 1.2.1, SoundFile 0.14.0 and psutil 7.2.2. Rendering uses the project’s own geometry, SVG subset, glyphs and shaders. Rebuilding in this workspace needs no download or active account. The private music library and reference material are for local production only.

### Image and sound

- `studio/camera.py` defines the millimetre geometry. `studio/model.py` and `studio/linked.py` create native objects, modifiers, shared meshes, cameras and rotation constraints. `studio/evaluations.py` exports the stepped Bevel profile and edited Cylinder from the factory object data.
- `studio/direction.py` defines the editorial clock, shutter samples and camera poses. `studio/optics.py`, the GLSL files and the original diagrams in `studio/letters.py` provide the lighting and detail. `studio/editor.py` and `studio/actions.py` supply the vector UI.
- `score.py` cuts Nihilore’s *Monolithic* to four phrases. `studio/sound.py` layers clicks, switch, motor and shutter recordings. `mix.py` measures the decoded stereo program and checks individual contacts with `cinetic-studio/scripts/stage.py`.
- `render.py` renders at the requested raster and writes the native master as independent H.264 runs. `assemble.py` checks compressed packets through the joins. `mix.py` copies that picture stream into the stereo AAC program. `covers.py` decodes the chosen film frame into the poster.

