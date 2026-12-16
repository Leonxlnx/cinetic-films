# Track it once — Triage study

Private alternate for the duplicate suggestion. The comparison sheets use **triage** for the approved version, **duet** for this study. Each label is a frame in the 60 Hz film.

Scored insert B (`b.mp4`) lasts 5.75 seconds, using frames 312–656 and the corresponding section of the approved mix. The picture changes only in 342–495. The sound is a sample-trimmed excerpt with a fresh AAC encode for this short file. This recording, the interface references and all third-party materials have the same [credits](../credits.md) as the parent film.

- Comparison (`b-compare.png`) pairs the existing art on the left with the new art on the right.
- Overview (`b-small.png`) follows the new sequence. The native duplicate choices stay at frames 569 and 650.
- Entrance (`b-in.png`) examines the complementary cuts through the word duplicates.
- Shared text (`b-join.png`) checks the two titles’ real common phrase. The two surfaces turn edge-on. A single contour reopens at full size and remains clear around frames 389–406.
- Handoff (`b-turn.png`) shows how the interior of duplicates becomes the live Duplicate of label.
- Decision (`b-act.png`) shows the lower-case y becoming the capital Y. The Inter outlines have matching shoulders. The shorter capital stem is subdivided to match the lower-case curve controls. The final path agrees exactly with the Y in You choose.

The enlarged two-line issue comparison is editorial. The interface after the comparison is the same reconstructed one in the approved version. The fold in the two matching endings communicates the suggestion. A team member still has to make both choices.

## Private reconstruction

From the workspace root, the following command rebuilds the contact sheets and 345-frame excerpt. It writes within this directory.

```powershell
.venv/Scripts/python.exe -B projects/queue_run.py cycles -- .venv/Scripts/python.exe -B projects/cycles/experiment/trial.py duet b
```

The earlier `a-*.png` files and `duet_a.py` document the first private proposal. The director requested a longer, sharper shared line and a more immediate transition into You choose. B uses `duet.py`, `choice.py` and the short exposure windows in `watch.py`.

The scored insert passed strict full decoding at 960 × 540 and 60 Hz. Its SHA-256 digest is `d190537c4894e85f8ec436ab8c0d679519c0e62609068277dabfea6477223f4d`. The approved parent film and preview were independently rechecked against their original hashes.
