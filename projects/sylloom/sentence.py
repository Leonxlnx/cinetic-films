"""An actor is a shaped run. The whole line prepares space before the
individual words arrive. Slits follow the 1:2 cut of the two l stems."""
from stage import *

@dataclass(frozen=True)
class Piece:
    word:str
    path:sk.Path
    x:float
    end:float
    top:float
    bottom:float
    @property
    def cx(self):return (self.x+self.end)/2
    @property
    def cy(self):return (self.top+self.bottom)/2
    @property
    def w(self):return self.end-self.x

class Phrase:
    def __init__(self,text,size,weight,track):
        L=self.L=shape(text,size,weight,track)
        self.am=[]
        start=0
        for word in text.split(' '):
            p=L.slice(start,start+len(word))
            l,t,r,b=box(p)
            self.am.append(Piece(word,p,l,r,t,b))
            start+=len(word)+1
        self.cx=L.cx
        self.cy=L.cy
        self.size=size
    def live_right(self,t,frames,early=12,tail=4):
        spans=[a.end for a in self.am]
        value=spans[0]
        if len(frames)!=len(spans):raise ValueError((self.L.text,frames))
        for i,k in enumerate(frames[1:]):
            value+=(spans[i+1]-spans[i])*u(t,k-early,k+tail)
        return value
    def origin(self,t=0,frames=None,x=960,y=540,early=12,tail=4):
        return x-(self.cx if frames is None else .5*(self.am[0].x+self.live_right(t,frames,early,tail))),y-self.cy

@lru_cache(maxsize=160)
def phrase(text,size,weight=471,track=-.035):
    return Phrase(text,size,weight,track)

def stripe_gate(l,r,top,bottom,cy,slope=.5):
    return curve((l-(top-cy)*slope,top),(r-(top-cy)*slope,top),(r-(bottom-cy)*slope,bottom),(l-(bottom-cy)*slope,bottom),None)

def silk_gate(c,path,a,col,vivid=PURPLE,pulse=0,width=None,reverse=False,skew=.5):
    if a<.0005:return
    if a>.999 and pulse<.002:
        paint(c,path,col);return
    l,t,r,b=box(path)
    h=b-t
    if width is None:width=h*.24
    z=.5*(b+t)
    margin=2+h*abs(skew)*.51
    slope=skew*(-1 if reverse else 1)
    tip=lerp(l-margin-width,r+margin+width,a) if not reverse else lerp(r+margin+width,l-margin-width,a)
    with mask(c,path):
        if reverse:
            paint(c,stripe_gate(tip,r+margin+2,t-2,b+2,z,slope),col)
            if pulse>0:paint(c,stripe_gate(tip,tip+width,t-2,b+2,z,slope),vivid,pulse)
        else:
            paint(c,stripe_gate(l-margin-2,tip,t-2,b+2,z,slope),col)
            if pulse>0: paint(c,stripe_gate(tip-width,tip,t-2,b+2,z,slope),vivid,pulse)
def breath(c,path,t,k,col=INK,v=PURPLE,kind=0,power=1):
    '''Arrive at k. Further movement tends to zero during the read.'''
    z=path.computeTightBounds();h=z.height()
    if t<k-11:return
    if t>=k+14:paint(c,path,col);return
    if kind==0:
        q=land(t,k-10,k+2,2.1)
        with local(c,-h*.35*(1-q),0):
            silk_gate(c,path,q,col,v,1,h*.28)
    if kind==1:
        q=land(t,k-8,k+1,2.4)
        scale=1-.31*(1-q)+.045*beat(t,k+1,4,8)
        y=.63*h*(1-q)-.025*h*beat(t,k,4,10)
        with crop(c,z.left()-25,z.top()-35,z.right()+26,z.bottom()+1,True):
            mod(c,path,0,y,1-.045*beat(t,k,4,7),scale,col=blend(v,col,u(t,k-4,k+7)),alpha=q)
    if kind==2:
        q=land(t,k-8,k+1,2.3)
        with local(c,.19*h*(1-q),0):silk_gate(c,path,q,blend(v,col,u(t,k-4,k+7)),v,1,reverse=True)
    if kind==3:
        q=u(t,k-9,k+1)
        y=h*(1-q)*.65
        off=h*(1-q)*.32
        frac=clamp(2*q)
        with local(c,-off,-y):
            with crop(c,z.left()-60,z.top()-1,z.right()+60,z.centerY()):
                paint(c,path,col,frac)
        with local(c,off,y):
            with crop(c,z.left()-60,z.centerY(),z.right()+60,z.bottom()+2):
                paint(c,path,col,frac)
    if kind==4:
        q=land(t,k-10,k+2,3.8)
        mod(c,path,.5*h*(1-q),0,.87+.13*q,1,col=blend(v,col,u(t,k,k+11)),alpha=clamp(1.3*q))

