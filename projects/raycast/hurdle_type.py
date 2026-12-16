"""Numerical collision tests for the two real o counters and the period."""
from jump import *
import relay
def distance(box,x,y,r):
    a,b,u,v=box
    return hypot(max(0,a-x,x-u),max(0,b-y,y-v))-r
def pair_gap(a,b):
    x=max(a[0]-b[2],b[0]-a[2]);y=max(a[1]-b[3],b[1]-a[3])
    return max(x,y)if max(x,y)<0 else hypot(max(0,x),max(0,y))
def parts(t):
    q=slogan()
    o=q.one(4)
    x,y,r=profile_layout(t)
    groups=((0,4,1145,1169,-1),(5,10,1148,1172,1),
            (11,16,1154,1179,1),(16,None,1159,1183,1))
    delays=(0.,.28,.6,1.)
    out={}
    def append(g,dx,dy,down):
        if 1222<=t<1270:down=step_down(t,baseline_lag(g,q))
        high=max(q.y-.5,g.y+dy)
        low=min(q.y+q.h+1.5,g.bottom+dy)
        if high>=low:return
        out[g.index]=(g.x+dx,high+down,g.right+dx,low+down)
    for i,(a,b,ts,te,side)in enumerate(groups):
        if t<=ts:continue
        p=quick(t,ts,te)
        shift=abs(x-o.cx)+max(0,r-14)
        dx=min(0,x-o.cx-max(0,r-14)-8*(1-p)) if side<0 else shift+11*i*(1-p)
        dy=(1-p)*(75+10*i)
        if t>=1330:
            dt=delays[i]*13
            dy+=leave(t,1330+dt,1349+dt)*93
            dx-=28*leave(t,1330+dt,1349+dt)
        down=step_down(t,(10,7,3,1)[i])
        for g in q.piece(a,b):
            if g.index==21 and t>=1330:
                if t<1351:append(g,0,0,down)
            else:append(g,dx,dy,down)
    if t>1166:
        d=leave(t,1332.5,1351.5)
        append(o,x-o.cx-28*d,y-o.cy+93*d,step_down(t,8.5))
    return out

def probe(t):
    q=slogan()
    letters=parts(t)
    o=q.one(4)
    x,y,r=profile_layout(t)
    rim=smooth(t,1156,1171)
    if 1156<t<=1173:r+=7.25*rim
    p=relay.track(t)
    eye=(x,y,r) if t<=1173 else relay.iris_bounds(t) if t>=1336 else None
    avoid=int(4 if t<=1173 else 21)
    out={}
    def add(k,d,i,j):
        row=(round(float(d),3),float(t),i,j)
        if k not in out or row<out[k]:out[k]=row
    for i,v in letters.items():
        if eye and i!=avoid:add('aperture',distance(v,*eye),i,avoid)
        add('bead',distance(v,*p[:3]),i,-1)
        if i+1 in letters and i in (3,4,15,20,21):
            add('boundary',pair_gap(v,letters[i+1]),i,i+1)
    if eye:add('orbit',hypot(eye[0]-p[0],eye[1]-p[1])-eye[2]-p[2],avoid,-1)
    return out
def baseline_review():
    q=slogan()
    def series(v):
        spread=[]
        neighbor=[]
        for t in range(1211,1271):
            marks=[]
            for g in q.glyphs:
                i=g.index
                old=10 if i<4 else 8.5 if i==4 else 7 if i<11 else 3 if i<16 else 1
                h=(key(t-old,(1211,0),(1217,24,7.6),(1228,114,4.6),(1235,132),(1244,128))
                   if not v else step_down(t,baseline_lag(g,q)))
                marks.append(h)
            spread.append((round(max(marks)-min(marks),2),t))
            neighbor.extend((round(abs(a-b),2),t,q.glyphs[j].index)for j,(a,b)in enumerate(zip(marks,marks[1:])))
        return max(spread),max(neighbor)
    print('baseline, total rise / largest neighboring offset',series(0),series(1))
def report(a,b):
    by_key={}
    for t in np.arange(a,b,.25):
        for k,r in probe(t).items():
            if k not in by_key or r<by_key[k]:by_key[k]=r
    print(a,b,by_key)
if __name__=='__main__':
    baseline_review()
    if 'wave' not in sys.argv:
        for a,b in ((1145,1174),(1174,1195),(1195,1256),(1256,1319),(1330,1348),(1348,1363)):report(a,b)
        for g in slogan().glyphs: print(g.index,g.ch,*(round(z,1)for z in (g.x,g.y,g.right,g.bottom)))
