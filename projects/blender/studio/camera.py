"""APERTURE. Parametric geometry of the P28 pocket camera.

The coordinate system is Blender's, positive Z up and minus Y looking out
through the lens. One scene unit here is a millimetre. Dimensions and every
profile below are original. No model or library prop is loaded.
"""
from __future__ import annotations
from dataclasses import dataclass
import numpy as np
from math import sin, cos, pi, radians, atan2, sqrt
from functools import lru_cache

TAU=2*pi
FRONT=((1,0,0),(0,0,1),(0,-1,0))
TOP=((1,0,0),(0,1,0),(0,0,1))
LEFT=((0,-1,0),(0,0,1),(-1,0,0))
RIGHT=((0,1,0),(0,0,1),(1,0,0))
BACK=((-1,0,0),(0,0,1),(0,1,0))
LENS=(8.5,0,-1.45)
DIAL=(33,0,0)
TRIGGER=(-44.8,-1.5,0)
BODY=(112,31.5,68)
RADIUS=6.4
NBLADES=9
NGRIP=12
SLIDE_A=7.6
SLIDE_B=7.4

# Material, roughness, metallic, finish code. Material color is display sRGB.
PALETTE=[
    ('Chalk',            'E6E4DC',.37,.10,1),
    ('Ceramic',          'F1EFE6',.18,.06,2),
    ('Tangerine',        'F65A18',.43,.04,3),
    ('Vermilion cap',    'F44B12',.22,.14,4),
    ('Basalt',           '161A1C',.35,.15,5),
    ('Gasket',           '0A0B0B',.51,.02,6),
    ('Black anodized',   '323739',.27,.64,7),
    ('Milled edge',      '808885',.19,.87,8),
    ('Bead blasted',     'AFAFA8',.32,.82,9),
    ('Steel',            'D4D5CF',.145,.94,10),
    ('Polished black',   '15191D',.13,.53,11),
    ('Fresnel',          'DDDFDA',.27,.24,12),
    ('Diffuser',         'E1E3DE',.17,.08,13),
    ('AF glass',         '294557',.13,.54,14),
    ('Lens coating',     'BDDFE8',.045,0,15),
    ('Coated rear cell', '123440',.17,.61,16),
    ('Iris leaf',        '373D41',.32,.55,17),
    ('Optical trap',     '030709',.45,.24,18),
    ('Carbon display',   '121517',.15,.27,19),
    ('Sensor seal',      '2B2C2F',.38,.22,20),
    ('Print',            'F0ECE7',.38,.03,21),
    ('Contact',          'D7AF61',.22,.86,22),
    ('Orange index',     'FF6521',.21,.13,23),
    ('Lens shade',       '17191C',.32,.35,24),
    ('Status light',     '2FF6CE',.12,.03,25),
]
M={k:i for i,(k,*_) in enumerate(PALETTE)}

# Mechanical groups. The same indices drive the native animation and the film.
STATIC=0
FOCUS=1
OUTER=2
INNER=3
BUTTON=4
MODE=5
LEAF=20
# Features with an operation or print attached.
HOUSING=1
GRIP=2
RIDGE=3
FIXED=4
BARREL=5
FRONT_INK=6
MODE_INK=7
SHELL_INK=8
GLASS=9
APERTURE=10
METER=11
RIM=12
INDEX=13
VENT=14
TOP_INK=15
FLASH=16
FLUTING=17

def linear(html):
    c=np.array([int(html[i:i+2],16)/255 for i in [0,2,4]])
    return tuple(np.where(c<=.04045,c/12.92,((c+.055)/1.055)**2.4))

@dataclass
class Part:
    name:str
    mat:int
    phase:float
    move:int
    feature:int
    param:float
    p:np.ndarray
    n:np.ndarray
    grid:np.ndarray
    quads:np.ndarray

    @property
    def title(self):return PALETTE[self.mat][0]

    def tri(self):
        return self.quads[:,[0,1,2,0,2,3]].reshape(-1).astype('u4')

    @property
    def coat(self):return self.title=='Lens coating'

    @property
    def label(self):return self.feature in (FRONT_INK,MODE_INK,SHELL_INK,TOP_INK)


