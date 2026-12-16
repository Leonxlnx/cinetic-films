# Google Photos · First Light

A search for balloons brings back a morning in Cappadocia. The flight becomes a short film to share.

[Film](https://raw.githubusercontent.com/Leonxlnx/cinetic-films/main/Google-Photos.mp4) · [Production](master.py) · [Picture](film.py) · [Sound](mix.py) · [Timeline](../../catalog/cues/photos.json) · [Credits](credits.md) · [All films](../../README.md)

2,700 frames at 60 fps · 54 cues · So Good · LiQWYD

## Production notes

These notes describe the original workstation. Paths to raw media, proofs and generated outputs refer to local files. See [the build guide](../../BUILD.md) for what the source checkout includes.

A 45-second independent editorial film about Google Photos on Android. Ten pictures by Sonse follow the same morning in Cappadocia from 6:09 to 7:22. The search result becomes a Cinematic photo, the first clip in a new movie, and the thumbnail of a shareable result.

[Film](https://raw.githubusercontent.com/Leonxlnx/cinetic-films/main/Google-Photos.mp4) · Poster (`poster.jpg`) · [Credits and sources](credits.md) · [Picture and sound cues](cues.json) · [Audio comparisons](matches.json)

The film uses reconstructed controls and local demonstration data. It never opens an account, publishes a link or reads a clipboard. The system link preview deliberately omits the private part of a URL. Google has no affiliation with this study.

## Follow the edit

The clock begins at frame 0. Frames run at 60 Hz. Endpoints in this table are inclusive.

| Frames | Picture | Editable source |
| --- | --- | --- |
| 0–265 | Memories, classic search and Gboard | [search.py](search.py) |
| 266–674 | Best match, Favorite and Create | [cinema.py](cinema.py) and [control.py](control.py) |
| 675–921 | Cinematic photo, movement out to the handset and Save | [dawn.py](dawn.py) and [handset.py](handset.py) |
| 922–1153 | Hold the saved clip and select the day | [select_day.py](select_day.py) |
| 1154–1480 | Ten pictures take their positions in Video maker. Choose the local recording. | [edit.py](edit.py) and [music.py](music.py) |
| 1481–1742 | Beat matching, a trim to a marker and playback | [music.py](music.py) |
| 1743–2265 | The resulting cut from ignition to first light | [flight.py](flight.py) |
| 2266–2699 | Return to the editor, save the movie, share and copy the link preview | [outro.py](outro.py) |

The image library runs newest first. The timeline plays forward in time. During the short trip between them each exposed cell travels into its own interval. The departing Create sheet hides the crossings. In the movie itself seven cuts register a particular point on a photographed balloon against the next frame.

The opening image and the near and far surfaces in the Cinematic photo use the same intact source. A pinhole camera projects the measured seams, rounded envelope, suspension and terrain. A shader recovers coverage at the rigging from the bright sky. The camera, screen, rails and buttons move on distinct planes during the return to the handset. The perspective movement is an editorial reconstruction of the effect.

## Rebuild locally

Run from the root of this workspace with its existing Windows virtual environment, FFmpeg and FFprobe on the path. The default command requests one shared low-priority queue ticket at a time and resumes already verified chapters.

```powershell
.venv/Scripts/python.exe projects/photos/rebuild.py
```

To rebuild a revised passage, give the controller one or more chapter names. The join checks every existing chapter before assembly. Add `--force` to rerender matching chapters.

```powershell
.venv/Scripts/python.exe projects/photos/rebuild.py check track join
```

The full order is `prepare`, `memory`, `search`, `depth`, `phone`, `check`, `track`, `lift`, `valley`, `copy`, `join`. Run `prepare` after editing sound. [reel.py](reel.py) renders each chapter at 1920 × 1080 with short subframe exposures during camera moves. When a sheet moves vertically, [optics.py](optics.py) calculates its exposure from the actual travel during that interval and applies a continuous directional filter to that layer alone. [film.py](film.py) preserves hard cuts. [master.py](master.py) verifies the inputs and packet clock, combines the native H.264 chapters without another picture encode, then adds a single stereo AAC stream at 48 kHz. A full decode precedes the replacement of the deliverables.

The rebuild uses local source files only. [source-manifest.json](source-manifest.json) lists the used photography, music, field recordings, original marks and fonts with checksums. The local materials, private audition alternatives, source downloads, reference captures, work files and unmixed audio belong to the editing workspace. Keep the credits with the film.

## Sound and verification

[score.py](score.py) is the edit of LiQWYD’s *So Good*. The phrase change crosses a forty-beat omission at 110 BPM. [score_cues.py](score_cues.py) specifies the measured in-points of the finger, camera and balloon recordings. [mix.py](mix.py) sets their perspective, frequencies, placement and levels. The waveform on the green track comes from the actual recording.

[conform.py](conform.py) compares edited takes and excerpts of the separate music recording to the decoded AAC. Positive delays mean the nearest waveform match occurred later than the named picture frame. Music-grid matches locate the recorded phrase at a beat coordinate. They do not prove an individual acoustic onset or a visible action. A weak or ambiguous correlation remains inconclusive. The two short anticipations are deliberate.

- Native meter and stream report (`proof/final-analysis.json`)
- Delivery hashes and poster frame (`proof/delivery.json`)
- Projection coverage and registered cuts (`proof/geometry.json`)
- Production log (`worklog.md`)

