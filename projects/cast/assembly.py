"""Scored editorial cut with live acoustic gestures and sample-clock contacts.

The two draft mixes in score.py establish the source joints. This passage
preserves the exposed melodic response of the first and adds actual rests.
"""
from pathlib import Path
import sys
ROOT = Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT.parent))
import guard
guard.gentle()
sys.path.insert(0,str(ROOT))

from score import *
from positions import KEYS,stroke


def phrase(dst,src,beg,end,source_bar,gain,pre=.032,slip=0):
    # A local excerpt trim belongs to this new edit. The original source phase
    # estimate is only the grid reference. A forward slip reaches the note earlier.
    lead=fsec(bar(beg))
    start=max(0,lead-fsec(pre) if beg else 0)
    stop=min(N,fsec(bar(end)))
    anchor=fsec(SOURCE+source_bar*BAR+slip)
    a=anchor+start-lead
    b=a+(stop-start)
    if a<0 or b>len(src):raise ValueError((beg,end,a,b,len(src)))
    excerpt=src[a:b].copy()
    levels=trace([(bar(k)-start/SR,d) for k,d in gain],len(excerpt))
    excerpt*=db(levels)[:,None]
    if beg:
        n=lead-start-fsec(.005)
        v=.5-.5*np.cos(np.linspace(0,np.pi,n,dtype=np.float32))
        excerpt[:n]=excerpt[:n]*v[:,None]+dst[start:start+n]*(1-v[:,None])
    dst[start:stop]=excerpt


def aperture(a,b,c,d):
    start=round(a*F)
    end=round(d*F)
    if not (0<=start<end<=N and a<b<=c<d):raise ValueError((a,b,c,d))
    w=np.ones(end-start,np.float32)
    l=round(b*F)-start
    r=end-round(c*F)
    w[:l]=.5-.5*np.cos(np.linspace(0,np.pi,l,dtype=np.float32))
    w[-r:]=.5+.5*np.cos(np.linspace(0,np.pi,r,dtype=np.float32))
    return slice(start,end),w


def gated_room(x,t0,t1,seed):
    # The tail belongs to the actual preceding beat. It bridges into the silence
    # and is short enough to leave the last trigger dry.
    dry=fade(low(high(x[t0*F:t1*F],286),6900),.017,.021)
    ir=np.zeros((fsec(.78),2),np.float32)
    rng=np.random.default_rng(seed)
    for n in range(160):
        ms=16+float(rng.random())**.76*735
        p=float(rng.uniform(-.72,.72))
        level=(.73+.27*rng.random())*math.exp(-ms*.0059)*(-1 if n%2 else 1)
        ir[fsec(ms*.001)]=level*np.array([math.sqrt(1-p),math.sqrt(1+p)])
    out=signal.fftconvolve(dry,ir,axes=0).astype(np.float32)
    return fade(out,.011,.085)


def recording(version):
    guard.budget(ROOT,10)
    take=load_source(AUDIO/"master-key.mp3",141)
    mix=np.zeros((N,2),np.float32)
    phrase(mix,take,0,20,0,
           [(0,1.30),(3.8,1.48),(7.7,.67),(8,-1.23),(11,-1.63),(14,-1.93),(15.85,-3.3),
            (16,-3.85),(16.93,-3.28),(19.9,-2.62)],.032,.008)
    phrase(mix,take,20,24,100,[(20,-2.9),(21.72,-2.4),(23.73,-1.6)],.032,.013 if version=="E" else .004)
    phrase(mix,take,24,28,80,[(24,-7.2),(25.8,-7.12),(27.95,-7.06)],.024)
    phrase(mix,take,28,34,84,[(28,-2.37),(29,-2.41),(31.95,-3.13),(32,-6.8),(33.5,-8.5)])
    del take
    tail(mix,bar(32)+.28,1.50)
    # An intentional half-beat of air on the first answer, full stop before the
    # downbeat, then a smaller pocket under the repeat. Preserve the lead line.
    strong=version in ("C","E","F","G","H")
    curve=[
        (77,95,118,132,3.15 if version in ("E","F","G","H") else 2.1),
        (391,401,409,420,1.57),
        (622,637,650,669,1.82),
        (1404,1416,1438,1453,3.8 if strong else 2.7),
        (1630,1641,1655,1665,1.2),
        (1868,1887,1939.8,1942.8,25.8 if strong else 11.6),
        (2325,2337,2357,2371,6.45 if version in ("E","F","G","H") else (5.25 if strong else 3.9)),
    ]
    decay=gated_room(mix,1861,1884,657)
    for a,b,c,d,amount in curve:
        interval,p=aperture(a,b,c,d)
        mix[interval]*=db(-p*amount)[:,None]
    stamp(mix,peak(decay,-20.3 if strong else -25.),1861*F)
    from balance import width
    return fade(width(mix,version),.003,.035)


