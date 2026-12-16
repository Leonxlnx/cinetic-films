"""Local diagnostics for the sound cut, including transient anchors and mono translation."""
from acoustics import *

BANDS=(45.,160.,380.,1000.,2300.,5100.,10100.,19800.)

def readmix(name):
    y,n=sf.read(name+'.wav',dtype='float32')
    assert n==SR and y.shape==(SAMPLES,2)
    return y
def enclosure(x):
    return float(np.mean(x.astype('f8')**2)**.5)
def dbs(x):
    return float(10.*np.log10(max(1.e-14,float(x))))
def spectrum(x):
    if x.ndim==2:x=mono(x)
    w=sg.windows.tukey(len(x),.135)
    f=np.fft.rfftfreq(len(x),1./SR)
    bands=np.digitize(f,BANDS,right=False)
    z=np.abs(np.fft.rfft(x.astype('f8')*w))**2
    z*=2./(len(x)*(w*w).sum())
    return np.bincount(bands,weights=z,minlength=len(BANDS)+1)[1:-1]
def compare(x,m):
    a=spectrum(x)
    b=spectrum(m)
    relative=10.*np.log10((a+1.e-14)/(b+1.e-14))
    return dict(raw_db=decibels(enclosure(x)),mid_db=decibels(enclosure(mono(x))),
                gain_versus_music=decibels(enclosure(x)/max(1.e-11,enclosure(m))),
                differences=np.round(relative,2).tolist(),bands=[round(dbs(v),2) for v in a])
def find_anchor(x,anchor):
    # Find the loudest 2 ms and the first identifiable 1 ms attack in the
    # short edited region. No inference about synchronization from this alone.
    if len(x)<ms(5):return {}
    fast=mono(x)
    high=bus(fast,680.,'high',2)
    kern=np.ones(ms(2))/ms(2)
    env=np.convolve(high.astype('f8')**2,kern,mode='same')
    active=np.flatnonzero(env>env.max()*.08)
    if not len(active):return {}
    peak=env.argmax()
    on=int(active[0])
    off=int(active[-1])
    start=round((on-anchor)*1000/SR,3)
    loud=round((int(peak)-anchor)*1000/SR,3)
    return dict(detection_ms=start,strongest_ms=loud,span_ms=round((off-on)*1000/SR,2))
def impact(frame,tag,fx,mus):
    k=frame*SPF
    a,b=k-ms(9),k+ms(31)
    return dict(frame=frame,tag=tag,attack=compare(fx[a:b],mus[a:b]),tail=compare(fx[b:b+ms(71)],mus[b:b+ms(71)]))
def dispersion(mix,begin=0,end=SAMPLES):
    x=mix[begin:end].astype('f8')
    mid=(x[:,0]+x[:,1])*.5
    side=(x[:,0]-x[:,1])*.5
    corr=float(np.mean(x[:,0]*x[:,1])/(enclosure(x[:,0])*enclosure(x[:,1])+1.e-15))
    return dict(mono_drop=decibels(enclosure(mid)/max(1.e-12,enclosure(x))),
                width_db=decibels(enclosure(side)/max(1.e-12,enclosure(mid))),correlation=corr)
def printrow(v):
    u=v['attack']
    a=v.get('raw',{})
    onset='%+5.1f/%+5.1f'%(a['detection_ms'],a['strongest_ms']) if a else '           '
    bands=' '.join('%+3.0f'%n for n in u['differences'])
    print('%4d %-5s %s  %3.0f  %3.0f   %3.0f   %s'%(v['frame'],v['tag'][:5],onset,u['raw_db'],u['gain_versus_music'],v['tail']['gain_versus_music'],bands))
def inspect(tag='mix'):
    guard.budget(ROOT,10)
    effects=readmix('effects')
    music=readmix('music')
    mix=readmix('mix')
    assert np.max(abs(mix.astype('f8')-effects-music))==0.
    hits=readjson('test/hits.json')
    archive=np.load('test/hits.npz')
    out=[]
    print('   f take   on /peak    FX vsMu  tail   45 160 380   1k  2k  5k 10k')
    for item in hits:
        if item['source']=='Miami Spice':continue
        row=impact(item['frame'],item['source'],effects,music)
        row['raw']=find_anchor(archive[item['ref']],item['hit_sample'])
        out.append(row)
        printrow(row)
    for f in (17,162,183,218,338,418,632,750,904,1221,1413,1721,2132,2312,2362,2499):
        r=impact(f,'blend',effects,music)
        printrow(r)
        out.append(r)
    quality={l:dispersion(s) for l,s in [('fx',effects),('music',music),('mix',mix)]}
    print('stereo',[(k,round(v['mono_drop'],2),round(v['width_db'],1),round(v['correlation'],3)) for k,v in quality.items()])
    active=[(f,dispersion(mix,f*SPF,(f+24)*SPF)['correlation']) for f in range(0,2638,12)]
    print('lowest stereo correlation',[(f,round(q,3)) for f,q in sorted(active,key=lambda o:o[1])[:3]])
    print('trailing level',[(f,round(decibels(enclosure(mix[f*SPF:(f+18)*SPF])),1)) for f in (2557,2581,2605,2629,2653,2677)])
    exportjson('test/levels-'+tag+'.json',dict(events=out,stereo=quality))
if __name__=='__main__':inspect(*(sys.argv[1:2] or ['work']))

