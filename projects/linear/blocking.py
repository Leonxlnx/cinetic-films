"""The shared movement language. Time in output frames, speed in units/frame."""
from inkline import *
from dataclasses import dataclass
from bisect import bisect_right

BAR=86.4
PULSE=28.8
START=7.2
def bar(i):
    return START+BAR*i
def glide(t,keys):
    """Cubic interpolation with explicitly directed in and out velocities."""
    if t<keys[0][0]:return keys[0][1]
    j=bisect_right(keys,t,key=lambda v:v[0])
    if j==len(keys):return keys[-1][1]
    a,b=keys[j-1:j+1]
    u=a[-1] if len(a)>2 else 0
    v=b[2] if len(b)>2 else 0
    dt=b[0]-a[0]
    p=(t-a[0])/dt
    return lerp(a[1],b[1],p*p*(3-2*p))+p*(1-p)*dt*(u*(1-p)-v*p)
def sweep(t,a,b,entry=0,exit=0):
    return glide(t,[(a,0,entry/(b-a)),(b,1,exit/(b-a))])
def land(t,a,b,recoil=.047,damp=.58):
    p=p0(t,a,b)
    return glide(p,[(0,0,0),(damp,1+recoil),(1,1)])
def curve(t,a,b,ha,hb,p):
    return (a*(1-p)**3+3*ha*p*(1-p)**2+3*hb*(1-p)*p*p+b*p**3)
def bezier(a,ha,hb,b,p):
    return tuple((a0*(1-p)**3+3*ha0*p*(1-p)**2+3*hb0*(1-p)*p*p+b0*p**3) for a0,ha0,hb0,b0 in zip(a,ha,hb,b))
def reveal(q,a,b):
    if b<=a:return sk.Path()
    if a<=0 and b>=1:return q
    ms=sk.PathMeasure(q,False,4.)
    seg=sk.Path()
    ms.getSegment(ms.getLength()*max(a,0),ms.getLength()*min(b,1),seg,True)
    return seg
def onpath(q,p):
    ms=sk.PathMeasure(q,False,4.)
    (x,y),(u,v)=ms.getPosTan(ms.getLength()*sat(p))
    return x,y,math.degrees(math.atan2(v,u))
def transform_affine(c,a,b,o):
    c.concat(sk.Matrix.MakeAll(a[0],b[0],o[0],a[1],b[1],o[1],0.,0.,1.))
def projected_plane(c,projection,z):
    m=projection
    c.concat(sk.Matrix.MakeAll(m[0,0]*960,m[0,1]*960,(m[0,2]*z+m[0,3]+1)*960,
                            -m[1,0]*540,-m[1,1]*540,(-m[1,2]*z-m[1,3]+1)*540,0.,0.,1.))
def projected_point(projection,x,y,z):
    m=projection
    return (m[0,0]*x+m[0,1]*y+m[0,2]*z+m[0,3]+1)*960,(-m[1,0]*x-m[1,1]*y-m[1,2]*z-m[1,3]+1)*540
def plane_rect(frame,z=-2):
    # For diagnostic coverage checks only.
    m=frame
    p=np.asarray([[m[0,0],m[0,1]],[m[1,0],m[1,1]]],dtype='f8')
    return [np.linalg.solve(p,[x-m[0,2]*z-m[0,3],y-m[1,2]*z-m[1,3]]) for x in (-1,1) for y in (-1,1)]
def contact(stills,name,w=432,cols=3,clear='F5F6F7',margin=8):
    """Small non-sequential contact board, never writes video."""
    h=w*9//16
    m=margin;rows=math.ceil(len(stills)/cols)
    canvas=sk.Surface((w+m)*cols+m,(h+m)*rows+m)
    c=canvas.getCanvas();c.clear(col(clear))
    for j,(f,fn) in enumerate(stills):
        guard.budget(P,10)
        # Separate surfaces preserve local clears, layers and clipping.
        plate=sk.Surface(w,h);d=plate.getCanvas();d.clear(col('F3F4F4'))
        d.scale(w/1920,w/1920)
        fn(d,f)
        c.drawImage(plate.makeImageSnapshot(),m+(j%cols)*(w+m),m+(j//cols)*(h+m))
    canvas.makeImageSnapshot().save(str(P/'proof'/(name+'.png')),sk.kPNG)

