"""Deterministic continuous timeline, sampled in output-frame units.

The entire route, including the 3D view, exists at every fractional frame.
One output frame uses a centered, rectangular exposure. The shorter sweeps
on text keep its stems solid. No timing is interpolated from a movie.
"""
from blocking import *
import opener as O
import desktop as U
import revision as C
import trial as T
import harbor as H
import voyage as V
import dusk as D
import terminus as E
import cv2 as cv
cv.setNumThreads(1)
cv.ocl.setUseOpenCL(False)
import time,json,hashlib
from collections import Counter

FPS=60
WIDTH=1920
HEIGHT=1080
TOTAL=2700
FREEZE=2592
BRANCH=E.BRANCH

# Sampling is set by the fastest moving edge sharing a composition.
# (last active frame, nominal samples at full size, open fraction)
RAYS=[
    (117, 0,.218),  # computed from the illustrated carriage and the overline
    (166, 1,0.),
    (179, 2,.22),
    (185, 5,.222),
    (204, 8,.194),
    (214, 5,.222),
    (262, 3,.257),
    (291, 3,.257),
    (322, 2,.225),
    (350, 1,0.),
    (363, 6,.198),
    (388, 7,.169),
    (404, 5,.218),
    (437, 3,.204),
    (566, 1,0.),
    (598, 6,.196),
    (628, 5,.217),
    (652, 5,.220),
    (682, 4,.223),
    (708, 2,.196),
    (728, 2,.205),
    (746, 3,.195),
    (771, 5,.182),
    (789, 3,.212),
    (816, 5,.195),
    (846, 4,.189),
    (868, 2,.228),
    (901, 2,.202),
    (918, 3,.245),
    (925, 4,.206),
    (945, 8,.104),
    (959, 5,.172),
    (1007,4,.258),
    (1026,3,.249),
    (1040,2,.19),
    (1096,1,0.),
    (1115,4,.218),
    (1148,6,.212),
    (1166,3,.212),
    (1189,1,0.),
    (1267,2,.249),
    (1319,4,.234),
    (1340,3,.241),
    (1379,1,0.),
    (1492,2,.232),
    (1575,2,.28),
    (1592,2,.208),
    (1642,3,.174),
    (1664,2,.223),
    (1812,3,.309),
    (2038,2,.346),
    (2052,4,.196),
    (2087,5,.148),
    (2217,2,.176),
    (2226,5,.243),
    (2245,9,.163),
    (2257,5,.24),
    (2289,3,.267),
    (2318,2,.242),
    (2340,1,0.),
    (2376,2,.229),
    (2412,1,0.),
    (2448,3,.252),
    (2519,0,.206),
    (2532,2,.22),
    (2561,4,.204),
    (2582,3,.209),
    (2591,2,.225),
    (TOTAL,1,0.)]
def sampling(f,width,qa='master'):
    for end,n,shutter in RAYS:
        if f<=end:break
    if n==0:
        speed=abs((O.nose(f+.5)-O.nose(f-.5)) if f<118 else (E.arriving(f+.5)-E.arriving(f-.5)))
        if 92<f<107:speed=max(speed,42.)
        if f>105 and f<118:speed=9.
        n=min(12,max(2,math.ceil(speed*shutter/1.57)))
    if qa=='single':return 1,0.
    if qa=='preview':
        if n>1:n=max(1,math.ceil(n*width/WIDTH*.565))
        return n,shutter*.87
    if qa=='detail':
        n=max(1,math.ceil(n*width/WIDTH))
        return n,shutter
    assert qa=='master' and width==WIDTH
    return n,shutter

def exposures(f,width,qa='master'):
    n,shutter=sampling(f,width,qa)
    if n<=1:return (float(f),)
    # Restrict the two masters to identical frames before the editorial alternate.
    if f in (0,BRANCH):return tuple(f+shutter*(i+.5)/(2*n) for i in range(n))
    if f>=FREEZE:return (float(FREEZE),)
    return tuple(f+shutter*((i+.5)/n-.5) for i in range(n))
def composition(c,f,mini,public=False,jitter=(0.,0.)):
    if f<263:O.opening(c,f)
    elif f<567:U.context(c,f)
    elif f<1536:T.resolve(c,f)
    elif f<2038:V.scene(c,f,mini,jitter)
    elif f<2218:D.handover(c,f,mini)
    else:E.end_scene(c,f,public)