@lru_cache(maxsize=128)
def strips(rows,cols):
    a=np.arange(rows*cols,dtype='i4').reshape(rows,cols)[:-1,:-1].ravel()
    return np.column_stack((a,a+1,a+1+cols,a+cols))


class Machining:
    def __init__(self):
        self.parts=[]
        self.center=(0,0,0)
        self.basis=TOP
        self.set(0)

    def set(self,phase,move=0,feature=0,param=0,center=(0,0,0),basis=TOP):
        self.phase=phase
        self.move=move
        self.feature=feature
        self.param=param
        self.center=center
        self.basis=basis

    def grid(self,name,mat,p,n,grid=None,*,phase=None,move=None,feature=None,param=None,center=None,basis=None):
        rows,cols,_=p.shape
        if basis is None:basis=self.basis
        if center is None:center=self.center
        if grid is None:
            v,u=np.meshgrid(np.arange(rows),np.arange(cols),indexing='ij')
            grid=np.dstack((u,v))
        if n.ndim==2:
            n=np.broadcast_to(n,p.shape)
        p=p.reshape(-1,3)@np.asarray(basis)+np.asarray(center)
        n=n.reshape(-1,3)@np.asarray(basis)
        part=Part(name, M[mat] if isinstance(mat,str) else mat,
                  self.phase if phase is None else phase,
                  self.move if move is None else move,
                  self.feature if feature is None else feature,
                  self.param if param is None else param,
                  p.astype('f4'),n.astype('f4'),grid.reshape(-1,2).astype('f4'),strips(rows,cols))
        self.parts.append(part)
        return part

    def lathe(self,name,mat,profile,steps=128,flutes=0,cut=0.0,*,alpha=0.0,**kw):
        """Revolve a section in (radius, axial depth, outward angle) order."""
        if flutes:steps=flutes*8
        th=np.linspace(0,TAU,steps+1)+alpha
        c,s=np.cos(th),np.sin(th)
        r,z,ang=np.asarray(profile,float).T
        a=np.radians(ang)
        nr,nz=np.cos(a),np.sin(a)
        rr=np.broadcast_to(r[:,None],(len(r),len(th)))
        slope=0.
        if flutes and cut:
            # Rounded, recessed radial scallops. Slope changes the true normal.
            rr=rr+(.5*cut)*(np.cos(flutes*th)-1)
            slope=.5*cut*flutes*np.sin(flutes*th)/np.maximum(rr,.25)
        zz=np.broadcast_to(z[:,None],rr.shape)
        p=np.stack((rr*c,rr*s,zz),axis=-1)
        n=np.stack((nr[:,None]*(c-s*slope),nr[:,None]*(s+c*slope),
                    np.broadcast_to(nz[:,None],rr.shape)),axis=-1)
        n/=np.maximum(np.linalg.norm(n,axis=-1,keepdims=True),1e-8)
        return self.grid(name,mat,p,n,**kw)

    def ring(self,name,mat,ro,ri,lo,hi,b=.13,*,steps=128,n=3,flutes=0,cut=0,**kw):
        """Lathed annulus, including both return surfaces and rounded shoulders."""
        assert ro>ri>=0 and hi>lo,(name,ro,ri,lo,hi)
        b=min(b,(ro-ri)*.46,(hi-lo)*.49)
        profile=[]
        if ri<=1e-5:
            profile.append((.0001,lo,-90))
        else:
            profile+=arc(ri+b,lo+b,b,180,270,n)
        profile+=arc(ro-b,lo+b,b,-90,0,n)
        profile+=arc(ro-b,hi-b,b,0,90,n)
        if ri<=1e-5:
            profile.append((.0001,hi,90))
        else:
            profile+=arc(ri+b,hi-b,b,90,180,n)
            profile.append(profile[0])
        return self.lathe(name,mat,profile,steps=steps,flutes=flutes,cut=cut,**kw)

    def cap(self,name,mat,r,lo,hi,b=.18,*,steps=48,n=3,**kw):
        return self.ring(name,mat,r,0,lo,hi,b,steps=steps,n=n,**kw)

    def prism(self,name,mat,width,height,lo,hi,r=1,b=.12,*,steps=8,n=3,**kw):
        """Extrude a rounded rectangle. The four corner radii can differ."""
        rr=np.broadcast_to(np.asarray(r,float),(4,)).copy()
        b=min(b,float(rr.min())*.98,(hi-lo)*.48)
        assert np.all(rr>0) and width>0 and height>0 and hi>lo,name
        ph=np.linspace(0,pi/2,steps+1)[None,:]+np.arange(4)[:,None]*pi*.5
        a=np.r_[ph.ravel(),ph[0,0]]
        rr=rr[:,None]
        cx=(width/2-rr)*np.array([1,-1,-1,1])[:,None]
        cy=(height/2-rr)*np.array([1,1,-1,-1])[:,None]
        c=np.stack((cx+np.cos(ph)*rr,cy+np.sin(ph)*rr),axis=-1).reshape(-1,2)
        contour=np.vstack((c,c[0]))
        radial=np.column_stack((np.cos(a),np.sin(a)))
        bands=[(-max(width,height),lo,-90),*arc(-b,lo+b,b,-90,0,n),
               *arc(-b,hi-b,b,0,90,n),(-max(width,height),hi,90)]
        p=[]
        norms=[]
        for i,(d,z,theta) in enumerate(bands):
            q=contour+radial*d if i not in (0,len(bands)-1) else contour*1.e-6
            p.append(np.column_stack((q,np.full(len(a),z))))
            nt=radians(theta)
            norms.append(np.column_stack((radial*cos(nt),np.full(len(a),sin(nt)))))
        return self.grid(name,mat,np.asarray(p),np.asarray(norms),**kw)

    def roundcube(self,name,mat,size,r,steps=8,**kw):
        """Six patches of a chamfered cuboid. Its original eight controls remain
        implicit in the sign of each position, for the live Bevel preview."""
        h=np.array(size)*.5
        for axis in range(3):
            i=(axis+1)%3
            j=(axis+2)%3
            for sign in (-1,1):
                def samples(z):
                    pts=z-r+r*np.tan(np.linspace(0,pi/4,steps+1))
                    return np.r_[-pts[::-1],pts]
                u,v=np.meshgrid(samples(h[i]),samples(h[j]))
                p=np.zeros((*u.shape,3))
                p[:,:,i]=u*sign
                p[:,:,j]=v
                p[:,:,axis]=sign*h[axis]
                c=np.clip(p,-h+r,h-r)
                n=p-c
                n/=np.linalg.norm(n,axis=-1,keepdims=True)
                p=c+r*n
                tag=(axis*2+int(sign>0))
                self.grid(name+' '+str(tag),mat,p,n,param=tag,**kw)

