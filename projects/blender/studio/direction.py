"""Aperture | motion language and the 60 Hz exposure model.

All edits are on integer frame numbers. Inside a shot the 3D camera, control
values and pointer can be sampled at arbitrary shutter times. A control
may move through an exposure. Its discrete consequence never leaks backward
through the cut. Native F-curves are sampled from the background .blend.
"""
from __future__ import annotations
from dataclasses import dataclass, field, replace
from pathlib import Path
from functools import lru_cache
import math, json, colorsys, bisect
import numpy as np
from optics import Pose, vec, Eye, jitters, factory, cam, ORANGE, PROJECT
import editor as E
import thin_lens
from letters import draw as txt,width

# Geometry and editor density by workspace.
CLAY=Pose(shade=0,chosen=0,grain=.003,vignette=0,glow=0,cavity=.49,ridge=1.35,ui=1.6,
          slide=0.,cell=0.,aperture=0,gridOpacity=.86)
MAT=replace(CLAY,shade=1,gridOpacity=.48,leafLight=1.38,grain=.004,cavity=.47,ridge=0.)
LIT=Pose(az=-23.,el=16.,dist=316.,span=196.,slide=0,cell=0,grain=.007,vignette=.026,
         glow=.014,leafLight=1.43,cavity=.62)
LAUNCH=replace(CLAY,az=factory()[0],el=factory()[1],size=(32,32,32),aim=(-.6622,-1.472,.0214),
               dist=588.418,span=1033.5,dest=(789.,501.),stage=0,bevel=0,cavity=0,ridge=0.,ui=1,
               gridOpacity=1.,chosen=1)
# Front glass, diaphragm, mode dial face, orange end and release coordinates.
GLASS=np.array((8.5,-28.85,-1.45))
SLIT=np.array((8.5,-19.02,-1.45))
KNOB=np.array((33.,0.,39.3))
RIBS=np.array((-41.,-21.42,14.4))
BUTTON=np.array((-44.8,-1.5,37.4))
STUDIO=cam.linear('E7E5E1')

def unit(x):return max(0.,min(1.,x))
def progress(f,start,end):return unit((f-start)/(end-start))
def smooth(f,a,b):
    v=progress(f,a,b)
    return v*v*(3.-2.*v)
def soft(f,a,b):
    v=progress(f,a,b)
    return v*v*v*(10.-15.*v+6.*v*v)
def in_(f,a,b,p=3.):return progress(f,a,b)**p
def out(f,a,b,p=3.):return 1.-(1.-progress(f,a,b))**p
def follow(f,a,b,lead=.54):
    v=progress(f,a,b)
    return smooth(v,0.,1.)*(1.-lead)+out(v,0.,1.)*lead
def mix(a,b,t):return a+(b-a)*t
def blend(a,b,t):return np.asarray(a)*(1.-t)+np.asarray(b)*t
def bridge(f,start,end,a,b,blend_=smooth):
    t=blend_(f,start,end)
    if isinstance(a,(list,tuple,np.ndarray)):return blend(a,b,t)
    return mix(a,b,t)
def bend(a,b,c,d,t):
    u=1.-t
    return u**3*np.asarray(a)+3*u*u*t*np.asarray(b)+3*u*t*t*np.asarray(c)+t**3*np.asarray(d)
def curved(f,start,end,a,b,c,d,ease=smooth):
    return bend(a,b,c,d,ease(f,start,end))
def contact(f,at,hold=0):
    return smooth(f,at-2.,at+1.)*(1.-smooth(f,at+1+hold,at+7+hold))
def index_at(f,initial,events):
    i=bisect.bisect_right([v[0] for v in events],f)-1
    return initial if i<0 else events[i][1]
def pin(p,point,destination):return p.pin(point,destination)
def srgb(html):return tuple(int(html[k:k+2],16)/255 for k in (0,2,4))
def hsv(html):return colorsys.rgb_to_hsv(*srgb(html))
def hex_(hue,sat,value):return E.hexcol(colorsys.hsv_to_rgb(hue,sat,value))
@lru_cache(maxsize=1)
def tracks():
    raw=json.loads((PROJECT/'source'/'native-motion.json').read_text(encoding='utf-8-sig'))
    return {k:x['samples'] for k,x in raw.items()}
def native(key,frame):
    q=tracks()[key]
    ix=max(0.,min(len(q)-1.-1e-8,8.*(frame-1.)))
    j=int(ix)
    return mix(q[j],q[j+1],ix-j)
def pose_at(p,frame,motion=True):
    stage=native('outer',frame)
    return replace(p,slide=stage,cell=native('cell',frame)-stage,focus=native('focus',frame),
                   press=native('trigger',frame),dial=native('dial',frame),
                   iris=native('iris',frame) if motion else p.iris)
def center_at(frame,pt=SLIT):
    return np.asarray(pt)-vec(0,native('cell',frame),0)

@dataclass(frozen=True)
class Plan:
    p:Pose|None
    gui:object=None
    n:int=6
    shutter:float=.36
    graphics:int=1
    note:str=''
@dataclass(frozen=True)
class Scene:
    start:int
    action:str
    fn:object

REGISTRY={}
def cut(frame,title):
    def take(fn):
        if frame in REGISTRY:raise KeyError(frame)
        REGISTRY[frame]=Scene(frame,title,fn)
        return fn
    return take
def load(studio=True):
    import material, modeling, lighting, animation, finish
    if 0 not in REGISTRY:raise ValueError('Missing opening')
    import sleeves
    sleeves.install()
    if studio:
        import showcase
        showcase.install()
def find(f):
    seq=sorted(REGISTRY)
    k=bisect.bisect_right(seq,f)-1
    if k<0 or f>2699:raise ValueError('Unavailable frame '+str(f))
    return REGISTRY[seq[k]]
def expose(image,gui):
    surf,c=E.on_image(image)
    gui(c)
    surf.flushAndSubmit()
class Director:
    def __init__(self,width=1920):
        self.eye=Eye(width)
        self.overlay=np.zeros((self.eye.h,self.eye.w,4),'u1')
    def __enter__(self):return self
    def __exit__(self,*args):self.eye.release()
    def shoot(self,f:int,quality=1.,still=0,force_n=0):
        fn=find(f).fn
        one=fn(f,float(f))
        if one.p is None:
            self.overlay.fill(0)
            expose(self.overlay,one.gui)
            return self.overlay
        n=force_n or max(1,round(one.n*quality))
        if still:n=still
        gui=one.gui
        g=1 if quality<.47 or not gui or still else min(n,one.graphics)
        eye=self.eye
        eye.reset()
        mid=-1
        for i,jitter in enumerate(jitters(n)):
            t=f if still else f+one.shutter*((i+.5)/n-.5)
            state=fn(f,t) if abs(t-f)>1e-7 else one
            if g>1:
                group=min(g-1,int((i+.5)/n*g))
                if group!=mid:
                    t_ui=f+one.shutter*((group+.5)/g-.5)
                    ui=fn(f,t_ui).gui
                    self.overlay.fill(0)
                    if ui:expose(self.overlay,ui)
                    eye.gui(self.overlay)
                    mid=group
            eye.layer(thin_lens.shift(state.p,i,n),1./n,jitter)
        rgba=eye.result()
        if gui and g==1:
            rgba=rgba.copy()
            expose(rgba,gui)
        return rgba

