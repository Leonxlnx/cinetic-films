# Cinetic Films

42 independent motion studies in seven volumes. Follow a cut from its first drawing to its shaders, camera moves, sound cues and final MP4. All films run at 1920 × 1080 and 60 fps.

[Watch on GitHub](https://github.com/Leonxlnx/cinetic-films/releases) · [Get just the code](#get-just-the-code) · [Build guide](BUILD.md) · [Cinetic](https://github.com/Leonxlnx/cinetic)

## Start with a shot

- **[The Guest List](projects/askgrok/)** moves from a conversation to a desktop handoff. Compare the [desktop artwork](projects/askgrok/signal/desktop.py) with the [204 cue points](catalog/cues/askgrok.json).
- **[Give It Time](film/)** turns a lighting bug into a trip around the Earth. Read the [globe shader](film/scene.glsl) alongside the [time sheet](film/BEATS.md).
- **[Make It Jump](projects/cursor/)** changes one jump in a small program. Inspect the [code on screen](projects/cursor/jump.js) and [how its motion is recorded](projects/cursor/trace.js).
- **[Play It Again](projects/claudecode/)** follows a waveform through a code edit. Try the [three interaction tests](projects/claudecode/wave/waveform.test.js) locally.

## Get just the code

The film files live at the root. This partial checkout skips them and old releases.

```sh
git clone --filter=blob:none --single-branch --depth 1 --no-tags --no-checkout https://github.com/Leonxlnx/cinetic-films.git
cd cinetic-films
git sparse-checkout set --no-cone '/*' '!/*.mp4'
git checkout main
```

Explore 113,000 frames and 3,461 cues with Python 3.13. The catalog tool uses the standard library and runs offline.

```sh
python tools/films.py list
python tools/films.py info askgrok
python tools/films.py cues askgrok --frame 360 --radius 90
python tools/films.py verify
```

To add the movies later, run `git sparse-checkout disable`. Use `python tools/films.py verify --videos` to compare all 42 files with their published SHA-256 digests.

## Films

[I Originals](#i-originals) · [II Visual effects](#ii-visual-effects) · [III AI tools](#iii-ai-tools) · [IV Products](#iv-products) · [V Launch](#v-launch) · [VI Motion](#vi-motion) · [VII AI & sound](#vii-ai-and-sound)

### VII AI and sound

[Volume VII downloads](https://github.com/Leonxlnx/cinetic-films/releases/tag/volume-seven)

| Film | Product | Length | Source |
| --- | --- | ---: | --- |
| [The Guest List](https://raw.githubusercontent.com/Leonxlnx/cinetic-films/main/Grok-Bot.mp4) | Grok Bot | 45 s | [Project](projects/askgrok/) · [Picture](projects/askgrok/signal/desktop.py) · [Sound](projects/askgrok/signal/sound.py) · [Cues](catalog/cues/askgrok.json) |
| [Point to It](https://raw.githubusercontent.com/Leonxlnx/cinetic-films/main/Codex-Point-to-It.mp4) | Codex | 45 s | [Project](projects/codexapp/) · [Picture](projects/codexapp/film.py) · [Sound](projects/codexapp/score.py) · [Cues](catalog/cues/codexapp.json) |
| [Play It Again](https://raw.githubusercontent.com/Leonxlnx/cinetic-films/main/Claude-Code-Play-It-Again.mp4) | Claude Code | 45 s | [Project](projects/claudecode/) · [Picture](projects/claudecode/opening.py) · [Sound](projects/claudecode/mix.py) · [Cues](catalog/cues/claudecode.json) |

### VI Motion

[Volume VI downloads](https://github.com/Leonxlnx/cinetic-films/releases/tag/volume-six)

| Film | Product | Length | Source |
| --- | --- | ---: | --- |
| [Word by Word](https://raw.githubusercontent.com/Leonxlnx/cinetic-films/main/Descript-Word-by-Word.mp4) | Descript | 45 s | [Project](projects/descript/) · [Picture](projects/descript/film.py) · [Sound](projects/descript/mix.py) · [Cues](catalog/cues/descript.json) |
| [More River, Please](https://raw.githubusercontent.com/Leonxlnx/cinetic-films/main/Affinity-Meander.mp4) | Affinity | 45 s | [Project](projects/affinity/) · [Picture](projects/affinity/film.py) · [Sound](projects/affinity/mastering.py) · [Cues](catalog/cues/affinity.json) |
| [Make It Jump](https://raw.githubusercontent.com/Leonxlnx/cinetic-films/main/Cursor-Make-It-Jump.mp4) | Cursor | 45 s | [Project](projects/cursor/) · [Picture](projects/cursor/picture.py) · [Sound](projects/cursor/mix.py) · [Cues](catalog/cues/cursor.json) |
| [Play It Again](https://raw.githubusercontent.com/Leonxlnx/cinetic-films/main/Sylloom-Play-It-Again.mp4) | Sylloom | 45 s | [Project](projects/sylloom/) · [Picture](projects/sylloom/film.py) · [Sound](projects/sylloom/scoreproof.py) · [Cues](catalog/cues/sylloom.json) |
| [Which You?](https://raw.githubusercontent.com/Leonxlnx/cinetic-films/main/DeepL-Which-You.mp4) | DeepL Pro | 45 s | [Project](projects/deepl/) · [Picture](projects/deepl/register_page.py) · [Sound](projects/deepl/mixroom.py) · [Cues](catalog/cues/deepl.json) |
| [Press Play](https://raw.githubusercontent.com/Leonxlnx/cinetic-films/main/Rive-Press-Play.mp4) | Rive | 45 s | [Project](projects/rive/) · [Picture](projects/rive/film.py) · [Sound](projects/rive/mix.py) · [Cues](catalog/cues/rive.json) |
| [Before Noon](https://raw.githubusercontent.com/Leonxlnx/cinetic-films/main/Slack-Huddles-Before-Noon.mp4) | Slack huddles | 45 s | [Project](projects/slack/) · [Picture](projects/slack/gesture.py) · [Sound](projects/slack/mastermix.py) · [Cues](catalog/cues/slack.json) |
| [Three Letters](https://raw.githubusercontent.com/Leonxlnx/cinetic-films/main/Raycast-Three-Letters.mp4) | Raycast | 45 s | [Project](projects/cast/) · [Picture](projects/cast/assembly.py) · [Sound](projects/cast/score.py) · [Cues](catalog/cues/cast.json) |
| [Save the Date](https://raw.githubusercontent.com/Leonxlnx/cinetic-films/main/Huekin-Save-the-Date.mp4) | Huekin | 45 s | [Project](projects/huekin/) · [Picture](projects/huekin/picture.py) · [Sound](projects/huekin/audio.py) · [Cues](catalog/cues/huekin.json) |
| [Three Reports](https://raw.githubusercontent.com/Leonxlnx/cinetic-films/main/Linear-Three-Reports.mp4) | Linear | 45 s | [Project](projects/cycles/) · [Picture](projects/cycles/src/render.py) · [Sound](projects/cycles/src/score.py) · [Cues](catalog/cues/cycles.json) |

### V Launch

[Volume V downloads](https://github.com/Leonxlnx/cinetic-films/releases/tag/volume-five)

| Film | Product | Length | Source |
| --- | --- | ---: | --- |
| [Windward](https://raw.githubusercontent.com/Leonxlnx/cinetic-films/main/Nibsail-Windward.mp4) | Nibsail | 45 s | [Project](projects/procreate/) · [Picture](projects/procreate/press.py) · [Sound](projects/procreate/mix.py) · [Cues](catalog/cues/procreate.json) |
| [Can a Website Bloom?](https://raw.githubusercontent.com/Leonxlnx/cinetic-films/main/v0-Anthesis.mp4) | v0 | 45 s | [Project](projects/zero/) · [Picture](projects/zero/render.py) · [Sound](projects/zero/soundtrack.py) · [Cues](catalog/cues/zero.json) |
| [Bell Street](https://raw.githubusercontent.com/Leonxlnx/cinetic-films/main/Piplet-Bell-Street.mp4) | Piplet | 45 s | [Project](projects/logic/) · [Picture](projects/logic/sequence.py) · [Sound](projects/logic/score.py) · [Cues](catalog/cues/logic.json) |
| [How High?](https://raw.githubusercontent.com/Leonxlnx/cinetic-films/main/Claude-How-High.mp4) | Claude | 45 s | [Project](projects/resolve/) · [Picture](projects/resolve/render.py) · [Sound](projects/resolve/mix.py) · [Cues](catalog/cues/resolve.json) |
| [Sunday Fetch](https://raw.githubusercontent.com/Leonxlnx/cinetic-films/main/Wefto-Sunday-Fetch.mp4) | Wefto | 45 s | [Project](projects/raycast/) · [Picture](projects/raycast/film.py) · [Sound](projects/raycast/mix.py) · [Cues](catalog/cues/raycast.json) |
| [Before It Pops](https://raw.githubusercontent.com/Leonxlnx/cinetic-films/main/Perplexity-Before-It-Pops.mp4) | Perplexity | 45 s | [Project](projects/perplexity/) · [Picture](projects/perplexity/film.py) · [Sound](projects/perplexity/soundtrack.py) · [Cues](catalog/cues/perplexity.json) |
| [A Print That Moves](https://raw.githubusercontent.com/Leonxlnx/cinetic-films/main/Kiprill.mp4) | Kiprill | 45 s | [Project](projects/nothing/) · [Picture](projects/nothing/bird.py) · [Sound](projects/nothing/mix.py) · [Cues](catalog/cues/nothing.json) |
| [Next Stop, Harbor](https://raw.githubusercontent.com/Leonxlnx/cinetic-films/main/Codex-Next-Stop-Harbor.mp4) | Codex | 45 s | [Project](projects/linear/) · [Picture](projects/linear/edit.py) · [Sound](projects/linear/score.py) · [Cues](catalog/cues/linear.json) |

### IV Products

[Volume IV downloads](https://github.com/Leonxlnx/cinetic-films/releases/tag/volume-four)

| Film | Product | Length | Source |
| --- | --- | ---: | --- |
| [Name This Jelly](https://raw.githubusercontent.com/Leonxlnx/cinetic-films/main/Firefox.mp4) | Firefox | 45 s | [Project](projects/firefox/) · [Picture](projects/firefox/paint.py) · [Sound](projects/firefox/mix.py) · [Cues](catalog/cues/firefox.json) |
| [Take Flight](https://raw.githubusercontent.com/Leonxlnx/cinetic-films/main/MacBook-Air-M5.mp4) | MacBook Air | 45 s | [Project](projects/air/) · [Picture](projects/air/src/film.py) · [Sound](projects/air/src/audio.py) · [Cues](catalog/cues/air.json) |
| [Night Swim](https://raw.githubusercontent.com/Leonxlnx/cinetic-films/main/Spotify.mp4) | Spotify | 45 s | [Project](projects/spotify/) · [Picture](projects/spotify/picture.py) · [Sound](projects/spotify/music.py) · [Cues](catalog/cues/spotify.json) |
| [First Light](https://raw.githubusercontent.com/Leonxlnx/cinetic-films/main/Google-Photos.mp4) | Google Photos | 45 s | [Project](projects/photos/) · [Picture](projects/photos/film.py) · [Sound](projects/photos/mix.py) · [Cues](catalog/cues/photos.json) |
| [Aperture](https://raw.githubusercontent.com/Leonxlnx/cinetic-films/main/Blender.mp4) | Blender | 45 s | [Project](projects/blender/) · [Picture](projects/blender/studio/model.py) · [Sound](projects/blender/mix.py) · [Cues](catalog/cues/blender.json) |

### III AI tools

[Volume III downloads](https://github.com/Leonxlnx/cinetic-films/releases/tag/volume-three)

| Film | Product | Length | Source |
| --- | --- | ---: | --- |
| [The Lineup](https://raw.githubusercontent.com/Leonxlnx/cinetic-films/main/Gemini-to-Sheets.mp4) | Gemini | 45.2 s | [Project](projects/gemini/) · [Picture](projects/gemini/acts.py) · [Sound](projects/gemini/score.py) · [Cues](catalog/cues/gemini.json) |
| [Right to the Point](https://raw.githubusercontent.com/Leonxlnx/cinetic-films/main/Apple-Writing-Tools.mp4) | Apple Intelligence | 43.5 s | [Project](projects/writing/) · [Picture](projects/writing/opening.py) · [Sound](projects/writing/score.py) · [Cues](catalog/cues/writing.json) |
| [Where’s the Yellow?](https://raw.githubusercontent.com/Leonxlnx/cinetic-films/main/NotebookLM-Mind-Maps.mp4) | NotebookLM | 45.5 s | [Project](projects/mindmap/) · [Picture](projects/mindmap/film.py) · [Sound](projects/mindmap/reedy.py) · [Cues](catalog/cues/mindmap.json) |
| [Why Five?](https://raw.githubusercontent.com/Leonxlnx/cinetic-films/main/ChatGPT-Study-Mode.mp4) | ChatGPT | 44.8 s | [Project](projects/study/) · [Picture](projects/study/film.py) · [Sound](projects/study/score.py) · [Cues](catalog/cues/study.json) |
| [Two Sides](https://raw.githubusercontent.com/Leonxlnx/cinetic-films/main/GitHub-Copilot.mp4) | GitHub Copilot | 43.6 s | [Project](projects/copilot/) · [Picture](projects/copilot/film.py) · [Sound](projects/copilot/score.py) · [Cues](catalog/cues/copilot.json) |

### II Visual effects

[Volume II downloads](https://github.com/Leonxlnx/cinetic-films/releases/tag/volume-two)

| Film | Product | Length | Source |
| --- | --- | ---: | --- |
| [A Second of Light](https://raw.githubusercontent.com/Leonxlnx/cinetic-films/main/Lightroom-Masking.mp4) | Lightroom | 44 s | [Project](projects/lightroom/) · [Picture](projects/lightroom/film.py) · [Sound](projects/lightroom/score.py) · [Cues](catalog/cues/lightroom.json) |
| [A Word in Tokyo](https://raw.githubusercontent.com/Leonxlnx/cinetic-films/main/Google-Lens.mp4) | Google Lens | 44.6 s | [Project](projects/lens/) · [Picture](projects/lens/reels.py) · [Sound](projects/lens/score.py) · [Cues](catalog/cues/lens.json) |
| [A Song Slips Away](https://raw.githubusercontent.com/Leonxlnx/cinetic-films/main/Shazam-Cold-Funk.mp4) | Shazam | 45 s | [Project](projects/shazam/) · [Picture](projects/shazam/sequence.py) · [Sound](projects/shazam/score.py) · [Cues](catalog/cues/shazam.json) |
| [RIFT](https://raw.githubusercontent.com/Leonxlnx/cinetic-films/main/Framer-RIFT.mp4) | Framer | 43.2 s | [Project](projects/framer/) · [Picture](projects/framer/film.py) · [Sound](projects/framer/score.py) · [Cues](catalog/cues/framer.json) |
| [The Sky, on Your Time](https://raw.githubusercontent.com/Leonxlnx/cinetic-films/main/Stellarium-Time.mp4) | Stellarium | 44 s | [Project](projects/stellarium/) · [Picture](projects/stellarium/projector.py) · [Sound](projects/stellarium/mix.py) · [Cues](catalog/cues/stellarium.json) |

### I Originals

[Volume I downloads](https://github.com/Leonxlnx/cinetic-films/releases/tag/volume-one)

| Film | Product | Length | Source |
| --- | --- | ---: | --- |
| [After Hours](https://raw.githubusercontent.com/Leonxlnx/cinetic-films/main/AirPods-Pro-3.mp4) | AirPods Pro 3 | 44.1 s | [Project](projects/airpods/) · [Picture](projects/airpods/cut.py) · [Sound](projects/airpods/mix.py) · [Cues](catalog/cues/airpods.json) |
| [Open Court](https://raw.githubusercontent.com/Leonxlnx/cinetic-films/main/Figma-Smart-Animate.mp4) | Figma | 45 s | [Project](projects/figma/) · [Picture](projects/figma/board.py) · [Sound](projects/figma/mix.py) · [Cues](catalog/cues/figma.json) |
| [Stelvio](https://raw.githubusercontent.com/Leonxlnx/cinetic-films/main/Strava-Flyover.mp4) | Strava | 44.55 s | [Project](projects/strava/) · [Picture](projects/strava/cut.py) · [Sound](projects/strava/score.py) · [Cues](catalog/cues/strava.json) |
| [Windy!](https://raw.githubusercontent.com/Leonxlnx/cinetic-films/main/Notion-Calendar.mp4) | Notion Calendar | 47.5 s | [Project](projects/notion/) · [Picture](projects/notion/cut.py) · [Sound](projects/notion/score.py) · [Cues](catalog/cues/notion.json) |
| [One Hit](https://raw.githubusercontent.com/Leonxlnx/cinetic-films/main/Ableton-Live-13.mp4) | Ableton Live 13 | 48.78 s | [Project](projects/ableton/) · [Picture](projects/ableton/cinema.py) · [Sound](projects/ableton/mix.py) · [Cues](catalog/cues/ableton.json) |
| [Give It Time](https://raw.githubusercontent.com/Leonxlnx/cinetic-films/main/Codex-Persistent-1080p.mp4) | Codex | 40 s | [Project](film/) · [Picture](film/render.py) · [Sound](film/mix.py) · [Cues](catalog/cues/codex.json) |

## Working with the films

The production folders preserve the original project names and layout. Some working names differ from the products on screen. Use [the catalog](catalog/films.json) to match them. Each film has a production entry point, a visual module, an audio module, a timeline and a link to the original credits.

[Build notes](BUILD.md) cover the rendering environment, excluded material and file layout. [The Cinetic skill](https://github.com/Leonxlnx/cinetic) is maintained separately.

## License and credits

The original software in this repository is available under the [MIT license](LICENSE). Each film is an independent concept. The films, recordings, fonts, third-party designs, marks and other media are outside that software license. See the credits in each project before reusing material. The named brands did not commission these studies.