def arc(x,z,r,a,b,n):
    return [(x+r*cos(radians(t)),z+r*sin(radians(t)),t) for t in np.linspace(a,b,n+1)]

def small_knob(s,name,xx,yy,ro,lo,hi):
    c=(xx,yy,0)
    s.cap(name+' rim','Milled edge',ro,lo-.05,hi,.08,center=c,steps=40)
    s.cap(name+' recess','Gasket',ro*.70,hi-.04,hi+.018,.025,center=c,steps=32)
    s.cap(name+' well','Optical trap',ro*.53,hi+.012,hi+.024,.005,center=c,steps=24)

def shell(s):
    s.set(0)
    s.roundcube('Cube','Chalk',BODY,RADIUS,steps=9,feature=HOUSING)
    s.set(1,basis=BACK)
    s.prism('Back • seam','Gasket',109.3,65,13.4,16.22,7.8,.4)
    s.prism('Back • plate','Chalk',109.3,65,16.18,19.1,7.8,1.05)
    s.set(1.25,basis=TOP,feature=GRIP)
    # The orange end cap wraps the front and back faces. Its inside edge seats
    # a fine black compression seal over the surface of the cast shell.
    c=(-44.55,-.56,0)
    s.prism('Grip • seal','Gasket',26.55,39.8,-33.72,33.72,(3.1,9.3,10.6,3.8),2.85,steps=15,n=7,center=c)
    s.prism('Grip • overmould','Tangerine',26.10,40.90,-34.2,34.2,(3.3,9.8,11.1,3.85),3.05,steps=16,n=7,center=(-45.0,-.7,0))
    s.set(2,basis=FRONT,feature=RIDGE)
    # Straight linear array. Each rubber land is a separate convex form.
    # The motion study starts with one, then raises Count to twelve.
    for i in range(NGRIP):
        x=-47.0+i*1.075
        s.prism(f'Rib {i+1:02d}','Tangerine',.725,52.8,20.78,21.59,.36,.29,
                steps=4,n=4,center=(x,0,-.10),param=i)
    # Blind lands continue around the wrap.
    for i in range(1,14):
        q=i*.097
        x=-47.0-11.1*sin(q)
        y=-10.05-11.1*cos(q)
        basis=((cos(q),-sin(q),0),(0,0,1),(-sin(q),-cos(q),0))
        s.prism(f'Wrap {i:02d}','Tangerine',.64,52.8,-.25,.48,.318,.24,
                steps=4,n=3,center=(x,y,-.1),param=11+i,phase=2.4,basis=basis)
    s.set(8.35,basis=FRONT)
    # The model code is printed directly on the front face in the common UV pass.

