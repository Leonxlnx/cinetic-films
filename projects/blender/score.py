"""The original recording and the synchronization edit. 48 kHz stereo."""
from pathlib import Path
import sys
P=Path(__file__).resolve().parent
sys.path.insert(0,str(P.parent))
import guard
guard.gentle()
import soundfile as sf
from scipy.signal import resample_poly, sosfilt, butter
import numpy as np
from math import gcd
import json, hashlib, subprocess

SR=48000
FRAME=800
BPM=176.
PULSE=60/BPM
PHASE=.03162730823863636
T0=.041
MUSIC=P/'music'/'Monolithic.mp3'

def downbeat(n):return T0+n*PULSE
def picture(n):return round(60*downbeat(n))
def sample(n):return round(SR*downbeat(n))
def origin(n):return PHASE+n*PULSE
def db(v):return 10**(np.asarray(v)/20)
def ease(x):
    a=np.clip(x,0.,1.)
    return (3.-2.*a)*a*a

def source(song,start,n):
    """Align the sampled downbeat separately on every phrase."""
    sr=song.samplerate
    pad=.14
    off=max(0,round((start-pad)*sr))
    song.seek(off)
    x=song.read(int(n*sr/SR+pad*sr*3),dtype='float32',always_2d=True)
    div=gcd(sr,SR)
    src=resample_poly(x,SR//div,sr//div,axis=0)
    a=round((start-off/sr)*SR)
    return src[a:a+n]

def cut(variant='A'):
    assert hashlib.sha256(MUSIC.read_bytes()).hexdigest()==json.loads(MUSIC.with_suffix('.json').read_text())['sha256']
    # Each tuple is the destination beat, source beat, trim level, and the
    # crossfade in ms ending just before the accented arrival.
    cuts={
        'A':[(0,705,1.9,21),(32,769,-.7,87),(64,1025,-2.1,221),(96,1185,-3.,91)],
        'B':[(0,833,.3,21),(32,705,1.95,79),(48,785,-.62,65),(64,1025,-2.16,133),(96,1185,-3.04,145)]
    }[variant]
    n=SR*45
    acc=np.zeros((n,2),'f4')
    with sf.SoundFile(MUSIC) as song:
        for i,(dst,src,g,ms) in enumerate(cuts):
            a=max(0,sample(dst)-round(ms*SR/1000)-round(.012*SR))
            b=n if i==len(cuts)-1 else sample(cuts[i+1][0])
            data=source(song,origin(src)+(a-sample(dst))/SR,b-a)*db(g)
            e=sample(dst)-round(.012*SR)-a
            f=ease(np.arange(e)/e)[:,None]
            if i==0:acc[a:a+e]=data[:e]*f
            else:
                theta=f*np.pi*.5
                acc[a:a+e]=acc[a:a+e]*np.cos(theta)+data[:e]*np.sin(theta)
            acc[a+e:b]=data[e:]
    # Let the harmonic landing open into a short diffuse space. No other
    # music or synthetic notes. A 41 ms lead preserves the original attack.
    tail0=sample(128)
    tail=acc[tail0:].copy()
    tail*=1.-ease((np.arange(len(tail))/SR-.45)/.47)[:,None]
    glass=np.zeros_like(tail)
    for i,(delay,lev) in enumerate([(83,.10),(131,.10),(222,.094),(289,.072),(321,.071),(377,.061),
                                  (430,.054),(478,.053),(527,.047),(574,.032),(635,.027),(686,.027),(738,.022)]):
        j=round(delay*SR/1000)
        glass[j:]+=tail[:-j,::(-1 if i%2 else 1)]*lev
    acc[tail0:]=tail+glass
    acc[-int(.38*SR):]*=ease(np.arange(int(.38*SR))[::-1]/(.38*SR))[:,None]
    return acc.astype('f4')

def proof(label='A'):
    x=cut(label)
    dest=P/'edits'/('music'+label+'.wav')
    # Preliminary private audition level. Final loudness belongs to the mix.
    x*=db(-4.15)
    sf.write(dest,x,SR,subtype='FLOAT')
    print(label,x.shape,'peak',round(20*np.log10(abs(x).max()),2))
    seq=[]
    for j,(a,b) in enumerate([(0,3.8),(9.8,12.9),(20.0,23.8),(31.1,34.9),(42.1,45)]):
        q=x[round(a*SR):round(b*SR)].copy()
        e=int(.062*SR)
        q[:e]*=ease(np.arange(e)/e)[:,None]
        q[-e:]*=ease(np.arange(e)[::-1]/e)[:,None]
        seq.extend([q,np.zeros((int(.089*SR),2))])
    short=resample_poly(np.concatenate(seq).mean(1),1,3)
    sf.write(P/'proofs'/('music'+label+'-joins.wav'),short,16000)
    for i in range(3):
        q=x[i*15*SR:(i+1)*15*SR]
        sf.write(P/'proofs'/('music'+label+'-'+str(i)+'.wav'),resample_poly(q.mean(1),1,3),16000)
    print('beat pictures',[picture(k) for k in range(0,129,8)])
if __name__=='__main__':
    guard.budget(P,10)
    for label in sys.argv[1:] or ['A']:
        proof(label)

