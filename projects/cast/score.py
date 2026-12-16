"""Master Key. A through-composed 32-bar cut for Raycast and a small set of contacts.
Use via the shared queue. No audio from reference movies enters this score.
"""
from pathlib import Path
import sys
ROOT = Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT.parent))
import guard
guard.gentle()

import json, math, subprocess
import numpy as np
from scipy import signal, ndimage
import soundfile as sf
from audition import read
sys.path.insert(0,str(ROOT.parent.parent/"cinetic-studio"/"scripts"))
import stage

SR = 48000
FPS = 60
N = 45*SR
F = SR//FPS
BPM = 178
BEAT = 60/BPM
BAR = BEAT*4
GRID = 1/FPS
SOURCE = .038
OUT = ROOT/"build"
AUDIO = ROOT/"audio"


def fsec(sec):
    return int(round(sec*SR))


def bar(b,q=0):
    return GRID+b*BAR+q*BEAT


def db(d):
    return 10**(np.asarray(d)/20)


def amp(x):
    return 20*np.log10(max(.0000001,float(np.max(abs(x)))))


def level(x):
    return 10*math.log10(max(.000000001,float(np.mean(x*x))))


def tail(x,start,length):
    i = max(0,fsec(start))
    count = fsec(length)
    x[i:i+count] *= (.5+.5*np.cos(np.linspace(0,np.pi,len(x[i:i+count]),dtype=np.float32)))[:,None]
    x[i+count:] = 0


def fade(x,ti=.002,to=.006):
    out=x.copy()
    if ti:
        n=min(len(x),fsec(ti))
        out[:n]*=(.5-.5*np.cos(np.linspace(0,np.pi,n)))[:,None]
    if to:
        n=min(len(x),fsec(to))
        out[-n:]*=(.5+.5*np.cos(np.linspace(0,np.pi,n)))[:,None]
    return out


def high(x,hz,poles=2):
    sections=signal.butter(poles,hz,"highpass",fs=SR,output="sos")
    return signal.sosfilt(sections,x,axis=0).astype(np.float32)


def low(x,hz,poles=2):
    sections=signal.butter(poles,hz,"lowpass",fs=SR,output="sos")
    return signal.sosfilt(sections,x,axis=0).astype(np.float32)


def peak(x,gain):
    return x*(float(db(gain))/max(.000001,float(np.abs(x).max())))


def pan(x,p):
    return np.asarray(x[:,None]*np.sqrt(np.stack([1.-.85*p,1.+.85*p],axis=-1)),dtype=np.float32)


def spread(x,taps):
    """Quiet reflections in milliseconds, positive and negative taps per channel."""
    room=np.zeros((len(x)+int(SR*max(t for t,_,_ in taps)/1000)+1,2),np.float32)
    room[:len(x)]=x
    for ms,l,r in taps:
        delay=round(SR*ms/1000)
        room[delay:delay+len(x)]+=x[:,::-1]*[l,r]
    return room


def stamp(mix,x,t):
    a=max(0,t)
    b=min(len(mix),t+len(x))
    if a<b:
        mix[a:b]+=x[a-t:b-t]


def trace(points,n=N):
    q,v=zip(*points)
    rate=240 # Four guide points per frame. Interpolate the audio itself at sample rate.
    grid=np.arange(math.ceil(n/(SR/rate))+2)*int(SR/rate)
    v=np.interp(grid,np.asarray(q)*SR,v)
    return np.interp(np.arange(n,dtype=np.float32),grid,v).astype(np.float32)


