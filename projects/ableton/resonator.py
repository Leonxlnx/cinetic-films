"""Radial version of the two audible lanes around the original drum.
Short, curved key faces, brass posts and a machined common return.
"""
from take import *
from sync import *

RADIUS=(1.252,1.535)
COUNT=(7,16)
HEIGHT=(.19,.234)
ROWS=(1,3)
def wrap_x(mesh,radius):
    """Bend uniformly divided strips into an arc without panel cracks."""
    v,indices=mesh.data()
    a=v[:,0].copy()/radius;s=np.sin(a);c=np.cos(a)
    r=radius-v[:,1]
    v[:,0]=s*r;v[:,1]=-c*r
    nx=v[:,3].copy()*radius/r
    ny=v[:,4].copy()
    v[:,3]=nx*c-ny*s;v[:,4]=nx*s+ny*c
    v[:,3:6]/=np.maximum(np.linalg.norm(v[:,3:6],axis=1,keepdims=True),.0001)
    out=Mesh();out.add(v,indices)
    return out

def wedge(q,i,active):
    r=RADIUS[i];n=COUNT[i]
    w=2*pi*r/n-.034
    h=HEIGHT[i]
    face=Mesh()
    strips=round(w/(.024 if q else .048))
    face.block(w,h,-.062,.0,.021,.011,13 if active else 16,5,strips)
    face.block(w-.015,h-.018,-.095,-.06,.023,.005,6,4,strips)
    face.block(w-.027,h-.025,-.091,-.084,.018,.002,7,4,strips)
    return wrap_x(face,r)
def switch_post(q,i):
    m=Mesh();r=RADIUS[i]
    width=2*pi*r/COUNT[i]-.034
    for s in (-.241,.241):
        a=width*s/r
        xyz=(r*sin(a),-r*cos(a),0)
        m.ring(.031,-.316,-.082,.003,2,24,pos=xyz)
        m.ring(.045,-.142,-.088,.006,3,24,pos=xyz)
        m.ring(.047,-.117,-.102,.003,20,24,pos=xyz)
        m.ring(.048,-.109,-.106,.0008,2,24,pos=xyz)
    return m

def bracket(q):
    m=Mesh()
    n=448 if q else 234
    m.ring(1.719,-.398,-.286,.021,3,n,inside=1.083)
    m.ring(1.701,-.313,-.231,.013,6,n,inside=1.107)
    m.ring(1.718,-.362,-.348,.003,2,n,inside=1.637)
    m.ring(1.687,-.261,-.182,.016,15,n,inside=1.103)
    m.ring(1.706,-.279,-.19,.011,3,n,inside=1.663)
    m.ring(1.677,-.206,-.184,.004,7,n,inside=1.661)
    m.ring(1.395,-.194,-.175,.006,6,n,inside=1.365)
    m.ring(1.372,-.184,-.171,.003,20,n,inside=1.366)
    m.ring(1.135,-.211,-.146,.006,6,n,inside=1.081)
    for i in range(2):
        r=RADIUS[i];count=COUNT[i];width=2*pi*r/count-.034
        for j in range(count):
            for d in (-.241,.241):
                a=(j*2*pi/count+width*d/r)
                xyz=(r*sin(a),-r*cos(a),0)
                m.ring(.058,-.196,-.167,.004,1,24,pos=xyz)
                m.ring(.047,-.171,-.148,.003,7,24,inside=.036,pos=xyz)
    return m

def prepare_resonator(studio):
    studio.factories["bracket"]=bracket
    for i in range(2):
        studio.factories[f'rod{i}']=lambda q,i=i:switch_post(q,i)
        for active in range(2):
            studio.factories[f'wedge{i}.{active}']=lambda q,i=i,active=active:wedge(q,i,active)
def perimeter(b,clock=1.):
    ret=[Item('bracket')]
    for i,(r,n,row) in enumerate(zip(RADIUS,COUNT,ROWS)):
        step=((b-LAUNCH)*4.)%64.
        phase=step%n
        ring=0.
        for j in range(n):
            angle=2*pi*j/n+ring
            act=velocity(b,row,j)>0
            d=abs((phase-.19-j+n*.5)%n-n*.5)
            near=exp(-(d/.71)**2)
            pressed=attack(b,row,j,.43) if act else 0.
            z=-.076+near*.046
            if act:
                z=.134-.18*pressed
                light=.933+.67*pressed+.22*near
                hue=(.993*light,.353*light+.077*pressed,.003+.086*pressed)
            else:
                x=.089+.72*near
                hue=(x,x,x)
            pose=transform((0,0,z),az(angle))
            ret.append(Item(f'wedge{i}.{int(act)}',pose,hue))
            ret.append(Item(f'rod{i}',pose))
    return ret

def quarters(b):
    h,m=striker_clock(b)
    # The reflected wave has spent its energy before the next trigger.
    return Sounding(h,.91,m,.0,.48*b,1.,1.02)

def ring_camera(b):
    if b<60.:
        p=smooth(b,56.,60.,1.67)
        off=soft(b,56.,57.52)
        aim=vector((.089,-1.568,-.029),(.415,-1.137,-.004),p)
        return orbit(aim,.88+1.93*p,16.-41.*p,6.+36.*p,3.-17.*p,45.+11.*off,.017+.009*p)
    if b<64.:
        p=advance(b,60.,64.)
        return orbit((.0,.0,.03),4.576+.26*p,-36.+51.*p,28.+8.*p,-9.+15.*p,50.,.014)
    if b<68.:
        p=advance(b,64.,68.)
        return orbit((-.08,-1.237,.05),1.81+.54*p,31.-61.*p,6.+9.*p,4.-11.*p,45.+3.*p,.024)
    p=smooth(b,72.,76.,1.78)
    return orbit((.0,-.071,.004),6.31-3.74*p,32.-39.*p,74.-47.*p,-5.+18.*p,56.-9.*p,.004+.017*p)
def rings(b):
    s=quarters(b)
    cam=ring_camera(b)
    ex=Exposure(gain=1.11,vignet=.34,dimmer=.952,key=(-.628,.676,.774),extent=4.23,profile=3)
    items=kit(s,True,73000)+perimeter(b)
    return cam,ex,s,items

