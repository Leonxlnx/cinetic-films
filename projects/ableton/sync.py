"""Exposure controls derived from the exact authored drum-row states.

The music bed stays linear. Its unambiguous kick attacks are measured on the low
band. The standout event arrives on sixteenth 12 of each bar, one sixteenth
ahead of a straight fourth kick. The demo anticipates that same accent.
"""
from clockwork import *
from bisect import bisect_right,bisect_left

@lru_cache(maxsize=32)
def onsets(row,j=None):
    return tuple(q.beat for q in score() if q.row==row and (j is None or j==q.column))

def tail(b,seq):
    k=bisect_right(seq,b)
    return 32. if not k else b-seq[k-1]
def before(b,seq):
    k=bisect_left(seq,b)
    return 32. if k>=len(seq) else seq[k]-b
def attack(b,row,col=None,width=.36):
    events=onsets(row,col)
    h=tail(b,events)
    t=before(b,events)
    return max(1.-arrival(h,.0,width,2.4),soft(.077-t,0.,.077))

# A separate onset map for the physical transducer in the finished recording.
# It tracks measured syncopation. The visible editor remains the demonstration.
@lru_cache(maxsize=1)
def actuations():
    points=[]
    for bar in range(28,92,4):
        # The second kick of alternate bars is brought forward.
        for step in (0,4 if (bar-28)%8==0 else 3,8,11):points.append(bar+step*.25)
    return tuple(points)
def striker_clock(b):
    beats=actuations()
    last=tail(b,beats);nxt=before(b,beats)
    pressure=.046
    k=-nxt if nxt<pressure else last
    p=arrival(last,.024,.48,2.64)*(1.-soft(.205-nxt,0.,.205))
    return k*T,.341*p

