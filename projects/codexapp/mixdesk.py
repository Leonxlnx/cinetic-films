"""Clocked fader automation and additive post-limiter stems. 48 kHz stereo."""
from sonics import *
import pyloudnorm as pyln
import argparse
FX=CACHE/'gestures'
METER=pyln.Meter(FS,block_size=.4)
TARGET=-14.42
CEILING=-3.48
def mono_levels(y):
    left,right=y[:,0],y[:,1]
    mono=.5*(left+right)
    side=.5*(left-right)
    return dict(peak=db(peak(y)),rms=db(rms(y)),mid=db(rms(mono)),side=db(rms(side)),
        left=db(rms(left)),right=db(rms(right)),coherence=float(np.dot(left,right)/(np.linalg.norm(left)*np.linalg.norm(right)+1.e-10)))
def oversampled(y,details=False):
    """Four-times oversampling with continuity either side of every input block."""
    length=len(y)
    hop=FS*4
    local=np.zeros(length,'f4')
    for start in range(0,length,hop):
        end=min(length,start+hop)
        a=max(0,start-48)
        b=min(length,end+48)
        for k in range(2):
            window=signal.resample_poly(y[a:b,k],4,1,window=('kaiser',8.4))
            peak4=np.abs(window[(start-a)*4:(end-a)*4]).reshape(-1,4).max(axis=1)
            local[start:end]=np.maximum(local[start:end],peak4)
    if details:return local
    return db(peak(local))
def loudness(y):
    return float(METER.integrated_loudness(y))
def describe(a,true_peak=True):
    vals=mono_levels(a)
    vals.update(loudness=loudness(a))
    if true_peak:vals.update(true_peak=oversampled(a))
    return {k:round(v,5)for k,v in vals.items()}
def fade_envelope(lane,left,right,duration,lift=.0):
    a=round(left*FS)
    b=round(right*FS)
    x=np.arange(a,b,dtype='f4')/FS
    t=easing(x,left,right)
    lane[a:b]*=lift+t*(duration-lift)
def correction(y,fac):
    """Per-sample common gains, no saturation. Quicker on contact than on release."""
    tp=oversampled(y,True)
    over=np.maximum(.0,20.*np.log10(np.maximum(tp*fac,1.e-7))-CEILING)
    if peak(over)<.001:return np.ones((len(y),1),'f4')*fac,dict(count=0,hot=.0,peak_reduction=.0)
    active=over>.0
    marks=np.flatnonzero(active)
    starts=np.r_[0,np.flatnonzero(np.diff(marks)>106)+1]
    regions=np.split(marks,starts[1:])
    reduction=np.zeros_like(over)
    pad=sec(.0013)
    records=[]
    for group in regions:
        top=peak(over[group])
        rise=sec(.0035+.0024*min(1.7,top))
        release=sec(.047+.011*min(3.,top))
        left=group[0]-pad
        right=group[-1]+pad
        i=max(0,left-rise)
        j=min(len(y),right+release)
        q=np.arange(i,j)
        shape=easing(q,left-rise,left)
        shape*=1.-easing(q,right,right+release)
        reduction[i:j]=np.maximum(reduction[i:j],shape*top)
        records.append([round(group[0]/FS,5),round(top,4)])
    profile=gaussian_filter1d(reduction,10.)
    meter=dict(count=len(regions),hot=float(active.mean()),active=float((profile>.04).mean()),
        peak_reduction=peak(profile),largest=sorted(records,key=lambda q:-q[1])[:10])
    return (fac*ratio(-profile))[:,None].astype('f4'),meter
def master(music,fx):
    dry=music+fx
    pre=describe(dry,False)
    fac=ratio(TARGET-pre['loudness'])
    gain,limits=correction(dry,fac)
    results=loudness(dry*gain)
    if abs(results-TARGET)>.032:
        fac*=ratio(TARGET-results)
        gain,limits=correction(dry,fac)
    m=music*gain
    b=fx*gain
    a=m+b
    print('pre LU',round(pre['loudness'],3),'gain',round(db(fac),3),'reduction',round(limits['peak_reduction'],2),limits['count'],flush=True)
    stats=dict(premaster=pre,gain=db(fac),target=TARGET,reduction=limits)
    return m,b,gain,stats
def pcm(a):
    assert peak(a)<1.
    return np.rint(a*(2**23)).astype('i4')
def write24(path,values):
    assert np.max(abs(values))<2**23
    sf.write(path,values*256,FS,subtype='PCM_24')
