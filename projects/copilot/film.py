"""Two sides. The print, actual code and two Tab actions share one 60 Hz clock."""
from stage import *
import overture,entry,divide,hint,traverse,transfer,register,signet
START=0
END=signet.FINISH
PARTS=[
    ('imprint',0,134),
    ('decision',134,249),
    ('workbench',249,entry.PICK),
    ('first-edit',entry.PICK,divide.BEGIN),
    ('two-counts',divide.BEGIN,558),
    ('other-half',558,685),
    ('arrow',685,divide.NEXT),
    ('suggestion',divide.NEXT,hint.JUMP+1),
    ('leaf',hint.JUMP+1,1160),
    ('iris',1160,traverse.LAND),
    ('review',traverse.LAND,register.PRESS+1),
    ('one',register.PRESS+1,register.PRESS+89),
    ('alignment',register.PRESS+89,1780),
    ('impression',1780,signet.HERO),
    ('return',signet.HERO,2186),
    ('reverse',2186,2365),
    ('name',2365,END)]
assert all(a[2]==b[1] for a,b in zip(PARTS,PARTS[1:]))

def base_samples(k,n):
    if n<=1:return 1
    if 1591<=k<1607:return round(n*3.35)
    if 1834<=k<1936:return n+1
    if 2355<=k<2405:return max(2,n//2)
    if 19<=k<44 or 80<=k<98 or 929<=k<960:return n+2
    if 1494<=k<1516 or 1578<=k<1624:return n+3
    if 1148<=k<1179 or 1225<=k<1236:return n+1
    if 0<=k<124 or 128<=k<190 or 224<=k<276:return n
    if 306<=k<365 or 438<=k<551 or 556<=k<625 or 658<=k<771:return n
    if 780<=k<850 or 855<=k<924:return max(2,n-1)
    if 924<=k<967 or 1000<=k<1034:return n
    if 1034<=k<1318:return n
    if 1328<=k<1490:return max(2,n-1)
    if 1490<=k<1527 or 1541<=k<1712:return n
    if 1834<=k<1947 or 2097<=k<2356:return n
    return 1

# The moving cuts and stamped numbers cover very different distances per
# frame. Native 60 Hz counts are derived from camera-space velocity followed
# by a comparison with 36 to 192 exposure references on the fast edges.
# The shutter centre and opening below remain common to all resolutions.
NATIVE=[
    (0,5,10),(15,20,14),(20,28,32),(28,41,46),(41,51,32),(51,80,24),
    (80,99,20),(99,108,10),
    (230,240,12),(240,253,24),(253,270,16),(270,281,10),(306,357,12),(357,369,8),
    (476,530,10),(560,601,10),(698,706,12),(706,713,22),(713,745,36),(745,750,14),
    (787,834,16),(866,906,18),(933,962,16),
    (1007,1037,10),(1037,1093,12),(1093,1250,18),(1250,1304,12),
    (1331,1370,10),(1434,1472,10),(1490,1519,21),
    (1577,1590,22),(1598,1603,56),(1603,1613,26),(1613,1615,48),
    (1615,1620,88),(1620,1624,36),(1624,1627,16),
    (1664,1695,14),(1936,1955,5),(2086,2098,4),(2110,2161,9),(2210,2332,10),
]
MINIMUM={k:m for start,stop,m in NATIVE for k in range(start,stop)}

def time_samples(k,n):
    base=base_samples(k,n)
    if n<6:return base
    return max(base,MINIMUM.get(k,1))

def shutter(k):
    if 1024<=k<1310:return .41
    if 1490<=k<1555:return .44
    if 1579<=k<1680:return .49
    if 2190<=k<2356:return .565
    return .502

class Film:
    def __init__(self,width=960,scale=1.,edition=0):
        self.lens=Device(width,scale)
        self.stage=Stage(self.lens)
        self.edition=edition
    def expose(self,t,tm):
        st=self.stage
        q=t*60.
        k=round(tm*60.)
        if k<363:overture.intro(st,q)
        elif k<divide.BEGIN:entry.first_edit(st,q)
        elif k<divide.NEXT:divide.movie(st,q)
        elif k<=hint.JUMP:hint.hint(st,q)
        elif k<traverse.LAND:traverse.passage(st,q)
        elif k<signet.HERO:transfer.contact(st,q)
        else:signet.signature(st,q,self.edition)
    def frame(self,k,samples=4):
        t=k/60.
        return self.lens.output(self.expose,t,time_samples(k,samples),span=shutter(k))
