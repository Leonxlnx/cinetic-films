"""Private substitution for the printed turn only, f915–1000.

The 'ow' from 'Now' belongs to 'down'. The 'in' from 'count-in' leads
'into'. These are the exact shaped letters, re-registered at their new
locations, with 'count' retained in the center.
"""
import sys
from pathlib import Path
TRIAL=Path(__file__).parent.resolve()
sys.path.insert(0,str(TRIAL.parent))
from words import *
import demo
from dataclasses import dataclass

OLD,NEW=demo.OLD,demo.NEW
BASE_A=demo.OLD_COUNT.anchor()[0]
BASE_B=demo.NEW_COUNT.anchor()[0]
BASE=demo.retitle
# After selection, retain the first approved expressions on the left of
# the A/B sheet. Resolve only the saved title function from that snapshot.
PREVIOUS=TRIAL.parent/'earlier'/'demo.py'
if PREVIOUS.is_file():
    from importlib.util import spec_from_file_location,module_from_spec
    spec=spec_from_file_location('earlier_demo',PREVIOUS)
    original=module_from_spec(spec)
    spec.loader.exec_module(original)
    BASE=original.retitle
CUTIN=915
CUTOUT=1001
def part(v,key):return v.select(key)

@dataclass(frozen=True)
class Strip:
    key:str
    side:int
    begin:int
    lift:int
    cross0:int
    cross1:int
    settle:int
    height:int
    color:int
    before:int
    after:int

ARCS=(
    Strip('ow',-1,925,945,949,978,982,258,MINT,CANVAS,MINT),
    Strip('in',+1,917,943,948,977,980,274,MELON,MELON,CANVAS),
)
SOURCES={k:OLD.select(k) for k in ('N','ow','turn that','-','in')}
TARGETS={k:NEW.select(k) for k in ('in','to a','d','ow','n.')}
CORE=list('count')
HEART=[demo.OLD.select(k,1 if k in ('o','u','n') else 3 if k=='t' else 0) for k in CORE]
for k,v in zip(CORE,HEART):
    assert v.ink[0]>=demo.OLD_COUNT.ink[0]-.01,(k,v.ink)
for arc in ARCS:
    assert max(abs(a-b) for a,b in zip(inkdim(SOURCES[arc.key]),inkdim(TARGETS[arc.key])))<.001

def common(f):
    return CX+mix(BASE_A,BASE_B,ease(f,942,979))

def strength(f):
    return ease(f,948,962)*(1-ease(f,965,980))

def core_shape(f,i):
    v=HEART[i]
    x,y=v.anchor()
    lift=strength(f)
    size=1+.205*lift
    offset=(x-BASE_A)*size+(i-2)*28*lift
    return common(f)+offset,CY+y*size,size

def core(c,f):
    direction=ease(f,952,974)
    for i,v in enumerate(HEART):
        x,y,z=core_shape(f,i)
        xx,yy=v.anchor()
        col=blend(MELON,MINT,ease(f,950+i*3,960+i*3))
        with posed(c,x,y,z):
            draw_at(c,v,-xx,-yy,col)

def draw_at(c,v,x,y,col,a=1):
    with posed(c,x,y):draw(c,v.path,col,a)

def cut_type(c,v,x,y,t,hue,sgn,anchor=0):
    """Fold a piece into the cut boundary nearest its destination."""
    if t<.0005:
        draw_at(c,v,x,y,hue)
        return
    if t>=.9999:return
    ax,ay=v.anchor(anchor,.5)
    with save(c):
        c.concat(fold_matrix(x+ax,y+ay-sgn*55*t,48*t,
                         yaw=0,pitch=sgn*85*t,fl=1240))
        c.translate(-ax,-ay)
        draw(c,v.path,blend(hue,PLUM,.6*t),a=1-ease(t,.73,1))

def neighbors(c,f):
    if f<955:
        x=common(f)-BASE_A
        cut_type(c,SOURCES['N'],x,CY,ease(f,943,951),CANVAS,1)
        cut_type(c,SOURCES['turn that'],x,CY,ease(f,940,952),CANVAS,-1,1)
        cut_type(c,SOURCES['-'],x,CY,ease(f,941,950),MELON,1)
    if f>969:
        x=common(f)-BASE_B
        cut_type(c,TARGETS['to a'],x,CY,1-ease(f,970,983),CANVAS,-1,1)
        cut_type(c,TARGETS['d'],x,CY,1-ease(f,973,984),MINT,1)
        cut_type(c,TARGETS['n.'],x,CY,1-ease(f,971,983),MINT,1)