def combine(sounds):
    """Align the acoustic contacts and preserve any preceding breath in the take."""
    hit=max(s[0][1] for s in sounds)
    n=hit+max(len(s[0][0])-s[0][1] for s in sounds)
    out=np.zeros((n,2),np.float32)
    for (x,h),lev in sounds:stamp(out,peak(x,lev),hit-h)
    return out,hit


def group(items):
    start=min(t*F-h for t,(x,h),lev in items)
    stop=max(t*F-h+len(x) for t,(x,h),lev in items)
    y=np.zeros((stop-start,2),np.float32)
    for t,(x,h),level in items:stamp(y,peak(x,level),t*F-h-start)
    return y,-start


class Key(Desk):
    def thin(self,j,p=0,pitch=1.15):
        # Hard edge from a different recorded strike. Its measured onset is
        # retained through the rate change, even at very low playback levels.
        f=self.ticks[j%4]
        lead=min(144,f)
        raw=self.stick[f-lead:f+fsec(.087)]
        index=round(lead/pitch)
        x=self.pitch(raw,pitch)
        x=high(low(x,10800),560)
        return fade(pan(x,p),.0008,.029),index

    def hammer(self,i,hz,p=0,grade=1):
        hard=self.thin(i,p,(.846,1.05,1.17,1.28)[i%4])
        soft=self.wood(i+1,hz,p,.571+.046*(i%3))
        strike=self.resonance(hz*2,.24,p,.8,.091,(1,1.997,2.94,4.59),(1,.49,.21,.08),.00082)
        tone=self.resonance(hz*.5,.31,p*.5,.7,.41,(1,2.13,3.02,4.76),(1,.13,.06,.025),.0025)
        return combine([(hard,-3.4+grade),(soft,-3.25),((strike,0),-7.5),((tone,0),-4.1)])

    def accent(self,i,hz,p=.05,depth=.46,rate=1.034):
        a=self.fold(i,rate,p,depth,hz)
        b=self.thin(i,p,.74+.097*(i%3))
        return combine([(a,-1.55),(b,-4.75)])

    def response(self,hz,p=0):
        membrane=self.resonance(hz,.365,p,.93,.58,(1,2.09,2.9,6.12),(1,.44,.13,.04),.0014)
        chrm=self.resonance(hz*3,.127,p,.67,-.13,(1,1.777,2.5,4.899),(1,.33,.16,.07),.00073)
        skin=self.thin(2,p,.618)
        return combine([((membrane,0),-1.6),((chrm,0),-8.3),(skin,-3.7)])

    def touch(self,i,hz,p):
        tick=self.thin(i+1,p,1.36-.106*(i%4))
        bright=self.rim(i,hz,p)
        natural=self.wood(i+3,hz*.5,.32*p,.86)
        return combine([(tick,-4.1),(bright,-3.6),(natural,-6.8)])

    def rim(self,i,hz,p):
        tap=self.thin(i,p,.66+.09*i)
        ring=self.resonance(hz,.225,p*.69,.95,.044,(1,2.03,3.002,4.13),(1,.23,.115,.07),.0016)
        dep=self.resonance(.5*hz,.3,0,.81,.079,(1,2.001,4.01,6.005),(1,.17,.12,.08),.0017)
        return combine([(tap,-8.4),((ring,0),-2.1),((dep,0),-7.4)])


