"""Transparent, stereo-linked mix and level checks. Use only under the queue."""
from score import *
import pyloudnorm as pyl
import json
TARGET=-14.42
CEIL=-1.98
def loudness(x,sr=SR):
    return float(pyl.Meter(sr).integrated_loudness(x))
def stereo_width(x):
    z=x[:,0]+x[:,1];d=x[:,0]-x[:,1]
    return float(db(np.sqrt(np.sum(d*d)/np.maximum(1.e-14,np.sum(z*z)))))
def overs(x):
    # Four-fold interpolation with an extended passband for short high-frequency attacks.
    if len(x)==0:raise ValueError('empty sound')
    hi=signal.resample_poly(x,4,1,axis=0,window=('kaiser',8.4))
    return np.max(np.abs(hi).reshape(len(x),4,2),axis=(1,2))
def levels(x):
    p=overs(x)
    return dict(lufs=loudness(x),sample_peak_dbfs=float(db(np.max(abs(x)))),true_peak_dbtp=float(db(np.max(p))),
        sides_relative_db=stereo_width(x),correlation=float(np.corrcoef(x[:,0],x[:,1])[0,1]))
def peak_curve(y,gain,ceiling):
    # Peak detector works at 192 kHz. A 6 ms pre-read leads a short and smoothly
    # curved, stereo-linked attenuation. Damping time follows the depth of reduction.
    step=SR//1000
    peakdb=np.float32(db(y))
    req=np.maximum(0.,np.maximum.reduceat(peakdb,np.arange(0,len(y),step))+gain-ceiling)
    ahead=ndimage.maximum_filter1d(req,size=9,origin=-2,mode='nearest')
    prev=0.
    env=np.empty_like(ahead)
    for j,d in enumerate(ahead):
        prev=max(float(d),prev*exp(-1./(60.+11.*prev)))
        env[j]=prev
    raw=np.interp(np.arange(len(y)),(np.arange(len(env))+.5)*step,env)
    for n in (71,83):raw=ndimage.uniform_filter1d(raw,size=n,mode='nearest')
    return np.float32(raw)
def normalize(x,target=TARGET,ceiling=CEIL):
    lv0=loudness(x)
    peak_tp=overs(x)
    g=target-lv0
    for _ in range(4):
        r=peak_curve(peak_tp,g,ceiling)
        y=np.float32(x*np.power(10.,(g-r[:,None])*.05))
        lv=loudness(y)
        if abs(target-lv)<.021:break
        g+=target-lv
    return y,dict(before_lufs=lv0,gain_db=g,integrated_lufs=lv,reduction_peak_db=float(np.max(r)),
                time_gt_1db=float(np.mean(r>1.)),target=target,ceiling=ceiling)
def excerpt(segments,tag):
    seq=[]
    for j,(lo,hi,opt)in enumerate(segments):
        print(f'{tag} {lo}-{hi} polish={opt}',flush=True)
        guard.budget(D,10)
        m=Window(lo,hi,retouch=opt).mix()
        y,info=normalize(m,target=-17.5)
        print(info,flush=True)
        print(levels(y),flush=True)
        seq.append(signal.resample_poly(env(y,.015,.075).mean(axis=1),1,2))
        seq.append(np.zeros(8500,dtype='float32'))
    sf.write(OUT/(tag+'.wav'),np.concatenate(seq),24000)
def audition():
    excerpt([(1226,1450,False),(1226,1450,True)],'holdAB')
    excerpt([(2340,2570,False),(2340,2570,True)],'tailAB')
    excerpt([(1480,1810,True)],'ringlight')
def master():
    guard.budget(D,10)
    take=Window(0,2700)
    x=take.mix()
    for name,val in take.buses.items():
        if np.max(abs(val))<1.e-5:continue
        print(name,loudness(val),db(np.max(abs(val))),flush=True)
    guard.budget(D,10)
    y,info=normalize(x)
    assert np.all(np.isfinite(y))
    sf.write(CACHE/'mix.wav',y,SR,subtype='PCM_24')
    info['measure']=levels(y)
    info['parts']={}
    for lo,hi,name in [(0,180,'bell'),(180,331,'keys'),(331,634,'triads'),(634,937,'kit'),
                       (937,1241,'arrange'),(1241,1544,'hold'),(1544,1657,'quiet'),(1657,1847,'release'),
                       (1847,2150,'drive'),(2150,2453,'sleeve'),(2453,2700,'return')]:
        sec=y[lo*SPF:hi*SPF]
        info['parts'][name]=dict(lufs=loudness(sec),peak_dbfs=float(db(np.max(abs(sec)))))
    (CACHE/'levels.json').write_text(json.dumps(info,indent=2))
    print(json.dumps(info,indent=2),flush=True)
if __name__=='__main__':
    if 'audition' in sys.argv:audition()
    elif 'master' in sys.argv:master()
