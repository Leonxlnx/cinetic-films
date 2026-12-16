# Spotify · Night Swim

Two songs, one beat per minute apart. A four-bar mix takes us from sunset by the pool to a stadium at night.

[Film](https://raw.githubusercontent.com/Leonxlnx/cinetic-films/main/Spotify.mp4) · [Production](render.py) · [Picture](picture.py) · [Sound](music.py) · [Timeline](../../catalog/cues/spotify.json) · [Credits](credits.md) · [All films](../../README.md)

2,700 frames at 60 fps · 55 cues · Pool + Arena · KV

## Production notes

These notes describe the original workstation. Paths to raw media, proofs and generated outputs refer to local files. See [the build guide](../../BUILD.md) for what the source checkout includes.

[Watch the film](https://raw.githubusercontent.com/Leonxlnx/cinetic-films/main/Spotify.mp4) · Poster (`poster.jpg`) · [Credits and sources](credits.md) · [Verification](verification.json)

Sol hears **Pool** by KV and saves it to Night Swim, a playlist that already contains **Arena**. The two songs sit one beat per minute apart. Sol changes their order and makes a four-bar transition. The incoming stadium lights appear first as a reflection in the outgoing rooftop pool. At 33.75 seconds, the bass and the skyline both belong to Arena.

This is an independent motion study of **Mix on Spotify Premium for mobile**. It uses a reconstructed interface, invented listener and original cover and Canvas illustrations. It has no affiliation with Spotify or KV. The music was licensed independently. The edit runs offline without a Spotify account, the Spotify API or any Spotify-sourced recording, cover, lyric or preview.

## Watch the cut

The master runs exactly 45 seconds. Each frame has a zero-based number from 0 to 2699, and each occupies 800 stereo samples at 48 kHz. See [the full cue sheet](cues.json) for the action on each contact.

| Time | Frame | Action |
| --- | ---: | --- |
| 0.00 s | 0 | Launch, search for KV and filter for songs |
| 3.75 s | 225 | Play Pool and open its illustration from the mini-player |
| 7.03 s | 422 | Save to Liked Songs, then add to Night Swim |
| 11.25 s | 675 | Open Your Library and pick Night Swim |
| 12.45 s | 747 | A single wave crosses the tiled pool on the playlist cover |
| 14.53 s | 872 | Enable Mix and reveal the two tempos and estimated keys |
| 17.35 s | 1041 | Take the handle on Pool |
| 18.75 s | 1125 | The row settles before Arena |
| 20.15 s | 1209 | Open Auto and adjust the timing by one bar |
| 23.90 s | 1434 | Choose Rise and see its three settings |
| 26.25 s | 1575 | Start Preview and the actual four-bar overlap |
| 29.77 s | 1786 | The recorded envelopes open into the two locations |
| 33.75 s | 2025 | The stadium takes over on the incoming downbeat |
| 35.17 s | 2110 | Save the transition |
| 36.57 s | 2194 | Play the second song in the finished mixed playlist |
| 37.50 s | 2250 | Expand Arena into Now Playing |
| 41.25 s | 2475 | Cut to the recording’s own ending |
| 42.40 s | 2544 | Bring up the Spotify wordmark and finish on “Mix on Premium” |

## What is reconstructed

The screen geometry comes from Spotify’s August 2025 launch material and February 2026 editing examples, normalized to a 390-point mobile width. The film frames parts of that design at different distances. It uses DM Sans as a locally licensed type substitute. The official mark and wordmark come directly from the press kit. The tap indications, camera, expanded artwork, waveform apertures and sounds are editorial animation.

The playlist, counts, order of search results and playback are illustrative. No live catalog query or regional availability check was made. Both named recordings, their original tempos and the other song titles come from KV’s published releases. The key estimates are from the independently licensed audio. A pitch-class analysis suggests A minor for Pool and E minor for Arena, shown as 8A and 9A. A service’s key estimates could differ.

The reorder is manual. The editor appears with four bars already chosen. The film omits some navigation and jumps into the songs to make the blend audible in full. Overlap, End bass swap and the low-pass effect follow the documented Rise preset. The acoustic result is an original mix of two recordings. It illustrates the settings without claiming to reproduce Spotify’s private audio processing.

## Rebuild in this workspace

Run from the root of the shared production workspace in PowerShell. All materials needed for a normal rebuild are local.

```powershell
.venv/Scripts/python.exe projects/queue_run.py spotify -- .venv/Scripts/python.exe projects/spotify/night_swim_release.py
```

The single-pass production path verifies the source hashes, repaints the illustrations, makes the PCM score and waveform data, renders the native movie and checks it before replacing the master. To use the current paintings and stereo PCM exactly as prepared for the approved cut, append `--frozen`.

For a shorter workprint of the transition at full cadence, run the following command after the audio pass.

```powershell
.venv/Scripts/python.exe projects/queue_run.py spotify -- .venv/Scripts/python.exe projects/spotify/render.py review/transition.mp4 --start 1470 --end 2070 --width 960 --quality proof
```

### Editing guide

| Area | Source |
| --- | --- |
| Timing and camera | [picture.py](picture.py), [launch.py](launch.py), [route.py](route.py), [splice.py](splice.py), [end.py](end.py) |
| Projected interface, text and icons | [ui.py](ui.py), [screens.py](screens.py) |
| Waterfront and reflections | [art.py](art.py), [coast.py](coast.py), [swell.py](swell.py) |
| Playlist and other covers | [basin.py](basin.py), [sleeves.py](sleeves.py) |
| Recordings, timing and contacts | [measure.py](measure.py), [music.py](music.py), [listening.py](listening.py), [recap.py](recap.py) |
| Output | [render.py](render.py), [edition.py](edition.py), [night_swim_release.py](night_swim_release.py) |
| Checks | [verify_master.py](verify_master.py), [playback_check.py](playback_check.py), [native_details.py](native_details.py), [audio_diagnostic.py](audio_diagnostic.py) |

The two envelopes in the editor use the actual recording excerpts. Each has one extra bar on either side of the selected four bars. The bar clock is 128 bpm, with 112.5 picture frames or 90,000 stereo samples per bar. Pool is slowed from 129 bpm. The first 14 bars come from Pool, its next four bars overlap Arena, and the last six bars use Arena. The last two bars jump to the recording’s release.

The [direction notes](DIRECTION.md) include source measurements and the key visual alignments. Each output frame is rendered at 1920 × 1080 on the CPU. The single-pass master uses 3,020 native exposure samples for its 2,700 frames. The fastest sliding sheets have shorter exposures to keep the letters clear. Cuts land on a single unblended frame. A cover moving in perspective uses filtered resolutions based on its projected size. The marks are area-sampled from unmodified source PNGs. The skyline plates are wider than the output. A moving wind field directs the reflections and one short disturbance crosses the water before the change of light.

The production environment used Python 3.13.17, NumPy 2.5.5, SciPy 1.18.1, Skia Python 144.1, uharfbuzz 0.57.0, OpenCV headless 5.1.0.95, SoundFile 0.14.0, psutil 7.2.2, and FFmpeg and ffprobe 8.0.1 with libx264. The workspace provides the queue and resource guard plus the Cinetic Studio lettering and timing helpers.

## Review and rights

[verification.json](verification.json) records the decoded stream properties, file digests, level meter and poster. The audit checks faststart, square pixels, limited-range Rec.709, progressive H.264 at 60 fps, presentation timestamps and AAC stereo duration. [The contact measurements](matches.json) compare 31 individual edited field takes directly to the decoded AAC. [The music measurements](music-matches.json) compare ten reference points from the two dry recordings after tempo conversion. The search radius is 85 milliseconds. Positive delay means the best match fell after its picture cue. Quiet taps, filtering and competing drums can make a result weak or ambiguous. Those readings do not establish the contact time.

The poster is decoded frame 2398. The local review folder also contains the two waveforms at frame 1834 (`review/native/poster-1834.jpg`) and the native review coordinates (`review/points.json`). The optional secondary diagnostic and chapter analysis scripts are separate from the direct release measurements.

Keep the complete credit copy (`public.txt`) with any publication of the film. The MP4 comment carries the same text. [Credits](credits.md) gives source links and edits. The reference plates, recordings, separate sound files, drafts and caches are working materials for this study. Share only the intended film, stills and credit copy. For the production history, see the work log (`WORKLOG.md`).
