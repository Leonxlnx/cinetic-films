"""Named picture contacts. Times are musical beats in the selected edit.
Only contacts with identifiable source audio appear in the match table.
The deliberate mute and the audible repetition have separate diagnostics.
"""
from pathlib import Path
import json
from timing import f
P=Path(__file__).resolve().parent

CUES=[
    (0,'The two ends of the sign meet at the first kick'),
    (1,'The last letter of “words” lands on the first backbeat'),
    (3,'A wave crosses the middle of “motion”'),
    (3.5,'The warm diagonal opens through “your”'),
    (5,'The baseline bends under “beat”'),
    (8,'The ribbons close into “Play” on a low note'),
    (9,'The two halves of “it” meet'),
    (10,'“Again” completes the first line'),
    (12,'“Kick” lands on the lilac field'),
    (14,'A second kick answers the marked word'),
    (15,'The folded selection turns from “word” to “Play”'),
    (16,'The playhead reaches the first kick in the score'),
    (18,'“Play” compresses on its linked kick'),
    (21,'The clap brings the second target into focus'),
    (23,'The clap label lands under “it”'),
    (24,'“Play” compresses on the downbeat'),
    (25,'The i and t meet on the backbeat'),
    (30,'The kick crosses into its new word'),
    (31,'“Play” receives its first clap'),
    (32,'The next kick goes to “it”'),
    (33,'“Play” closes on the next clap'),
    (35,'The last clap starts the gold shutter'),
    (38,'The first segment, “syl”, lifts from the line'),
    (38.5,'The middle segment, “la”, rises on the half beat'),
    (39,'The last segment, “bles”, takes its own stroke'),
    (42,'The pickup stops halfway between the two beats'),
    (46,'The e doubles in width as Hold reaches two beats'),
    (48,'The kick bends the baseline under “it”'),
    (49,'“Play” closes above the two crests'),
    (49.5,'The a lands in its new half-beat slot'),
    (50,'The stress falls on “gain”'),
    (52,'The live line enters the type editor'),
    (54,'The selection reaches the second letter'),
    (56,'The last timing pin lights'),
    (57,'One S replaces the selected P and l'),
    (60,'The pulse returns under “it”'),
    (61,'“Say” inherits the two-part clap'),
    (61.5,'The a lands ahead of the long stress'),
    (62,'The nine sections of ink prepare to open'),
    (64,'“It” strikes again as the field changes to lilac'),
    (65,'“Say” closes above the double crest'),
    (65.5,'The pickup lands on “loud”'),
    (66,'The swell passes to “er”'),
    (68,'“You” lands below the r in flight'),
    (70,'The pressure returns under “beat”'),
    (72,'The music starts to lose its lower frequencies'),
    (80,'The exact silent kick position returns with sound'),
    (81,'The two halves of “Play” fold in on the clap'),
    (81.5,'The pickup reaches “loud”'),
    (82,'The held syllable “er” unfolds'),
    (83,'“Play” takes the second clap of the bar'),
    (84,'“Play it again” returns to the plum field'),
    (85,'The last “Play” closes on the handclap'),
    (85.5,'The a lands once more on the pickup'),
    (86,'The light starts to move through “gain”'),
    (87.84,'The fabric catches as the two hooks approach', 'cloth'),
    (88,'The two stems close into the sign'),
    (89,'The final musical answer lands inside the lettering')
]
def rows():
    return [dict(frame=f(item[0]),action=item[1]) for item in CUES]
def write():
    r=rows()
    assert all(x['frame']<y['frame'] for x,y in zip(r,r[1:]))
    (P/'cues.json').write_text(json.dumps(r,indent=2,ensure_ascii=False)+'\n','utf-8')
if __name__=='__main__':write()
