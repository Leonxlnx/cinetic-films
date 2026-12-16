# Slack huddles

Private production record for the independent educational study. The release description and permissions are in [credits.md](credits.md). The full film uses simulated controls and fictional work. The example assumes an enabled paid Slack plan, internal teammates, and the desktop app on macOS or Windows for drawing.

## Files

| Item | Bytes | SHA-256 |
| --- | ---: | --- |
| [Finished film](https://raw.githubusercontent.com/Leonxlnx/cinetic-films/main/Slack-Huddles-Before-Noon.mp4) | 29,397,725 | `fbd5674b649d497468683e382f6228480199e0dede8b46e95d46d4f987f6207f` |
| JPEG at frame 1148 (`poster.jpg`) | 430,427 | `a56ac8bb4da622b944f65942653313d7d3666a6ec723f3af7153571415f78c59` |
| 540p workprint (`preview.mp4`) | 12,010,580 | `20fea3ad94e269fb0b8a8f0cd08b4298b6cc29b3e84f2c4ce108098737b4fe60` |
| [Earlier film](https://raw.githubusercontent.com/Leonxlnx/cinetic-films/main/Slack-Huddles-Before-Noon.mp4) | 29,288,437 | `9c78f794ef864020d989ebe36dafbf5d01087348e6a950c075540c0eb0d600a9` |
| First scored proof (`proof/blue.mp4`) | 1,575,739 | `47ae82ee31cce8af2eabdb3dac30cfe634a88b7ffb0f6028387cc6aa37203f14` |

The [archived version](https://raw.githubusercontent.com/Leonxlnx/cinetic-films/main/Slack-Huddles-Before-Noon.mp4) remains available with its original verification (`earlier/VERIFY.md`), source, references, chapters and reports. The archive guide (`earlier/RESTORE.md`) describes the 708-file checksum test and how to rebuild in an independent directory. A temporary offline restore reproduced its original native drawing fingerprint and read a shared audio source.

## Selected freehand treatment

The action item leaves the canvas before the graphic intervention. One voice releases an amber stroke. It circles “blue cover,” gathers the blue from those words and lands on the i in “print.” The checkbox stays open. This editorial animation adds no operation to the reconstructed Slack controls.

| Native position | Time | Review |
| --- | ---: | --- |
| 2134 | 35.567 s | A warm drop leaves the waveform (`proof/selection-1.png`) |
| 2184 | 36.400 s | The amber loop closes (`proof/selection-2.png`) |
| 2209 | 36.817 s | The second voice has colored the choice (`proof/freehand-detail.png`) |
| 2281 | 38.017 s | Blue follows the opening loop (`proof/selection-3.png`) |
| 2295 | 38.250 s | Ink meets the dot of the i (`proof/print-detail.png`) |
| 2314 | 38.567 s | The original movement resumes (`proof/selection-4.png`) |

The four phone comparisons (`reports/selection.json`) place the earlier master, selected master and selected preview side by side at 320 × 180. Native crops verify that the mark clears the words and lands on the letter. The [geometry study](experiment/clearance.json) sampled 1,360 positions. Both edges have at least 9.2 native pixels of clearance during the reading interval.

The edition record (`reports/edition.json`) shows that the native source CRCs differ only from 2134 through 2313. The other 2,520 source records match. All 2,220 video packets in five untouched chapters carry identical encoded payloads, timestamps, durations and flags. The affected chapter from 2087 through 2566 was encoded as a unit. Slight H.264 residuals are measurable outside the new mark within this chapter. At 2314, for instance, the two decoded 320-pixel images differ by a mean absolute 0.0072 RGB units out of 255.

The new preview (`preview.mp4`) is a 960 × 540 rendering from the selected source. Its 352 raw positions from 2048 through 2399 agree with the approved treatment study (`experiment/return.mp4`) before encoding. The earlier preview predated the paper curl correction in the approved native master. That correction is now present in both sizes. All 19 lines, their reading intervals, the poster, the soundtrack and the 45-second running time are unchanged.

## Image checks

- The master receipt (`reports/master-receipt.json`) covers six independently encoded chapters and a full decode with fatal codec errors enabled. All six share one AVC configuration. No decode errors.
- The technical record (`reports/technical.json`) verifies 2,700 progressive positions over exactly 45.000 s at 1920 × 1080 and 60 fps. Every position advances by 1,000 ticks on the 60,000 Hz clock. The H.264 High stream is 4:2:0, limited Rec. 709 with square pixels. The MP4 begins with its movie index. The container and AVC bitstream both specify 1/1/1 with the full-range flag clear.
- The decoded review (`reports/master/index.html`) found no errors, irregular timestamps, doubled cadence, local flashes or near-solid runs. The seven isolated peaks correspond to the expanding insertion point at 111 and 112, four intentional cuts at 600, 1196, 2087 and 2567, and the change from white to warm paper at 2377.
- The centered title holds from 2583 through 2699, a full 117 frames or 1.95 s. All source frames in that hold have CRC32 `145b36b6`. The decoded letter bounds stay at x 321–1598 and y 462–617. Minor H.264 residuals are visible in pixel differences. The largest mean adjacent change is 0.001593 luma units. At most 51 pixels in a frame change by more than ten units. See the native title comparison (`proof/static-signature.png`).
- The poster comes from the decoded master, at presentation tick 1,148,000. It measures 49.453 dB RGB PSNR against the source image before JPEG compression. The fold detail (`proof/ink-on-paper.png`) shows the corrected contact at native scale.

The first ten reads (`proof/read-native-1.png`) and remaining nine reads (`proof/read-native-2.png`) show the visible first and last frame of each phrase. During the earlier master review the blue edge first crossed “decision” at 1629. Its final clear frame is 1628. The [edit map](edit.json) and playback page now use 1629 as the exclusive end. The initial review (`earlier/reports/master/first-review.json`) and correction record (`earlier/reports/read-correction.json`) preserve that change. The selected film retains that read window.

The first five contact studies (`proof/detail-native-1.png`) cover the headphones, notes menu, selection, confirmation and pencil. The middle set (`proof/detail-native-2.png`) follows the pen, raised lettering, departure, ink screens and the o becoming e. The last set (`proof/detail-native-3.png`) shows the hand cursor, task, transfer of print, four process inks and the masthead becoming the title. Each row samples three and one frames on either side of the labeled native point.

## Sound checks

All 2,111 AAC packets, including payloads, timestamps, durations, flags and priming, match the approved master. The encoded AAC stream SHA-256 is `60786ca4d4ea910f9e4e3b3f1673860272ed097b54fd46899a26b6fc8db1d0bb`. Its two 48 kHz channels begin at zero after 1,024 samples of encoder priming. The last packet contributes 384 samples to the program. A player respecting the packet durations plays exactly 2,160,000 samples per channel. The 640 trailing transform samples are excluded.

The decoded measurement (`reports/sound.json`) gives −14.594 LUFS integrated, −2.029 dBTP and a peak below −58 dBFS in the last 60 ms. The independent FFmpeg review measured −14.6 LUFS and −2.0 dBTP, with no offset. All 45 edited sounds matched directly in stereo and all 45 matched in mono. The largest reported absolute delay was 0.062 ms. The cue table (`reports/cue-timings.csv`) lists the versions, intrinsic attack, placement and detected position of each cue.

A separate music-subtracted check marked the repeating pitch as weak at frame 1382 due to a competing correlation peak. Its best match still measured zero delay. The direct full-mix result was 0.4308 correlation in stereo and 0.4551 in mono, both at zero delay. [matches.json](matches.json) contains only direct stereo evidence.
