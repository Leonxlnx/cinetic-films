"""Shutter directions and exposure integration for 60 distinct positions/s.

Angles are fractions of a 16 2/3 ms frame, expressed in degrees.
There is never an exposure across an edit boundary. Fast letter sweeps have
a soft centre-weighted shutter. The pressure on the printed page is defined
by a moving continuous field; use a shorter exposure for ink than for paper.
"""
from functools import lru_cache
from collections import Counter
import math
from pointershutter import refine

FPS=60
LENGTH=2700
STOP=2583
# The status dot, rectangle, note header, assignment and printed h are
# material match cuts. Sampling the other scene would make an unintended fade.
CUTS=(0,600,1196,1955,2087,2567,2583,2700)

# Inclusive positions, angle, centered exposure count.
DIRECTIONS=(
    (1,17,80,3,'Opening stroke'),
    (18,51,78,3,'Words separate and make room for the caret'),
    (111,118,64,3,'Blade builds'),
    (119,133,70,1,'Analytical shutter on the opening blade'),
    (134,147,69,3,'Name arrives'),
    (199,229,83,3,'Editors out of type'),
    (266,279,68,3,'Editors head towards the channel'),
    (280,297,75,5,'Turn call into channel'),
    (298,325,91,5,'Call header arrives'),
    (326,347,74,3,'Approach the headphones'),
    (355,360,68,3,'Button acknowledgment'),
    (361,383,83,3,'Call opens'),
    (384,401,61,3,'Ravi joins'),
    (402,443,77,3,'Move into the AI notes control'),
    (461,479,60,3,'Open the menu'),
    (488,527,79,3,'Into the confirmation'),
    (549,573,72,3,'Zoom to the active status disc'),
    (600,625,88,5,'Status disc across the incoming T'),
    (626,652,77,3,'Unroll the deadline'),
    (686,743,84,3,'Voice ridges coil into covers'),
    (775,786,72,3,'Separate the two proposals'),
    (787,803,63,5,'Each cover releases a word of the question'),
    (804,812,72,3,'Question between designs'),
    (874,879,69,3,'Designs return to the center'),
    (880,890,62,5,'Recover the two halves of the question'),
    (891,906,75,3,'Pair aligns with screen share'),
    (914,944,80,3,'Share window is revealed'),
    (968,996,81,3,'Choose the pencil'),
    (1033,1077,73,3,'Return from the pencil control'),
    (1087,1143,58,5,'Keep the moving nib visible'),
    (1145,1175,61,3,'Lift the nib'),
    (1181,1194,58,3,'Writing runs out'),
    (1197,1229,71,3,'The mark becomes the word'),
    (1317,1340,72,3,'Return to the call'),
    (1341,1347,47,9,'First word leaves the moving window'),
    (1348,1353,58,7,'The huddle comes up out of the window'),
    (1354,1367,61,3,'Finish the clause'),
    (1374,1396,61,3,'One speaker leaves'),
    (1401,1452,76,3,'Move to Leave'),
    (1469,1512,83,3,'The article changes hands'),
    (1618,1643,89,5,'Crease between two clauses'),
    (1644,1661,67,3,'Writer and task'),
    (1714,1739,73,3,'Notes expands'),
    (1740,1773,82,5,'The counter opens into the next page'),
    (1775,1808,59,3,'Continue the sentence'),
    (1834,1879,72,3,'Reveal the thread'),
    (1900,1932,65,3,'Pointer takes the card'),
    (1955,1978,68,3,'From card to canvas'),
    (1990,2023,70,3,'Make the decision readable'),
    (2087,2117,71,3,'The task stays in view'),
    (2128,2177,56,3,'Passing the task'),
    (2178,2183,56,3,'The amber mark closes around the choice'),
    (2189,2195,64,3,'Send the first clause away'),
    (2196,2208,64,7,'Carry the article between clauses'),
    (2209,2220,58,3,'Reveal the gap in the conversation'),
    (2255,2263,56,3,'The free end of the mark turns toward print'),
    (2264,2333,68,3,'Carry print out of the action'),
    (2334,2362,76,3,'Complete the line'),
    (2381,2418,48,3,'The rising phrase'),
    (2433,2454,48,3,'Pull back from the moving screen'),
    (2485,2522,66,3,'Finished print'),
    (2549,2566,79,5,'Register the masthead with the title'),
    (2567,2581,78,3,'Settle the editorial title'),
)
assert all(a<b and 0<angle<=180 and n in (1,3,5,7,9) for a,b,angle,n,_ in DIRECTIONS)
assert all(a[1]<b[0] for a,b in zip(DIRECTIONS,DIRECTIONS[1:]))

@lru_cache(maxsize=LENGTH)
def exposure(f):
    if not isinstance(f,int) or not 0<=f<LENGTH:raise ValueError(f)
    if f in CUTS:return ((float(f),1),)
    angle,n=53.,1
    for a,b,width,count,_ in DIRECTIONS:
        if f<a:break
        if a<=f<=b:
            angle,n=width,count
            break
    angle,n=refine(f,angle,n)
    radius=n//2
    # Quadrature includes the centre. Leave half a sampling interval
    # at either end of the shutter opening.
    return tuple((f+i*angle/(360.*n),radius+1-abs(i)) for i in range(-radius,radius+1))

def summary():
    steps=Counter(len(exposure(i)) for i in range(LENGTH))
    counts=sum(k*v for k,v in steps.items())
    print('positions',sum(steps.values()),'samples',counts,'exposures',dict(steps))
    for f in range(LENGTH):
        passes=exposure(f)
        assert f in [s for s,_ in passes]
        assert all(abs(s-f)<.25 for s,_ in passes)
        assert abs(sum((s-f)*w for s,w in passes))<1e-8
        assert not any(min(passes)[0]<cut<max(passes)[0] for cut in CUTS)

if __name__=='__main__':summary()
