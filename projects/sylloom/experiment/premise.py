"""Private alternative performances. All material from the production is read only."""
from pathlib import Path
import sys
EX=Path(__file__).resolve().parent
PROJECT=EX.parent
sys.path.insert(0,str(PROJECT.parent))
import guard
guard.gentle()
sys.path.insert(0,str(PROJECT))
import cv2
cv2.setNumThreads(1)
cv2.ocl.setUseOpenCL(False)
from stage import *
from dataclasses import dataclass
from reprise import LIVE,VOID,N,NEXT,sound_drive,VOICE,repeat_line
from fold import form,loop_path
from song import bar
from weave import strip
import json,hashlib

def sha(path):
    with path.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def check():
    guard.budget(EX,10)
    read=lambda p:json.loads(p.read_text('utf-8-sig'))
    for mode in ('final','preview'):
        proof=read(PROJECT/'proof'/(mode+'-verification.json'))
        assert sha(PROJECT/(mode+'.mp4'))==proof['sha256']
        if mode=='final':
            assert sha(PROJECT/'poster.jpg')==proof['poster']['sha256']
    manifest=read(PROJECT/'cache'/'final.job.json')['files']
    for name,digest in manifest.items():
        p=PROJECT/name
        if not p.exists():p=PROJECT/'cache'/name
        assert sha(p)==digest,name
    approved=['final.mp4','poster.jpg','preview.mp4','README.md','credits.md',
        'public.txt','WORK.md','edit.json','cues.json','matches.json','details.json']
    state={s:sha(PROJECT/s)for s in approved}
    record=EX/'frozen.json'
    if record.exists():assert read(record)==state
    else:record.write_text(json.dumps(state,indent=2)+'\n','utf-8')
    return state

assert [VOID,LIVE,NEXT,N]==[2199,2314,2429,115]
assert VOICE==(0,29,43,58,86,115)
assert EX.name=='experiment'
HITS=(0,29,43,58,86)
BERRY='5926b7'
RUST='a54007'
OLD='original'
LOOP='thread'
INKED='ink'
PRESS='pressure'
SILK='silk'
FURL='furl'
TIP='tip'
THREADS=(SILK,FURL,TIP)
ALTS=(PRESS,*THREADS)
PARTS=((0,2),(2,4),(5,7),(8,12),(12,14))

def nearest(q,*where):
    return min((q-x+n for x in where for n in (-N,0,N)),key=abs)
def packet(q):
    q=q%N
    band=sound_drive(q)
    k=nearest(q,0,58)
    c=nearest(q,29,86)
    a=q-43
    s=q-58
    return band,k,c,a,s

@dataclass(frozen=True)
class Act:
    sx:float
    sy:float
    rise:float
    ink:object
    charge:float=0.
    bow:float=0.
    tip:float=0.

def action(q,mode):
    if mode in ALTS:
        from full_word import accents
        return accents(q)
    bands,k,c,p,d=packet(q)
    bass,core,edge,air=bands
    # The moments of contact are fixed before any interpolation. The
    # music determines the tensile strength of the following release.
    jam=beat(c,0,6,9)
    heel=beat(k,0,6,9)
    lift=beat(p,0,7,9)
    accent=beat(d,0,7,12)
    if mode==INKED:a=1.
    elif mode==LOOP:a=.72
    else:raise ValueError(mode)
    scalar=.28+.72*a
    press=plateau(k,-9,-2,4,19)
    spring=beat(k,8,7,12)
    pair=plateau(c,-9,-1,3,14)
    breath=plateau(p,-9,-2,3,12)
    hold=plateau(d,-8,0,30,54)
    slow=plateau(d,0,8,27,51)
    tone=.52*core+.38*edge+.1*air
    tension=plateau(d,-5,2,12,52)*(.67+.33*tone)
    wind=knots(k,(-13,0),(-6,-47),(0,128),(8,-112),(16,29),(25,0))
    x=1+scalar*(.57*heel+.23*press+.082*spring)
    y=1+scalar*(.36*press-.39*heel+.31*spring)
    pulse=1 if mode==INKED else .82
    if 31<=q<86: pulse*=.8
    word=blend(INK,BERRY,press*.96)
    it=Act(x,y,pulse*wind+a*(18*jam+28*lift),word,press*(.71+.27*bass),
        a*21*(heel-spring),a*14*(heel-spring))
    # A clap opens into two halves but the letterspace closes again on
    # the exact clap. Restitution opens a smaller, softer gap.
    span=knots(c,(-14,0),(-6,1),(0,0),(5,.29),(12,0))
    fold=knots(c,(-14,0),(-6,1),(0,0),(6,-.27),(14,0))
    fall=knots(c,(-12,0),(-6,35),(0,-102),(7,32),(17,0))
    body=beat(c,0,9,13)
    def side(sign):
        value=blend(INK,RUST,pair)
        return Act(1+scalar*(.153*pair+.107*jam),
            1+scalar*(.22*body+.32*jam),a*(fall+sign*47*fold-24*heel),
            value,pair*(.77+.22*edge),a*16*body,-sign*a*24*jam)
    jump=knots(p,(-11,0),(-6,38),(0,-126),(7,46),(14,-19),(21,0))
    pickup=Act(1+scalar*(.146*lift+.058*breath)-.085*tension,
        1+a*(.23*breath+.24*lift),a*(jump-24*heel+27*jam),
        blend(INK,RUST,breath),breath*(.8+.2*core),-a*45*lift,0.)
    stretch=knots(d,(-7,0),(0,98),(8,-61),(18,26),(33,-35),(49,0))
    length=1+scalar*(.2*accent+.29*hold+.065*slow*core)
    depth=1+scalar*(.42*accent+.34*hold+.15*slow*tone)
    prolong=Act(length,depth,a*(stretch+34*lift+(core-.4)*41*slow),
        blend(INK,BERRY,hold),tension,a*14*hold,a*26*hold*(1-slow*.5))
    # Pl to ay, Play to it, it to loud, loud to er.
    gaps=(a*(55*span-8*jam),-13*press-12*pair,-12*press-8*breath,11*lift+5*hold)
    return (side(-1),side(1),it,pickup,prolong),gaps

