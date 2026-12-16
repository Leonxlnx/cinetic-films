from pathlib import Path
import sys
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from openbook import *
import json

def regions(c,t,shift=(0.,0.,0.),fill=None):
    dx,dy,other=shift
    x,y,z=book(t)
    p,q,r=final_words()
    a=ease(t,40.021,40.748,1.763)
    base=token(x,y,z)
    leading=sk.Path()
    if not base.interpolate(p,1.-a,leading):raise RuntimeError('Study')
    following=transform(textshape('mode','Book',-.017),
                    x+(54.+width('Study ',63.,'Book',-.017)-.017*63.)*z,y+.367*63.*z,z*63./2048.)
    trailing=sk.Path()
    if not following.interpolate(q,1.-a,trailing):raise RuntimeError('mode')
    icon=(x-30.6*z,y-34.*z,61.2*z,68.6*z)
    b,d,e=map(boxshape,(leading,trailing,r))
    if c is not None:
        c.clear(color(WHITE))
        chat.page_icon(c,x+dx,y+dy,z,chat.PEN)
        translated(c,leading,dx,dy,paint(chat.PEN))
        translated(c,trailing,dx,dy,paint(chat.PEN))
        translated(c,r,other,dy,paint(BLACK))
    return dict(time=round(t,4),study=b,mode=d,icon=icon,secondary=e,
             left=icon[0],right=d[0]+d[2],extent_center=.5*(icon[0]+d[0]+d[2]),
             gap_first=b[0]-icon[0]-icon[2],gap_next=d[0]-b[0]-b[2],
             gap_below=e[1]-b[1]-b[3],heading_top=min(icon[1],b[1],d[1]),
             baseline=b[1]+b[3],mode_base=d[1]+d[3],last=e[1]+e[3])
def optical(image):
    # Give a monochrome blue stroke proportionately less contrast weight
    # than a black stroke. Compare overall extent and visual mass.
    luminance=cv.cvtColor(image,cv.COLOR_RGB2GRAY)
    ink=255.-luminance.astype(float)
    ys,xs=np.where(ink>128.)
    def center(w):return float((w*np.arange(len(w))).sum()/w.sum())
    return dict(ink_extent=[int(xs.min()),int(ys.min()),int(xs.max()),int(ys.max())],
            cx=center(ink.sum(0)),cy=center(ink.sum(1)))
def test():
    moments=[regions(None,t) for t in np.linspace(40.2,42.22,1001)]
    active=[r for r in moments if r['time']>=40.745]
    frames=[]
    detail=[]
    for dx,dy,other in [(0,0,0),(-18,1,7),(-8,9,10),(9,14,9),(-4,-7,0),(0,8,0)]:
        surface,c=sheet(768)
        report=regions(c,43.,(dx,dy,other))
        source=pixels(surface)
        image=cv.resize(source,(384,216),interpolation=cv.INTER_AREA)
        report['optical']=optical(image)
        report['choice']=[dx,dy,other]
        frames.append(cv.copyMakeBorder(image,1,1,1,1,cv.BORDER_CONSTANT,value=(222,222,222)))
        detail.append(report)
    print(detail[0],flush=True)
    for k in ('extent_center','gap_first','gap_next','gap_below','heading_top'):
        print(k,min(r[k] for r in active),max(r[k] for r in active))
    print('Transient gap',min(q['gap_first'] for q in moments),min(q['gap_next'] for q in moments))
    encode(S/'centering.png',np.vstack([np.hstack(frames[i:i+2]) for i in range(0,len(frames),2)]))
    (S/'centering.json').write_text(json.dumps(detail,indent=2))
if __name__=='__main__':test()
