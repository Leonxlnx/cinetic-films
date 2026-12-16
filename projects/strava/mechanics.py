"""Road bicycle macro geometry. Units are millimetres. Positive z faces the drive side."""
from pathlib import Path
import sys
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT.parent))
from guard import gentle,budget
gentle()
from math import *
import numpy as np
from functools import lru_cache
BLACK=1
STEEL=2
CHROME=3
ORANGE=4
CARBON=5
RUBBER=6
GUM=7
GRAPHITE=8
STAINLESS=9
LUBE=10
MESH=11
RACE=12
FORK=13
WHITE=14
CRANK=15
SPOKE=16
VALVE=17
BRASS=18
RIVET=19
CHAIN=20
PITCH=12.7
REAR_TEETH=25
FRONT_TEETH=36
R=PITCH*FRONT_TEETH/(2.*pi)
r=PITCH*REAR_TEETH/(2.*pi)
Z=51.
def parameters(c):
    al=asin((R-r)/c)
    d=sqrt(c*c-(R-r)**2)
    return 2.*d+pi*(R+r)+2.*al*(R-r),al,d
c=414.
links=round(parameters(c)[0]/PITCH/2.)*2
for _ in range(10):
    c-=(parameters(c)[0]-links*PITCH)*.5
L,alpha,d=parameters(c)
slope=-.163
top=pi*.5+slope+alpha
low=-pi*.5+slope-alpha
front=np.array([cos(slope)*c,sin(slope)*c,0.])
rear=np.zeros(3)
front_arc=(pi+2*alpha)*R
REAR_ZERO=top-pi/REAR_TEETH
FRONT_ZERO=top+d/R-pi/FRONT_TEETH
def polar(radius,angle,z):
    return np.array([radius*np.cos(angle),radius*np.sin(angle),z])
def glsl_defs():
    scalar={'L':L,'slope':slope,'rearRadius':r,'frontRadius':R,'run':d,'frontArc':front_arc,
            'top':top,'low':low,'pitch':PITCH,'zchain':Z}
    return '\n'.join([f'const float {k}={v:.9f};' for k,v in scalar.items()])+f'\nconst vec2 crank=vec2({front[0]:.9f},{front[1]:.9f});\n'
def normalize(v):
    return np.asarray(v)/np.maximum(1e-10,np.linalg.norm(v,axis=-1,keepdims=True))
def grid(nx,ny):
    q=np.arange(nx*ny,dtype='uint32').reshape((nx,ny))
    return q[:-1,:-1,None]+np.array([0,1,ny,ny,1,ny+1],dtype='uint32')
