"""A common clock for the sound file, the playhead and the active drag."""
from mathcut import *

BPM=124
BEAT=60./BPM
LEAD=.030
OFFSET=.037
IN_BEAT=505
LENGTH=20
PULL=72.20
LET_GO=74.72
JUMP=8

def seconds(beat):return LEAD+BEAT*beat
def sample(beat):return round(SR*seconds(beat))
def frame(beat):return FPS*seconds(beat)
def hit(beat):return round(frame(beat))
def beat_of(f):return (f/FPS-LEAD)/BEAT
def head_beat(b):return 444.+b-JUMP*velvet(PULL,LET_GO,b)
def position_at(f):return (head_beat(beat_of(f))-IN_BEAT)/LENGTH
def clock_at(f):return position_at(f)*LENGTH*BEAT
def stamp(seconds):
    n=max(0,int(seconds*100.+1e-5))
    return f'{n//6000:02d}:{(n//100)%60:02d}.{n%100:02d}'

if __name__=='__main__':
    for b in [0,*range(4,66,4),70.5,71,71.5,72,PULL,73,74,LET_GO,75,76,78,79,80,82,84,86,88,89,90]:
        f=hit(b)
        print(f'{b:6.2f} {f:4d} {f/FPS:6.3f}',(stamp(clock_at(f)),round(160+1600*position_at(f))) if b>=62 and b<=85 else '')

