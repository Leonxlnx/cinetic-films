"""Meshes for a studio drum, tensioning hardware and slide mallet.

XY is the skin plane, +Z points away from the head, measure in radii.
Geometry stays in object space and receives scene motion per instance.
The revolution profile includes explicit corner normals and bevels.
"""
from paths import np
from math import pi,cos,sin,sqrt
from functools import lru_cache

RUBBER=1; STEEL=2; COATED=3; SHELL=4; MEMBRANE=5; BLACK=6; WASHER=7; FELT=8; STRIPE=9; LACQUER=10; SCREEN=11; BRASS=12

def az(a):
    s,c=sin(a),cos(a)
    return np.array([[c,-s,0],[s,c,0],[0,0,1]],dtype='f')
def ax(a):
    s,c=sin(a),cos(a)
    return np.array([[1,0,0],[0,c,-s],[0,s,c]],dtype='f')
def ay(a):
    s,c=sin(a),cos(a)
    return np.array([[c,0,s],[0,1,0],[-s,0,c]],dtype='f')
I=np.eye(3,dtype='f')

@lru_cache(maxsize=60)
def circle(n):
    a=np.linspace(0,2*pi,n,endpoint=False,dtype='f')
    return np.cos(a),np.sin(a)
@lru_cache(maxsize=60)
def quads(m,n):
    j=np.arange(n,dtype='i')
    k=(j+1)%n
    q=np.stack((j,k,j+n,j+n,k,k+n),-1)
    return (q+(np.arange(m-1,dtype='i')*n)[:,None,None]).ravel()