def launch(c,ph,t,frames,x=960,y=540,fill=INK,high=None,kind=(0,1,2),early=12,tail=4):
    if high is None: high={}
    with local(c,*ph.origin(t,frames,x,y,early,tail)):
        for i,(piece,k) in enumerate(zip(ph.am,frames)):
            col=high.get(i,fill)
            breath(c,piece.path,t,k,col,PURPLE if fill==INK else YOLK,kind[i%len(kind)])

def kick(c,p,t,k,base,hit,power=1,ink_under=False):
    # The pressure peaks exactly at contact. A rolled return lets an
    # elastic rebound settle before the competing instrument speaks.
    b=p.computeTightBounds()
    d=t-k
    h=b.height()
    gain=beat(t,k,5,7)*power
    push=beat(t,k+7,7,10)*power
    move=knots(d,(-10,0),(-5,-.05),(0,.064),(7,-.091),(16,.008),(23,0))*power
    sx=1+.047*gain-.029*push
    sy=1-.182*gain+.117*push
    tint=blend(base,hit,plateau(t,k-3,k,k+3,k+19))
    if ink_under:
        pos=knots(d,(-9,-25),(0,12),(8,3),(20,0))
        w=b.width()*(.30+.7*plateau(d,-8,0,9,20))
        x=b.centerX();y=b.bottom()+h*.18
        amp=knots(d,(-12,0),(-5,0),(0,1),(8,.7),(18,0))
        path=curve((x-w/2,y),(x-w*.25,y,x-w*.2,y+pos,x,y+pos),(x+w*.2,y+pos,x+w*.25,y,x+w/2,y))
        line(c,path,hit,h*.043,amp)
    pivot(c,p,b.centerX(),b.bottom(),0,h*move,sx,sy,col=tint)

def split_gap(p):
    # Select a real glyph side-bearing nearest the word's balance point.
    # This leaves counters intact when the hands move apart.
    segments=[]
    for verb,v in p:
        if verb==sk.Path.kMove_Verb:
            x=v[0].x()
            segments.append([x,x])
        elif verb!=sk.Path.kClose_Verb:
            for a in v:
                segments[-1][0]=min(segments[-1][0],a.x())
                segments[-1][1]=max(segments[-1][1],a.x())
    parts=[]
    for x,y in sorted(segments):
        if parts and x<=parts[-1][1]:parts[-1][1]=max(parts[-1][1],y)
        else:parts.append([x,y])
    bounds=p.computeTightBounds()
    if len(parts)<2:return bounds.centerX()
    center=bounds.left()+.385*bounds.width()
    return min([.5*(i[1]+j[0])for i,j in zip(parts,parts[1:])],key=lambda q:abs(q-center))

def clap(c,p,t,k,base,hit,power=1):
    # One seam. Two color fields jump together with the clap.
    d=t-k
    z=p.computeTightBounds(); h=z.height();cy=z.centerY()
    edge=knots(d,(-11,0),(-5,1),(0,0),(4,.14),(11,0))*power
    drift=knots(d,(-11,0),(-5,-.044),(0,0),(6,.019),(13,0))*power
    col=blend(base,hit,plateau(d,-5,-.1,3,14))
    if edge<.001:
        paint(c,p,col);return
    cx=split_gap(p)
    for side in (-1,1):
        a,b=(z.left()-h,cx) if side<0 else (cx,z.right()+h)
        with local(c,.073*h*side*edge,-drift*h*side):
            with crop(c,a,z.top()-2,b,z.bottom()+2):
                paint(c,p,col)
                if edge>.04:
                    with mask(c,p):
                        l=cx+side*.11*h*edge
                        paint(c,stripe_gate(l-h*.084,l+h*.084,z.top()-2,z.bottom()+2,cy),blend(hit,SNOW,.6),edge*.86)
def selected(c,path,t,tag,k,base=INK):
    if tag=='Kick':kick(c,path,t,k,base,PURPLE,.7)
    else:clap(c,path,t,k,base,'a54e12',.74)
def strips(c,path,t,hit,col,accent,span=16):
    # Readable traveling stress, not a second copy of the word.
    paint(c,path,col)
    if not hit-span<=t<hit+span:return
    l,a,r,b=box(path);z=(a+b)/2
    x=lerp(l-(b-a),r+b-a,u(t,hit-span,hit+span))
    d=(b-a)*.49
    with mask(c,path):
        paint(c,stripe_gate(x-d,x+d,a-2,b+2,z),accent)
def seam(c,p,t,k,intensity=1,base=INK,tone=PURPLE):
    b=p.computeTightBounds();h=b.height();v=u(t,k-7,k+9)
    with mask(c,p):
        paint(c,p,base)
        if .001<v<.999:
            x=lerp(b.left()-.6*h,b.right()+.6*h,v)
            paint(c,stripe_gate(x-h*.23,x+h*.23,b.top()-2,b.bottom()+2,b.centerY()),tone,intensity)