def lens(s):
    s.set(3.0,STATIC,FIXED,center=LENS,basis=FRONT)
    s.ring('Socket • contact gasket','Gasket',30.35,25.85,15.50,16.46,.30,steps=144)
    s.ring('Socket • machined seat','Bead blasted',29.92,25.62,16.28,18.05,.44,steps=144,phase=3.15)
    s.ring('Socket • recessed key','Milled edge',29.02,25.52,17.92,18.26,.072,steps=144,phase=3.35)
    s.ring('Socket • index collar','Black anodized',28.86,25.9,18.18,20.47,.18,steps=144,phase=3.7)
    s.ring('Socket • polished line','Steel',28.80,27.50,20.33,20.55,.064,steps=144,phase=3.82)
    s.ring('Socket • bearing','Gasket',28.15,25.62,20.46,21.21,.19,steps=144,phase=4.0)
    s.cap('Mount key','Orange index',.69,18.25,18.53,.1,steps=36,center=(8.5,0,27.95),feature=INDEX)
    s.set(4.3,FOCUS,FLUTING,center=LENS,basis=FRONT)
    # Focus ring, a pair of precision return shoulders and 120 rounded grooves.
    s.ring('Focus • trailing lip','Black anodized',28.43,26.52,20.88,21.54,.20,steps=144)
    s.lathe('Focus • scallops','Black anodized',
        [(28.09,21.25,-75),(28.42,21.42,-53),(28.54,21.60,-18),
         (28.54,21.69,0),(28.54,25.27,0),(28.51,25.42,17),
         (28.37,25.55,52),(28.08,25.68,70)],
         flutes=120,cut=.45,phase=4.45)
    s.ring('Focus • root','Basalt',28.07,26.30,21.3,25.85,.13,steps=144,phase=4.43)
    s.ring('Focus • front lip','Black anodized',28.43,26.28,25.42,26.02,.16,steps=144,phase=4.6)
    s.ring('Focus • diamond edge','Milled edge',28.37,27.86,25.96,26.14,.056,steps=144,phase=4.61)
    s.ring('Focus • front face','Black anodized',28.06,26.13,25.88,26.46,.12,steps=144,phase=4.81)
    s.ring('Focus • inner gasket','Gasket',26.36,25.70,24.5,26.25,.09,steps=144,phase=4.9)
    s.cap('Focus • painted spot','Orange index',.46,26.43,26.52,.038,steps=24,
          center=(8.5,0,25.7),feature=INDEX,phase=4.82)

    s.set(5.1,OUTER,BARREL,center=LENS,basis=FRONT)
    s.ring('Extension • outer tube','Basalt',25.91,24.2,17.05,27.25,.24,steps=144)
    s.ring('Extension • heel','Polished black',25.96,24.8,18.55,19.08,.12,steps=144)
    s.ring('Extension • depth stripe','Orange index',25.965,24.9,19.05,19.41,.10,steps=144,phase=5.20)
    s.ring('Extension • witness ring','Black anodized',25.98,24.05,26.69,27.42,.19,steps=144,phase=5.27)
    s.ring('Extension • slip seal','Gasket',24.4,23.72,25.42,27.25,.11,steps=144,phase=5.32)
    s.set(5.4,INNER,BARREL,center=LENS,basis=FRONT)
    s.ring('Extension • inner tube','Black anodized',23.89,20.2,17.72,28.46,.23,steps=144)
    s.ring('Extension • seal line','Polished black',23.93,23.13,25.15,25.55,.086,steps=144,phase=5.5)
    s.ring('Extension • crown','Black anodized',24.0,20.3,27.54,29.3,.24,steps=144,phase=5.7)
    s.ring('Extension • face chamfer','Milled edge',23.90,23.58,29.09,29.34,.058,steps=144,phase=5.71)
    s.ring('Identification ring','Basalt',23.56,17.66,28.81,29.32,.16,
           steps=192,feature=FRONT_INK,phase=5.77)
    s.ring('Filter • retainer','Polished black',17.84,16.68,28.49,29.17,.14,steps=144,phase=5.85)
    s.ring('Filter • exposed edge','Milled edge',17.67,17.47,29.088,29.172,.028,steps=144,phase=5.88)

    s.set(6,INNER,RIM,center=LENS,basis=FRONT)
    s.ring('Baffle • upper','Lens shade',20.5,16.46,26.04,28.85,.19,steps=144)
    for i in range(5):
        h=28.74-i*.38
        s.ring('Baffle • step '+str(i+1),'Lens shade',16.55-i*.26,16.16-i*.26,
               h-.46,h,.07,steps=144,n=2,phase=6.02+.03*i)
    s.ring('Baffle • foreground','Polished black',20.26,14.6,24.40,26.97,.25,steps=144,phase=6.19)
    s.ring('Baffle • internal','Basalt',20.70,14.0,20.85,25.20,.38,steps=144,phase=6.22)
    s.ring('Baffle • stop','Lens shade',21.16,12.35,20.05,21.52,.30,steps=144,phase=6.25)
    s.ring('Baffle • bore','Black anodized',13.84,12.63,21.27,21.63,.068,steps=144,phase=6.26)
    for i in range(3):
        s.ring(f'Baffle • inner return {1+i}','Polished black',14.38,13.75,
               21.63+i*.62,21.84+i*.62,.05,steps=128,n=2,phase=6.27)
    # Elements are continuous curved surfaces. Glass fronts are optically
    # composited after the occluding body and all independently driven leaves.
    for k,(rc,d,sag) in enumerate([(14.72,26.84,2.01),(13.75,22.72,-.99)]):
        prof=[]
        for rad in np.linspace(rc,.00001,14):
            z=d+sag*(1-(rad/rc)**2)
            a=90-np.degrees(np.arctan(2*sag*rad/(rc*rc)))
            prof.append((rad,z,a))
        s.lathe('Spherical optic '+str(k+1),'Lens coating',prof,steps=144,phase=6.72+k*.1,
                feature=GLASS,param=k)
    s.ring('Sensor • trap','Optical trap',23.4,8.42,15.52,18.25,.26,steps=128,phase=6.3)
    s.ring('Sensor • window','Coated rear cell',9.77,6.45,15.9,17.93,.35,steps=128,phase=6.3)
    s.cap('Sensor • rear stop','Optical trap',7.0,15.45,17.11,.7,steps=96,phase=6.3)
    for i in range(NBLADES):
        # Nine spring leaves rotate about real pivots on the diaphragm carrier.
        a=TAU*i/NBLADES
        beta=radians(58.5)+a
        dx=np.array((-sin(beta),cos(beta)))
        nx=np.array((cos(beta),sin(beta)))
        pivot=14.75*np.array((cos(a),sin(a)))
        t=np.linspace(0,1,19)
        line=22.3*t
        # At the closed stop the heel of each leaf must still cover its
        # neighbour at the 12.35 mm baffle, including an oblique ray.
        width=np.interp(t,[0,.08,.16,.22,.28,.46,.68,.85,.96,1],
                            [.3,4.2,6.94,8.85,9.28,9.4,8.6,6.3,3.55,.1])
        edge=np.sin(t*pi)*-.42
        p=[];ns=[]
        for fraction in [1,.994,.977,.013,.003,0.]:
            x=pivot[None,:]+line[:,None]*dx+(edge+width*fraction)[:,None]*nx
            h=19.02+(.5-t)*.36-.018*(fraction in [0.,1.])
            p.append(np.column_stack((x,h)))
            norm=np.zeros((len(t),3));norm[:,2]=1.
            if fraction in [0.,1.]:
                norm[:,:2]=nx*(1 if fraction else -1)*.52
                norm/=np.linalg.norm(norm,axis=-1,keepdims=True)
            ns.append(norm)
        s.grid(f'Iris • leaf {i+1:02d}','Iris leaf',np.array(p),np.array(ns),move=LEAF+i,
               feature=APERTURE,phase=6.33+i*.038,param=i)


