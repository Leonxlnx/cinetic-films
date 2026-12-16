"""One source of truth for the demo, striker, MIDI, camera, foley and cue list.
All editor times in quarter notes at 123 bpm, 4/4. Zero-based step numbers in code.
"""
from math import *
from dataclasses import dataclass
from functools import lru_cache

BPM=123.
T=60./BPM
BEATS=100
FPS=60
FRAMES=round(BEATS*T*FPS)
DURATION=FRAMES/FPS
BED=20.
IN_POINT=.080+120.*T
LAST=92.
LAUNCH=8.
INTRO=.5
NAMES=('Closed Hat','Side Stick','Snare','Kick')
TABS=('Velocity','Offset','Length','Repeat','Pitch','Chance')
def clamp(x):return max(0.,min(1.,x))
def u(t,a,b):return clamp((t-a)/(b-a))
def soft(t,a,b):
    v=u(t,a,b)
    return v*v*(3.-2.*v)
def smooth(t,a,b,k=2.16):
    x=u(t,a,b)
    return x**k/(x**k+(1.-x)**k)
def arrival(t,a,b,k=4):return 1.-(1.-u(t,a,b))**k
def mix(a,b,x):return a+(b-a)*x
def pulse(t,c,w):return exp(-((t-c)/w)**2)
def ramp(t,knots):
    if t<knots[0][0]:return knots[0][1]
    for (a,x),(b,y) in zip(knots,knots[1:]):
        if t<=b:return mix(x,y,smooth(t,a,b))
    return knots[-1][1]

CREATE=5.59
# The four clicks land just ahead of the playhead.
ACTIVATE=(
 (7.72,3,0,112),(8.64,3,4,112),(9.63,3,8,112),(10.50,3,11,112),
 (11.54,1,0,103),(12.18,1,3,103),
 (12.93,0,2,99),(13.37,0,6,99),(14.24,0,10,99),(15.12,0,14,99),
 (36.77,2,4,111),(38.72,2,12,111),
)
TRIM=(16.52,18.12)
VEL=(40.14,40.93)
REPEAT_TAB=43.61
REPEAT=(45.11,46.62)
def detents(section,count):
    start,end=section
    return tuple(mix(start,end,.5-sin(asin(1.-2.*(k+.5)/count)/3.)) for k in range(count))
def span(b,i):
    return round(mix(16,7,soft(b,*TRIM))) if i==1 else 16
def repeat(b,i,j):
    return 1+round(3*soft(b,*REPEAT)) if i==2 and j==12 else 1
def velocity(b,i,j):
    for t,x,y,v in ACTIVATE:
        if b>=t and i==x and j==y:
            if i==2 and j==4:return round(mix(v,46,soft(b,*VEL)))
            return v
    return 0
def display_beat(b):
    # Latch discrete controls to the nearest 60 Hz frame. Motion is sampled independently.
    return (floor(b*T*FPS+.5)+.5-1.e-7)/(FPS*T)
def editing(b,i):
    return (i==1 and TRIM[0]<=b<TRIM[1]) or (i==2 and (VEL[0]<=b<VEL[1] or REPEAT[0]<=b<REPEAT[1]))
def playhead(b,i):
    if b<LAUNCH or editing(b,i):return -1
    return floor(4.*(b-LAUNCH)+1.e-6)%64%span(b,i)
@dataclass(frozen=True)
class Note:
    beat:float
    row:int
    column:int
    v:int
    roll:int

@lru_cache(maxsize=1)
def score():
    ev=[]
    for step in range(round(4.*(LAST-LAUNCH))):
        b=LAUNCH+step*.25
        for row in range(len(NAMES)):
            j=playhead(b,row)
            if j<0:continue
            v=velocity(b,row,j)
            if not v:continue
            n=repeat(b,row,j)
            for k in range(n):
                ev.append(Note(b+.25*k/n,row,j,v,k))
    return tuple(sorted(ev,key=lambda q:q.beat))

def flicks():
    return (CREATE,*[t for t,*_ in ACTIVATE],TRIM[0],VEL[0],REPEAT_TAB,REPEAT[0])

def struck(b,i,j,width=.225):
    # No sampled envelope. The press and return are evaluated in continuous time.
    if b<LAUNCH:return 0.
    k=floor((b-LAUNCH)*4.)
    e=LAUNCH+k*.25
    if playhead(e,i)!=j or not velocity(e,i,j):return 0.
    rate=repeat(e,i,j)
    p=(b-e)%(0.25/rate)
    w=width/rate
    return max(0.,(1.-clamp(p/w))**2.23)