class Geometry:
    def __init__(self):
        self.v=[]
        self.t=[]
        self.i=0
        self.group=0
    def add(self,P,N,idx,mat):
        P=np.asarray(P,dtype='float32')
        N=np.broadcast_to(np.asarray(N,dtype='float32'),P.shape)
        a=np.empty((P.size//3,8),dtype='float32')
        a[:,:3]=P.reshape(-1,3)
        a[:,3:6]=N.reshape(-1,3)
        a[:,6]=mat
        a[:,7]=self.group
        self.v.append(a)
        self.t.append(np.asarray(idx,dtype='uint32').reshape(-1,3)+self.i)
        self.i+=len(a)
    def mesh(self):
        return np.concatenate(self.v),np.concatenate(self.t)
    def lathe(self,profile,n=96,origin=(0,0,0),sweep=tau,begin=0,mod=None,smooth=False):
        """Concentric profile retaining hard bevels between segments."""
        pts=np.array(profile)
        R0=pts[:,0]
        Z0=pts[:,1]
        a=np.linspace(begin,begin+sweep,n+1)
        R=np.broadcast_to(R0[:,None],(len(pts),n+1)).copy()
        if mod is not None:R+=mod(a,R0)
        P=np.stack([R*np.cos(a),R*np.sin(a),np.broadcast_to(Z0[:,None],R.shape)],axis=-1)
        if smooth:
            G=normalize(np.cross(np.gradient(P,axis=1),np.gradient(P,axis=0)))
        for k in range(len(pts)-1):
            ma=profile[k][2]
            if not ma:continue
            pp=P[k:k+2]
            tng=np.gradient(pp,axis=1)
            N=G[k:k+2] if smooth else normalize(np.cross(tng,pp[1]-pp[0]))
            self.add(pp+origin,N,grid(2,n+1),ma)
    def beam(self,A,B,rx,ry=None,mat=BLACK,n=18,top=None,axis=(0.,0.,1.)):
        A=np.array(A);B=np.array(B)
        D=normalize(B-A)
        R=np.cross(D,axis)
        if np.linalg.norm(R)<.01:R=np.cross(D,[0.,1.,0.])
        R=normalize(R);U=normalize(np.cross(R,D))
        ry=ry if ry is not None else rx
        top=top or (rx,ry)
        ang=np.linspace(0,tau,n+1)
        co=np.cos(ang)[:,None]*R
        si=np.sin(ang)[:,None]*U
        P=np.stack([A+rx*co+ry*si,B+top[0]*co+top[1]*si])
        N=normalize(np.stack([co/rx+si/ry,co/top[0]+si/top[1]]))
        self.add(P,N,grid(2,n+1),mat)
    def bolt(self,xyz,scale=1.,mat=STEEL):
        self.lathe([(0.,-.6,mat),(3.3,-.6,mat),(3.3,.33,CHROME),(3.05,.59,mat),(1.72,.59,mat),(1.65,.42,0)],n=22,origin=xyz,mod=lambda a,r:r[:,None]*(scale-1))
        self.lathe([(2*scale,.52,BLACK),(1.64*scale,.35,BLACK),(1.64*scale,.02,BLACK),(0.,.02,0)],n=6,origin=xyz)
    def stamp(self,P,z,w,mat,tops=None):
        p=np.array(P,dtype='float64')
        xy=np.concatenate([p,p[:1]])
        left=np.column_stack([xy,np.full(len(xy),z-w*.5)])
        right=left.copy()
        right[:,2]=z+w*.5
        for sign,layer in [(1,right),(-1,left)]:
            if tops is not None:face=tops
            else:face=[[0,i,i+1] for i in range(1,len(xy)-2)]
            self.add(layer,(0.,0.,sign),face,mat)
        N=normalize(np.cross(np.gradient(left,axis=0),[0.,0.,1.]))
        self.add(np.stack([left,right]),N,grid(2,len(left)),mat)
def cassette(g):
    g.group=1
    # Hub body, flanges, bearing shields.
    g.lathe([(0,-36,BLACK),(21,-36,GRAPHITE),(23,-35,CHROME),(23,-33,BLACK),(20,-30,GRAPHITE),
             (14,-27,GRAPHITE),(10.5,-19,GRAPHITE),(10.5,8,GRAPHITE),(15,18,BLACK),(22,20,CHROME),(22,23,BLACK),(13,26,GRAPHITE),(13,68,BLACK),(0,68,0)])
    for i,teeth in enumerate([34,30,27,25,23,21,19,17,15,13,12,11]):
        rp=teeth*PITCH/tau
        depth=Z+(i-3)*3.53
        if teeth==REAR_TEETH:
            depth=Z
        n=teeth*13
        def tooth(a,rad):
            # Rounded, shallow hook cut away by the roller seats.
            phase=(a-REAR_ZERO)*teeth
            crest=np.minimum(1.,np.maximum(0.,(.23+np.cos(phase))*1.12))
            relief=np.sqrt(np.clip(1.-(np.cos(phase*.5)*1.77)**2,0.,1.))
            return (3.4*crest-3.85*relief)[None,:]*(rad[:,None]>rp-.5)
        ma=STEEL if i!=3 else STAINLESS
        g.lathe([(rp-9.,-.63,ma),(rp-8.6,-.83,ma),(rp-4.1,-.83,ma),(rp,-.72,CHROME),
                 (rp+.10,-.49,ma),(rp+.10,.52,CHROME),(rp,.78,ma),(rp-4.4,.78,ma),
                 (rp-5.2,.48,ma),(rp-7.5,.48,ma),(rp-8.5,.83,CHROME),(rp-9.,.61,ma),(rp-9.,-.63,0)],
                 n=n,origin=(0.,0.,depth),mod=tooth)
        # Web bridges leave cutouts through the stack.
        for j in range(6):
            a=tau*j/6.+.12*sin(i)
            g.beam(polar(12.5,a+.16,depth),polar(rp-6.7,a,depth),4.3,.87,ma,n=10,top=(4.8,.87))
    g.lathe([(10,78,BLACK),(18,78,CHROME),(19,79,GRAPHITE),(19,80,CHROME),(18.6,80.3,GRAPHITE),(10,80.3,0)],96)
def drive(g):
    g.group=2
    for j in range(5):
        a=tau*j/5.-.23
        g.beam(front+polar(14.,a+.46,Z),front+polar(R-8.,a,Z),16.,4.7,CRANK,n=20,top=(11.5,3.8))
        g.bolt(front+polar(R-13.6,a,Z+3.45),1.25,CHROME)
    def tooth(a,rad):
        phase=(a-FRONT_ZERO)*FRONT_TEETH
        return (3.3*np.clip(1.34*(np.cos(phase)+.22),0.,1.)-3.88*np.sqrt(np.clip(1.-(np.cos(phase*.5)*1.77)**2,0.,1.)))[None,:]*(rad[:,None]>R-.5)
    g.lathe([(R-18.,-.71,GRAPHITE),(R-16.,-1.,CRANK),(R-5.,-1.,GRAPHITE),(R,-.76,CHROME),
             (R+.18,-.34,STEEL),(R+.18,.48,CHROME),(R,.78,GRAPHITE),(R-4.,.95,BLACK),
             (R-6.,1.3,GRAPHITE),(R-16.,1.3,CHROME),(R-18.,1.,0)],n=FRONT_TEETH*14,origin=front+[0.,0.,Z],mod=tooth)
    g.lathe([(0.,41.,CRANK),(28.,41.,CRANK),(25.,60.,GRAPHITE),(18.,63.,CRANK),(10.,64.,BLACK),(0.,64.,0)],72,front)
    g.beam(front+[0,0,65],front+[-6.,171.,77.],19.,9.,CRANK,n=30,top=(13.,7.))
    g.lathe([(0.,69.,CRANK),(18.,69.,GRAPHITE),(18.,74.,CRANK),(16.4,75.,GRAPHITE),(8.2,75.,BLACK),(0.,75.,0)],64,front)
    g.bolt(front+[0.,0.,75.],1.7)
def wheel(g):
    g.group=1
    # High-volume race slick and the carbon rim overlap at the bead.
    profile=[]
    for a in np.linspace(-2.51,2.51,37):
        rad=318.+16.*cos(a)
        ma=RUBBER if abs(a)<1.02 else GUM
        profile.append((rad,14.4*sin(a),ma))
    profile+= [(305.,8.35,0)]
    g.lathe(profile,512,smooth=True)
    g.lathe([(263.,-2.,BLACK),(264.,-4.5,CARBON),(267.,-7.1,CARBON),(287.,-12.5,CARBON),
         (304.,-13.95,GRAPHITE),(310.,-13.95,BLACK),(311.8,-13.5,GRAPHITE),
         (311.8,13.4,GRAPHITE),(310.4,14.,BLACK),(307.,14.,CARBON),
         (289.,13.,CARBON),(270.,9.2,CARBON),(266.,6.5,CARBON),(263.,3.2,GRAPHITE),(263.,-2.,0)],480,smooth=True)
    # A thin lacquered registration pinstripe, uninterrupted except at the valve seat.
    g.lathe([(302.3,13.92,WHITE),(303.2,13.98,0)],288,begin=.2,sweep=tau-.34)
    for j in range(24):
        a=tau*j/24
        z=-34. if j%2==0 else 21.
        direction=-1. if j%4<2 else 1.
        hub=polar(20.8,a+direction*.75,z)
        rim=polar(263.,a,(-1.)**j*.9)
        g.beam(hub,rim,.8,1.15,SPOKE,n=9)
        g.beam(rim,hub*.039+rim*.961,1.3,1.33,GRAPHITE,n=8)
        g.beam(hub,hub+np.array((0,0,2.3)),1.71,1.71,CHROME,n=8)
    a=.13
    g.beam(polar(245,a,0),polar(264,a,0),2.6,2.6,VALVE,n=12)
    g.beam(polar(240,a,0),polar(245,a,0),2.9,2.9,BLACK,n=16)
def chassis(g):
    g.group=0
    # Rear triangle and lacquered dropouts. The driveside stay clears the chain.
    joint=front+[-124.,422.,0.]
    for side in (-1,1):
        zv=-64. if side<0 else 84.
        g.beam((0,0,zv),joint+[0,0,side*14],7.,6.,FORK,n=20,top=(12.7,9.3))
        g.beam((0.,-4.,zv),(160.,-46.,side*53.),12.,6.2,FORK,n=20,top=(9.4,6.))
        g.beam((160.,-46.,side*53.),front+[0,0,side*25.],9.4,6.,FORK,n=20,top=(21.,11.))
        g.lathe([(0,-6,BLACK),(14,-6,GRAPHITE),(15.1,-3,FORK),(15.1,2.5,GRAPHITE),(14.3,3.2,BLACK),(0,3.2,0)],48,origin=(0,0,zv))
    g.lathe([(0.,87.2,GRAPHITE),(11.5,87.2,BLACK),(12.,88.7,GRAPHITE),(11.5,90.6,CHROME),
        (10.4,91.,GRAPHITE),(6.1,91.,BLACK),(0.,91.,0)],n=64)
    g.bolt((0.,0.,91.),1.8)
    g.beam(front,joint,19.,15.,FORK,n=32,top=(17.,14.))
    g.beam(front,front+[466.,376.,0.],36.,20.,FORK,n=28,top=(30.,18.))
    g.beam(front+[0,0,-38.],front+[0,0,38.],31.,31.,GRAPHITE,n=24)
def roller(g,outer):
    g.group=3
    # Stamped steel plates, alternately narrow and wide, built about the pin.
    d=PITCH*.5
    rr=4.1 if outer else 4.0
    a=np.linspace(-.5*pi,.5*pi,11)
    right=np.stack([d+rr*np.cos(a),rr*np.sin(a)],axis=-1)
    left=-right
    top=np.array([[d*.5,rr*.846],[0,rr*.738],[-d*.5,rr*.846]])
    shape=np.concatenate([right,top,left,-top])
    contour=np.vstack([shape,shape[:1]])
    for side in [-1,1]:
        lead=side*(2.45 if outer else 1.65)
        edge=side*(2.96 if outer else 2.26)
        zz=np.full((len(contour),1),edge)
        dir2=normalize(np.gradient(contour,axis=0)[:,::-1]*[1,-1])
        mid=np.column_stack([contour,zz*0.+lead])
        lip=np.column_stack([contour,zz-side*.20])
        face=np.column_stack([contour-dir2*.19,zz])
        edgeNormal=np.column_stack([dir2,zz*0.])
        g.add(np.stack([mid,lip]),edgeNormal,grid(2,len(mid)),STEEL)
        g.add(np.stack([lip,face]),normalize(edgeNormal+[0.,0.,side]),grid(2,len(lip)),CHROME)
        internal=np.tile([0.,0.,edge],(len(mid),1))
        g.add(np.stack([face,internal]),(0,0,side),grid(2,len(face)),CHAIN if outer else STAINLESS)
    g.lathe([(0,-2.14,LUBE),(3.42,-2.14,LUBE),(3.75,-1.7,LUBE),(3.75,1.7,STEEL),(3.5,2.1,STEEL),(0.,2.1,0)],20,origin=(-d,0.,0.))
    g.lathe([(0,2.53,RIVET),(1.88,2.53,RIVET),(1.88,3.02,CHROME),(1.67,3.28,RIVET),
         (.83,3.28,GRAPHITE),(.71,3.15,RIVET),(0.,3.15,0)],20,origin=(-d,0.,0.))
    g.lathe([(1.95,2.97,GRAPHITE),(2.15,2.97,0)],20,origin=(-d,0.,0.))
def build():
    main=Geometry()
    wheel(main)
    cassette(main)
    drive(main)
    chassis(main)
    linksA=Geometry()
    linksB=Geometry()
    roller(linksA,True)
    roller(linksB,False)
    return main.mesh(),linksA.mesh(),linksB.mesh()
if __name__=='__main__':
    budget(ROOT)
    data=build()
    np.savez(ROOT/'cache'/'cycle2.npz',**{f'{k}{i}':m for i,mesh in enumerate(data) for k,m in zip(('v','f'),mesh)})
    print('triangles',len(data[0][1]),len(data[1][1])*links,links,L,c,front,flush=True)

