"""A real movement from the working JavaScript and one pointer with a precisely defined tip."""
from ink import *
from dataclasses import dataclass

EVENTS=load('assets/choreography.json')
PROMPT='Make the words jump over the cursor.'
D=shape(PROMPT)
SIZE=D.fit(98.67,1620)
DOM=SIZE/74.
BASE=Y-D.cy*SIZE
ORIGIN=X-D.cx*SIZE
BASIC=(730.,750.,768.,793.,818.,840.,858.)
JUMP=3
ALT=1999.
IMPACT=ALT+EVENTS['last']['touches'][0]
assert IMPACT==2034
def vertical(t,name='first'):
    plan=EVENTS[name]
    if t<0 or t>=plan['frames']:return 0.
    sample=plan['records'][0 if t<plan['records'][1]['start'] else 1]
    u=sat((t-sample['start'])/sample['frames'])
    return lerp(sample['from'],sample['to'],2*u-u*u if sample['from']==0 else u*u)
def arrival(name):return EVENTS[name]['frames']
def contact(order=JUMP,size=SIZE,center=X,base=BASE):
    q=D.words[order]
    return (center+(q.cx-D.cx)*size,base)
def boxof(order=JUMP,size=SIZE,center=X,base=BASE):
    l,t,r,b=D.words[order].ink
    return (center+(l-D.cx)*size,base+t*size,(r-l)*size,(b-t)*size)
@dataclass
class Spot:
    x:float
    y:float
    angle:float=0.
    scale:float=1.
    def pair(self):return self.x,self.y
def cubic(a,b,c,d,p):
    t=sat(p); u=1-t
    return a*u**3+3*b*t*u*u+3*c*t*t*u+d*t**3
def curve(a,b,c,d,p):
    return tuple(cubic(*group,p) for group in zip(a,b,c,d))
def route(f,knots):
    if f<=knots[0][0]:return Spot(*knots[0][1:])
    if f>=knots[-1][0]:return Spot(*knots[-1][1:])
    # Non-uniform cubic interpolation, with harmonic-mean tangents.
    for i in range(len(knots)-1):
        a,b=knots[i],knots[i+1]
        if a[0]<=f<=b[0]:break
    dur=b[0]-a[0]
    t=(f-a[0])/dur
    def slope(k,j):
        if k==0 or k==len(knots)-1:return 0.
        p,q,r=knots[k-1:k+2]
        x=(q[j]-p[j])/(q[0]-p[0])
        y=(r[j]-q[j])/(r[0]-q[0])
        return (2.*x*y/(x+y)) if x*y>0 else 0.
    return Spot(*(cubic(a[j],a[j]+slope(i,j)*dur/3.,b[j]-slope(i+1,j)*dur/3.,b[j],t)
                 for j in range(1,len(a))))
# A desktop pointer has a vertical left stem. Use rounded corners and a live hotspot.
MOUSE=pathdata('M0 0 L0 57 Q0 59 1.8 57.4 L15.6 43.5 L26.3 66.8 Q26.9 68.3 28.5 67.7 L38.2 63.2 Q39.3 62.6 38.6 61.2 L27.7 38.5 L47.7 38.5 Q49.4 38.5 48.3 37.2 Z')
# A custom, more pointed editorial arrow takes over on the post-print landing.
def arrow(c,p,a=1,col=0x141410,edge=PAPER,shadow=True,border=3.25):
    if a<.002 or p.scale<=.001:return
    local(c,p.x,p.y,p.scale,p.angle)
    if shadow:
        c.save();c.translate(0,3.8)
        shade=pig(0,.27*a)
        shade.setMaskFilter(sk.MaskFilter.MakeBlur(sk.BlurStyle.kNormal_BlurStyle,4.2))
        c.drawPath(MOUSE,shade);c.restore()
    if border:c.drawPath(MOUSE,stroke(edge,border*2,a))
    c.drawPath(MOUSE,pig(col,a))
    c.restore()
def cross(c,p,a=1):
    if a<.001:return
    local(c,p.x,p.y,p.scale)
    for dx,dy in [(0,1),(1,0)]:
        line(c,-dx*32.,-dy*32.,dx*32.,dy*32.,WHITE,8.5,a,False)
    for dx,dy in [(0,1),(1,0)]:
        line(c,-dx*30.,-dy*30.,dx*30.,dy*30.,0x0F1012,4.5,a,False)
    c.restore()
def area(c,q,ink,a=1,wide=0):
    x,y,w,h=q
    rect(c,x-wide,y-wide,w+2*wide,h+2*wide,ink,a)
def one_at_a_time():
    track=[(716.,-95.,738.,-18.,1.4),(724.,96.,595.,8.,1.09)]
    for i,t in enumerate(BASIC):
        x,y,w,h=boxof(i)
        left=ORIGIN+(D.words[i].x-.095)*SIZE
        track.append((t,left,BASE+(31. if i==3 else 6.),(6.,-4.,10.,-7.,3.,1.,-4.)[i],1.))
        peak=t+(11. if i not in (1,5) else 8.)
        track.append((peak,x+w*.52,BASE-(24 if i!=3 else 37),-1.4 if i<3 else 4.8,1.16 if i==3 else 1.))
    track.extend([(884.,1801.,BASE+37.,12.,1.),(891.,1824.,BASE+61.,9.,1.),
                  (901.,1828.,BASE+62.,5.,1.),(916.,1216.,BASE+84.,-20.,1.21),
                  (925.,1106.,BASE+47.,-7.,1.12),(934.,1045.,BASE-14.,0.,1.05)])
    return tuple(track)
FIRST_PASS=one_at_a_time()
def requested(c,f,origin=(ORIGIN,BASE),size=SIZE,inks=None,starts=None,profile='first',a=1):
    ratio=size/74.
    for i,q in enumerate(D.words):
        ink=DARK if inks is None else inks[i]
        start=starts[i] if starts else 10000.
        pos=vertical(f-start,profile)*ratio
        D.stamp(c,origin,size,ink,a,q,dy=pos)
def run(c,f):
    requested(c,f,starts=BASIC)
    arrow(c,route(f,FIRST_PASS))
if __name__=="__main__":
    print('origin',ORIGIN,BASE,DOM)
    for k,j in enumerate(BASIC):
        print(k,boxof(k),route(j,FIRST_PASS),route(j+10,FIRST_PASS))
    b=Board(1080)
    run(b.c,804)
    b.save('proofs/clearance.jpg')
