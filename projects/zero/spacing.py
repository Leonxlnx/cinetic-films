"""Path and interval measurements. Executed before animation is rendered."""
from pathlib import Path
import math,sys,json
D=Path(__file__).resolve().parent
sys.path.insert(0,str(D.parent))
import guard
guard.gentle()
from vector import *
import opening as op
import construction as build
import transport as type2
import experience as exp
from motion import beat
from studio import published_window,revised_phase,edited_pose,SCALE,FULL,FULL_BOX
from registration import at as slit_at,HALF
from PIL import Image

def question(f):
    _,_,web,bloom,_,pre,left,y=op.positions(f)
    return (left,web,web+op.word_width("website"),bloom,bloom+op.word_width("bloom"))
def surface(f):
    p=build.middle_pose(f)
    return (p.ink[1],1./p.field,p.exhibit[3],p.exhibit[1])
def grip(f):
    extent,hue,x,y,r=type2.mechanism(f)
    return (x,y,extent*700.+220.,r*12.,type2.register(f)+420.)
def test_drag(f):
    slider=FULL_BOX[0]+SCALE*FULL.dot(revised_phase(f))
    echo=FULL_BOX[0]+SCALE*FULL.dot(edited_pose(f).open)
    return (slider,echo)
def window(f):
    (x,y,w,h),p=published_window(f)
    return (x,x+w,y,y+h,h/p.field)
def width(f):
    w,z,v=exp.layout(f)
    offset=w*.5-z*v.side
    return (960.-w*.5,960.-offset,960.+offset,960.+w*.5)
def registration(f):
    a,b=slit_at(f,0.)
    return (a,b,-HALF,HALF)
def page(f):
    w,z,v=exp.layout(f)
    p=exp.finished_pose(f)
    return (w/1920.,p.field/4.,exp.live_phase(f),p.elev*.66)
def finish(f):
    p=exp.closeup_pose(f)
    return (p.exhibit[1],p.exhibit[2],p.focal,p.exhibit[3])

def chart(c,caption,top,fn,a,b,low,high,tags):
    inks=[0x963c67,0x35685e,0x3f57b7,0xd99047,0x172b32]
    label(c,caption,40.,top+12.,21.,BLACK,500,-.022,0)
    x=496.
    for j,key in enumerate(tags):
        circle(c,x,top+12.,4.,inks[j])
        label(c,key,x+10.,top+12.,14.,BLACK,400,-.01,0)
        x+=advance(key,14,400,-.01)+42.
    x0=76.;x1=1457.;y0=top+44.;y1=top+217.
    args=list(range(a,b+1))
    readings=np.asarray([fn(i) for i in args])
    result={}
    for i in range(6):
        y=interp(y0,y1,i/5.)
        segment(c,x0,y,x1,y,EDGE,1.)
        label(c,f'{interp(high,low,i/5.):g}',63.,y,12.,MUTED,400,-.01,1)
    for k in range(89):
        pos=beat(k)
        if pos<a or pos>b:continue
        x=interp(x0,x1,(pos-a)/(b-a))
        segment(c,x,y0,x,y1,0xd8d8dd,1.)
        label(c,str(pos),x,y1+12.,12.,MUTED)
    for j,key in enumerate(tags):
        points=[(interp(x0,x1,(i-a)/(b-a)),interp(y1,y0,(row[j]-low)/(high-low))) for i,row in zip(args,readings)]
        lineart(c,points,inks[j],2.08)
        velocity=np.diff(readings[:,j])
        k=int(np.argmax(np.abs(velocity)))
        acc=np.diff(velocity)
        jolt=np.diff(acc)
        m=int(np.argmax(np.abs(acc)))
        p=int(np.argmax(np.abs(jolt)))
        result[key]={"largest_step":round(float(velocity[k]),5),"at":a+k+1,
            "peak_acc":round(float(acc[m]),5),"acc_at":a+m+2,
            "peak_jerk":round(float(jolt[p]),5),"jerk_at":a+p+3}
    return result

cases=[
    ('The baseline',question,107,173,300.,1560.,['start','website L','website R','bloom L','bloom R']),
    ('Script on the curving surface',surface,431,596,-.42,1.8,['pigment','inverse field','angle','spread']),
    ('The counter releases its grip',grip,1270,1416,200.,1080.,['o center x','baseline y','track','radius ×12','camera +420']),
    ('Two-way test in Preview',test_drag,1416,1582,936.,1396.,['control','flower response']),
    ('Visit Site becomes the viewport',window,1859,1884,0.,1280.,['left','right','top','bottom','height / field']),
    ('An expanding waterline',width,2041,2118,0.,1920.,['outer left','logo left','notes right','outer right']),
    ('The responsive viewport',page,1884,2353,0.,1.05,['width','half-field / 4','opening','elevation × .66']),
    ('The last diagonal',finish,2470,2587,-.72,2.1,['seam','tissue','focus','angle']),
    ('Slit over the original mark in pixels',registration,2500,2537,-48.,48.,['lower edge','upper edge','negative limit','positive limit']),
]
s=sk.Surface(1504,46+len(cases)*259);c=s.getCanvas();c.clear(color(WHITE))
records={}
for k,(name,*params) in enumerate(cases):records[name]=chart(c,name,24.+k*259.,*params)
data=s.makeImageSnapshot().toarray(colorType=sk.ColorType.kRGBA_8888_ColorType)
Image.fromarray(data).convert("RGB").save(D/'review'/'paths.png')
(D/'review'/'paths.json').write_text(json.dumps(records,indent=2))
for k,v in records.items():print(k,[(field,row['largest_step'],row['at']) for field,row in v.items()])
print('Question dot',op.TARGET,'Ring',type2.OSC)
print('Question gap',[(n,round(question(n)[3]-question(n)[2])) for n in (112,125,132,139,145,148,152,156,169)])
print('Hold to rib front',[(n,round(surface(n)[0],2)) for n in (448,464,478,490,505,511,518,532)])
