"""Deploy individual parts of the shaped invitation out of their own anchors.

An initially edge-on span turns toward the reader. Each paper strip retains
the arc length of the typeset source at every position. One traveling band of
rake, a tiny cast on the stock and a trace of red inside the cut are all tied
to its spatial tangent.
"""
from pathlib import Path
import sys
ROOT = Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT.parent))
import guard
guard.gentle()
sys.path.insert(0,str(ROOT))


import numpy as np
from counter import sleeve
from ink import *
from leaf import draw_grid
from message import REDINK,INK


def open_run(c,q,from_x,offset,sign,reached,tone,p,aperture=.306,kind='wide'):
    if p<.004:return
    if p>.996:return q.draw(c,tone,dx=float(offset[0]),dy=float(offset[1]))
    w,h,x,y,k,shader=sleeve(q)
    nx=3+math.ceil(q.w/4.86)
    ny=5
    dist=(np.linspace(x,x+w/k,nx,dtype=np.float32)-from_x)*sign
    if sign<0:dist=dist[::-1]
    travel=np.maximum(0,dist)
    u=travel/max(24,travel[-1])
    delay=.52*np.power(u,1.31)
    local=np.clip((p-delay)/(1-delay),0,1)
    angle=(1-local)**1.11*(PI*.5-.004)
    arc=np.sin(PI*local)
    # Right and left paper leave the table in opposed arcs.
    pitch=(.095*np.sin(PI*u)+.068*sign*u)*arc
    twist=sign*(.14-.35*u)*arc
    cb,sb=np.cos(angle),np.sin(angle)
    cp,sp=np.cos(pitch),np.sin(pitch)
    ct,st=np.cos(twist),np.sin(twist)
    tangent=np.stack((sign*cb*cp,sp,-sb*cp),axis=1)
    transverse=np.stack((-sign*cb*sp,cp,sb*sp),axis=1)
    light=np.stack((sign*sb,np.zeros_like(sb),cb),axis=1)
    side=transverse*ct[:,None]+light*st[:,None]
    normal=light*ct[:,None]-transverse*st[:,None]
    center=np.empty_like(tangent)
    center[0]=[sign*travel[0],0,0]
    center[1:]=center[0]+np.cumsum((tangent[:-1]+tangent[1:])*.5*np.diff(travel)[:,None],axis=0)
    cy=q.baseline-q.size*.345
    cross=np.linspace(y,y+h/k,ny,dtype=np.float32)[:,None,None]-cy
    points=center[None,:,:]+side[None,:,:]*cross
    lens=2490.
    m=lens/(lens-points[:,:,2:3])
    xy=m*points[:,:,:2]
    xy+=np.array((from_x+offset[0],cy+offset[1]),np.float32)
    base=np.array(split(tone),dtype=np.float32)
    spec=np.clip((-.27*normal[:,1]+.63*normal[:,0]*sign+.715*normal[:,2]),0,1)**29
    nz=np.maximum(0,normal[:,2])
    red=np.array(split(REDINK),dtype=np.float32)
    front=np.minimum(1,np.maximum(.0,1.49*sb-.21))
    col=(base+(red-base)*front[:,None])*(.75+.26*nz[:,None])
    col+=.39*247*spec[:,None]
    rgb8=np.clip(col,0,255).astype(np.uint32)
    vis=np.clip((nz-.113)*4.57,0,1)
    if float(np.max(vis))<.0019:return
    aa=np.rint(vis*255).astype(np.uint32)
    packed=(aa<<24)|(rgb8[:,0]<<16)|(rgb8[:,1]<<8)|rgb8[:,2]
    ps=points[:,:,2].mean(0)
    flat=np.clip((-ps+5)/60,0,1)
    shadow=xy.copy()
    shadow[:,:,0]+=flat*3.71
    shadow[:,:,1]+=flat*5.45
    dark=np.rint(48*vis*flat*arc).astype(np.uint32)
    if sign<0:
        xy=xy[:,::-1]
        shadow=shadow[:,::-1]
        packed=packed[::-1]
        dark=dark[::-1]
    if aperture:
        from sensors import local_texture
        shader,w,h=local_texture(c,q,xy,aperture,kind)
    draw_grid(c,shadow,shader,((dark<<24)|np.uint32(0x291F1D)).tolist()*ny,w,h)
    draw_grid(c,xy,shader,packed.tolist()*ny,w,h)