class Mesh:
    def __init__(self):
        self.v=[];self.i=[];self.length=0
    def add(self,v,i):
        self.v.append(v);self.i.append(i+self.length);self.length+=len(v)
    def data(self):
        return np.vstack(self.v).astype('f'),np.concatenate(self.i).astype('u4')
    def include(self,mesh,pos=(0,0,0),rot=I,scale=(1,1,1)):
        v,i=mesh.data()
        v[:,0:3]=(v[:,0:3]*scale)@rot.T+pos
        norm=(v[:,3:6]/scale)@rot.T
        v[:,3:6]=norm/np.maximum(np.linalg.norm(norm,axis=1,keepdims=True),1e-6)
        self.add(v,i.astype('i'))
    def lathe(self,profile,n=192,material=STEEL,shift=(0,0,0)):
        # Each profile sample is r,z,normal-r,normal-z. Optional occlusion factor
        co,si=circle(n);m=len(profile)
        p=np.array([list(x)+[1]*(5-len(x)) for x in profile],'f')
        v=np.empty((m,n,8),'f')
        v[:,:,0]=p[:,0,None]*co+shift[0];v[:,:,1]=p[:,0,None]*si+shift[1];v[:,:,2]=p[:,1,None]+shift[2]
        v[:,:,3]=p[:,2,None]*co;v[:,:,4]=p[:,2,None]*si;v[:,:,5]=p[:,3,None]
        v[:,:,6]=material;v[:,:,7]=p[:,4,None]
        self.add(v.reshape(-1,8),quads(m,n))
    def ring(self,r,z1,z2,b=.003,mat=STEEL,n=224,s=4,inside=.0,pos=(0,0,0),ao=1):
        p=[];b=min(b,(z2-z1)*.499,(r-inside)*.499)
        def arc(rc,zc,a0,a1):
            for a in np.linspace(a0*pi*.5,a1*pi*.5,s):
                p.append((rc+b*cos(a),zc+b*sin(a),cos(a),sin(a),ao))
        if inside:
            arc(inside+b,z1+b,2,3)
        else:p.append((0,z1,0,-1,ao))
        arc(r-b,z1+b,-1,0);arc(r-b,z2-b,0,1)
        if inside:
            arc(inside+b,z2-b,1,2)
            p.append(p[0])
        else:p.append((0,z2,0,1,ao))
        self.lathe(p,n,mat,pos)
    def plane(self,w,h,z,mat=COATED):
        x=w/2;y=h/2
        v=np.array([(u,v,z,0,0,1,mat,1) for u,v in [(-x,-y),(x,-y),(x,y),(-x,y)]],'f')
        self.add(v,np.array([0,1,2,2,3,0],'i'))
    def block(self,w,h,z1,z2,corner=.015,bevel=.004,mat=COATED,n=5,along=0):
        # Rounded rectangle extruded with a toroidally filleted outer edge.
        b=min(bevel,(z2-z1)*.499,corner*.999)
        corner=min(corner,w*.4999,h*.4999)
        out=[]
        for j in range(4):
            a,aa=j*pi/2,(j+1)*pi/2
            x,y=(w*.5-corner)*np.sign(cos(a+.4)),(h*.5-corner)*np.sign(sin(a+.4))
            for r in np.linspace(a,aa,n):
                out.append((x,y,cos(r),sin(r)))
            if along and j%2==0:
                for xx in np.linspace(x,-x,along+2)[1:-1]:
                    out.append((xx,y,0.,1. if j==0 else -1.))
        q=np.array(out,'f')
        tang=q[:,2:4];ct=q[:,0:2]
        profiles=[]
        for side in (-1,1):
            for a in np.linspace((-pi/2 if side==-1 else 0),(0 if side==-1 else pi/2),5):
                z=(z1+b if side==-1 else z2-b)+sin(a)*b
                v=np.empty((len(q),8),'f')
                v[:,0:2]=ct+(corner+(cos(a)-1)*b)*tang;v[:,2]=z
                v[:,3:5]=tang*cos(a);v[:,5]=sin(a);v[:,6]=mat;v[:,7]=1.
                profiles.append(v)
        m=len(q);p=len(profiles)
        i=quads(p,m)
        j=np.arange(1,m-1,dtype='i')
        cap=np.stack((j*0,j,j+1),-1).ravel()
        if along:
            j=np.arange(0,m//2-1,dtype='i')
            cap=np.stack((j,j+1,m-1-j,m-1-j,j+1,m-2-j),-1).ravel()
        i=np.r_[i,cap[::-1],cap+(p-1)*m]
        self.add(np.vstack(profiles),i.astype('i'))

def drumhead(quality=1):
    m=Mesh()
    n=448 if quality else 240
    # Damped membrane displaced in stage.glsl at impact.
    m.lathe([(r,-.002,0,1,1-.6*(r/.947)**24) for r in np.linspace(.947,0,164 if quality else 96)],n,MEMBRANE)
    return m

def hoop(quality=1):
    m=Mesh();n=448 if quality else 208
    # lower and upper spun hoops, three quarter milled edge
    m.ring(.948,-.544,-.012,.003,SHELL,n,inside=.915)
    m.ring(.964,-.534,-.485,.005,BLACK,n,inside=.941)
    m.ring(.967,-.521,-.516,.002,STEEL,n,inside=.947)
    m.ring(.964,-.105,-.019,.005,BLACK,n,inside=.937)
    m.ring(.971,-.105,-.099,.002,STEEL,n,inside=.95)
    m.ring(.988,-.080,-.016,.005,COATED,n,inside=.954)
    m.ring(.992,-.08,-.071,.003,STEEL,n,inside=.977)
    m.ring(.997,-.071,-.059,.002,RUBBER,n,inside=.968)
    m.ring(.99,-.024,-.015,.002,STRIPE,n,inside=.966)
    m.ring(.946,-.009,.003,.0015,RUBBER,n,inside=.918)
    m.ring(.952,-.014,.016,.005,COATED,n,inside=.938)
    m.ring(.963,-.01,.018,.002,STEEL,n,inside=.95)
    m.ring(.986,-.018,.032,.006,BLACK,n,inside=.961)
    m.ring(.980,.024,.0345,.0029,STEEL,n,inside=.965)
    m.ring(1.,-.054,.019,.005,COATED,n,inside=.97)
    m.ring(1.002,-.006,.018,.002,STEEL,n,inside=.989)
    for j in range(8):
        a=(j+.5)*pi*.25
        m.include(peg(quality),rot=az(a))
    return m

@lru_cache(None)
def peg(quality):
    m=Mesh();n=44 if quality else 24
    pos=(1.017,0,0)
    # Hoop lug and through rod
    def plate(w,h,x,a,b,r,bev,mat=COATED):
        b1=Mesh();b1.block(w,h,a,b,r,bev,mat)
        m.include(b1,pos=(x,0,0))
    plate(.114,.112,1.005,-.054,-.02,.04,.004,BLACK)
    plate(.108,.105,1.007,-.048,-.008,.033,.004,STEEL)
    plate(.101,.099,1.009,-.041,-.015,.032,.003,COATED)
    m.ring(.015,-.324,-.022,.001,STEEL,n,pos=pos)
    m.ring(.034,-.016,.000,.002,RUBBER,n,pos=pos)
    m.ring(.036,-.006,.003,.002,STEEL,n,pos=pos)
    m.ring(.031,.002,.013,.002,WASHER,n,pos=pos)
    m.ring(.028,.011,.033,.0015,STEEL,8,inside=.012,pos=pos)
    m.ring(.012,.008,.024,.0005,BLACK,6,pos=pos)
    plate(.09,.083,.977,-.385,-.273,.024,.004,RUBBER)
    plate(.116,.073,.989,-.381,-.28,.032,.007,COATED)
    m.ring(.027,-.334,-.247,.002,STEEL,n,pos=pos)
    m.ring(.029,-.29,-.253,.003,WASHER,n,pos=pos)
    m.ring(.03,-.262,-.254,.001,STEEL,n,pos=pos)
    for z in np.arange(-.246,-.228,.0034):
        m.ring(.016,z,z+.0033,.0015,STEEL,n,3,pos=pos)
    return m

def striker(quality):
    m=Mesh();n=192 if quality else 112
    # Slightly elliptical felt mallet with black rubber band, brass seat and chrome slide.
    p=[]
    for a in np.linspace(-pi/2,0,29):
        p.append((.094*cos(a),.094+.094*sin(a),cos(a),sin(a)))
    p.extend([(.094,.118,1,0),(.093,.124,.8,.6),(.087,.131,.5,.866),(.078,.132,0,1),(.01,.132,0,1)])
    m.lathe(p,n,FELT)
    m.ring(.096,.093,.119,.003,RUBBER,n)
    m.ring(.098,.099,.103,.0015,STRIPE,n)
    m.ring(.072,.129,.143,.0025,STEEL,n)
    m.ring(.06,.141,.182,.005,COATED,n)
    m.ring(.049,.175,.203,.0025,BRASS,8)
    m.ring(.04,.202,.225,.0025,STEEL,n)
    m.ring(.024,.218,1.1,.003,STEEL,n)
    return m

def solenoid(quality):
    m=Mesh();n=160
    m.ring(.125,.0,.188,.009,COATED,n,inside=.04)
    m.ring(.095,-.005,.014,.005,STEEL,n,inside=.033)
    m.ring(.033,-.006,.014,.003,BLACK,n,inside=.024)
    m.ring(.139,.033,.089,.009,SHELL,n)
    m.ring(.139,.096,.128,.004,BLACK,n)
    for i in range(9):m.ring(.151,.158+i*.023,.174+i*.023,.004,COATED,n)
    m.ring(.112,.13,.43,.005,BLACK,n)
    return m

