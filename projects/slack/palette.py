"""Compare local licensed recordings by transient, spectral balance and ear."""
from tune import *
from pathlib import Path
import io,zipfile

KENNEY=D.parent/'assets/kenney-interface'
PENCIL=D/'sound/pencil.zip'
FLIP=D/'sound/FlippingPages_0.ogg'
PAIRS=[
 ['pencil_write','pencil_erase','flip'],
 ['click_001','click_002','click_003','click_004','click_005','switch_001','switch_002','switch_003','switch_004','switch_005','switch_006','switch_007'],
 ['tick_001','tick_002','tick_004','toggle_001','toggle_002','toggle_003','toggle_004','scroll_001','scroll_002','scroll_003','scroll_004','scroll_005'],
 ['glass_001','glass_002','glass_003','glass_004','glass_005','glass_006','pluck_001','pluck_002','drop_001','drop_002','drop_003','drop_004'],
 ['scratch_001','scratch_002','scratch_003','scratch_004','scratch_005','select_001','select_002','select_003','select_004','select_005','select_006','select_007','select_008'],
]

@lru_cache(maxsize=70)
def info(which):
    if which in ('pencil_write','pencil_erase'):
        blob=zipfile.ZipFile(PENCIL).read('flac/'+which+'.flac')
    elif which=='flip':blob=FLIP.read_bytes()
    else:blob=(KENNEY/(which+'.ogg')).read_bytes()
    a,sr=sf.read(io.BytesIO(blob),dtype='float32',always_2d=True)
    return dict(hash=hashlib.sha256(blob).hexdigest(),sr=sr,n=len(a),a=a)
def quick(y,sr):
    n=len(y);env=abs(y)
    mx=max(env)
    leading=np.argmax(env>mx*.13)
    peak=np.argmax(env)
    rms=np.sqrt(np.mean(y*y))
    hz=np.fft.rfftfreq(len(y),1/sr)
    v=abs(np.fft.rfft(y));f0=hz[np.argmax(v)]
    bright=(hz*v**2).sum()/max(1e-8,(v**2).sum())
    return n/sr,leading/sr,peak/sr,mx,rms,f0,bright

def compare(groups=PAIRS):
    for i,clips in enumerate(groups):
        review=[]
        print('Group',i,'name','time','first','peak','pkdb','avdb','pitch','centroid','interval',flush=True)
        for which in clips:
            data=info(which);sr=data['sr']
            a=data['a'].mean(1)
            t,f,h,mx,rms,p,br=quick(a,sr)
            a=signal.resample_poly(a,24000,sr)
            nn=max(10800,(len(a)+2000 if i==0 else 0))
            out=np.zeros(nn,'f')
            a=a/max(mx/.54,rms/.095)
            out[:min(nn,len(a))]=a[:nn]
            out[-2000:]*=np.linspace(1,0,2000)
            review.append(out)
            print(f'{which:14} {t:.3f} {f:.3f} {h:.3f} {db_amp(mx):>4.1f} {db_amp(rms):>5.1f} {p:5.0f} {br:5.0f} {nn/24000:.2f}')
        sf.write(D/'cache'/f'comparison-{i}.wav',np.hstack(review),24000)
if __name__=='__main__':compare()
