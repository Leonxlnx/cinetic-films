"""One time base for the recording, pitches, percussion, waveform and animation."""
from math import *
FPS=60
TEMPO=95
BEAT=3600/TEMPO
BAR=4*BEAT
ANCHOR=28
def fr(bar,beat=0.):return ANCHOR+((bar-1)*4+beat)*BEAT
def when(bar,beat=0.):return round(fr(bar,beat))
def barpos(frame):return (frame-ANCHOR)/BAR+1
def sec(frame):return frame/FPS
# The two physical strikes are separated by 11,887 original 48 kHz samples.
FIRST=0.0836
SECOND=0.33123
REC_LEAD=.035
REC_SEC=.734
PREROLL=.0012
START=REC_LEAD+SECOND-PREROLL
END=START+.155
FADE=.095
RECORDED_MODE=3256.
def hz(note):return 440.*2**((note-69)/12)
def note_name(note):return ('C C# D Eb E F F# G Ab A Bb B'.split()[note%12]+str(note//12-1))
def pitch_rate(note):return hz(note)/RECORDED_MODE
def pickup(note):return PREROLL/pitch_rate(note)
VOICINGS=[(65,70,74),(69,74,77),(67,72,76)]
CHORDS=[(0,0),(1.5,1),(2.5,1),(4,1),(5.5,1),(6.5,1),(7,2),(7.5,2)]
# The printed key pressure and the sound share these differences in level.
TOUCH_DB=(0.,-.8,-1.7,-.15,-.95,-1.85,.0,-.9)
def pressure(j):return 10**(TOUCH_DB[j]/20.)
def played(t,on,duration):return max(0,min(1.,t-on+1))*min(1.,max(0.,on+duration-t))
LEAD=[(when(2,i+1),n)for i,n in enumerate(VOICINGS[0])]
STACK=[(when(3,b),idx)for b,idx in CHORDS]
ALL_NOTES=[(when(3,b),n,round(BEAT*(.30 if b<7 else .22)))for b,chord in CHORDS for n in VOICINGS[chord]]
DRUMS=[(0,'Kick'),(1,'Snare'),(1.5,'Kick'),(2.5,'Kick'),(3,'Snare')]
def beatseq(first,count,hats=False):
    for bar in range(first,first+count):
        for beat,name in DRUMS:
            yield when(bar,beat),name
        if hats:
            for beat in (.5,1.5,2.5):yield when(bar,beat),'Hat'
DRUM_EVENTS=sorted([*beatseq(5,2),*beatseq(7,2,True)])
DROP=when(12)
RETURN=when(17)
SIGN=2598
CLOSE_RING=2512
def beatval(t):return (t-ANCHOR)/BEAT
def source_time(beat):return .345+beat*(60/TEMPO)
def flash(t,hits,release=8.,rise=.3):
    return max((exp(-max(0.,t-n)/release)*min(1.,max(0.,1.+(t-n)/rise)) for n in hits if -.5<=t-n<release*8),default=0.)
if __name__=='__main__':
    print([(b,when(b),round(sec(when(b)),2))for b in range(1,19)])
    print(LEAD,STACK,DRUM_EVENTS)