@lru_cache(maxsize=3)
def alphabet(mode):
    size=260 if mode==LOOP else 264
    base=bar('Play','louder',size,482,-.033).line
    heavy=bar('Play','louder',size,568,-.033).line
    data=[]
    for i,j in PARTS:
        path=base.slice(i,j)
        raw=box(path)
        # Both master outlines come from the same shaped run.
        masters=form(path,heavy.slice(i,j))
        data.append((path,raw,masters))
    return base,data

@dataclass(frozen=True)
class Body:
    motion:Act
    path:sk.Path
    b:tuple
    x:float
    y:float
    w:float
    h:float
    master:object
    def vertex(self,p):
        u,v=p
        return (self.x+(u-self.b[0])*self.motion.sx,
            self.y+(v-self.b[1])*self.motion.sy)
    def trace(self):
        return tx(self.path,self.x-self.b[0]*self.motion.sx,self.y-self.b[1]*self.motion.sy,
            self.motion.sx,self.motion.sy)
    def bounds(self):return self.x,self.y,self.x+self.w,self.y+self.h

def place_words(q,mode):
    q%=N
    acts,gaps=action(q,mode)
    line,data=alphabet(mode)
    baseline=540-line.cy
    widths=[(b[2]-b[0])*a.sx for (_,b,_),a in zip(data,acts)]
    spans=[v+data[i+1][1][0]-data[i][1][2]for i,v in enumerate(gaps)]
    x=.5*(W-sum(widths)-sum(spans))
    groups=[]
    for i,((p,b,m),a) in enumerate(zip(data,acts)):
        h0=b[3]-b[1]
        y=baseline+(b[1]+b[3])*.5+a.rise-.5*h0*a.sy
        groups.append(Body(a,p,b,x,y,widths[i],h0*a.sy,m))
        x+=widths[i]+(spans[i] if i<4 else 0)
    return groups

def knead(body):
    # A continuous map through the actual contours. All points move
    # through their own counter spaces with no copies behind.
    a=body.motion
    if max(abs(a.bow),abs(a.tip),abs(a.charge))<.00005:return body.trace()
    m=body.master
    p=lerp(m.light.p,m.heavy.p,clamp(a.charge))
    u,v=p.T
    z=(u-u.min())/np.ptp(u)
    h=(v-v.min())/np.ptp(v)
    # Keep side bearings invariant. The pressure bunches up the
    # outer shoulders and increases the height near the center.
    wave=np.sin(np.pi*z)
    xx=body.x+body.w*(z+.025*a.charge*np.sin(2*np.pi*z))
    yy=body.y+body.h*h+a.bow*(wave-.45)+a.tip*(z-.5)
    yy+=(h-.5)*a.charge*body.h*(.16*wave-.065)
    return loop_path(np.column_stack((xx,yy)),m.contours)

def play(c,q,mode):
    q=q%N
    wash(c,PAPER)
    if mode==OLD:return repeat_line(c,q)
    groups=place_words(q,mode)
    if mode==LOOP:
        from thread_pass import transfers
        transfers(c,q,groups)
        for b in groups:paint(c,b.trace(),b.motion.ink)
    elif mode in ALTS:
        from full_word import show
        if mode in THREADS:
            from tie import underline
            underline(c,q,groups,mode)
        show(c,q,groups)
    else:
        for b in groups:paint(c,knead(b),b.motion.ink)

def private_still(t,mode,w=640,fn=None):
    assert 0<=t<N and mode in [LOOP,INKED,OLD,*ALTS]
    guard.budget(EX,10)
    s=sk.Surface(w,round(w*9/16));c=s.getCanvas();c.scale(w/W,w/W)
    play(c,t,mode)
    s.makeImageSnapshot().save(str(EX/(fn or f'{mode}-{t}.png')),sk.kPNG)
if __name__=='__main__':
    check()
    private_still(int(sys.argv[2]),sys.argv[1])
