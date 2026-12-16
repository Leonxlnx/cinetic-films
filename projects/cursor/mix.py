"""Build and audition the whole score. The decoded master uses the same evidence functions."""
from foley import *
from dataclasses import asdict
sys.path.append(str(ROOT/'cinetic-studio'/'scripts'))
from stage import find_hit
import shutil
N=45*SR
def lay(track,sound,index):
    lo=max(0,index); hi=min(len(track),index+len(sound))
    if hi>lo:track[lo:hi]+=sound[lo-index:hi-index]
def db_dip(g,where,atten,attack,decay):
    lo=max(0,where-sample(attack))
    hi=min(len(g),where+sample(decay))
    t=np.arange(lo-where,hi-where)
    a=np.where(t<0,t/sample(attack),t/sample(decay))
    g[lo:hi]-=atten*np.square(np.cos(.5*pi*a))
def limiter(mix,dbmax=-2.4):
    # Link both channels. A conservative hold and two short smooths keep
    # the gain envelope continuous without dragging down the dance rhythm.
    v=np.max(np.abs(mix),axis=1)
    ceiling=gain(dbmax)
    small=np.minimum(1.,ceiling/np.maximum(v,1.e-7))
    envelope=ndimage.minimum_filter1d(small,sample(.026),origin=sample(.006))
    envelope=ndimage.uniform_filter1d(envelope,sample(.008))
    envelope=ndimage.uniform_filter1d(envelope,sample(.003))
    return mix*envelope[:,None],dict(deepest=round(db(envelope.min()),3),active=round(float((envelope<.998).mean()),4))
def headroom(mix,target=-14.45):
    stats=meter(mix)
    out=mix*gain(target-stats['I'])
    initial=meter(out)
    setup=[]
    if initial['TP']> -2.05:
        dbmax=-2.5
        for i in range(3):
            limited,record=limiter(out,dbmax)
            hit=meter(limited)
            limited*=gain(target-hit['I'])
            hit=meter(limited)
            setup.append(dict(dBFS_ceiling=dbmax,stats=hit,limiting=record))
            if hit['TP']<=-1.98:break
            dbmax-=max(.35,2.1+hit['TP'])
        out=limited
    final=meter(out)
    return out,dict(unscaled=stats,normalized=initial,limiter=setup,master=final)
def pitched(y,t):
    # Rehearse the brief tuned accents relative to the local harmony.
    a,b=sample(t-.24),sample(t+.24)
    if a<0 or b>len(y):return None
    h=y[a:b].mean(axis=-1)
    bins=np.abs(np.fft.rfft(h*np.hanning(len(h)),SR))
    p=signal.find_peaks(bins[:850],distance=12)[0]
    p=sorted([int(k) for k in p if k>120],key=lambda k:-bins[k])
    low=sorted([int(k) for k in signal.find_peaks(bins[:120],distance=10)[0] if k>=35],key=lambda k:-bins[k])
    return low[:2]+p[:5]
def score_windows(music):
    guide=[]
    for f,t,label in SCORE:
        z=locate(music,sample(t),.012)
        guide.append(dict(frame=f,action=label,flux_center=t,
             weighted_peak=round(z/SR,6),peak_offset_ms=round((z/SR-f/60.)*1000.,2)))
    return guide
def audition_files(y,name,stereo=False,rate=24000):
    for i in range(3):
        part=y[i*SR*15:(i+1)*SR*15]
        if not stereo:part=part.mean(axis=-1)
        if SR!=rate:part=signal.resample_poly(part,rate,SR,axis=0)
        sf.write('refs/'+name+'-'+str(i)+'.wav',part,rate,'PCM_16')
def event_mix(takes=None):
    takes=takes or accents()
    effects=np.zeros((N,2),'f4')
    duck=np.zeros(N,'f4')
    report=[]
    for e in takes:
        y,k=e.build()
        contact=e.frame*FRAME
        lay(effects,y,contact-k)
        if e.dip:db_dip(duck,contact,e.dip,e.before,e.after)
        record=asdict(e)
        record.update(hit_sample=int(k),peak=round(db(peak(y)),3),length=round(len(y)/SR,4))
        report.append(record)
    return effects,duck,report
def match_cues(program,rate=SR,score=None,eventset=None,start=0.):
    if rate!=SR:raise ValueError(rate)
    out=[]
    eventset=eventset or accents()
    def compare(take,frame,action,k):
        hit=frame/60.-start
        if not (.0<=hit<len(program)/SR):return
        proof=find_hit(program,take,hit,k/SR)
        out.append(dict(frame=frame,action=action,**proof))
    for e in eventset:
        y,k=e.build()
        compare(y,e.frame,e.label,k)
    if score is None:score=assemble()
    for entry in score_windows(score):
        frame=entry['frame']
        k=sample(entry['weighted_peak'])
        lo=max(0,k-sample(.08))
        hi=min(len(score),k+sample(.224))
        compare(score[lo:hi],frame,entry['action'],k-lo)
    return sorted(out,key=lambda a:a['frame'])
def build():
    print(pulse(),'score',flush=True)
    score=assemble()
    music=meter(score)
    print('Music before gain',music,flush=True)
    dry_gain=-14.88-music['I']
    score*=gain(dry_gain)
    fx,duck,report=event_mix()
    # Reserve the lightest color for the silent opening of the last word.
    db_dip(duck,1995*FRAME,.6,.176,.52)
    # The final low chord is released into the engineered room.
    music_bed=score*(10**(duck/20.))[:,None]
    mix=fx+music_bed
    fade_n=sample(.181)
    mix[-fade_n:]*=np.square(np.cos(np.linspace(.0,pi/2,fade_n)))[:,None]
    out,stats=headroom(mix)
    print(pulse(),'gain',round(dry_gain,3),stats,flush=True)
    stats.update(music=music,composition_gain=dry_gain,mono=meter(out.mean(axis=-1)))
    stats['correlation']=round(float(np.corrcoef(out.T)[0,1]),5)
    stats['last_half_second_rms']=round(db(rms(out[-sample(.5):])),3)
    print('mono',stats['mono'],'corr',stats['correlation'],'last',stats['last_half_second_rms'],flush=True)
    guide=score_windows(score)
    print('music',[(q['frame'],q['peak_offset_ms']) for q in guide],flush=True)
    freqs={f:pitched(score,f/60.) for f in (754,817,1300,1629,1760,2034,2076,2339,2542)}
    print('pitches',freqs,flush=True)
    evidence=match_cues(out,score=score)
    print('source evidence',[(q['frame'],q['correlation'],q['evidence'][0]) for q in evidence],flush=True)
    save('cues.json',cues())
    save('refs/mix-log.json',dict(stats=stats,events=report,music=guide,score_peaks=freqs,analog_evidence=evidence))
    Path('sound').mkdir(exist_ok=True)
    sf.write('sound/mix.wav',out,SR,subtype='PCM_24')
    audition_files(out,'mix')
    audition_files(fx,'fx')
    print(pulse(),'done',flush=True)
if __name__=="__main__":
    gated()
    build()
