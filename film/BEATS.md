# One rotation

A developer needs a globe where city lights follow the sun.
A convincing daylight globe can still be wrong. Lights stranded on its day side give the viewer the test.
They enable Persistent mode. One request lasts through multiple attempts.
Codex builds the mesh, checks the lighting, catches the error, and corrects it.
The viewer scrubs through dusk. The horizon from the first shot comes back full of lights.

## Direction

A day passing on a single object makes persistence visible. A search montage and a dashboard count-up would both hide the work.
The circle of the Earth travels through the send control, switch, dial, and working demo. OpenAI Sans moves in short, masked phrases.
The camera goes through the switch to change scale. A custom shader handles focus, lens response and material, as the same object changes from a round control to a lit sphere. Blue is the active state. Gold is the reward.

## Music map

At 130 BPM every four beats take 24/13 seconds. Frame numbers come from absolute times.
| Beats | Composition | Picture and connection | Sound |
|---|---|---|---|
| 0–8 | Orbital panorama | Start over the unlit horizon. A question resolves as the camera pulls into the composer. | Opening phrase, depth |
| 8–12 | Product | Type the end of one request. The camera follows the pointer toward the model. | Laptop keys |
| 12–16 | Detail | The model menu opens. Compress the switch under the cursor. | Small click, breath |
| 16–20 | Extreme macro | The thumb travels. Lens the rim of the active switch. | Switch, first full kick |
| 20–24 | Title | The active control carries the name of the feature. | Groove opens |
| 24–28 | Product | Return to the composer and send. | Press |
| 28–32 | Dial | Time begins to spool from the action. | Clock mechanism |
| 32–40 | Full bleed | A globe grows through meridians. The dial marks become its grid. | Bass figure |
| 40–48 | Inspection | Move from the lit preview to the daylight check. Show the problem. | Receding ticks |
| 48–56 | Diff | Reverse the daylight mask. Check again. | Short mechanical taps |
| 56–64 | Preview | Scrub forward. The same side of the globe goes dark. | Slider |
| 64–72 | Flight | The result fills the screen. Skim the lights. | Full bed |
| 72–80 | Return | Complete the thought above the returning horizon. | Release |
| 80–end | Signature | The sphere yields to the real product mark. | Music decay |

## Devices and poster frame

The one-line story is that a promising globe looks finished until a daylight check catches the city lights, then Codex corrects the mask so the viewer can move the finished world from noon to night.

The poster frame inside the movie is **1830**. At 30.50 seconds the lights on the night side fill the foreground and sunlight arrives on the left. The separate cover uses the same camera, the night map and a new title composition. The scale change runs from a thumb-sized control to a full planet. The curved blue edge recurs as atmosphere, glass, escapement and meridian.

## Join test

Numbers are zero-based at 60 fps. The frame ranges include the lead and settle. All transitions stay in the same camera sequence. There are no hard picture cuts.

| Frames | Outgoing subject | Incoming subject | What carries across | Move | Timing |
| --- | --- | --- | --- | --- | --- |
| 163–249 | Horizon | Prompt | Round Earth contracts to the send control | Camera pullback | Beat 8 with a catch after it |
| 315–373 | Prompt | Picker | Selected model and cursor | Push into detail | Press just after 12 |
| 398–490 | Menu | Glass switch | Sliding thumb and blue rim leave the menu plane | Material change | Press at 15.92, latch at 16.35 |
| 488–593 | Glass switch | Feature name | Switch turns flat, slides left and reveals type | Pull and reveal | Beat 20 |
| 626–684 | Feature name | Composer | The illuminated switch returns to the Persistent indicator | Match position | Beat 24 |
| 720–808 | Send | Working | The center becomes a blue pin, the rim opens into the bezel | Radial separation | Press at 26.24, mechanism at 28.28 |
| 827–909 | Working | Elapsed time | Dial accelerates under changing numerals | Type substitution in the dial | Ticks accelerate through 32 |
| 915–1078 | Dial | Globe | Aperture opens on blue meridians, filaments meet the surface | Push through the center | Musical dip near 34, reveal at 37.46 |
| 1044–1124 | Globe | Daylight check | Same moving globe becomes the preview | Reframe | Beat 40 |
| 1193–1267 | Failed test | Patch | Error row opens to reveal the faulty line | Resize and unfold | Beat 44 and a paper movement |
| 1358–1421 | Patch | New results | The two code rows return as the tests | Reverse the fold | Beats 50–52 |
| 1490–1568 | New results | Atlas | Globe and slider expand to fill the window | Enter preview | Beat 56 |
| 1697–1821 | Atlas | Night flight | City lights stay on the surface as the camera moves close | Orbital dive | Beat 64 |
| 1920–2055 | Night flight | Opening horizon | The skyline returns with the corrected lights | Coast into dawn | Beat 72 |
| 2134–2282 | Planet | Codex | The sphere recedes to the footprint of the real mark | Circular reveal | Final accent at 80 |

