"""UI position and type measurement. This module has no context or raster output."""
from interface import *
from dataclasses import dataclass
import replay
import firstlight
import approval
import bounds

@dataclass
class Print:
    name:str
    box:tuple
    clip:tuple
    color:tuple
    alpha:float
    softness:float
    blur:float
    layer:int
    @property
    def x(self):return .5*(self.box[0]+self.box[2])
    @property
    def y(self):return .5*(self.box[1]+self.box[3])
    @property
    def w(self):return self.box[2]-self.box[0]
    @property
    def h(self):return self.box[3]-self.box[1]
    @property
    def visible(self):
        def extent(b,c,l,r,v):
            return max(.0,min(c,r,v)-max(.0,b,l))
        x,y,u,v=self.box
        a,b,c,d=self.clip
        return extent(x,u,a,c,W)*extent(y,v,b,d,H)/(max(.02,self.w)*max(.02,self.h))
    @property
    def safe(self):
        x,y,u,v=self.box
        return min(x,y,W-u,H-v)
    def row(self):
        return [round(float(q),3) for q in (self.x,self.y,self.w,self.h,self.visible,self.alpha,self.softness,self.blur,self.safe)]

class Probe:
    def __init__(self,parent,handle):
        self.parent=parent
        self.handle=handle
    def draw(self,*args,**kwargs):
        self.parent.instructions.append((self.handle,args,kwargs))
    def print(self,*args,**kwargs):
        self.draw(*args,**kwargs)

class Plot:
    def __init__(self,c):
        self.c=c
        self.tex=None
        self.n=320
        self.contours=Probe(c,'edges')
    def light(self,*args,**kwargs):self.c.instructions.append(('shape',args,kwargs))
    def ui(self,*args,**kwargs):self.c.instructions.append(('track',args,kwargs))

class Measure(Canvas):
    def __init__(self):
        self.atlas=Atlas()
        self.res=1.
        self.spectrum=Plot(self)
        self.cutEdge=Probe(self,'cut')
        self.trench=Probe(self,'trench')
        self.impression=Probe(self,'impression')
        self.relief=Probe(self,'press')
        self.transfer=Probe(self,'reprise')
        self.acousticMotion=Probe(self,'acousticMotion')
        self.name=''
        self.start(0)
    def bytes(self):raise RuntimeError('Position data only')
    def image(self):raise RuntimeError('Position data only')
    def start(self,t):
        self.layer=0
        self.frame=t
        self.keep=None
        self.printed=[]
        self.plane=flat
        self.instructions=[]
    def shutter(self,at,t,span=.43,n=3):at(t,span/n)
    def world(self,*args,**kwargs):self.instructions.append(('base',args,kwargs))
    def store(self):
        self.keep=self.layer
        self.layer+=1
        self.use()
    def join(self,kind=0,origin=(X,Y),distance=1000.,feather=18.,angle=0.,shadow=.26,lit=.16,refraction=.0,
             extra=(0.,0.,0.,0.),profile=None,motion=(.0,.0,.0,.0)):
        # Account for the overlap of the two projections over the edit point.
        # This is deliberately conservative at a moving edge, ignoring refraction.
        self.instructions.append(('join',kind,(origin,distance,feather,angle)))
        ca,sa=cos(radians(angle)),sin(radians(angle))
        def mask(x,y):
            dx,dy=x-origin[0],y-origin[1]
            rt=dx*ca+dy*sa
            cross=-dx*sa+dy*ca
            if kind<.5:d=abs(rt)-distance
            elif kind<1.5:d=rt-distance
            elif kind<2.5:d=hypot(dx,dy)-distance
            elif kind<3.5:
                q,r=abs(dx)-distance+extra[1],abs(dy)-extra[0]+extra[1]
                d=hypot(max(q,.0),max(r,.0))+min(max(q,r),.0)-extra[1]
            elif kind<4.5:d=abs(rt)-distance-extra[0]*cross**2*.001
            else:
                d=max(abs(rt)-distance,abs(cross)-extra[0])
            return 1.-ramp(-feather,feather,d)
        for p in self.printed:
            if p.visible<=.0001:continue
            taps=[mask(p.x+u*p.w,p.y+v*p.h) for u in (-.48,.0,.48) for v in (-.44,.44)]
            p.alpha*=min(taps) if p.layer==self.layer else 1.-max(taps)
        self.keep=None
    def lens(self,focus=DOF_NONE,shift=(0.,0.,0.,0.),spot=(X,Y,-3.,-1.),grade=(1.,1.,1.),grain=.003,path=None):
        self.instructions.append(('lens',focus,shift))
        for p in self.printed:
            if p.layer!=self.layer:continue
            x,y=p.x,p.y
            d=abs(x*focus[0]+y*focus[1]-focus[2])
            p.softness+=max(.0,d*focus[3]*.001-.35)
            xx,yy=x-spot[0],y-spot[1]
            flow=ramp(spot[2],spot[3],hypot(xx,yy))
            p.blur+=flow*hypot(shift[0]+xx*shift[2]-yy*shift[3],shift[1]+yy*shift[2]+xx*shift[3])
            if path is not None:p.blur+=flow*hypot(*path.variation(x,y))
    def type(self,text,*args,**kwargs):
        self.name=text
        return super().type(text,*args,**kwargs)
    def icon(self,name,*args,**kwargs):
        self.name='@'+name
        return super().icon(name,*args,**kwargs)
    def _add(self,sprite,x,y,w,h,color,alpha,plane=None,r=0.,outline=0.,soft=0.,blur=(0.,0.),clip=FULL,gradient=None,axis=(0.,1.)):
        if not sprite or alpha<.0005 or w<.01 or h<.01:return
        p=plane or self.plane
        if p.raw(x,y)[2]<.015:return
        if p.a[2]==0 and p.b[2]==0 and p.b[0]==0 and p.a[1]==0:
            x0,y0=p(x-.5*w,y-.5*h)
            x1,y1=p(x+.5*w,y+.5*h)
        else:
            corners=[p(x+dx*w,y+dy*h) for dx in (-.5,.5) for dy in (-.5,.5)]
            xs,ys=zip(*corners)
            x0,x1=min(xs),max(xs)
            y0,y1=min(ys),max(ys)
        movement=blur.bounds(x,y,w,h) if isinstance(blur,InkMotion) else blur
        item=Print(self.name,(x0,y0,x1,y1),clip,rgb(color),float(alpha),float(soft),hypot(*movement),self.layer)
        self.printed.append(item)
    def evaluate(self,f):
        self.start(f)
        replay.show(self,self.spectrum,f)
        return self.printed