def controls(s):
    # A two-stage release, concentric witness ring and short throw switch.
    s.set(7.0,center=TRIGGER,basis=TOP)
    s.cap('Release • washer','Gasket',8.80,33.85,34.49,.21,steps=96)
    s.ring('Release • bezel','Black anodized',8.53,5.63,34.21,36.73,.40,steps=96,n=5)
    s.lathe('Release • grip','Black anodized',
            [(8.35,34.51,-50),(8.64,34.68,-18),(8.64,36.02,0),(8.52,36.21,39),(8.30,36.34,68)],
            flutes=66,cut=.25)
    s.ring('Release • polished break','Steel',7.68,7.53,36.55,36.79,.042,steps=96,n=3)
    s.ring('Release • seal','Gasket',5.81,5.21,35.04,36.63,.18,steps=96)
    s.cap('Release • shaft','Basalt',5.19,34.81,37.01,.40,steps=96,n=4,move=BUTTON)
    s.lathe('Release button','Ceramic',[
        (4.38,36.72,-43),(4.94,36.96,-35),(5.14,37.09,-20),(5.16,37.35,4),
        (5.06,37.58,28),(4.83,37.72,68),(4.63,37.76,90),(4.26,37.72,101),
        (3.3,37.54,98),(2.6,37.46,95),(1.2,37.36,94),(.0001,37.35,90)],
        steps=96,move=BUTTON,phase=7.1)
    # A short lever projects from the knurled on/off collar.
    s.prism('Switch • tongue','Black anodized',9.65,4.35,34.54,36.36,1.93,.44,
            center=(-36.4,-1.5,0),steps=8,phase=7.15)
    s.cap('Switch • index','Orange index',.69,36.33,36.47,.05,center=(-33.65,-1.5,0),steps=32)
    # Flash sync slot with inset contacts and returns.
    s.set(7.6,center=(-10.8,0,0))
    s.prism('Sync • seat','Milled edge',20.5,19.5,33.88,34.57,2.1,.20)
    s.prism('Sync • insulator','Basalt',18.4,16.9,34.50,34.91,.73,.11)
    for i,side in enumerate([-1,1]):
        c=(-10.8+9.3*side,0,0)
        s.prism('Sync • rail '+str(i),'Bead blasted',1.72,19.2,34.22,36.22,.65,.19,center=c)
        s.prism('Sync • return '+str(i),'Steel',3.65,19.36,36.10,36.82,.81,.21,
                center=(-10.8+8.25*side,0,0))
        s.prism('Sync • contact strip '+str(i),'Milled edge',.42,14.4,34.85,35.04,.185,.07,
                center=(-10.8+5.23*side,0,0),steps=3)
    s.cap('Sync • center contact','Steel',1.81,34.87,35.13,.09,steps=44)
    for i in range(4):
        s.cap('Sync • pad '+str(i+1),'Contact',.70,34.87,35.065,.08,
              center=(-10.8+(i-1.5)*2.34,5.08,0),steps=24)
    # P/A/S/M selector, with a bright datum on the fixed shoulder.
    s.set(7.35,STATIC,center=DIAL)
    s.cap('Mode • base','Gasket',11.58,33.75,34.49,.26,steps=96)
    s.cap('Mode • footing','Black anodized',11.15,34.39,35.18,.21,steps=96)
    s.ring('Mode • bearing','Gasket',10.87,7.75,35.07,35.78,.11,steps=96)
    s.prism('Mode • datum','Orange index',2.93,1.09,33.96,34.16,.495,.061,
            center=(19.17,.0,0),steps=6)
    s.set(7.45,MODE,center=DIAL)
    s.cap('Selector • inner','Bead blasted',10.86,35.58,39.16,.41,steps=96)
    s.lathe('Selector • knurl','Bead blasted',
            [(10.58,35.5,-75),(11.04,35.65,-55),(11.29,35.95,-15),(11.29,36.01,0),
             (11.29,38.67,0),(11.27,38.72,12),(11.08,38.93,45),(10.67,39.10,74)],
             flutes=84,cut=.41)
    s.ring('Selector • chamfer','Steel',10.99,10.36,38.91,39.24,.12,steps=96)
    s.cap('Mode dial','Black anodized',10.51,39.10,39.28,.071,steps=96,n=3,feature=MODE_INK)
    s.ring('Mode • center ring','Milled edge',4.24,3.98,39.20,39.30,.048,steps=72)
    s.cap('Mode • lock','Basalt',3.88,39.22,39.42,.09,steps=72)
    # Paired microphone perforations.
    s.set(7.84,STATIC,VENT)
    for side in (-1,1):
        for i in range(3):
            for j in range(2):
                s.cap('Microphone • '+str(side)+' '+str(i)+str(j),'Gasket',.61,33.97,34.033,.02,
                      center=(10.10+i*2.18,7.32*side+j*1.98,0),steps=16,n=2)

