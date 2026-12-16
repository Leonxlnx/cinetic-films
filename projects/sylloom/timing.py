"""Sample clock and edit. F uses nearest displayed video frame."""
FPS=60
R=48000
SPF=R//FPS
BPM=125
BEAT=R*60//BPM
FIRST=10*SPF
ORIGIN=2496
FRAMES=2700
LENGTH=FRAMES*SPF
def sm(b): return FIRST+round(b*BEAT)
def f(b): return round(sm(b)/SPF)
def sec(b): return sm(b)/R
def at(t): return (t*SPF-FIRST)/BEAT
def grid(t):
    # A displayed onset must be *on* the strike even if the beat is
    # a fraction of a frame later. Interpolate within each exact pair.
    q=at(t)
    lo=round(q)
    if t<f(lo):lo-=1
    return lo+(t-f(lo))/(f(lo+1)-f(lo))
from typing import NamedTuple
class PhraseFrames(NamedTuple):
    kick:int
    clap:int
    pickup:int
    hold:int
    backbeat:int
    end:int

def phrase_frames(start,relative=False):
    """The shared four slots after the word trade and the half-beat edit.

    Identify the actual sample position first and round only once per
    contact. Consecutive measures have different rounded stop lengths.
    """
    base=f(start) if relative else 0
    return PhraseFrames(*(f(start+b)-base for b in (0,1,1.5,2,3,4)))

def source_index(bar,beat=0): return ORIGIN+round((4*bar+beat)*BEAT)
def sample_into(clip,q):
    b,e,bar=clip
    return source_index(bar,q-b)
# beat in, beat out, actual source bar 
EDITS={
    'A':[(0,8,0),(8,32,8),(32,40,32),(40,48,46),(48,64,56),(64,72,68),(72,76,70),(80,88,68),(88,90,79.25)],
    'B':[(0,8,4),(8,24,8),(24,32,20),(32,40,36),(40,48,46),(48,64,64),(64,72,60),(72,76,62),(80,88,28),(88,90,79.25)],
}
# The picture trial keeps the clearer entrance of A and opens the high
# percussion at the name switch. Preserve complete four-beat groups.
EDITS['C']=[(0,8,0)]+EDITS['B'][1:]
EDITS['D']=EDITS['C'][:]
EDITS['F']=EDITS['D'][:]
# F2 retains the music edit. The live return starts on the first sample
# after a whole silent bar, and the last fabric contact is 3 dB closer.
EDITS['F2']=EDITS['F'][:]
def source_at(b,edition='C'):
    for clip in EDITS[edition]:
        if clip[0]<=b<clip[1]:
            return sample_into(clip,b)
