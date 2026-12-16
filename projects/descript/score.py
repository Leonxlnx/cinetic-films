"""Funk Trunk. Keep genuine phrasing, make three editorial holes."""
from cut import *
import subprocess as sp
AUD=BUILD/'score.wav'
# First four bars keep the original invitation and first horn. The voice
# replaces the next bar and an in-breath. Restart on a real brass downbeat.
# A final comparison removes two bars of bed, interrupted by one pickup.
PARTS=[
    # in / exclusive out in picture frames, recording at intended bar
    (0,432,0.0),
    (612,1188,81.6),
    (1188,1764,52.8),
    (1764,1908,62.4),
    (1980,2052,156.0),
    (2124,2700,170.4),
]
PLAY=((RAW_PLAY,FULL),(UP_PLAY,UP),(DOWN_PLAY,DOWN))

def music_file():
    guard.budget(ROOT,10)
    path=SOURCE/'funk-trunk.mp3'
    x,sr=sf.read(path,dtype='float32')
    assert x.ndim==2 and x.shape[1]==2
    from scipy import signal
    if sr!=SR:x=signal.resample_poly(x,SR,sr,axis=0).astype('f')
    return x

def edge(x,n,fade_in=False):
    if n<=0:return
    t=np.linspace(0,1,n,dtype='f')
    c=(np.sin(np.pi*t*.5)**2)[:,None]
    if fade_in:x[:n]*=c
    else:x[-n:]*=c[::-1]

@lru_cache(maxsize=1)
def music():
    pcm=music_file()
    y=np.zeros((SPF*LENGTH,2),dtype='f')
    for j,(a,b,head) in enumerate(PARTS):
        # Preserve the three staggered opening drums. At all subsequent bar
        # entries the first strong upper edge lands 40 ms into the source
        # position. Trim to this measured attack and keep a short pickup.
        lead=round((.026 if a==0 else .040)*SR)
        i=a*SPF
        k=b*SPF
        count=k-i
        start=round(head*SR)+lead
        before=round(.011*SR) if a>0 else 0
        # Crossfades end four milliseconds before musical downbeats. Let
        # sustains reach beyond a hard cut only at a natural end of phrase.
        adjacent=j+1<len(PARTS) and b==PARTS[j+1][0]
        z=pcm[start-before:start+count].copy()
        missing=count+before-len(z)
        if missing:
            # MP3 duration metadata overstates the actual decoded tail.
            # The last few silent samples follow the complete decay.
            assert b==LENGTH and 0<missing<.021*SR,(a,b,missing,len(pcm))
            print('tail silence in 48 kHz samples',missing,flush=True)
        edge(z,max(100,before-180),True)
        edge(z,round((.012 if adjacent else .092 if b!=LENGTH else .225)*SR))
        y[i-before:k-missing]+=z
    # Tame the very first tom a little and ride to the count-in.
    t=np.arange(len(y),dtype='f')/SPF
    y*=gain(np.interp(t,[0,100,180,405,429,600,632,1188,1520,1700,1800,1890,1980,2130,2234,2550,2700],
      [-1,-1,0,0,-1.2,-1,.3,0,.2,-.4,-1.4,-1,0,-.8,-1.1,.2,0]))[:,None]
    return y

def voice():
    out=np.zeros(LENGTH*SPF,dtype='f')
    # Unaltered cadence and pitch, with one constant level adjustment for
    # each whole audition. The final and previous three words are identical.
    for onset,order in PLAY:
        x=piece(order)
        t=onset*SPF
        out[t:t+len(x)]=x*gain(5.8 if order==FULL else 7.8)
    # Match the soft intake of the narrator as the consonant comes out of
    # absolute silence. Keep the unvoiced /th/ and all original picture times.
    at=DOWN_PLAY*SPF
    out[at:at+5100]*=gain(np.interp(np.arange(5100),[0,2200,3200,5000],[-6.75,-6,-5,0]))
    return np.repeat(out[:,None],2,axis=1)

def prepare():
    guard.budget(ROOT,10)
    b=music()
    v=voice()
    for name,y in [('music',b),('voice',v)]:
        print(name,'peak',db(np.max(np.abs(y))),'rms',db(rms(y)),flush=True)
        sf.write(BUILD/(name+'.wav'),y,SR,subtype='FLOAT')
    sf.write(BUILD/'take.wav',source(),SR,subtype='FLOAT')
    sf.write(AUD,(b+v)*gain(-3.2),SR,subtype='PCM_24')
    dump(PROOF/'voice-edits.json',records())
    print(stamp(),digest(AUD),flush=True)
if __name__=='__main__':prepare()