def finish(s):
    s.set(8.0,STATIC,FLASH,center=(42.45,0,19.15),basis=FRONT)
    s.prism('Flash • seal','Gasket',19.85,9.43,15.41,16.49,3.38,.36,steps=12,n=4)
    s.prism('Flash • frame','Black anodized',19.46,9.08,16.08,16.61,3.19,.24,steps=12,n=4)
    s.prism('Flash • inner edge','Polished black',18.66,8.26,16.39,16.71,2.74,.128,steps=12,n=3)
    s.prism('Flash • reflector','Bead blasted',16.65,6.31,16.54,16.77,2.10,.10,steps=12)
    s.prism('Flash • inner diffuser','Diffuser',15.74,5.57,16.68,16.83,1.76,.062,steps=12)
    for i in range(26):
        x=(i-12.5)*.546
        height=4.88-.95*max(0,(abs(x)-5.9))**2
        s.prism(f'Flash • prism {i:02d}','Fresnel',.43,height,16.79,16.98,.211,.085,steps=2,n=2,
                center=(42.45+x,0,19.15))
    # AF assist and sensor.
    s.set(8.14,STATIC,METER,center=(42.32,0,7.03),basis=FRONT)
    s.cap('AF • socket','Gasket',3.17,15.38,16.28,.27,steps=60)
    s.ring('AF • edge','Milled edge',2.9,2.39,16.15,16.42,.116,steps=60)
    s.cap('AF • filter','Polished black',2.57,16.04,16.39,.14,steps=60)
    s.lathe('AF • optic','AF glass',[(2.03,16.39,64),(1.81,16.50,68),
            (1.19,16.75,73),(.73,16.84,81),(.0001,16.88,90)],steps=48)
    s.cap('Pilot • socket','Gasket',1.40,15.57,15.98,.17,steps=40,center=(49.52,0,7.03))
    s.cap('Pilot • lens','Status light',1.00,15.93,16.13,.09,steps=40,center=(49.52,0,7.03))
    # Strap anchors. Rings are deliberately open with a real hole.
    for side in (-1,1):
        x=56 if side==1 else -58
        c=(x,0,11.38)
        s.set(8.22,center=c,basis=RIGHT if side>0 else LEFT)
        s.prism(f'Lug • foot {side}','Milled edge',8.82,8.16,-1.9,.55,2.15,.42,steps=7)
        s.set(8.26,center=(x+side*2.58,0,11.38),basis=FRONT)
        s.ring(f'Lug • eye {side}','Steel',3.39,1.48,-1.91,1.91,.61,steps=56,n=5)
        s.ring(f'Lug • ferrule {side}','Milled edge',2.21,1.48,1.62,1.95,.11,steps=48)
    # Warm-white back, flush glass, thumb controls. A glimpse on orbit.
    s.set(8.55,basis=BACK,center=(5.4,0,-.8))
    s.prism('Monitor • recess','Basalt',70.1,50.43,18.42,19.69,4.4,.48)
    s.prism('Monitor • graphite','Polished black',69.32,49.71,19.58,20.11,4.10,.22)
    s.prism('Monitor • glass','Carbon display',64.27,44.86,20.06,20.28,1.91,.089)
    s.set(8.62,basis=BACK,center=(42,0,-4.41))
    s.ring('Rear • wheel','Black anodized',8.10,4.97,18.94,21.64,.49,steps=80)
    s.cap('Rear • select','Basalt',4.65,18.95,21.71,.69,steps=64)
    s.cap('Rear • left','Basalt',2.96,18.95,20.40,.43,steps=44,center=(37.6,0,11.65))
    s.cap('Rear • right','Basalt',2.96,18.95,20.40,.43,steps=44,center=(47,0,11.65))
    # Real baseplate seat and tripod receiver, visible from below.
    s.set(8.7,basis=((1,0,0),(0,-1,0),(0,0,-1)),center=(8.5,0,0))
    s.cap('Tripod • well','Gasket',5.03,33.72,34.04,.10,steps=56)
    s.ring('Tripod • insert','Steel',4.77,3.18,33.94,34.12,.068,steps=64)
    s.prism('Foot • front','Gasket',14.6,3.82,33.93,34.33,1.73,.15,center=(39,-7.95,0))
    s.prism('Foot • rear','Gasket',14.6,3.82,33.93,34.33,1.73,.15,center=(39,7.95,0))
    s.prism('Foot • grip','Gasket',12.46,5.8,34.05,34.33,2.20,.12,center=(-45,0,0))

