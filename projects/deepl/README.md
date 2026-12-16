# DeepL Pro · Which You?

How do you say ‘you’ in German? Translate a question for a client, then ask an old friend.

[Film](https://raw.githubusercontent.com/Leonxlnx/cinetic-films/main/DeepL-Which-You.mp4) · [Production](build.py) · [Picture](register_page.py) · [Sound](mixroom.py) · [Timeline](../../catalog/cues/deepl.json) · [Credits](credits.md) · [All films](../../README.md)

2,700 frames at 60 fps · 35 cues · Skyscraper Samba · Scott Buckley (www.scottbuckley.com.au)

## Production notes

These notes describe the original workstation. Paths to raw media, proofs and generated outputs refer to local files. See [the build guide](../../BUILD.md) for what the source checkout includes.

Independent DeepL Pro concept film, 45 seconds. The English question has one word for the person receiving it. German makes the writer choose. The formal client and the familiar friend turn out to be one person.

## Watch and inspect

- `final.mp4` is the native 1920 × 1080 master. `poster.jpg` comes from its decoded frame 2370, at 39.500 seconds.
- `preview.mp4` is a 1152 × 648 review copy made from this exact master. It carries the original AAC stream. The complete first edition, its timing cut and production sources are preserved in `earlier/`.
- `proof.mp4` isolates frames 1467 through 1963 at 1280 × 720. It starts at the cut to “Prefer ‘a moment’?” and runs through the article change. Only the ends of this excerpt have added audio fades.
- `credits.md` explains the product reconstruction, language, music, licenses and source edits. `public.txt` is the short credit for a description or media record. Keep the artist’s credit intact wherever the video is shared.
- `edit.json` is the visible copy and timing plan. Frame 0 is the first displayed image. Endpoints named `read_until` are exclusive. `details.json` lists points of interest in the original 1920 × 1080 coordinate system.
- `cues.json` lists intended audible contacts. `matches.json` compares reference samples against audio decoded from the finished picture. A positive offset means the detected sound falls after the specified visual frame. Repeated musical material can produce a weak or ambiguous time match even with high correlation.

The interface is an animated reconstruction using the documented web translator interaction. The examples, music edit, movement and letter transformations were created for this independent study. This is a staged demonstration. The suggested alternatives can differ in the product.

## The selected movement

The pale selection behind *Sie* stays in place as the translated answer leaves the editor. Its two sides open into a blue page. On the paper contact at frame 880, *your* takes the place of *Sie*. The selection travels to *oldest friend?*, then the editor opens on a note at frame 934. The highlight folds down over the active setting. The F in **Formal tone** becomes the lowercase f in *informal*.

The movement itself occupies frames 793 through 985. The original film has independent, closed groups of pictures beginning at frames 753, 873 and 993. The final revision reprints just the two affected groups, from 753 through 992. The other 2,460 original H.264 packets and all 2,111 AAC packets keep their bytes and timestamps. Compare the earlier picture and the selected motion proof in `experiment/switch-compare.png`. For the full native version, use `review/final/page.png` and the unscaled frames in `review/final/details/`.

## How it works

The performance uses continuously timed vector outlines. A capital I opens into the i of Writing. The same question is translated in two registers. The web control contributes six letters to “informal”. In the close-up, the n of *Minute* leaps into *einen*. The three letters *ien* survive the second change of recipient. The writer’s Y and the addressee’s ou meet at the final crease.

| Frames | Source | Action |
| --- | --- | --- |
| 0–298 | `front.py`, `curl.py`, `overture.py` | Open the printed edge, then carry you into a new sentence |
| 299–520 | `tongue.py` | Reuse the question to introduce German |
| 521–792 | `preferences.py`, `address.py`, `recipient.py`, `registers.py`, `controls.py` | Select a formal tone for the new client and see the answer |
| 793–985 | `register_page.py`, `presswork.py` | Open the selection and change the address |
| 986–1184 | `preferences.py`, `answerback.py`, `controls.py` | Choose informal tone and receive the revised translation |
| 1185–1424 | `agreement.py`, `chord.py`, `permutation.py` | Pair the pronoun with the changing verb |
| 1425–1700 | `alternatives.py`, `fount.py` | Select a new noun and carry its color into the phrase |
| 1701–1963 | `gift.py`, `smallprint.py` | Turn the noun and land the extra n |
| 1964–2292 | `callback.py`, `binding.py` | Turn client around its three shared letters |
| 2293–2699 | `decision.py` | Bring the two readings of you together and print the mark |

`assembly.py` owns frame assignment. `paper.py` shapes the type with HarfBuzz and draws the outlines with Skia. `crease.py`, `glaze.py` and `castshadow.py` control the turns, highlights and penumbrae. `geometer.py` checks vector intersections. `shutter.py` measures velocities at fractional times and chooses a centered aperture and sample count per frame. `expose.py` redraws the moving portion for each sample. `build.py` streams these exposures into H.264. `bind_pages.py` binds the replacement groups into the original packet sequence.

The music and effects use a 48,000 Hz clock with exactly 800 stereo samples per picture. `band.py` and `arrange.py` edit the licensed recording on its original rhythm. `desk.py`, `instrument.py` and `striker.py` construct, time and mix the paper, keys and resonances. `mixroom.py` produces a stereo master, a matching AAC track and the isolated references used to check sync. Keep the source recordings, probes and unfinished material in `sound/`, `ref/`, `review/` and `work/` with the project.

## Rebuild in this workspace

Use PowerShell at the workspace root with the existing `.venv`, `projects/guard.py`, `projects/queue_run.py` and `cinetic-studio/scripts/stage.py`. The project already contains the required local sources. The build needs neither a browser nor a DeepL account. Use one queue ticket at a time and let each command finish.

The recorded environment is Python 3.13.17, Skia Python 144.1, uharfbuzz 0.57.0, fonttools 4.69.1, NumPy 2.5.5, SciPy 1.18.1, OpenCV Python Headless 5.1.0.95, soundfile 0.14.0, pyloudnorm 0.2.0, psutil 7.2.2, and FFmpeg and ffprobe 8.0.1 with libx264. Local identity checks use the saved retrieval hashes. `folio.py` records current inputs and versions in `work/inputs.json`. `ref/receipts.tsv` contains the source links, dates and checksums from retrieval.

```powershell
.venv/Scripts/python.exe -B -X utf8 projects/deepl/folio.py
.venv/Scripts/python.exe -B cinetic-studio/scripts/review.py --plan projects/deepl/edit.json --fps 60 --seconds 45 | Set-Content -Encoding utf8 -LiteralPath projects/deepl/work/line-review.json
.venv/Scripts/python.exe -B projects/queue_run.py deepl -- .venv/Scripts/python.exe -B -X utf8 projects/deepl/replay_earlier.py
.venv/Scripts/python.exe -B projects/queue_run.py deepl -- .venv/Scripts/python.exe -B -X utf8 projects/deepl/native.py
```

Use the retained `work/mix1/` and `earlier/final.mp4` for the two-group revision. If those music working files ever need reconstruction, the original queued command is `mixroom.py 1`. The chosen score is unchanged. `score_contacts.py` adds the reference for frame 934 from the isolated music. `build.py proof` can regenerate the short article study independently.

`native.py` checks the three earlier retakes and the new open-page sequence. It calculates the motion table, renders the two new groups at full native size, compares the packet sequences and delivers a completely verified master followed by the smaller review copy. The codec uses 60 progressive frames per second, square pixels, limited-range Rec. 709 4:2:0 and stereo AAC. `native.py --reuse-pages` accepts a staged pair of groups whose hashes and picture sources still agree. `native.py --preview-only` can regenerate the smaller file from a verified master.

## Preserving the first edition

`earlier/` is a complete snapshot of the first master, all of its production files, reference material, sources, tests and receipts. Its original instructions assume the initial working directory. To leave this snapshot intact, run `replay_earlier.py` as shown above to verify every file against `work/earlier.json`. Adding `--rebuild` to that queued command makes a new copy under `work/replay-a/`, sets the original workspace import paths and renders the old cut there. The procedure checks the resulting movie against the first master’s SHA-256. A previous replay directory is always left intact.

`work/binding.json` documents the current master’s source fingerprints, encoding settings and checks across all three independent keyframes. `work/page-geometry.json` records letter spacing and the closest approach to each returning paper edge. `work/final-build.json` identifies the retained segments and the insertion. Keep the comparison, archive and production records local.

## Verification and recovery

`verify.py` checks the container’s color box, H.264 stream headers, timing, complete sequential decode, end mark, decoded sound and contact offsets before promoting the file. `proofbook.py` creates small-screen sheets for both sides of each visible line and each sound contact. `review/final/` holds the inspection images, delta measurements and loudness log. `work/final-build.json` and `work/final-verified.json` record the encode settings, file hash and measurements. The equivalent files have the pass name `proof` or `preview` for smaller versions.

Use `build.py final --verify-only` inside the same queue invocation to check the native output again. `proof` and `preview` also accept the flag. If encoding completed and inspection was interrupted, `--resume-audit` reuses the staged file after comparing the stored hash and input fingerprints. A change outside the selected movement or a change to the score calls for a fresh full-film encode using `build.py final`. Frame numbering in the excerpt’s inspection notes stays on the 45-second clock.

In each inspection folder, `score-map.png` puts the actual decoded changes, measured audio level and planned reading spans on the same nine-second grid. `detail-proof.png` shows native crops around the fifteen selected movements. Each crop is shown at one display pixel per decoded picture pixel. The excerpt shows just the five relevant moments. The brand check compares the final shape, core color and first and last held images against the original digital artwork.

The supplemental `review/final/transport.json` compares complete pre-encode stereo windows with the decoded output around several cues. It measures transport through the AAC and MP4 stages. `review/final/phase.json` uses the same isolated contacts as the direct measurement, giving less weight to the loudest repeating notes. This second check leaves the original confidence flags in `matches.json` intact.

After the three completed passes, run `.venv/Scripts/python.exe -B -X utf8 projects/deepl/signoff.py` from the workspace. It compares the files with their encode receipts, the text and cue plans with the final notes, and the cover with the image extracted from the master. The combined receipt is `work/delivery.json`. To refresh the line review used by this check, save the UTF-8 output of the review command above in `work/line-review.json`.


The receipt records the full MP4 tracks and reads the progressive clock directly from the H.264 sequence parameter set. Both give 60 frames per second. The one-packet Annex B probe in `work/final-verified.json` serves to confirm color and profile. Its guessed frame rates are unreliable for timing that short sample.



The unchanged frames 753–792 and 986–992 share groups with the new motion and were compressed again from the original vector source. Their measurements are in `work/adjacent.json`. All frames outside those two groups kept their encoded bytes. The one-time comparison script `experiment/edge_quality.py` reads the earlier and final masters under the same queue.


