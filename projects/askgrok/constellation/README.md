# Grok Bot conversation

This section belongs to the director’s current cut. Its illustrative Slack exchange replaces the earlier monogram study for these shots. All names, messages, channels and dates are fictional. No account is involved.

## Integration

With projects/askgrok on the Python import path, pass the caller’s Skia canvas and absolute 60 Hz frame position to `constellation.render(c, f)`. It fills 1920 × 1080 logical units opaquely, accepts fractional times and preserves the canvas transform. The first shot owns frames 675 through 1067. Frame 1068 is the identical pose shared with the outgoing shot.

- `constellation.draw_question(c)` matches 675. Ari’s 136 px avatar starts at (214, 428). The question uses Lato Regular at 70 px with origin (384, 570).
- `constellation.draw_answer(c)` matches 970. The answer’s ink is centered on (960, 540). The text uses Lato Regular at 88 px.
- `constellation.draw_reply(c, text='', caret=1., button=None, press=0., copy=True, focus=1., show_target=True)` matches 1068 with default arguments. It returns the insertion x coordinate. The text begins at (300, 565) in Lato Regular at 70 px. “Invite the waitlist.” ends at insertion x 848.135. Set copy to false to omit the text, caret to 0 to hide the vertical stroke, and button to any value from 0 to 1 to control send activation explicitly. The arrow center is (1561, 540).
- `constellation.reply.interface(pg, ...)` draws that same control into an existing transparent or opaque Page without clearing.
- `constellation.conversation.CHANNEL_ORDER` contains FIRST, DAY, HOUR, YES, the 81 items in REPLIES, QUESTION and ANSWER in order. The 81 replies span 9:08–9:13 AM.

## Score cues

| Frame | Motion |
| --- | --- |
| 675 | Posted question |
| 682 | Reply light leaves Ari |
| 733 | A single lead splits to Eli and Maya |
| 765, 788 | Contact with Eli and Maya |
| 799, 807 | Both replies begin tracing the path to the answer |
| 815, 823 | The highlighted words leave the source text |
| 878, 885 | Friday and 10 AM ET join their matching positions |
| 893, 900 | The two light paths reach the Bot, with the larger accent at 900 |
| 970 | Clean centered answer |
| 972 | Connector departs beneath the profile |
| 1039 | Connector touches the insertion point |
| 1068 | Shared reply pose |

The light path is an editorial visualization. The team, thread and compact reply field are an enlarged reconstruction of the supported interaction. See [Grok Bot](https://grok.com/product/bot), [Team Bot setup](https://docs.grok.com/grok-bot/create-a-team-bot) and [Slack threads](https://slack.com/help/articles/115000769927-Use-threads-to-organize-discussions). The dark surface and isolated controls are art direction.

## Sources

The 16 adult portraits are fictional and were generated for this production. The source sheet is signal/source/people.png. The teal tile in product/profile-launch-tile.png uses the static round shape from Grok Bot’s profile picker and its teal color. The associated source is product/launch.py. The font is [Lato](https://www.latofonts.com/lato-free-fonts/) by Łukasz Dziedzic under the [SIL Open Font License](https://openfontlicense.org/open-font-license-official-text/).

Reaction graphics are [Twemoji 14.0.2 by Twitter and contributors](https://github.com/twitter/twemoji/tree/v14.0.2), licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The four SVGs are scaled intact within the UI. The source links and checksums are in reactions/sources.json and the license is in reactions/LICENSE-GRAPHICS.

## Verification

The reviewed contact boards are conversation (`boards/conversation.jpg`), convergence (`boards/convergence.jpg`) and reply (`boards/reply.jpg`). These are isolated poses. The accompanying checks do not export video.

Run `checks.py paths geometry native speed` through the shared project queue. It tests the 3D camera inverse, bright leading point positions, timing and text registration. The stages also test the three exact handoffs at half, two-thirds and full resolution, native Skia surfaces at 640 × 360, 1280 × 720 and 1920 × 1080, and a repeated frame after out-of-order sampling. The camera check samples geometry every half-frame without drawing it. The closest selected word is over 280 pixels from any frame edge. The closest leading point is over 90 pixels from any edge.