def camera_alpha(f):
    return min(sm(f,1652,1665),1-sm(f,2018,2038))
def offsets(n):
    if n==2:return ((-.126,-.14),(.126,.14))
    if n==3:return ((-.147,.11),(.14,.08),(.007,-.19))
    return [(0.,0.)]*n

def reading(f,public):
    # These intervals are deliberately still. No accelerated or resampled shot.
    for a,b in ((122,160),(445,485),(519,566),(1080,1095),(2592,2699)):
        if a<=f<=b:return (a,bool(public))
    return None

class Plate:
    """Local shutter samples of the two backgrounds behind a fast wipe."""
    def __init__(self,width,fn,f):
        self.width=width
        s=sk.Surface(width,width*9//16)
        c=s.getCanvas();c.clear(0xffffffff);c.scale(width/1920,width/1920)
        fn(c,f)
        self.ink=s.makeImageSnapshot()
    def __call__(self,c,a):
        if a<=0:return
        p=sk.Paint(Alphaf=a) if a<1 else None
        if self.width==1920:c.drawImage(self.ink,0,0,sk.SamplingOptions(),p)
        else:c.drawImageRect(self.ink,R(0,0,1920,1080),sk.SamplingOptions(),p)

class Projector:
    def __init__(self,width=1920,quality='master',jitter=True):
        assert width%16==0 and sampling(0,width,quality)
        self.width=width;self.height=width*9//16
        self.quality=quality;self.jitter=jitter
        self.mini=None
        self.one=np.empty((self.height,width,4),dtype='u1')
        self.pair=np.empty_like(self.one)
        self.under=None
        self.accum=np.empty_like(self.one,dtype='u2')
        info=sk.ImageInfo.Make(width,self.height,sk.ColorType.kBGRA_8888_ColorType,sk.AlphaType.kPremul_AlphaType)
        self.framebuffer=sk.Surface.MakeRasterDirect(info,self.one)
        assert self.framebuffer
        self.c=self.framebuffer.getCanvas()
        self.c.scale(width/WIDTH,width/WIDTH)
        self.held=None
        self.counts=Counter()
    def __enter__(self):return self
    def __exit__(self,*args):self.close()
    def close(self):
        if self.mini:
            self.mini.close()
            self.mini=None
        self.under=None
    def ensure(self,f):
        if self.mini is None and V.FIRST_RAIL-.5<=f<D.FULL+.5:
            guard.budget(P,10)
            ss,shadow=(1.5,2400) if self.quality=='master' else (1.29,1728) if self.quality=='detail' else (1.18,1344)
            self.mini=H.Miniature(self.width,ss=ss,shadow=shadow)
        elif self.mini is not None and f>D.FULL+2:self.close()
    def sample(self,f,public=False,jitter=(0.,0.)):
        c=self.c
        if not V.FIRST_RAIL<=f<D.FULL:c.clear(0xffffffff)
        first=c.getSaveCount()
        c.save()
        if V.FIRST_RAIL<=f<D.FULL:
            target=memoryview(self.one).cast('B')
            self.mini.draw(*V.parameters(f),jitter=jitter,target_bytes=target)
            if f<=V.LAST_PLAN:V.crossing(c,f,self.mini)
            if f>=D.FOLD:D.handover(c,f,self.mini,background=False)
        else:composition(c,f,self.mini,public,jitter)
        c.restoreToCount(first)
        self.counts['evaluations']+=1
        return self.one
    def miniature_pass(self,seq,dst):
        # Temporal integration stays on the Radeon through the whole exposure.
        n=len(seq)
        for i,k in enumerate(seq):
            alpha=camera_alpha(k) if self.jitter else 0
            a,b=offsets(n)[i]
            out=memoryview(dst).cast('B') if i==n-1 else False
            self.mini.draw(*V.parameters(k),jitter=(a*alpha,b*alpha),target_bytes=out,weight=1/(i+1))
        self.counts['evaluations']+=n
    def expose(self,f,public=False,sharp=False):
        assert 0<=f<TOTAL
        self.ensure(f)
        self.counts['frames']+=1
        key=reading(f,public)
        if key is not None and key==self.held:
            return self.one
        self.held=None
        seq=exposures(f,self.width,self.quality) if not sharp else (float(f),)
        n=len(seq)
        if seq[0]>V.LAST_PLAN and seq[-1]<D.FOLD:
            self.miniature_pass(seq,self.one)
            return self.one
        if n==1:
            v=self.sample(seq[0],public)
            self.held=key
            return v
        jitter=camera_alpha(f) if self.jitter else 0
        positions=offsets(n)
        sail=seq[0]>=D.FOLD and seq[-1]<D.FULL and n>2
        arch=seq[0]>2218 and seq[-1]<2255 and n>2
        plates=[]
        if sail or arch:
            # Only the mask moves at ~80 pixels per frame. Give that edge up to
            # nine samples. Two or three traces suffice for the slower backgrounds.
            if sail:
                if self.under is None:self.under=np.empty_like(self.one)
                self.miniature_pass([float(f)],self.under)
            groups=min(3 if arch else 2,n)
            for idx in range(groups):
                a,b=(n*idx)//groups,(n*(idx+1))//groups
                at=sum(seq[a:b])/(b-a)
                plate=Plate(self.width,D.poster,at) if arch or at>D.INK-.25 else None
                train=Plate(self.width,E.station,at) if arch else None
                plates.extend([(plate,train)]*(b-a))
        for i,k in enumerate(seq):
            a,b=positions[i]
            if sail:
                np.copyto(self.one,self.under)
                D.handover(self.c,k,self.mini,background=False,plate=plates[i][0])
                self.counts['evaluations']+=1
            elif arch:
                E.arrival(self.c,k,*plates[i])
                self.counts['evaluations']+=1
            else:self.sample(k,public,(a*jitter,b*jitter))
            if n==2:
                if i==0:np.copyto(self.pair,self.one)
                else:cv.addWeighted(self.pair,.5,self.one,.5,0,dst=self.one)
                continue
            if i==0:np.copyto(self.accum,self.one,casting='safe')
            else:cv.add(self.accum,self.one,dst=self.accum,dtype=cv.CV_16U)
        if n>2:cv.convertScaleAbs(self.accum,dst=self.one,alpha=1./n)
        return self.one

def writepng(name,image):
    path=P/'proof'/(name+'.png')
    assert image.shape[2] in (3,4)
    if image.shape[2]==4:
        assert cv.minMaxLoc(cv.extractChannel(image,3))[0]>=255
        image=cv.cvtColor(image,cv.COLOR_BGRA2BGR)
    assert cv.imwrite(str(path),image,[cv.IMWRITE_PNG_COMPRESSION,2])
    return path

def cards():
    # A few isolated native framing tests. No movie or frame sequence.
    shots=[62,193,373,544,634,938,1131,1608,1994,2072,2238,2491]
    cols=3;w=448;h=w*9//16;m=8
    board=np.full(((h+m)*math.ceil(len(shots)/cols)+m,(w+m)*cols+m,3),235,'u1')
    report=[]
    with Projector() as projector:
        for i,f in enumerate(shots):
            guard.budget(P,10)
            start=time.perf_counter();v=projector.expose(f)
            timing=time.perf_counter()-start
            count=sampling(f,1920)[0]
            print(f,'time',round(timing,3),count,'rays',flush=True)
            assert v[:,:,3].min()==255
            if f in (544,1131,1994,2072):writepng('native'+str(f),v)
            if f in (62,193,634,938,1608,2238,2491):
                writepng('motion'+str(f),v[329:837,520:1470])
            fit=cv.resize(v,(w,h),interpolation=cv.INTER_AREA)
            x=m+(i%cols)*(w+m);y=m+(i//cols)*(h+m)
            board[y:y+h,x:x+w]=fit[:,:,:3]
            report.append({'frame':f,'evaluations':count,'seconds':round(timing,5)})
    writepng('exposures',board)
    (P/'proof'/'cost.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
    for w,q in [(960,'preview'),(1280,'detail'),(1920,'master')]:
        ns=[sampling(f,w,q)[0] for f in range(TOTAL)]
        print(w,q,sum(ns),'scene evaluations',Counter(ns))
if __name__=='__main__':cards()