EDITORIAL=(LABEL,HEADING,READ,REVIEW,PLAY,ASK,CHECK,'3 tests passed.')
UI=('@star','@cue','Read','(waveform.js)','(player.js)',f'Read {len(approval.BEFORE)} lines',f'Read {len(approval.PLAYER)} lines',
    approval.OFFER,'Yes',' (shift+tab)','Update',approval.COUNTS,'Bash command','npm test',
    ' npm test *','(npm test)',*bounds.CASE,'Miami Spice','Grumplefunk','@scrub','@pointer')
KEYS=EDITORIAL+UI
PARTIAL=(approval.AFTER[16],approval.BEFORE[11])

def regions(hits):
    previous=None
    current=[]
    for f in hits:
        if previous is not None and f!=previous+1:
            yield current
            current=[]
        current.append(f)
        previous=f
    if current:yield current

def main(tag):
    c=Measure()
    guard.budget(ROOT,10)
    keeps={s:{} for s in KEYS+PARTIAL}
    crowded=[]
    for f in range(FRAMES):
        queue=c.evaluate(f)
        if f%270==0:guard.budget(ROOT,10)
        visible=set()
        for p in queue:
            if p.name not in keeps or p.visible<.001:continue
            priority=p.alpha*p.visible*p.h
            current=keeps[p.name].get(f)
            if current is None or priority>current[3]*current[4]*current[5]:
                keeps[p.name][f]=p.row()
            if p.name in EDITORIAL and p.visible>.995 and p.alpha>.8 and p.h>44:visible.add(p.name)
        if len(visible)>1:crowded.append([f,sorted(visible)])
    exportjson('test/positions-'+tag+'.json',keeps)
    digest={}
    for s,entries in keeps.items():
        bright={f for f,v in entries.items() if v[4]>=.993 and v[5]>=.86 and v[6]<max(3.35,.072*v[3]) and v[7]<5.}
        sections=[]
        for run in regions(sorted(bright)):
            if len(run)<5:continue
            ar=np.asarray([entries[f] for f in run])
            gr=dict(first=run[0],last=run[-1],native_h=round(float(ar[:,3].min()),1),
                    small_h=round(float(ar[:,3].min())*390/W,1),safe=round(float(ar[:,-1].min()),1))
            sections.append(gr)
        if sections:digest[s]=sections
    print(c.atlas.stats(),len(crowded),'overlaps',crowded[:4])
    for s,reg in digest.items():
        print(s,' '.join(f"{r['first']}–{r['last']} {r['native_h']}px / {r['safe']}" for r in reg))
    exportjson('test/type-'+tag+'.json',dict(legible=digest,overlap=crowded))
    size()

if __name__=='__main__':main(*(sys.argv[1:2] or ['work']))