def segment(dst,src,beg,end,source_bar,gain,pre=.032):
    """Splice before the incoming attack. The incoming downbeat stays phase-accurate."""
    attack=fsec(bar(beg))
    x0=max(0,attack-fsec(pre) if beg else 0)
    x1=min(N,fsec(bar(end)))
    anchor=fsec(SOURCE+source_bar*BAR)
    a=anchor+x0-attack
    b=a+x1-x0
    assert a>=0 and b<=len(src)
    clip=src[a:b].copy()
    leveldb=trace([(bar(b)-x0/SR,d) for b,d in gain],len(clip))
    clip*=db(leveldb)[:,None]
    if attack>x0 and beg:
        # S-shaped amplitude overlap finishes 5 ms ahead of the downbeat.
        count=attack-x0-fsec(.005)
        v=(.5-.5*np.cos(np.linspace(0,np.pi,count,dtype=np.float32)))[:,None]
        clip[:count]=clip[:count]*v+dst[x0:x0+count]*(1-v)
    dst[x0:x1]=clip


def load_source(path,duration=None):
    """Match the reference decode by transient before any artistic processing."""
    with sf.SoundFile(str(path)) as f:
        rate=f.samplerate
        a=f.read(-1 if duration is None else round(rate*duration),dtype="float32",always_2d=True)
    if rate!=SR:
        k=math.gcd(rate,SR)
        a=signal.resample_poly(a,SR//k,rate//k,axis=0).astype(np.float32)
    if a.shape[1]==1:
        a=np.repeat(a,2,axis=1)
    if path.stem=="master-key":
        attack=np.nonzero(np.abs(a[:SR//3].mean(axis=1))>.1)[0][0]
        if abs(attack-2462)>3:
            print("Gapless trim difference",int(attack-2462),"samples, using reference decode",flush=True)
            return read(path,SR,2,length=duration)
    return a


def song(version):
    guard.budget(ROOT,10)
    path=AUDIO/"master-key.mp3"
    raw=load_source(path,141)
    mix=np.zeros((N,2),np.float32)
    # First half. Opening percussion, rising top, new bass in the split, then a stop on the editor.
    segment(mix,raw,0,16,0,[(0,1.8),(4,1.95),(7.7,1.3),(8,-1.0),(14,-1.7),(15.85,-3.3)])
    if version=="A":
        segment(mix,raw,16,20,16,[(16,-3.9),(16.93,-3.1),(19.9,-2.5)])
    else:
        segment(mix,raw,16,20,96,[(16,-5.7),(17.65,-4.7),(19.9,-2.8)])
    segment(mix,raw,20,24,100,[(20,-2.75),(21.72,-2.2),(23.73,-1.25)])
    if version=="A":
        segment(mix,raw,24,28,80,[(24,-7.2),(25.8,-7.1),(27.95,-7.0)],.024)
    else:
        segment(mix,raw,24,28,48,[(24,-7.2),(25.8,-7.1),(27.95,-7.0)],.024)
    segment(mix,raw,28,34,84,[(28,-2.0),(29,-2.2),(31.95,-2.95),(32,-6.8),(33.5,-8.5)])
    # Release the last real downbeat, make room for the contact decay.
    tail(mix,bar(32)+.28,1.50)
    mix=fade(mix,.003,.035)
    return mix


class Desk:
    """Short natural wood and paper recordings underpin a related set of resonances."""
    def __init__(self):
        page=load_source(AUDIO/"page.mp3").mean(1)
        stick=load_source(AUDIO/"sticks.mp3").mean(1)
        edge_page=np.nonzero(abs(page)>.12)[0][0]
        edge_stick=np.nonzero(abs(stick)>.12)[0][0]
        self.page=page
        self.stick=stick
        self.page1=int(edge_page)
        self.page2=int(np.argmax(abs(page)))
        self.stick1=int(edge_stick)
        self.ticks=[]
        for i in range(4):
            moment=self.stick1+round(.5*i*SR)
            start=max(0,moment-480)
            idx=int(np.nonzero(abs(stick[start:moment+1800])>.13)[0][0])+start
            self.ticks.append(idx)
        print("paper",self.page1,self.page2,"wood",self.ticks,flush=True)

    @staticmethod
    def pitch(segment,rate):
        times=np.arange(0,len(segment)-1,rate)
        return np.interp(times,np.arange(len(segment)),segment).astype(np.float32)

    @staticmethod
    def resonance(hz,sec,p,v=1,desc=0,harm=(1,1.505,2.025,3.54),weights=(1,.38,.26,.12),attack=.002):
        n=fsec(sec)
        t=np.arange(n,dtype=np.float32)/SR
        wave=np.zeros(n,np.float32)
        for i,(multiple,w) in enumerate(zip(harm,weights)):
            phase=2*np.pi*hz*multiple*(t+desc*(1-np.exp(-34*t))/34)
            shape=(1-np.exp(-t/attack))*np.exp(-t*(6.4+i*.82)/sec)
            wave+=w*shape*np.sin(phase+.19*i)
        return fade(pan(wave*v,p),0,.009)

    def wood(self,i,hz,p,rate=.62):
        source=self.ticks[i%4]
        pre=min(source,round(.004*SR))
        x=self.pitch(self.stick[source-pre:source+fsec(.16)],rate)
        x=low(high(x,260),6200,3)
        hit=round(pre/rate)
        x=fade(peak(pan(x,p),-4.5),.001,.032)
        s=self.resonance(hz,.30,p,desc=.31)
        out=np.zeros((len(s)+hit,2),np.float32)
        stamp(out,x,0)
        stamp(out,peak(s,-3.0),hit)
        return spread(out,[(9,.09,-.03),(17,-.03,.13),(28,.047,.03)]),hit

    def fold(self,i=0,rate=.89,p=0,depth=.48,hz=146.83):
        # The first paper break is dry. The end of the turn has a different grain.
        center=(self.page1,self.page2)[i%2]
        lo=max(0,center-fsec(.174 if not i%2 else .119))
        hi=min(len(self.page),center+fsec(.138 if not i%2 else .178))
        x=self.pitch(self.page[lo:hi],rate)
        hit=round((center-lo)/rate)
        guide=np.linspace(0,1,len(x))
        motion=p+depth*np.sin(np.pi*(guide-.5))
        x=high(low(x,9600),180)
        a=fade(pan(x,np.clip(motion,-.85,.85)),.025,.045)
        a=peak(a,-2.8)
        s=self.resonance(hz,.4,p,desc=.48,harm=(1,1.99,4.07,5.055))
        out=np.zeros((max(len(a),len(s)+hit),2),np.float32)
        stamp(out,a,0)
        stamp(out,peak(s,-4.5),hit)
        return spread(out,[(10,.10,.03),(17,-.06,.08),(26,.08,.04),(39,.02,.065)]),hit

    def print_voice(self,i,hz,p):
        # A light upward wink with an instantaneous wooden contact and a smaller octave.
        src=self.page1 if i%2==0 else self.page2
        n=round(.052*SR)
        x=self.pitch(self.page[src-120:src+n],.83+.092*i)
        wood=fade(pan(high(x,580),p),.0008,.014)
        body=self.resonance(hz,.26,p,desc=.61,harm=(1,1.985,2.98,5.13),weights=(1,.41,.13,.1))
        ring=self.resonance(2*hz,.32,-p*.16,attack=.005)
        out=np.zeros((fsec(.4),2),np.float32)
        stamp(out,peak(wood,-4),0)
        stamp(out,peak(body,-1),140)
        stamp(out,peak(ring,-9),fsec(.041))
        return spread(out,[(12,.1,.05),(21,-.055,.084),(39,.012,.06)]),120

    def slide(self,duration=.405,sign=1,hz=196,bright=.18):
        # Rise inside the word, then a short warm strike. Filtered paper stays audible.
        n=fsec(duration)
        u=np.linspace(0,1,n,dtype=np.float32)
        a=(self.page1,self.page2)[int(sign>0)]
        p=self.page[a-fsec(.112):a-48]
        q=np.interp((u**1.65)*(len(p)-1),np.arange(len(p)),p)
        q=low(high(q,380),6600)
        sine=np.sin(2*np.pi*hz*duration*(.457*u+.193*u*u+.058*u**5))
        sin2=np.sin(2*np.pi*hz*duration*(.713*u+.422*u*u-.017*u**3))
        env=(1-u**14)*u**2.5
        a=peak(q,-5)*(.07+env)+bright*env*(sine+.22*sin2)
        ear=sign*(u-.5)*1.10
        x=fade(pan(a,ear),.012,.013)
        snap=self.resonance(hz,.44,.28*sign,desc=.19)
        out=np.zeros((n+len(snap),2),np.float32)
        stamp(out,peak(x,-5.7),0)
        stamp(out,peak(snap,-2),n)
        return spread(out,[(17,.09,.13),(38,.05,-.067),(59,.035,.01)]),n

    def lock(self):
        c,h=self.fold(1,1.095,0,-.42,98)
        out=np.zeros((fsec(1.63)+h,2),np.float32)
        stamp(out,peak(c,-7.2),0)
        # Shared tones from the real last harmony. A short upper sparkle gives way to air.
        for hz,t,p,v,l in ((103.83,0,0,-2,.81),(155.56,.003,-.17,-6,1.1),(392,.012,.13,-13,1.48),(523.25,.023,.24,-15,.99)):
            tone=self.resonance(hz,l,p,desc=.022,harm=(1,2.01,2.99,3.999),weights=(1,.34,.08,.02),attack=.0015)
            stamp(out,peak(tone,v),h+fsec(t))
        return spread(out,[(27,.12,.17),(41,.12,-.05),(75,.12,.035),(94,-.02,.08)]),h



def triplet(d,variant=0,steps=(10,10)):
    sec=[]
    notes=[196,293.66,392]
    for j in range(3):
        q=(-.26,0,.26)[j]
        x,h=d.wood(variant+j,notes[j],q if variant!=2 else -q,(.53,.624,.743)[j]+.015*variant)
        sec.append((x,h))
    lead=F*(steps[0]+steps[1])+sec[0][1]
    out=np.zeros((lead+fsec(.43),2),np.float32)
    for i,((x,h),df) in enumerate(zip(sec,(steps[0]+steps[1],steps[1],0))):
        stamp(out,peak(x,(-3.2,-2.4,-.9)[i]),lead-df*F-h)
    return out,lead


def build_tracks(v):
    guard.budget(ROOT,10)
    music=song(v)
    d=Desk()
    fx=np.zeros_like(music)
    hits=[]
    cuts=[]

    def spot(frame,label,sound,dbfs,duck=0):
        clip,hit=sound
        take=peak(clip,dbfs)
        hits.append((frame,label,"sound",take,hit))
        stamp(fx,take,frame*F-hit)
        if duck>0:
            cuts.append((frame/FPS,duck,.036,.105))

    def pulse(frame,label):
        hits.append((frame,label,"music",None,None))

    # First question and answer. Keep the source rhythm dry and in front.
    spot(122,"The question contracts to three g characters",d.fold(0,1.31,-.02,.58,196),-13.6,.6)
    pulse(163,"The Raycast signature settles beside the product name")
    spot(264,"Shorthand closes the gap in the promise",d.print_voice(0,293.66,.25),-17.5)
    pulse(325,"Mail takes its place in the open command")
    spot(405,"The Mail result opens a draft",d.fold(1,1.01,-.12,-.54,146.83),-15.5,.9)
    pulse(567,"Left Half is selected in Root Search")
    spot(648,"The Mail window lands on the center seam",d.slide(.40,-1,98,.068),-12.0,1.75)
    # The first and second copies have separate timbres. They recur at the next gig.
    spot(729,"Friday at 6 lifts off the schedule",d.print_voice(0,293.66,-.20),-14.8,.85)
    spot(850,"East Hall lifts off the schedule",d.print_voice(1,392,.18),-15,.85)
    spot(972,"The venue rests above the time in Clipboard History",d.fold(1,1.22,-.12,.53,196),-14.7,.8)
    pulse(1012,"Filtering for Fri isolates the previous entry")
    pulse(1214,"The Snippet phrase hands off to the command")
    pulse(1295,"Create Snippet opens on the musical break")
    spot(1437,"The third g completes the saved keyword",triplet(d,0),-15.8,.8)
    spot(1538,"Save Snippet commits both clipboard placeholders",d.wood(1,196,.1,.51),-15.2,.65)
    pulse(1619,"The two copied spans begin to trade positions")
    spot(1720,"The selected words reach their matching spaces",d.slide(.555,1,146.83,.07),-14.3,.7)
    # A short drop in the backing lets the three-letter performance take the spotlight.
    cuts.append((bar(23,2.4),3.7,.212,.226))
    spot(1922,"The last g triggers expansion in the first draft",triplet(d,1),-10.8,1.24)
    pulse(1943,"The first complete invitation opens on the beat")
    spot(2145,"Sunday at 3 replaces the previous time",d.print_voice(0,293.66,-.20),-13.5,.78)
    spot(2226,"Lake House becomes the most recent copy",d.print_voice(1,392,.18),-13.5,.78)
    cuts.append((bar(29,.03),2.3,.165,.203))
    spot(2357,"The third g triggers the second expansion",triplet(d,2),-12.1,.92)
    spot(2388,"The updated venue and time settle in the draft",d.fold(0,1.52,.04,.48,196),-14,.84)
    pulse(2509,"Next gig arrives with the last drum fill")
    spot(2590,"The complete Raycast wordmark locks",d.lock(),-12.3,.94)
    # Precedence and residual space use smooth, bounded stereo depth.
    duck=np.zeros(N,np.float32)
    for t,amount,a,r in cuts:
        k=fsec(t)
        x=np.linspace(-np.pi,0,fsec(a),endpoint=False)
        y=np.linspace(0,np.pi,fsec(r))
        lo=k-len(x)
        hi=k+len(y)
        duck[lo:hi]=np.maximum(duck[lo:hi],amount*(.5+.5*np.cos(np.r_[x,y])))
    music*=db(-duck)[:,None]

    evidence=[]
    for frame,label,kind,x,h in hits:
        if kind=="music":
            # Use only the isolated arranged music as a direct reference. Mark the attack
            # from energy growth in the edited take, before summing foley and limiting.
            h=fsec(.112)
            a=frame*F-h
            x=music[a:a+fsec(.39)].copy()
            delta=attack_offset(x,h)
            h+=delta
        else:
            delta=0
        evidence.append((frame,label,kind,x,int(h),int(delta)))
    return music,fx,evidence


def attack_offset(x,h):
    """Estimate the local drum edge to millisecond precision, allowing for source feel."""
    n=len(x)//48
    data=x[:n*48].reshape(n,48,2)
    g=np.sqrt(np.mean(data**2,axis=(1,2)))
    e=np.sqrt(np.mean(np.diff(data,axis=1)**2,axis=(1,2)))
    growth=np.maximum(0,e-np.roll(e,4))*1.65+np.maximum(0,g-np.roll(g,3))
    i=round(h/48)
    near=np.arange(max(3,i-17),min(n-1,i+19))
    j=near[np.argmax(growth[near])]
    return int(48*j-h)


def meter(x):
    """BS.1770 K-weighted channel energy, 400 ms windows at a 100 ms hop."""
    b=np.array([[1.53512485958697,-2.69169618940638,1.19839281085285,1,-1.69065929318241,.73248077421585],
                [1,-2,1,1,-1.99004745483398,.99007225036621]],np.float64)
    r=signal.sosfilt(b,x,axis=0)
    words=np.sum((r*r).reshape(-1,4800,2),axis=(1,2))/4800
    m=np.convolve(words,np.ones(4)/4,"valid")
    lk=-.691+10*np.log10(1e-14+m)
    a=m[lk>-70].mean()
    return float(-.691+10*np.log10(m[(lk>-70)&(m>a*.1)].mean()))


def limit(x,ceiling=-2.65):
    # Linked look-ahead. Ramps ride in dB and are interpolated at 48 kHz.
    y=np.max(abs(x).reshape(-1,48,2),axis=(1,2))
    peakdb=np.maximum(0,20*np.log10(1e-9+y)-ceiling)
    p=ndimage.maximum_filter1d(peakdb,size=9)
    t=np.arange(len(p),dtype=np.float64)
    release=np.maximum.accumulate(p+.068*t)-.068*t
    advance=np.maximum.accumulate((p-1.6*t)[::-1])[::-1]+1.6*t
    smooth=np.convolve(np.maximum(release,advance),np.array([.04,.1,.2,.32,.2,.1,.04]),"same")
    gain=np.interp(np.arange(len(x),dtype=np.float32),t*48+24,db(-smooth)).astype(np.float32)
    out=x*gain[:,None]
    return out,[round(float(z),3) for z in np.percentile(smooth,[65,90,99,100])]


def master(music,fx):
    guard.budget(ROOT,10)
    x=high(music+fx,23)
    # Keep the low anchor firmly centered while preserving the original upper image.
    side=low((x[:,0]-x[:,1])*.5,118)
    x[:,0]-=.75*side
    x[:,1]+=.75*side
    target=-14.42
    val=meter(x)
    amount=target-val
    for _ in range(3):
        out,reduction=limit(x*float(db(amount)))
        q=meter(out)
        if abs(q-target)<.075:
            break
        amount+=target-q
    print("pre",round(val,3),"gain",round(amount,3)," LUFS",round(q,3),"sample peak",round(float(amp(out)),2),"GR",reduction,flush=True)
    stats=[]
    for k in range(9):
        r=slice(k*5*SR,(k+1)*5*SR)
        stats.append([k*5]+[round(level(x),2) for x in [music[r],fx[r],out[r],out[r].mean(axis=-1)]])
    assert np.isfinite(out).all() and len(out)==N
    return out,dict(before=val,gain=amount,lufs=q,peak=float(amp(out)),reduction=reduction,levels=stats)


def make(v):
    save_mix(v,*build_tracks(v))


def save_mix(v,a,b,e):
    stem=OUT/("score-"+v)
    stem.mkdir(exist_ok=True,parents=True)
    sound,stats=master(a,b)
    sf.write(stem/"mix.wav",sound,SR,subtype="PCM_24")
    for i in range(6):
        # Low-bandwidth private audition of this audio-only cut.
        frag=sound[i*360000:(i+1)*360000]
        sf.write(stem/("listen-%d.wav"%i),signal.resample_poly(frag,1,2,axis=0),24000,subtype="PCM_16")
    marks=[]
    check=[]
    for f,label,kind,take,hit,offset in e:
        assert 0<=hit<len(take)
        path=stem/("contact-%04d.wav"%f)
        sf.write(path,take,SR,subtype="FLOAT")
        record=dict(frame=f,action=label,reference=path.name,hit=hit,kind=kind,source_attack_ms=round(offset/48,3))
        marks.append(record)
        check.append([f,stage.find_hit(sound,take,f/FPS,hit/SR)])
    report=dict(version=v,statistics=stats,contacts=marks,check=check)
    (stem/"report.json").write_text(json.dumps(report,indent=2,ensure_ascii=False),"utf8")
    print("direct",[(f,row['evidence'],row['delay_ms']) for f,row in check if row['evidence']!="match" or abs(row["delay_ms"])>10],flush=True)


if __name__=="__main__":
    for version in (sys.argv[1:] or ["A"]):
        assert version in ("A","B")
        make(version)