class Stage:
    def __init__(self,music):
        self.instrument=Key()
        self.music=music
        self.extra=np.zeros_like(music)
        self.records=[]
        self.gestures=[]
        self.dips=[]

    def spot(self,f,label,take,gain,room=0,register=True):
        x,h=take
        z=peak(x,gain)
        start=f*F-h
        if start<0 or start+len(z)>len(self.extra):raise ValueError((label,f,start,len(z)))
        stamp(self.extra,z,start)
        if register:self.records.append((f,label,"sound",z,h))
        self.gestures.append(dict(frame=f,action=label,start=int(start),samples=len(z),peak=gain,reference=register))
        if room:
            self.dips.append((f,room))

    def pulse(self,f,label):
        self.records.append((f,label,"music",None,None))

    def keyset(self,index,notes,levels,response):
        d=self.instrument
        wording=(
            ("First g enters the Keyword field","Second g enters the Keyword field","Third g completes the keyword"),
            ("First g lands in the draft","Second g lands in the draft","Third g triggers the first invitation"),
            ("First g starts the second trigger","Second g enters the new draft","Third g supplies the updated values"),
        )[index]
        for j,(f,hz,level) in enumerate(zip(KEYS[index],notes,levels)):
            pos=(j-1)*(.245 if index==1 else .166)
            if index==2:pos*=-1
            self.spot(f,wording[j],d.hammer(j+index,hz,pos,response),level)

    def pluck(self,take,notes):
        d=self.instrument
        for j,hz in enumerate(notes):
            f,x,n,rate=stroke(take,j)
            stereo=(x-.5)*.49+(.28 if not take else -.28)
            dbfs=(-22.5,-21.6,-21,-21.35,-22.3,-23.9)[j]-.9*take
            self.spot(f,"Acoustic pulse on the event listing",d.rim(n,hz,stereo),dbfs,0,False)

    def finish(self):
        dips=np.zeros(len(self.music),np.float32)
        for f,level in self.dips:
            box,x=aperture(f-4.1,f-.32,f+1.33,f+8.8)
            dips[box]=np.maximum(dips[box],x*level)
        self.music*=db(-dips)[:,None]
        evidence=[]
        for f,label,kind,x,h in sorted(self.records):
            shift=0
            if kind=="music":
                h=fsec(.112)
                a=f*F-h
                x=self.music[a:a+fsec(.39)].copy()
                shift=attack_offset(x,h)
                h+=shift
            evidence.append((f,label,kind,x,int(h),int(shift)))
        return self.music,self.extra,evidence


