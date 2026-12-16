"""Measure the three two-note gestures where the channels turn into colors.

Follow each moving optical target in the decoded 384-pixel image. The
exposure is compared with two independent attacks in the mixed soundtrack.
The preview predates the new plucks, so --rehearsal explicitly pairs the
picture with the newer signed PCM. The default tests the actual AAC master.
"""
from pathlib import Path
import math,sys
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent))
sys.path.insert(1,str(HERE))
import master,sync,duo,retina,routes
from space import *
from scipy import signal
from scipy.io import wavfile

LABELS=('yellow','cyan','magenta')
PAIRS=((0,1),(1,2),(2,0))
RANGE=(29.501,30.29)

def patch(pic,t,i):
    # The spline enters from the left. Ignore this area when measuring
    # the brightness, keeping it in the inspection strip for context.
    src=np.float32([[-.5,-.5],[47.5,-.5],[47.5,95.5],[-.5,95.5]])
    corners=[]
    for dx,dy in ((-16.,-34.),(18.,-34.),(18.,34.),(-16.,34.)):
        x,y=routes.project(t,routes.tr.RIGHT+dx,119.*(i-1)+dy)
        corners.append(((x+960.)/5.-.5,(y+540.)/5.-.5))
    transform=cv.getPerspectiveTransform(src,np.float32(corners))
    return cv.warpPerspective(pic,transform,(48,96),flags=cv.WARP_INVERSE_MAP|cv.INTER_LINEAR)

def energy(rgb,i):
    a,b=PAIRS[i]
    c=3-a-b
    # Count the common light of the intended primaries. Suppress white
    # spill, which can arrive with the outgoing screen transition.
    p=rgb[:,24:,:].astype('f')/255.
    hue=np.minimum(p[:,:,a],p[:,:,b])-.76*p[:,:,c]
    return float(np.mean(np.maximum(0.,hue-.18)))

def payload(path):
    l,r=map(frame,RANGE)
    pictures={}
    for f,pic in retina.frames(path,l,r):
        pictures[f]=[patch(pic,beat(f),i) for i in range(3)]
    result=[]
    for i,channel in enumerate(LABELS):
        target=29.813+.139*i
        onset=(FIRST+target*BEAT)*FPS
        values={f:energy(patches[i][:,:,::-1],i) for f,patches in pictures.items()}
        allowed=[f for f in values if abs(f-onset)<=6.]
        peak=max(allowed,key=values.get)
        # Quadratic interpolation is an estimate on three measured
        # frames, reported separately from the discrete exposure peak.
        a,b,c=[values[f] for f in (peak-1,peak,peak+1)]
        denom=a-2*b+c
        delta=.5*(a-c)/denom if denom<-.00001 else 0.
        sub=peak+float(np.clip(delta,-.5,.5))
        result.append(dict(color=channel,scheduled_fr=round(onset,4),brightest_fr=peak,
                           estimate_fr=round(sub,4),first_pluck_ms=round((sub-onset)/FPS*1000.,2),
                           second_pluck_ms=round(((sub-onset)/FPS-.027*BEAT)*1000.,2),
                           energy={str(f):round(v,5) for f,v in values.items()}))
    strip=np.vstack([np.hstack([pictures[f][i] for f in sorted(pictures)]) for i in range(3)])
    return result,strip

class Tagged(duo.Chorus):
    def put(self,b,x,level,pan=0.,what=None,offset=0):
        if round(b,3) in duo.LEAF_NOTES:
            what='attack '+str(duo.LEAF_NOTES[round(b,3)])
        return super().put(b,x,level,pan,what,offset)

def acoustic(data):
    # 16 ms includes the first string-like attack, stopping before
    # the next one. Use the same filter on the print and dry source.
    fx=Tagged(len(data),duo.CANDIDATES[duo.DEFAULT_EDIT][0][0]).cut()
    sos=signal.butter(2,[890.,6800.],btype='bandpass',fs=RATE,output='sos')
    mix=signal.sosfilt(sos,data.astype('d').mean(axis=1))
    readings=[]
    for n,name,dry in fx.events:
        if not name.startswith('attack '):continue
        y=signal.sosfilt(sos,dry.mean(axis=1))[:768]
        peak,delay,alt=sync.search(mix,y,n)
        zero=mix[n:n+len(y)]
        lock=float(np.dot(zero,y)/max(1.e-12,np.linalg.norm(zero)*np.linalg.norm(y)))
        readings.append(dict(pluck=('red','green','blue')[int(name[-1])],sample=n,
            frame=round(n/800.,5),best=round(peak,5),offset_ms=round(delay,3),
            competing=round(alt,5),at_origin=round(lock,5)))
    assert len(readings)==6
    return readings

def check(folder,review=False):
    screen=C/'preview.mp4' if review else ROOT/'final.mp4'
    audio=master.checked_audio(C/'master') if review else screen
    if review:
        rate,pcm=wavfile.read(audio,mmap=True)
        assert rate==RATE
    else:pcm=sync.decode(audio)
    optical,strip=payload(screen)
    heard=acoustic(pcm)
    report=dict(screen=screen.name,signal=audio.name,review=review,
                optics=optical,attacks=heard,first_strip_frame=frame(RANGE[0]))
    name='color-review' if review else 'color-print'
    master.write(folder/(name+'.json'),report)
    if not cv.imwrite(str(folder/(name+'.png')),strip):raise IOError(name)
    for endpoint in optical:
        print(endpoint['color'],'exposure peak in ms from two attacks',
              endpoint['first_pluck_ms'],endpoint['second_pluck_ms'],flush=True)
    print('Dry plucks against mix',[(r['offset_ms'],r['best']) for r in heard],flush=True)
    return dict(test=name,peaks=[r['brightest_fr'] for r in optical],
                onset_samples=[r['sample'] for r in heard])

if __name__=='__main__':check(C/'master','--rehearsal' in sys.argv)
