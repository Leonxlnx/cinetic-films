# Working with the source

Each project is a small production with its own tools. Start with the [film index](README.md#films). The project links point to the exact folders used to build the films, including early working names that stayed in imports.

## What runs from a source checkout

Use Python 3.13 to read the catalog or compile every included Python file without importing it. This check also reads the JSON files, checks the picture, production and sound paths, and verifies that the frame numbers in each timeline fall inside its movie.

```sh
python tools/films.py verify
python tools/films.py info claudecode
python tools/films.py cues claudecode --frame 1500 --radius 120
```

The time display is minutes, seconds and frames. Frame zero is the first displayed image. Several gestures can land on the same frame. The compact [timelines](catalog/cues/) preserve those overlaps. For sample offsets, pans or source recording identifiers, consult the original `cues.json` and the sound module inside each project.

With a recent Node.js release, you can run the exact route and waveform logic shown in two films. These tests use built-in Node modules.

```sh
node --test projects/linear/demo/route.test.js projects/claudecode/wave/waveform.test.js
```

## Where to look

| Path | Contents |
| --- | --- |
| [film](film/) | The first Codex film, including the Earth compositor and lighting shaders. |
| [projects](projects/) | 41 productions, their scene modules, GLSL, embedded demos, scores, acquisition scripts, checks and notes. |
| [projects/ink.py](projects/ink.py) | Shared type and drawing helpers. |
| [projects/queue_run.py](projects/queue_run.py) | The workstation queue used to run one heavy process at a time. |
| [cinetic-studio](cinetic-studio/) | The helper scripts and templates used by these cuts. |
| [work](work/) | Selected finishing, conform, measurement and encoding utilities. |
| [catalog/films.json](catalog/films.json) | Product, title, source folder, sound and picture entries, credits for the track and hashes of the MP4s on this branch. |
| [catalog/source.json](catalog/source.json) | The files checked by the catalog tool, excluding the list itself and movies. |

## Building a shot

1. Read the project's README, credits and acquisition code. Use a disposable working copy and a new output name. Production scripts can write intermediate files when imported. Some fetch assets from the network. The catalog and the two Node tests above do neither.
2. Start with the project's own `requirements.txt` where supplied. The original system ran Windows with Python 3.13, FFmpeg and ffprobe. Most renderers use NumPy, SciPy, Pillow, Skia, HarfBuzz, OpenCV and ModernGL. Some projects also use Blender, a browser, a C++ compiler, or format-specific libraries. GPU requirements vary by project.
3. Supply the materials you have permission to use. Original recordings, stems, stock photography, fonts, product artwork, third-party packages, reference clips and private work files stay outside this source distribution. Some scripts expect Windows system fonts. Replace paths and measurements for your platform. Reference analysis tools can require local footage or a `CINETIC_REFERENCE_DIR`.
4. Start with a small frame range. The [Codex walkthrough](film/README.md) shows how to verify assets and render a short section. For the other projects, use the commands in their notes and keep the original relative folder structure. Review disk and GPU requirements before starting a full render.

## Reading the production records

The production notes and checksums describe specific workstation builds. Some refer to local masters, frozen source, proof frames or trial cuts. The public movies are screening encodes. Their hashes can differ from a master even when the frame count is identical. The hashes in [the catalog](catalog/films.json) refer to the 42 MP4 files tracked on this branch.

This archive includes the production code and selected tests. A full rebuild can require files that are unavailable here. You can inspect the code, verify the catalog and run the standalone tests without obtaining those assets.