def print_stems(dest,m,b):
    # The approved print uses one final quantization. Preserve every exact
    # effects silence, with sub-LSB balance assigned to the continuous bed.
    result=pcm(m+b)
    effects=pcm(b)
    music=result-effects
    assert np.abs(music-pcm(m)).max()<=2
    write24(dest/'mix.wav',result)
    write24(dest/'effects.wav',effects)
    write24(dest/'music.wav',music)
    def read(name):
        q,rate=sf.read(dest/(name+'.wav'),dtype='int32',always_2d=True)
        assert rate==FS and q.shape==(CLIP,2)
        return q
    a=read('mix')
    residual=read('music')+read('effects')-a
    assert np.all(residual==0)
    return dict(additive_residual=int(abs(residual).max()),channels=a.shape[1],samples=len(a),
                stems={name:sign(dest/(name+'.wav'))for name in ('music','effects','mix')})
def window(level,begin,stop,change,attack,decay):
    """Frame-based volume changes evaluated at the sample clock."""
    a=max(0,tick(begin-attack))
    b=min(len(level),tick(stop+decay))
    t=np.arange(a,b,dtype='f4')/F60
    fade=easing(t,begin-attack,begin)*(1.-easing(t,stop,stop+decay))
    level[a:b]+=change*fade
def pencil(output,curve):
    for marks in curve:window(output,*marks)
def focus_band(y,low=True):
    filt=signal.butter(2,153. if low else 3164.,'lowpass'if low else 'highpass',fs=FS,output='sos')
    return signal.sosfiltfilt(filt,y,axis=0).astype('f4')
def ride(m,preset):
    volume=np.zeros(CLIP,'f4')
    air=np.zeros(CLIP,'f4')
    bass=np.zeros(CLIP,'f4')
    side=np.zeros(CLIP,'f4')
    # Preserve the second-act answer and the original ending rather than loop them.
    pencil(volume,[
       (.25,6.,-15.73,2.,10.4),
       (16.,20.,-2.2,5.,9.2),
       (68.,79.,-.74,7.,12.),
       (325.,328.,-.91,4.,7.),
       (394.,398.,-1.11,4.,7.),
       (429.,469.,-1.32,7.,9.),
       (525.,532.,-.74,4.,6.),
       (549.,565.,-1.14,6.,8.),
       (633.,640.,-1.72,7.3,9.),
       (714.,729.,-.54,13.,12.),
       (929.,962.,-1.49,18.,13.),
       (1115.,1629.,-.63,9.,12.),
       (1182.,1189.,-1.28,5.,9.),
       (1453.,1481.,-1.82,6.,8.),
       (1541.,1548.,-1.06,5.,7.),
       (1692.,1788.,-.67,18.,21.),
       (1902.,1916.,-3.1,29.,20.),
       (1925.,1934.,-7.9,17.,3.),
       (2038.,2064.,-1.61,18.,23.),
       (2201.,2216.,-1.34,7.,13.),
       (2438.,2443.,-1.58,5.,7.),
       (2498.,2506.,-1.83,6.,11.)])
    pencil(air,[
        (.0,8.,-17.,2.,11.),
        (322.,338.,-1.35,7.,10.),
        (431.,468.,-2.22,7.,8.),
        (546.,565.,-1.51,4.,8.),
        (916.,959.,-1.72,12.,16.),
        (1115.,1634.,-1.64,13.,17.),
        (1456.,1479.,-1.3,7.,9.),
        (1836.,1931.,-3.,32.,6.),
        (2043.,2098.,-4.1,18.,19.),
        (2476.,2494.,-1.1,9.,12.)])
    pencil(bass,[(11.,1048.,-.47,13.,61.),(1664.,1932.,.84,33.,7.),(1937.,2476.,-.49,5.,17.)])
    pencil(side,[(.0,12.,-4.1,4.,18.),(53.,189.,.57,27.,19.),(906.,1018.,1.,21.,27.),
                 (1671.,1925.,-.93,16.,8.),(2048.,2093.,-1.41,23.,19.)])
    if preset in ('b','c','d','e'):
        pencil(volume,[
            (212.,300.,-.43,18.3,14.),(426.,466.,-.19,5.,12.),
            (660.,703.,-.33,13.,21.),(939.,951.,-.7,16.,12.),
            (1116.,1630.,.32,14.,19.),(1339.,1370.,-.43,22.,18.),
            (1456.,1480.,.78,9.,17.),(1674.,1917.,-.81,17.,16.),
            (1877.,1916.,-.86,28.,14.),(2029.,2040.,-.37,7.,19.),
            (2047.,2092.,-3.78,11.,17.),(2183.,2241.,-.37,18.,29.),
            (2446.,2463.,-.35,6.,15.),(2505.,2514.,-.72,11.,7.)])
        pencil(air,[
            (398.,424.,.48,5.,7.),(556.,631.,.37,9.,12.),
            (1147.,1595.,.66,37.,39.),(1458.,1478.,.27,8.,9.),
            (1877.,1920.,-2.,28.,14.),(2046.,2094.,-4.81,11.,18.),
            (2211.,2221.,-1.6,6.,21.)])
        pencil(bass,[(1115.,1629.,-.31,22.,18.),(2048.,2094.,1.62,14.,16.)])
        pencil(side,[(1979.,2015.,1.4,28.,11.),(2044.,2095.,-2.31,13.,18.),
                     (2113.,2155.,.71,13.,29.),(2453.,2485.,1.464,13.,27.)])
    if preset in ('dry','unshaped'):
        volume*=.0;air*=.0;bass*=.0;side*=.0
    y=m.copy()
    y+=focus_band(m,True)*(ratio(bass)-1.)[:,None]
    y+=focus_band(m,False)*(ratio(air)-1.)[:,None]
    counter=.5*(y[:,0]-y[:,1])*(ratio(side)-1.)
    y[:,0]+=counter;y[:,1]-=counter
    return y*ratio(volume)[:,None]