Darkness is the space in the example project. White is the workspace around it. The switch is blue when enabled. Red and green occur only in test results and code changes. A return to the same white canvas closes the story. The five flight and interface changes share a light source or a physical object across the change.

## Review and fixes

- **Picture pass.** Refined the switch reflection and the contact shadow. Cut back the atmosphere, preserved the color of small city lights and restored visible cloud relief. Reworked the test panel into a single expanding contour, fixed a text mask and cleaned the edge where the Codex mark takes over from the planet.
- **Motion pass.** Latched the elapsed minutes to whole frames, eased the clock aperture, moved the handoff point under the switch and removed the dip in horizon height at the exit. Followed the slider with the pointer tip at every camera scale. Added a rotating field of 23,328 instances to the mesh reveal, with a different arrival time and direction for each.
- **4K pass.** A rounding overshoot near the view axis made a single invalid input to the glow pyramid. This appeared as local flashes in frames 195, 198, 1719, 1733, 1750, 1755, 1762 and 2194. Clamped the view cosine in the Earth shader and added a GPU guard before bloom. Added a three-frame local flash check to the portable review tool. Tested that it finds these defects in the old encode.
- **Send pass.** Kept the pressed control in view longer and let its rim separate into the first rings of the dial. Used ten subframes in the rapid traversal. Shortened the fading interface and held the center solid until the ring opens.
- **Sound pass.** Compared recordings, found the phrase boundaries, cut to the recording's closing cadence, lowered the bed before the biggest movements, and measured the final stereo mix. Earshot and FFmpeg measured the original full-resolution mix. A second review covered the full soundtrack by ear on a mono downmix of the revised release. The keyboard, switch and clock remain distinct as the arrangement builds.
- **Switch and dial revision.** Removed the glow ring and excess travel from the toggle. The seated ceramic thumb has an engraved infinity mark, a tight contact shadow and a polished blue edge. Replaced the many overlapping ridges of the clock with a fitted face, twelve hour indices, sixty divisions and a single blue progress arc. The logo, soundtrack and globe flight retain their original timing.

I decoded the revised 1080p and 4K files at 60 fps. Each has 2,400 frames. Neither scan found a local flash, missing timestamp or repeated-frame pattern. The isolated change at frame 897 is a skipped minute in the accelerated counter. The changing readout also crosses the motion threshold several times between frames 865 and 885. The dial remains in motion. The edge-to-edge crop at 29.5–31 seconds is the flight over Earth. The name of the mode and final product identification are intentional low-motion intervals.

The original encode used the Rec.709 matrix and limited range. I added matching transfer, primaries and sample-aspect information in the H.264 metadata. The encoded picture slices, audio and presentation timing were checked against the prior versions. Both masters signal square pixels, limited Rec.709, progressive H.264 and 48 kHz stereo AAC.

The frame review (`../delivery/Review/codex/index.html`) links the 1080p movie to its 51 sound placements. Comparing the edited takes against the encoded mix yielded 43 strong matches within one 48 kHz sample of the intended timeline. The remaining eight are less distinct in the mix, so I kept the authored timings after listening. A cue can have an intentional offset from the nearest full video frame. The final mix measured −14.4 LUFS integrated and −1.7 dBTP.
