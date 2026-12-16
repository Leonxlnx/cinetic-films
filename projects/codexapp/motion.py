"""Easing, optical centering and the clean 60 Hz clock."""
from desktop import *
from math import *
FPS=60.
FRAMES=2700
def onset(n):return (n+.5)*240./7.
def pair(a,b,k):return tuple(mix(x,y,k)for x,y in zip(a,b))
def arc(p,q,k,ax=.0,ay=.0):
    x,y=pair(p,q,k)
    arc=k*(1.-k)*4.
    return x+ax*arc,y+ay*arc
def snap(f,a,b):
    # A shorter rise than recovery. Both ends are flat in velocity.
    t=ramp(f,a,b)
    return 1.-(1.-t)**4*(1.+4.*t)
def coast(f,a,b):
    x=ramp(f,a,b)
    return sin(.5*pi*x)**2
def punch(f,hit,delay=5.,release=11.):
    return coast(f,hit-delay,hit)*(1.-coast(f,hit,hit+release))
def arrive(f,a,b,n=.036):
    t=ramp(f,a,b)
    return snap(f,a,b)+n*exp(-((t-.623)/.181)**2)*sin(t*pi)
def active(f,a,b,i=5.,o=5.):return smooth(f,a-i,a)*smooth(f,b+o,b)
def lensmove(a,b,t,x=960.,y=540.,ax=.0,ay=.0,bias=0.):
    # Hold a screen point while focus passes through it. Geometric field of view.
    ax1=(x-a[0])/a[2];ay1=(y-a[1])/a[2]
    bx1=(x-b[0])/b[2];by1=(y-b[1])/b[2]
    scale=exp(mix(log(a[2]),log(b[2]),t))
    ref=arc((ax1,ay1),(bx1,by1),t,ax,ay)
    return fit(*ref,scale,x,y)
def point_tween(p,q,t):
    return tuple(mix(a,b,t)for a,b in zip(p,q))
def lenslock(a,b,t,mx,my,ax=.0,ay=.0):
    scale=exp(mix(log(a[2]),log(b[2]),t))
    pt=arc(point(a,mx,my),point(b,mx,my),t,ax,ay)
    return fit(mx,my,scale,*pt)
def margin(q,label,order):
    if label:return
    q.tile(.0,.0,9.,12.,.0,0xff5566)
def center(g,txt,height,face,track,x=960.,y=540.):
    letters,b,w=g.press.layout(face,txt,track)
    z=height/(b[3]-b[1])
    return x-z*.5*(b[0]+b[2]),y-z*.5*(b[1]+b[3]),z
def field_vfx(scene,info,flush=True):
    if flush:scene.flush()
    scene.shadow(info)
    scene.full('field',scene.image,('castMap',),**info)
def draw_vfx(scene,info):
    scene.flush()
    scene.gl.enable(gl.DEPTH_TEST)
    scene.use('face',scene.image,('castMap',),castOnly=0,**info).render(gl.TRIANGLES,instances=int(info['pos'][3])*2)
    scene.gl.disable(gl.DEPTH_TEST)
def message(q,txt,h=75.,x=960.,y=540.,alpha=1.,ink=NIGHT,offset=0.,face='display',track=-.023):
    if alpha<.0002:return
    return q.line(txt,h,x+offset,y,face,ink,alpha,track)
def normalized_cam(mx,my,x,y,z):return fit(mx,my,z,x,y)
def align(t,l,r,a,b,curve=coast):return mix(a,b,curve(t,l,r))
