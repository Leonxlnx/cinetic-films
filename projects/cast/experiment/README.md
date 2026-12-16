# Private ordering study

Scored passage (`quick-private.mp4`) · Turn, frame by frame (`quick-frames.png`) · Reading-size passage (`quick-decoded.png`) · Measurements (`quick-proof.json`)

This is the short comparison requested after the full Raycast screening. Everything generated for it is confined to this directory. The earlier approved edition and the exact materials for these experiments have been preserved in earlier. The production edition later adopted the quick turn. These private scripts use the preserved inputs.

The suggested addition is **“Most recent first.”** The two letters at the head of *fill* leave their line and land in *first*. The turning letters underneath follow their horizontal position. The most recent venue takes the first slot of this particular invitation. There is no added label in the app and no change to the actual query, placeholders, controls, copy order, keyword or second draft.

The first rows of `types.png` compare the approved treatment and three ways to add labels next to the explicit placeholders. The bottom row is the original heading proposal. I prefer the latter for clarity. It keeps both values full size and leaves one thing to read at a time. `compare-turns.png` compares the movement before the final timing and spacing adjustments. The scored proof uses the shorter, tightened turn named `quick`.

## Read the passage

The proof starts at original frame 1472 and stops before frame 1824. The table follows the original 60 Hz clock. Indices start at zero and the last listed frame is included. Only the private excerpt boundaries have short audio ramps. All recorded and composed sounds retain their positions.

| Original frames | Seconds into proof | Moment |
| --- | ---: | --- |
| 1518–1579 | 0.767 | Let Clipboard History |
| 1601–1654 | 2.150 | fill in the blanks. |
| 1653–1671 | 3.017 | The pair breaks away and returns to a different word |
| 1672–1746 | 3.333 | Most recent first. |
| 1749–1838 | 4.617 | Type those three letters. The excerpt ends partway through this hold. |

The frame-by-frame sheet uses the movie decoder. The clearance test separately checks the original contour masks at eight positions per frame. The closest ink samples of the moving pair and the turning line stay 13 native pixels apart. The top margin never goes below 43 pixels across 153 measurements. [proposal.json](proposal.json) is a private copy of the complete editorial plan with the revised reading ranges. The plan checker reports 19 lines, 1,780 clear frames and no questions.

## Reproduce the passage on the studio workstation

Run from the root of the workspace. All inputs are local. Only the short section is assembled.

```powershell
.venv/Scripts/python.exe -B cinetic-studio/scripts/review.py --plan projects/cast/experiment/proposal.json --fps 60 --seconds 45
.venv/Scripts/python.exe -B projects/queue_run.py cast -- .venv/Scripts/python.exe -B -X utf8 projects/cast/experiment/proof.py quick --width 1280
```

[Credits and reconstruction notes](../credits.md) apply unchanged. This private proof retains the artist's requested 1000Handz.com credit in its comment. No publication is implied.

## Private review on 14 December 2026

This follow-up started at 03:02:41 UTC after the approved edition. The first comparison of 84 stills finished at 03:13:22 UTC. The heading approach was selected for the scored study at 03:14:57 UTC. Four tighter turn studies followed at 03:21:30 UTC. I increased the top margin and eased both ends of the moving seam. The proof ran through the queue at 03:25 UTC and took 47.59 seconds.

The resulting 5.866667-second excerpt has 352 native times at 1280 × 720, with 622 underlying drawings and seven independent seek comparisons. All five existing contact references match at their expected samples in the decoded stereo program. I inspected the extracted pictures and listened to the excerpt. The master and all 41 frozen rendering inputs retain their original SHA-256 digests.

The short study is 1,724,346 bytes. Its SHA-256 is `7c48eeba47d56a5012512f69c3e1aace7e5684663dbc8503ddf6e0673619ac6b`.
