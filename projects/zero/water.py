"""A rolling water lens over the two editorial macro frames.

Trace through both air-water boundaries of a sphere. Sample the finished
foreground through the lens. A studio hemisphere and a warm, reflected petal
supply the rim reflections. Work only in a small tile surrounding the drop.
"""
from pathlib import Path
import math,sys
D=Path(__file__).resolve().parent
sys.path.insert(0,str(D.parent))
import guard
guard.gentle()
import numpy as np
import cv2 as cv
cv.setNumThreads(1)

def dot(a,b):
    return sum(i*j for i,j in zip(a,b))
def through(ray,normal,ratio):
    ci=dot(ray,normal)
    rad=np.maximum(0.,1.-ratio**2*(1.-ci*ci))
    factor=ratio*ci+np.sqrt(rad)
    return tuple(ratio*a-factor*b for a,b in zip(ray,normal))
def lerp(a,b,t):
    return a+(b-a)*t
def clip(x):
    return np.minimum(1.,np.maximum(0.,x))
def ease(x):
    x=clip(x)
    return x*x*(3.-2.*x)

def dew(buf,x,y,radius,*,shape=0.,press=0.,turn=0.,alpha=1.,dark=0.,pool=.5,shadow=1.,reflection=.93):
    # Native Windows BGRA. Trace the refraction and tint in RGB.
    if radius<.2 or alpha<.003:return
    h,w=buf.shape[:2]
    reach=radius*1.95+2
    x0=max(0,math.floor(x-reach));x1=min(w,math.ceil(x+reach))
    y0=max(0,math.floor(y-reach));y1=min(h,math.ceil(y+reach))
    if x0>=x1 or y0>=y1:return
    yy,xx=np.mgrid[y0:y1,x0:x1].astype(np.float32)
    dx=(xx+.5-x)/radius
    dy=(y-yy-.5)/radius
    u=dx/(1.+press)
    v=dy*(1.+press)
    d2=u*u+v*v
    z=np.sqrt(np.maximum(.00001,1.-d2))
    distance=lerp(np.sqrt(d2),np.maximum(abs(u),abs(v)),shape)
    mask=clip((1.-distance)*radius+.5)*alpha
    n=(u,v,z)
    inside=through((0.,0.,-1.),n,.75018755)
    t=-2.*dot(inside,n)
    outpos=tuple(i+t*d for i,d in zip(n,inside))
    outdir=through(inside,tuple(-p for p in outpos),1.333)
    toplane=clip((-1.245-outpos[2])/np.minimum(-.06,outdir[2]))*2.35
    sampleX=outpos[0]+toplane*outdir[0]
    sampleY=outpos[1]+toplane*outdir[1]
    if reflection>0.:
        # A pearl of water touches the petal very near its lower pole.
        # The background is closer than the conjugate of this ball lens,
        # so the vessels remain visible through the center of the drop.
        depth=np.maximum(0.,(-1.095-outpos[2])/np.minimum(-.12,outdir[2]))
        depth=np.minimum(depth,2.4)
        weight=min(1.,reflection)
        sampleX=lerp(sampleX,outpos[0]+depth*outdir[0],weight)
        sampleY=lerp(sampleY,outpos[1]+depth*outdir[1],weight)
    mapX=x-.5+radius*sampleX*(1.+press)
    mapY=y-.5-radius*sampleY/(1.+press)
    refracted=cv.remap(buf,mapX,mapY,cv.INTER_LINEAR,borderMode=cv.BORDER_REFLECT_101)[:,:,2::-1]
    tile=buf[y0:y1,x0:x1,2::-1]
    own=tile.astype(np.float32)/255.
    # Air-side Schlick at 1.333. The reflection changes with the contact angle.
    rx,ry,rz=(2.*z*u,2.*z*v,2.*z*z-1.)
    fresnel=.02037+.97963*(1.-z)**5
    rr=rx*math.cos(turn)+ry*math.sin(turn)
    vv=ry*math.cos(turn)-rx*math.sin(turn)
    softbox=np.exp(-((rr+.571)**2*18.+(vv-.627)**2*116.+(rz-.516)**2*12.))
    sparkle=np.exp(-((rr+.626)**2+(vv-.643)**2+(rz-.443)**2)*148.)
    glint2=np.exp(-((rr+.376)**2+(vv-.685)**2+(rz-.629)**2)*207.)
    tall=np.exp(-((rr-.866)**2*134.+(vv-.073)**2*13.+(rz-.506)**2*25.))
    reflected=np.array([.072,.129,.054],np.float32)
    light=np.array([.989,.892,.946],np.float32)
    blur=ease((vv+.19)*2.1)*.84
    env=reflected+(light-reflected)*blur[...,None]
    env+=np.array([.25,.076,.161],np.float32)*clip(-vv*1.75)[...,None]
    if reflection>0.:
        # The two petals on opposite banks occupy different solid angles.
        # Integrate a thin, bright edge around each reflected blade.
        arc=.738*ry-.675*rx+.139*rz+.058*np.sin(3.14*rx)+.093*turn
        opening=ease((abs(arc)-.112)/.384)
        facing=ease(4.*arc+.5)
        dusk=np.array([.406,.066,.148],np.float32)
        dawn=np.array([.952,.363,.523],np.float32)
        petal=lerp(dusk,dawn,facing[...,None])
        streak=np.exp(-170.*(abs(arc)-.213)**2)
        edge=petal*(.81+.119*np.cos(62.*arc+3.*rz)+streak*.56)[...,None]
        env=lerp(env,edge,(opening*.922*min(1.,reflection))[...,None])
    interior=(refracted.astype(np.float32)/255.)**2.12
    rim=.235+.765*ease((z+.027)/.955)
    color=interior*rim[...,None]
    # The far arc concentrates a little colored light on the lower rim.
    arc=np.exp(-((np.sqrt(d2)-.837)**2*91.+(dx-.277)**2*2.6+(dy+.76)**2*3.47))
    color+=arc[...,None]*np.array([.849,.537,.747],np.float32)
    if reflection>0.:
        # Transmission loses more energy on the far side of the lens.
        # The caustic above restores the narrow illuminated arc.
        tint=.094+.131*ease((vv-.025)*2.11)+.153*ease((distance-.538)/.431)
        color*=np.maximum(.19,1.-reflection*tint)[...,None]
        color+=arc[...,None]*np.array([.327,.252,.304],np.float32)*reflection
    air=.064+.087*reflection
    color=lerp(color,env,(air+(1.-air)*fresnel)[...,None])
    color+=(softbox*.97+sparkle*1.39+glint2*1.33+tall*.32)[...,None]
    color+=.043*clip(vv)[...,None]
    color=np.sqrt(clip(color))
    color=lerp(color,np.full((1,1,3),.084,np.float32),dark)
    # Colored elliptical contact shadow and caustic on the receiving surface.
    s=.68+.41*pool
    shadowing=.24*np.exp(-2.01*((dx-.238)**2+(dy+.248)**2*s))
    shadowing+=.24*np.exp(-41.*(np.sqrt((dx-.056)**2+(dy+.093)**2)-.986)**2)
    cast=clip(shadowing*shadow*alpha*(1.-dark))
    own=own*(1.-cast[...,None])
    tile[:]=np.uint8(clip(lerp(own,color,mask[...,None]))*255.+.5)