def camera():
    s=Machining()
    shell(s)
    lens(s)
    controls(s)
    finish(s)
    return s.parts

def ink_uv(part):
    x,y,z=part.p.T
    if part.feature==FRONT_INK:
        u=(x-LENS[0])/48*.5+.25
        v=.25-(z-LENS[2])/48*.5
    elif part.feature==MODE_INK:
        u=(x-DIAL[0])/22*.5+.75
        v=.25-y/22*.5
    elif part.feature==SHELL_INK or part.feature==HOUSING:
        u=.25+(x-43.2)/20*.5
        v=.75-(z+20.4)/20*.5
    else:
        u,v=x*0,y*0
    return np.column_stack((u,v)).astype('f4')

def report(parts):
    print(f'{len(parts)} separate pieces, {sum(len(p.quads)*2 for p in parts):,} triangles')
    assert all(np.isfinite(p.p).all() and np.isfinite(p.n).all() for p in parts)
    for p in parts:
        assert np.min(np.linalg.norm(p.n,axis=1))>.95,p.name
        assert np.max(np.linalg.norm(p.n,axis=1))<1.05,p.name
        assert np.max(p.quads)<len(p.p)
    print('All normals, positions and quads valid')
    print('Lower',np.min(np.concatenate([p.p for p in parts]),axis=0),
          'upper',np.max(np.concatenate([p.p for p in parts]),axis=0))

if __name__=='__main__':report(camera())