def modifications(preset):
    groups={'typing':.0,'movement':.0,'contact':.0}
    levels={}
    if preset in ('b','c','d','e'):
        groups={'typing':-.85,'movement':-.12,'contact':.0}
        levels={'contour':-.48,'pin':-2.37,'side':.34,'reply':-.29,'apply':-.63,
                'plus':.67,'opening':-.33,'fold':.64,'show':-.71,'follow':-2.42,
                'close':-.54,'focus':-.65,'tapmsg':-.88,'send':-.67,'changed':-.43,
                'grip':-.34,'travel':-.83,'drop':-.29,'narrow':.43,'touch':-.26,
                'engage':-.39,'script':.447,'release':-.94,'shut':-.51,
                'field':-.92,'sweep':-.35,'icon':-.44,'name':-2.17}
    if preset=='soft':
        groups={'typing':-2.3,'movement':-2.5,'contact':-2.1}
    return groups,levels
def image_width(x,w):
    if abs(w-1.)<.0000001:return x
    # Change width around a fixed sum so even the furthest excursions fold cleanly to mono.
    m=.5*(x[:,0]+x[:,1])
    s=.5*(x[:,0]-x[:,1])*w
    return np.column_stack((m+s,m-s)).astype('f4')
def event_width(cue,preset):
    if preset=='a':return 1.
    label=cue['ident']
    values={
        'enter':1.26,'aperture':1.55,'contour':1.246,'compose':1.13,
        'plus':1.263,'opening':1.5,'fold':1.813,'show':1.346,'follow':1.604,
        'travel':1.53,'narrow':1.63,'engage':1.176,'script':1.64,
        'release':1.513,'sweep':1.489,'icon':1.165}
    return values.get(label,1.)
def edit_fx(metadata,preset):
    groups,levels=modifications(preset)
    effect=np.zeros((CLIP,2),'f4')
    for cue in metadata:
        x=cue['ident']
        level=cue['level']+groups.get(cue['group'],.0)+levels.get(x,.0)
        data=np.load(FX/(x+'.npy'),allow_pickle=False)
        w=event_width(cue,preset)
        sig=ratio(level)*image_width(data,w)
        a=cue['start']
        b=a+len(sig)
        assert a>=0 and b<=CLIP,(x,a,b)
        effect[a:b]+=sig
        cue.update(mix_level=level,stereo_width=w)
    return effect
def sample_all(label,program,b,mode):
    for n in range(5):
        h=slice(n*9*FS,(n+1)*9*FS)
        sample(label+str(n),program[h])
        if mode:sample(label+'-fx'+str(n),b[h])
def produce(preset='a',publish=False,hear=False,isolated=False,rebuild=False):
    if rebuild:
        import gestures
        gestures.write_bank()
    cues=load(FX/'directions.json')
    room()
    bed,rate=sf.read(CACHE/'music-a.wav',dtype='float32')
    assert bed.shape==(CLIP,2)and rate==FS
    shaped=ride(bed,preset)
    room()
    effects=edit_fx(cues,preset)
    m,b,gain,stats=master(shaped,effects)
    mix=m+b
    room()
    stats.update(mix=describe(mix),music=describe(m,False),effects=describe(b,False),preset=preset)
    print(stats['mix'],flush=True)
    print('stems',stats['music']['loudness'],stats['effects']['loudness'])
    dest=H if publish else CACHE/('desk-'+preset)
    dest.mkdir(exist_ok=True)
    if publish:
        save(H/'cues.json',[dict(frame=c['frame'],action=c['action'])for c in cues])
        stats.update(print_stems(H,m,b))
    else:
        write24(dest/'mix.wav',pcm(mix))
    np.save(dest/'gain.npy'if not publish else CACHE/'gain.npy',gain,allow_pickle=False)
    save(dest/'sound.json',stats)
    save(dest/'levels.json',cues)
    if hear:sample_all('desk-'+preset,mix,b,isolated)
    room()
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--preset',default='a')
    p.add_argument('--master',action='store_true')
    p.add_argument('--hear',action='store_true')
    p.add_argument('--isolated',action='store_true')
    p.add_argument('--rebuild',action='store_true')
    opts=p.parse_args()
    produce(opts.preset,opts.master,opts.hear,opts.isolated,opts.rebuild)