def perform(version,inspect=False):
    room=recording(version)
    st=Stage(room)
    d=st.instrument
    narrow=version in ("F","G","H")
    triple=d.touch if narrow else d.rim
    hit,band=st.spot,st.pulse

    # A muted statement of the keyboard rhythm is nested in the first fold.
    openers=group([
        (-20,d.rim(0,196,-.28),-10.1),
        (-10,d.rim(1,293.66,-.02),-8.5),
        (0,d.accent(0,196,.10,.53,1.26),-1.6),
    ])
    if version in ("E","F","G","H"):
        hit(102,"The first strip clears the first g",d.rim(0,196,-.28),-16.4,.51)
        hit(112,"The second strip clears the second g",d.rim(1,293.66,-.02),-15.67,.43)
        hit(122,"The third strip lets go and a caret follows the three letters",d.accent(0,196,.10,.53,1.26),-10.77)
    else:
        hit(122,"The paper contracts to three g characters",openers,-10.65)
    band(163,"The Raycast signature and Mac launcher line settle")
    hit(284 if version in ("E","F","G","H") else 264,"The light reaches the second half of shorthand",d.print_voice(0,293.66,.25),-14.2 if version in ("E","F","G","H") else -14.8,.4)
    band(325,"Open Mail lands before the letters become a result")
    hit(405,"The Mail envelope opens into a draft",d.accent(1,146.83,-.12,-.54,1.015),-11.45,.7)
    hit(588,"The highlighted Left Half command is accepted",d.response(196,.16),-13.97 if version in ("E","F","G","H") else -15.35,.67,version in ("E","F","G","H"))
    split=combine([(d.slide(.40,-1,98,.068),-2.6),(d.response(196,-.28),-4.25)])
    hit(648,"The Mail window reaches the center seam",split,-10.45)
    st.pluck(0,[196,293.66,392,523.25,392,261.63])
    hit(729,"Friday at 6 is copied from the schedule",d.print_voice(0,293.66,-.20),-12.8,.97)
    hit(850,"East Hall is copied from the schedule",d.print_voice(1,392,.18),-13.35,1.09)
    hit(972,"Clipboard History now holds the venue above the time",d.accent(1,196,-.12,.53,1.22),-11.7,1.25)
    band(1012,"Fri completes the filter on the previous entry")
    hit(1053,"The empty paper takes its first ink",d.accent(0,261.63,-.23,-.52,1.72),-14.95,.43,version in ("E","F","G","H"))
    hit(1164,"The i and t from invite land beside Save",d.hammer(1,293.66,-.19,.74) if version=="H" else triple(1,392,-.23),-13.45 if version=="H" else (-13.75 if narrow else -14.8),.9 if version=="H" else .72,version in ("E","F","G","H"))
    band(1214,"The top of Root Search passes behind the Snippet line")
    band(1295,"Create Snippet opens on the musical break")

    notes=[196,293.66,392]
    st.keyset(0,notes,(-13.8,-13.1,-11.7),.67)
    hit(1498,"Save Snippet commits both clipboard placeholders",d.hammer(1,196,.12),-11.93,1.32)
    band(1619,"The paper starts crossing the word blanks")
    if version=="H":band(1670,"The fi from fill lands in first")
    hit(1679,"The venue takes its place on the paper",triple(3,196,.13),-13.02 if narrow else -14.8,.82,version in ("E","F","G","H"))
    seat=combine([(d.slide(.526,.96,146.83,.061),-3.1),(d.response(293.66,.10),-3.4),
                  (d.accent(1,196,-.17,.23,1.71),-5.8)])
    hit(1720,"The earlier time settles beneath the venue",seat,-10.45,1.82)
    hit(1750,"The two rows part for the typing cue",d.accent(0,196,-.14,.42,1.51) if narrow else d.fold(0,1.51,-.14,.42,196),-14.11 if version=="H" else (-15.15 if narrow else -16.4),.62 if version=="H" else .33,version in ("E","F","G","H"))
    hit(1882,"The word three turns into an insertion point",d.thin(2,.03,.77),-16.55,.0,version in ("E","F","G","H"))
    st.keyset(1,notes,(-12.15,-11.5,-9.6),.48)
    band(1943,"The first complete invitation locks to its two baselines")

    band(2064,"The insertion point opens a second event listing")
    st.pluck(1,[196,392,233.08,392,233.08,155.56])
    hit(2145,"Sunday at 3 replaces the previous time",d.print_voice(0,233.08,-.20),-12.33,1.08)
    hit(2226,"Lake House becomes the most recent copy",d.print_voice(1,392,.18),-12.1,1.12)
    hit(2266,"The carried e arrives in Same",triple(0,392,-.25),-14.35 if narrow else -15.6,.4,version in ("E","F","G","H"))
    second_levels=(-11.98,-11.49,-10.61) if version in ("E","F","G","H") else (-13.68,-12.97,-11.42)
    if version=="H":second_levels=(-11.45,-11.21,-10.29)
    st.keyset(2,notes,second_levels,.91)
    hit(2388,"The updated venue and time settle in the draft",d.accent(0,196,.03,.49,1.56),-11.96,1.21)
    band(2509,"Next gig arrives with the last drum fill")
    locked=combine([(d.lock(),-1.41),(d.accent(1,207.65,-.03,.30,1.32),-5.15),
                    (d.thin(3,-.17,.94),-7.63)])
    hit(2590,"The whole Raycast wordmark locks in place",locked,-9.94,1.58)

    path=OUT/("score-"+version)
    path.mkdir(parents=True,exist_ok=True)
    (path/"gestures.json").write_text(json.dumps(sorted(st.gestures,key=lambda i:i["frame"]),indent=2),"utf8")
    a,b,e=st.finish()
    if inspect:return a,b,e
    save_mix(version,a,b,e)


if __name__=="__main__":
    version=sys.argv[1]
    if version not in ("C","D","E","F","G","H"):raise ValueError(version)
    perform(version)