def trans(arc,f):
    item=SOURCES[arc.key]
    v=TARGETS[arc.key]
    x0,y0=item.anchor()
    x1,y1=v.anchor()
    p=ease(f,arc.cross0,arc.cross1)
    total=u(f,arc.lift,arc.settle)
    rise=ease(f,arc.lift,959)*(1-ease(f,968,arc.settle))
    x=common(f)+mix(x0-BASE_A,x1-BASE_B,p)
    y=CY+mix(y0,y1,p)+arc.side*arc.height*rise
    xy=1+(.34 if arc.side==1 else .27)*rise
    incline=-sin(2*pi*total)*21
    return x,y,xy,incline

def sample_edges(arc,f):
    x,y,z,angle=trans(arc,f)
    w=inkdim(SOURCES[arc.key])[0]
    half=w*.5+mix(3,27,gate(f,arc.lift,955,973,arc.settle))
    h=59+20*gate(f,arc.lift,955,973,arc.settle)
    a=angle*pi/180
    ux,uy=z*cos(a),z*sin(a)
    direction=-arc.side
    tx,ty=x-ux*half*direction,y-uy*half*direction
    return (tx+uy*h,ty-ux*h),(tx-uy*h,ty+ux*h),(x,y,z,angle,half,h)

def ribbon(c,arc,f,ink):
    low=arc.lift
    high=arc.settle
    if f<=arc.begin:
        x=common(f)-BASE_A
        draw_at(c,ink,x,CY,arc.before)
        return
    if f>=high+10:
        draw_at(c,TARGETS[arc.key],common(f)-BASE_B,CY,arc.after)
        return
    start,end,state=sample_edges(arc,f)
    x,y,z,angle,half,h=state
    amt=out(f,arc.begin,arc.begin+12,2.4)*(1-ease(f,high-1,high+9))
    side=-arc.side
    if low<f<high:
        lag=(18 if side>0 else 17)*gate(f,low,959,967,high)
        points=[sample_edges(arc,f-lag*(1-i/36))[:2] for i in range(37)]
        profile=poly([a for a,b in points]+[b for a,b in reversed(points)])
        boxcol=arc.color
        if lag>.01:
            draw(c,profile,boxcol)
    ax,ay=ink.anchor()
    with posed(c,x,y,z,rot=angle):
        bg=center(0,0,2*half,2*h)
        col=arc.before if f<960 else arc.after
        draw_at(c,ink,-ax,-ay,col)
        if amt>0:
            with clipped(c,center(half*(amt-1)*side,0,2*half*amt,2*h)):
                box(c,bg,arc.color)
                draw_at(c,ink,-ax,-ay,PLUM)

def design(c,f):
    fill(c,PLUM)
    neighbors(c,f)
    for arc in ARCS:ribbon(c,arc,f,SOURCES[arc.key])
    core(c,f)

def private(c,f):
    if f<CUTIN or f>=CUTOUT:return BASE(c,f)
    design(c,f)

def render(c,f):
    return private(c,f)

def study(frames,cols=4,w=416,fn=design,outfile='draft.jpg',reference=False):
    h=w*9//16
    gap=9
    s,c=layer((w+gap)*cols+gap,(h+37)*ceil(len(frames)/cols)+gap,INK)
    for j,f in enumerate(frames):
        if j%5==0:guard.budget(ROOT,10)
        im,d=layer(w,h,CANVAS)
        d.scale(w/W,w/W)
        if reference and j%2==0:BASE(d,f)
        else:fn(d,f)
        x=gap+j%cols*(w+gap)
        y=gap+j//cols*(h+37)
        c.drawImage(im.makeImageSnapshot(),x,y)
        label(c,f'{f:04d}    {f/FPS:.2f} s',x+6,y+h+15,16,CREAM)
    jpg(TRIAL/outfile,s.makeImageSnapshot(),98)
if __name__=='__main__':
    args=sys.argv[1:]
    if args and args[0]=='still':
        f=int(args[1])
        w=int(args[2]) if len(args)>2 else 1152
        s,c=layer(w,w*9//16,PLUM)
        c.scale(w/W,w/W)
        design(c,f)
        jpg(TRIAL/f'turn-{f}.jpg',s.makeImageSnapshot(),98)
    else:
        study([915,924,933,939,944,948,951,954,957,960,963,966,969,972,975,978,981,984,988,996])

